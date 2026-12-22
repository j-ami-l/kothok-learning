CREATE TABLE chunk (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    source_id uuid NOT NULL REFERENCES source(id) ON DELETE CASCADE,
    content text NOT NULL,
    review_status text NOT NULL DEFAULT 'pending',
    embedding vector(256) NOT NULL
);
CREATE INDEX ix_chunk_workspace ON chunk (workspace_id, review_status);
CREATE INDEX ix_chunk_trgm ON chunk USING gin (content gin_trgm_ops);
ALTER TABLE chunk ENABLE ROW LEVEL SECURITY;
ALTER TABLE chunk FORCE ROW LEVEL SECURITY;
CREATE POLICY own_chunk ON chunk
    USING (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid)
    WITH CHECK (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid);
