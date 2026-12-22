CREATE TABLE workspace (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL UNIQUE,
    vertical text NOT NULL CHECK (vertical IN ('ecommerce', 'bank', 'islamic'))
);
ALTER TABLE workspace ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspace FORCE ROW LEVEL SECURITY;
CREATE POLICY own_workspace ON workspace
    USING (id = NULLIF(current_setting('app.workspace_id', true), '')::uuid);

CREATE TABLE source (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    title text NOT NULL,
    body text NOT NULL,
    status text NOT NULL DEFAULT 'pending',
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_source_workspace ON source (workspace_id, created_at);
ALTER TABLE source ENABLE ROW LEVEL SECURITY;
ALTER TABLE source FORCE ROW LEVEL SECURITY;
CREATE POLICY own_source ON source
    USING (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid)
    WITH CHECK (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid);

-- Login happens before the workspace is known, so it uses this one narrow door.
CREATE FUNCTION find_workspace(p_name text) RETURNS uuid
LANGUAGE sql SECURITY DEFINER SET search_path = public, pg_temp
AS $$ SELECT id FROM workspace WHERE name = p_name $$;
REVOKE ALL ON FUNCTION find_workspace(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION find_workspace(text) TO app;

INSERT INTO workspace (name, vertical) VALUES
    ('red-shop', 'ecommerce'), ('blue-shop', 'ecommerce'), ('demo-bank', 'bank');
