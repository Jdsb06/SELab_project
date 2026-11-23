CREATE TABLE users (
 id TEXT PRIMARY KEY NOT NULL,
 name TEXT NOT NULL CHECK(length(name)>0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE TABLE accounts (
 id TEXT PRIMARY KEY NOT NULL,
 user_id TEXT REFERENCES users(id),
 kind TEXT NOT NULL CHECK(kind IN ('USER_WALLET','SYSTEM_FUNDING','PLATFORM_FEE','MERCHANT','SETTLEMENT')),
 currency TEXT NOT NULL CHECK(length(currency)=3 AND currency GLOB '[A-Z][A-Z][A-Z]'),
 balance INTEGER NOT NULL DEFAULT 0 CHECK(kind='SYSTEM_FUNDING' OR balance>=0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(kind!='USER_WALLET' OR user_id IS NOT NULL),
 UNIQUE(id,currency)
) STRICT;
CREATE TABLE transactions (
 id TEXT PRIMARY KEY NOT NULL,
 type TEXT NOT NULL CHECK(type IN ('TRANSFER','SEED','REVERSAL','CAPTURE','REFUND','PAYOUT','FEE')),
 currency TEXT NOT NULL CHECK(length(currency)=3 AND currency GLOB '[A-Z][A-Z][A-Z]'),
 reversal_of TEXT UNIQUE REFERENCES transactions(id),
 seed_account_id TEXT REFERENCES accounts(id),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK((type='REVERSAL' AND reversal_of IS NOT NULL AND reversal_of!=id) OR (type!='REVERSAL' AND reversal_of IS NULL)),
 CHECK((type='SEED' AND seed_account_id IS NOT NULL) OR (type!='SEED' AND seed_account_id IS NULL)),
 UNIQUE(id,currency)
) STRICT;
CREATE UNIQUE INDEX one_opening_seed ON transactions(seed_account_id) WHERE type='SEED';
CREATE TABLE entries (
 id TEXT PRIMARY KEY NOT NULL,
 txn_id TEXT NOT NULL,
 account_id TEXT NOT NULL,
 currency TEXT NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('DEBIT','CREDIT')),
 amount_minor INTEGER NOT NULL CHECK(amount_minor>0),
 FOREIGN KEY(txn_id,currency) REFERENCES transactions(id,currency),
 FOREIGN KEY(account_id,currency) REFERENCES accounts(id,currency)
) STRICT;
CREATE INDEX entries_by_account ON entries(account_id,txn_id);
CREATE TABLE idempotency_keys (
 key TEXT NOT NULL CHECK(length(key) BETWEEN 1 AND 255),
 scope TEXT NOT NULL,
 request_hash TEXT NOT NULL CHECK(length(request_hash)=64),
 response_json TEXT CHECK(response_json IS NULL OR json_valid(response_json)),
 status TEXT NOT NULL CHECK(status IN ('IN_FLIGHT','COMPLETED')),
 status_code INTEGER CHECK(status_code BETWEEN 100 AND 599),
 txn_id TEXT REFERENCES transactions(id),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(scope,key),
 CHECK((status='IN_FLIGHT' AND response_json IS NULL AND status_code IS NULL) OR
 (status='COMPLETED' AND response_json IS NOT NULL AND status_code IS NOT NULL))
) STRICT;
CREATE TABLE api_keys (
 id TEXT PRIMARY KEY NOT NULL,
 user_id TEXT REFERENCES users(id),
 role TEXT NOT NULL CHECK(role IN ('ADMIN','MERCHANT')),
 key_hash TEXT NOT NULL UNIQUE,
 revoked_at TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(role!='MERCHANT' OR user_id IS NOT NULL)
) STRICT;
CREATE TABLE events (
 id TEXT PRIMARY KEY NOT NULL,
 txn_id TEXT REFERENCES transactions(id),
 type TEXT NOT NULL,
 payload_json TEXT NOT NULL CHECK(json_valid(payload_json)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE TABLE webhook_endpoints (
 id TEXT PRIMARY KEY NOT NULL,
 merchant_id TEXT NOT NULL REFERENCES users(id),
 url TEXT NOT NULL CHECK(url LIKE 'https://%'),
 secret_ref TEXT NOT NULL,
 enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE TABLE webhook_deliveries (
 id TEXT PRIMARY KEY NOT NULL,
 event_id TEXT NOT NULL REFERENCES events(id),
 endpoint_id TEXT NOT NULL REFERENCES webhook_endpoints(id),
 status TEXT NOT NULL DEFAULT 'PENDING' CHECK(status IN ('PENDING','IN_FLIGHT','DELIVERED','DEAD')),
 attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 6),
 next_attempt_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 lease_until TEXT,
 last_status INTEGER CHECK(last_status BETWEEN 100 AND 599),
 UNIQUE(event_id,endpoint_id)
) STRICT;
CREATE INDEX webhook_due ON webhook_deliveries(status,next_attempt_at);
CREATE TABLE payment_intents (
 id TEXT PRIMARY KEY NOT NULL,
 merchant_account_id TEXT NOT NULL,
 payer_account_id TEXT,
 currency TEXT NOT NULL,
 amount_minor INTEGER NOT NULL CHECK(amount_minor>0),
 captured_minor INTEGER NOT NULL DEFAULT 0 CHECK(captured_minor>=0 AND captured_minor<=amount_minor),
 refunded_minor INTEGER NOT NULL DEFAULT 0 CHECK(refunded_minor>=0 AND refunded_minor<=captured_minor),
 status TEXT NOT NULL CHECK(status IN ('CREATED','CAPTURED','PARTIALLY_REFUNDED','REFUNDED','CANCELLED')),
 capture_txn_id TEXT UNIQUE REFERENCES transactions(id),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(merchant_account_id,currency) REFERENCES accounts(id,currency),
 FOREIGN KEY(payer_account_id,currency) REFERENCES accounts(id,currency)
) STRICT;
CREATE TRIGGER transactions_no_update BEFORE UPDATE ON transactions BEGIN
 SELECT RAISE(ABORT,'immutable transactions');
END;
CREATE TRIGGER transactions_no_delete BEFORE DELETE ON transactions BEGIN
 SELECT RAISE(ABORT,'immutable transactions');
END;
CREATE TRIGGER entries_no_update BEFORE UPDATE ON entries BEGIN
 SELECT RAISE(ABORT,'immutable entries');
END;
CREATE TRIGGER entries_no_delete BEFORE DELETE ON entries BEGIN
 SELECT RAISE(ABORT,'immutable entries');
END;
CREATE TRIGGER transactions_no_replace BEFORE INSERT ON transactions
WHEN EXISTS (SELECT 1 FROM transactions WHERE id=NEW.id
 OR (NEW.reversal_of IS NOT NULL AND reversal_of=NEW.reversal_of)
 OR (NEW.type='SEED' AND type='SEED' AND seed_account_id=NEW.seed_account_id)) BEGIN
 SELECT RAISE(ABORT,'immutable transactions');
END;
CREATE TRIGGER entries_no_replace BEFORE INSERT ON entries
WHEN EXISTS (SELECT 1 FROM entries WHERE id=NEW.id) BEGIN
 SELECT RAISE(ABORT,'immutable entries');
END;
