ALTER TABLE webhook_deliveries ADD COLUMN cycle INTEGER NOT NULL DEFAULT 1 CHECK(cycle>0);
CREATE TABLE webhook_attempts (
 delivery_id TEXT NOT NULL REFERENCES webhook_deliveries(id),
 cycle INTEGER NOT NULL CHECK(cycle>0),
 attempt INTEGER NOT NULL CHECK(attempt BETWEEN 1 AND 6),
 started_at TEXT NOT NULL,
 finished_at TEXT,
 result TEXT NOT NULL CHECK(result IN ('IN_FLIGHT','DELIVERED','RETRY','DEAD','LEASE_EXPIRED')),
 http_status INTEGER CHECK(http_status BETWEEN 100 AND 599),
 PRIMARY KEY(delivery_id,cycle,attempt)
) STRICT;
