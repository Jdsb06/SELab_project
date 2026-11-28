CREATE TABLE payment_intents_v2 (
 id TEXT PRIMARY KEY NOT NULL,
 merchant_account_id TEXT NOT NULL,
 payer_account_id TEXT,
 currency TEXT NOT NULL,
 amount_minor INTEGER NOT NULL CHECK(amount_minor>0),
 captured_minor INTEGER NOT NULL DEFAULT 0 CHECK(captured_minor>=0 AND captured_minor<=amount_minor),
 refunded_minor INTEGER NOT NULL DEFAULT 0 CHECK(refunded_minor>=0 AND refunded_minor<=captured_minor),
 status TEXT NOT NULL CHECK(status IN ('CREATED','AUTHORIZED','EXPIRED','CAPTURED','PARTIALLY_REFUNDED','REFUNDED','CANCELLED')),
 capture_txn_id TEXT UNIQUE REFERENCES transactions(id),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 expires_at TEXT,
 fee_minor INTEGER NOT NULL DEFAULT 0 CHECK(fee_minor>=0 AND fee_minor<=captured_minor),
 fee_account_id TEXT REFERENCES accounts(id),
 FOREIGN KEY(merchant_account_id,currency) REFERENCES accounts(id,currency),
 FOREIGN KEY(payer_account_id,currency) REFERENCES accounts(id,currency),
 CHECK(status!='AUTHORIZED' OR (payer_account_id IS NOT NULL AND expires_at IS NOT NULL))
) STRICT;
INSERT INTO payment_intents_v2(id,merchant_account_id,payer_account_id,currency,amount_minor,captured_minor,refunded_minor,status,capture_txn_id,created_at)
 SELECT id,merchant_account_id,payer_account_id,currency,amount_minor,captured_minor,refunded_minor,status,capture_txn_id,created_at FROM payment_intents;
DROP TABLE payment_intents;
ALTER TABLE payment_intents_v2 RENAME TO payment_intents;
CREATE INDEX authorization_by_payer ON payment_intents(payer_account_id,expires_at) WHERE status='AUTHORIZED';
