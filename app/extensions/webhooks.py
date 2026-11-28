"""Merchant delivery actions and a bounded, leased webhook worker."""

import hashlib
import hmac
import os
from dataclasses import asdict
from datetime import timedelta

from app.application.ledger import LedgerError, SystemClock, UUIDGenerator, _json, _replay
from app.providers.interfaces import Clock, StoredResponse, WebhookTransport
from app.providers.webhook_transport import https_target
from app.providers.webhooks import Delivery, WebhookProvider, WebhookSession

RETRY_DELAYS = (1, 2, 4, 8, 16)


def signing_secret(ref: str) -> str:
    return os.environ.get(f"LEDGER_WEBHOOK_SECRET_{ref.upper()}", "")


class WebhookService:
    def __init__(self, provider: WebhookProvider, clock: Clock | None = None) -> None:
        self.provider = provider
        self.clock = clock if clock is not None else SystemClock()
        self.ids = UUIDGenerator()

    def _claim(
        self, session: WebhookSession, owner: str, action: str, key: str, payload: str
    ) -> tuple[str, StoredResponse | None]:
        scope = f"v1:webhooks:{owner}:{action}"
        digest = hashlib.sha256(payload.encode()).hexdigest()
        return scope, _replay(session, scope, key, digest)

    def register(self, owner: str, url: str, key: str) -> StoredResponse:
        try:
            https_target(url)
        except ValueError:
            raise LedgerError(
                "validation_error", "Use a public HTTPS webhook URL on port 443"
            ) from None
        with self.provider.write() as session:
            scope, replay = self._claim(session, owner, "register", key, url)
            if replay is not None:
                return replay
            if len(signing_secret(owner)) < 32:
                raise LedgerError(
                    "validation_error", "The operator must configure a signing secret"
                )
            id = "wh_" + self.ids.new_id()
            session.add_endpoint(id, owner, url, owner, self.clock.now().isoformat())
            response = StoredResponse(_json({"id": id, "url": url, "enabled": True}), 201)
            session.complete(scope, key, response, None)
            return response

    def disable(self, owner: str, id: str, key: str) -> None:
        with self.provider.write() as session:
            scope, replay = self._claim(session, owner, "disable", key, id)
            if replay is not None:
                return
            if not session.disable_endpoint(id, owner):
                raise LedgerError("not_found", "Webhook endpoint not found")
            session.complete(scope, key, StoredResponse("{}", 204), None)

    def events(self, owner: str, cursor: str | None, limit: int) -> dict[str, object]:
        with self.provider.read() as session:
            rows = session.webhook_events(owner, cursor, limit + 1)
        return {
            "items": [asdict(event) for event in rows[:limit]],
            "next_cursor": rows[limit - 1].id if len(rows) > limit else None,
        }

    def deliveries(self, owner: str, limit: int) -> list[Delivery]:
        with self.provider.read() as session:
            return session.deliveries(owner, limit)

    def detail(self, owner: str, id: str) -> dict[str, object]:
        with self.provider.read() as session:
            delivery = session.delivery(owner, id)
            if delivery is None:
                raise LedgerError("not_found", "Webhook delivery not found")
            return {
                **asdict(delivery),
                "attempt_log": [asdict(item) for item in session.delivery_attempts(id)],
            }

    def replay(self, owner: str, id: str, key: str) -> StoredResponse:
        with self.provider.write() as session:
            scope, replay = self._claim(session, owner, "replay", key, id)
            if replay is not None:
                return replay
            if session.delivery(owner, id) is None:
                raise LedgerError("not_found", "Webhook delivery not found")
            if not session.replay_delivery(id, self.clock.now().isoformat()):
                raise LedgerError("invalid_state", "Delivery is active or its endpoint is disabled")
            updated = session.delivery(owner, id)
            assert updated is not None
            response = StoredResponse(_json(asdict(updated)), 202)
            session.complete(scope, key, response, None)
            return response

    def run_once(self, transport: WebhookTransport) -> bool:
        now = self.clock.now()
        with self.provider.write() as session:
            work = session.claim_delivery(
                now.isoformat(), (now + timedelta(seconds=10)).isoformat()
            )
        if work is None:
            return False
        http_status = None
        secret = signing_secret(work.secret_ref)
        if len(secret) >= 32:
            now_seconds = str(int(self.clock.now().timestamp()))
            raw_body = work.raw_body.encode()
            signature = hmac.new(secret.encode(), now_seconds.encode() + b"." + raw_body, "sha256")
            try:
                http_status = transport.send(
                    work.endpoint_url,
                    raw_body,
                    {
                        "Content-Type": "application/json",
                        "X-Webhook-Timestamp": now_seconds,
                        "X-Webhook-Id": work.delivery.event_id,
                        "X-Webhook-Signature": "v1=" + signature.hexdigest(),
                    },
                    3,
                )
            except (OSError, ValueError):
                pass
        finished = self.clock.now()
        attempt = work.delivery.attempts
        due = finished
        if http_status is not None and 200 <= http_status < 300:
            status = "DELIVERED"
        elif attempt > len(RETRY_DELAYS):
            status = "DEAD"
        else:
            status = "PENDING"
            due += timedelta(seconds=RETRY_DELAYS[attempt - 1])
        with self.provider.write() as session:
            session.finish_delivery(
                work, finished.isoformat(), status, due.isoformat(), http_status
            )
        return True
