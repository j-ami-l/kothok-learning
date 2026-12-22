CREATE TABLE widget (
    public_key text PRIMARY KEY,
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    allowed_origin text NOT NULL
);
CREATE TABLE conversation (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    channel text NOT NULL CHECK (channel IN ('test', 'widget_chat')),
    started_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE message (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    conversation_id uuid NOT NULL REFERENCES conversation(id) ON DELETE CASCADE,
    question text NOT NULL,
    reply text NOT NULL,
    outcome text NOT NULL
);
CREATE TABLE handoff (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id uuid NOT NULL REFERENCES workspace(id) ON DELETE CASCADE,
    conversation_id uuid NOT NULL REFERENCES conversation(id) ON DELETE CASCADE,
    name text NOT NULL,
    phone text NOT NULL,
    issue text NOT NULL,
    status text NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'closed')),
    created_at timestamptz NOT NULL DEFAULT now()
);
DO $$
DECLARE t text;
BEGIN
    FOREACH t IN ARRAY ARRAY['widget', 'conversation', 'message', 'handoff'] LOOP
        EXECUTE format('CREATE INDEX ON %I (workspace_id)', t);
        EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
        EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
        EXECUTE format('CREATE POLICY own_rows ON %I
            USING (workspace_id = NULLIF(current_setting(''app.workspace_id'', true), '''')::uuid)
            WITH CHECK (workspace_id = NULLIF(current_setting(''app.workspace_id'', true), '''')::uuid)', t);
    END LOOP;
END $$;

-- A visitor has no login, only the public key
CREATE FUNCTION resolve_widget(p_key text) RETURNS TABLE (workspace_id uuid, allowed_origin text)
LANGUAGE sql SECURITY DEFINER SET search_path = public, pg_temp
AS $$ SELECT w.workspace_id, w.allowed_origin FROM widget w WHERE w.public_key = p_key $$;
REVOKE ALL ON FUNCTION resolve_widget(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION resolve_widget(text) TO app;
