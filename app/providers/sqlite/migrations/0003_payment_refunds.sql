CREATE TABLE payment_refunds (
 intent_id TEXT NOT NULL REFERENCES payment_intents(id),
 txn_id TEXT PRIMARY KEY NOT NULL REFERENCES transactions(id)
) STRICT;
CREATE INDEX refunds_by_intent ON payment_refunds(intent_id,txn_id);
CREATE TRIGGER refunds_no_update BEFORE UPDATE ON payment_refunds BEGIN
 SELECT RAISE(ABORT,'immutable refund links');
END;
CREATE TRIGGER refunds_no_delete BEFORE DELETE ON payment_refunds BEGIN
 SELECT RAISE(ABORT,'immutable refund links');
END;
CREATE TRIGGER refunds_no_replace BEFORE INSERT ON payment_refunds
WHEN EXISTS (SELECT 1 FROM payment_refunds WHERE txn_id=NEW.txn_id) BEGIN
 SELECT RAISE(ABORT,'immutable refund links');
END;
