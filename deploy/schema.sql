-- Owner-only bootstrap, once on a new dedicated database. Never run at startup.
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'policylens' THEN
        RAISE EXCEPTION 'Expected dedicated PolicyLens database';
    END IF;
END $$;
CREATE SCHEMA policylens;
CREATE TABLE policylens.guard (
    singleton boolean PRIMARY KEY CHECK (singleton),
    last_id bigint NOT NULL CHECK (last_id >= 0)
);
INSERT INTO policylens.guard VALUES (true, 0);
CREATE TABLE policylens.usage (
    id bigint PRIMARY KEY,
    provider text NOT NULL DEFAULT 'groq' CHECK (provider IN ('groq','gemini')),
    stamp timestamptz NOT NULL,
    tokens integer NOT NULL CHECK (tokens > 0),
    session_id uuid NOT NULL,
    retry_until timestamptz,
    settled boolean NOT NULL DEFAULT false
);
CREATE INDEX usage_time ON policylens.usage(stamp);
GRANT USAGE ON SCHEMA policylens TO policylens_runtime;
GRANT SELECT, UPDATE(last_id) ON policylens.guard TO policylens_runtime;
GRANT SELECT, INSERT, UPDATE(tokens,retry_until,settled) ON policylens.usage TO policylens_runtime;
COMMIT;
