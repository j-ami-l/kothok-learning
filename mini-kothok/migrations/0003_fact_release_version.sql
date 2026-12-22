ALTER TABLE workspace ADD COLUMN release integer NOT NULL DEFAULT 0;
ALTER TABLE source ADD COLUMN content_hash text NOT NULL DEFAULT '';

-- A row is valid in release R when release_from <= R and (release_to is empty or > R)
ALTER TABLE chunk ADD COLUMN release_from integer, ADD COLUMN release_to integer;
-- Text approved before releases existed must be approved again
UPDATE chunk SET review_status = 'pending';

CREATE TABLE fact (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    source_id uuid NOT NULL REFERENCES source(id) ON DELETE CASCADE,
    name text NOT NULL,
    value text NOT NULL,
    snippet text NOT NULL,
    review_status text NOT NULL DEFAULT 'pending'
        CHECK (review_status IN ('pending', 'approved', 'rejected')),
    release_from integer,
    release_to integer
);
CREATE INDEX ix_fact_workspace ON fact (workspace_id, review_status);

CREATE TABLE agent_version (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    number integer NOT NULL,
    release integer NOT NULL,
    status text NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'needs_fixes', 'ready', 'live', 'retired')),
    UNIQUE (workspace_id, number)
);
-- The database itself refuses two live versions
CREATE UNIQUE INDEX uq_one_live ON agent_version (workspace_id) WHERE status = 'live';

DO $$
DECLARE t text;
BEGIN
    FOREACH t IN ARRAY ARRAY['fact', 'agent_version'] LOOP
        EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
        EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
        EXECUTE format('CREATE POLICY own_rows ON %I
            USING (workspace_id = NULLIF(current_setting(''app.workspace_id'', true), '''')::uuid)
            WITH CHECK (workspace_id = NULLIF(current_setting(''app.workspace_id'', true), '''')::uuid)', t);
    END LOOP;
END $$;

-- A saved version never changes: the app may only move its status
REVOKE UPDATE, DELETE ON agent_version FROM app;
GRANT UPDATE (status) ON agent_version TO app;
