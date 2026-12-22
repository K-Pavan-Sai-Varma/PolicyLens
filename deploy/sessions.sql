-- Apply once after schema.sql using the dedicated PolicyLens owner.
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'policylens' THEN
        RAISE EXCEPTION 'Expected dedicated PolicyLens database';
    END IF;
END $$;
CREATE TABLE policylens.pending (
    owner bytea PRIMARY KEY,
    token bytea NOT NULL,
    context jsonb NOT NULL,
    expires timestamptz NOT NULL
);
CREATE TABLE policylens.turns (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bytea NOT NULL,
    turn jsonb NOT NULL,
    expires timestamptz NOT NULL
);
CREATE INDEX turns_owner ON policylens.turns(owner,id);
CREATE INDEX turns_expiry ON policylens.turns(expires);
CREATE INDEX pending_expiry ON policylens.pending(expires);
GRANT SELECT, INSERT, DELETE ON policylens.turns, policylens.pending TO policylens_runtime;
COMMIT;
