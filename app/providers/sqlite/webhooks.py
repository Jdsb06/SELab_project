"""SQLite outbox queue, lease fencing, and retained attempt history."""

import sqlite3
from dataclasses import replace
from typing import cast
from uuid import uuid4

from app.providers.webhooks import Delivery, DeliveryAttempt, DeliveryWork, WebhookEvent

COLUMNS = (
    "d.id,d.event_id,d.endpoint_id,d.status,d.attempts,d.cycle,d.next_attempt_at,d.last_status"
)


class SQLiteWebhookSession:
    connection: sqlite3.Connection

    def enqueue_event(self, id: str, txn_id: str, now: str) -> None:
        endpoints = self.connection.execute(
            """
            SELECT w.id FROM webhook_endpoints w
            WHERE w.enabled=1 AND EXISTS (
                SELECT 1 FROM entries e JOIN accounts a ON a.id=e.account_id
                WHERE e.txn_id=? AND a.kind='MERCHANT' AND a.user_id=w.merchant_id
            )
            """,
            (txn_id,),
        ).fetchall()
        self.connection.executemany(
            "INSERT INTO webhook_deliveries(id,event_id,endpoint_id,next_attempt_at) VALUES(?,?,?,?)",
            ((f"delivery_{uuid4().hex}", id, endpoint[0], now) for endpoint in endpoints),
        )

    def add_endpoint(self, id: str, owner: str, url: str, secret_ref: str, now: str) -> None:
        self.connection.execute(
            "INSERT INTO webhook_endpoints(id,merchant_id,url,secret_ref,created_at) VALUES(?,?,?,?,?)",
            (id, owner, url, secret_ref, now),
        )

    def disable_endpoint(self, id: str, owner: str) -> bool:
        result = self.connection.execute(
            "UPDATE webhook_endpoints SET enabled=0 WHERE id=? AND merchant_id=?", (id, owner)
        )
        return result.rowcount == 1

    def webhook_events(self, owner: str, after: str | None, limit: int) -> list[WebhookEvent]:
        rows = self.connection.execute(
            """
            SELECT ev.id,ev.type,ev.txn_id,ev.created_at FROM events ev
            WHERE ev.rowid > COALESCE((SELECT rowid FROM events WHERE id=?), 0)
              AND EXISTS (
                  SELECT 1 FROM entries e JOIN accounts a ON a.id=e.account_id
                  WHERE e.txn_id=ev.txn_id AND a.kind='MERCHANT' AND a.user_id=?
              )
            ORDER BY ev.rowid LIMIT ?
            """,
            (after, owner, limit),
        )
        return [WebhookEvent(*row) for row in rows]

    def deliveries(self, owner: str, limit: int) -> list[Delivery]:
        rows = self.connection.execute(
            f"SELECT {COLUMNS} FROM webhook_deliveries d JOIN webhook_endpoints w "
            "ON w.id=d.endpoint_id WHERE w.merchant_id=? ORDER BY d.rowid DESC LIMIT ?",
            (owner, limit),
        )
        return [Delivery(*row) for row in rows]

    def delivery(self, owner: str, id: str) -> Delivery | None:
        row = self.connection.execute(
            f"SELECT {COLUMNS} FROM webhook_deliveries d JOIN webhook_endpoints w "
            "ON w.id=d.endpoint_id WHERE w.merchant_id=? AND d.id=?",
            (owner, id),
        ).fetchone()
        return Delivery(*row) if row is not None else None

    def delivery_attempts(self, id: str) -> list[DeliveryAttempt]:
        rows = self.connection.execute(
            "SELECT cycle,attempt,started_at,finished_at,result,http_status "
            "FROM webhook_attempts WHERE delivery_id=? ORDER BY cycle DESC,attempt DESC LIMIT 100",
            (id,),
        )
        return [DeliveryAttempt(*row) for row in rows]

    def replay_delivery(self, id: str, now: str) -> bool:
        result = self.connection.execute(
            """
            UPDATE webhook_deliveries
            SET status='PENDING',attempts=0,cycle=cycle+1,next_attempt_at=?,last_status=NULL
            WHERE id=? AND status IN ('DEAD','DELIVERED')
              AND EXISTS (SELECT 1 FROM webhook_endpoints WHERE id=endpoint_id AND enabled=1)
            """,
            (now, id),
        )
        return result.rowcount == 1

    def claim_delivery(self, now: str, lease_until: str) -> DeliveryWork | None:
        self.connection.execute(
            """
            UPDATE webhook_attempts AS a SET result='LEASE_EXPIRED',finished_at=?
            WHERE a.result='IN_FLIGHT' AND EXISTS (
                SELECT 1 FROM webhook_deliveries d WHERE d.id=a.delivery_id
                AND d.cycle=a.cycle AND d.attempts=a.attempt AND d.lease_until<=?
            )
            """,
            (now, now),
        )
        self.connection.execute(
            "UPDATE webhook_deliveries SET status='DEAD',lease_until=NULL "
            "WHERE status='IN_FLIGHT' AND attempts=6 AND lease_until<=?",
            (now,),
        )
        row = self.connection.execute(
            f"""
            SELECT {COLUMNS},w.url,w.secret_ref,e.payload_json
            FROM webhook_deliveries d JOIN webhook_endpoints w ON w.id=d.endpoint_id
            JOIN events e ON e.id=d.event_id
            WHERE w.enabled=1 AND d.attempts<6 AND (
                (d.status='PENDING' AND d.next_attempt_at<=?)
                OR (d.status='IN_FLIGHT' AND d.lease_until<=?)
            )
            ORDER BY d.next_attempt_at,d.rowid LIMIT 1
            """,
            (now, now),
        ).fetchone()
        if row is None:
            return None
        delivery = replace(Delivery(*row[:8]), status="IN_FLIGHT", attempts=row[4] + 1)
        self.connection.execute(
            "UPDATE webhook_deliveries SET status='IN_FLIGHT',attempts=?,lease_until=? WHERE id=?",
            (delivery.attempts, lease_until, delivery.id),
        )
        self.connection.execute(
            "INSERT INTO webhook_attempts(delivery_id,cycle,attempt,started_at,result) "
            "VALUES(?,?,?,?,'IN_FLIGHT')",
            (delivery.id, delivery.cycle, delivery.attempts, now),
        )
        url, secret_ref, payload = cast(tuple[str, str, str], row[8:])
        return DeliveryWork(delivery, url, secret_ref, payload)

    def finish_delivery(
        self,
        work: DeliveryWork,
        now: str,
        status: str,
        next_attempt_at: str,
        http_status: int | None,
    ) -> None:
        d = work.delivery
        result = self.connection.execute(
            """
            UPDATE webhook_deliveries
            SET status=?,next_attempt_at=?,lease_until=NULL,last_status=?
            WHERE id=? AND cycle=? AND attempts=? AND status='IN_FLIGHT' AND lease_until>?
            """,
            (status, next_attempt_at, http_status, d.id, d.cycle, d.attempts, now),
        )
        if result.rowcount == 1:
            self.connection.execute(
                "UPDATE webhook_attempts SET finished_at=?,result=?,http_status=? "
                "WHERE delivery_id=? AND cycle=? AND attempt=?",
                (
                    now,
                    "RETRY" if status == "PENDING" else status,
                    http_status,
                    d.id,
                    d.cycle,
                    d.attempts,
                ),
            )
