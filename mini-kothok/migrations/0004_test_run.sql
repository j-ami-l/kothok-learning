ALTER TABLE agent_version ADD COLUMN reviewer_approved boolean NOT NULL DEFAULT false;
GRANT UPDATE (reviewer_approved) ON agent_version TO app;

CREATE TABLE test_run (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    version_number integer NOT NULL,
    score integer NOT NULL,
    results jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_test_run_workspace ON test_run (workspace_id, version_number, created_at);
ALTER TABLE test_run ENABLE ROW LEVEL SECURITY;
ALTER TABLE test_run FORCE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON test_run
    USING (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid)
    WITH CHECK (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid);
