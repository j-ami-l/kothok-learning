# All 26 decisions, in easy words

An ADR (*Architecture Decision Record*) says: what we chose, what we refused, and what it costs.

```
 Problem ─► options ─► choice ─► price we pay ─► how we check it
```

**How to use this page:** read the choice, cover the "Refused" column, and guess the reason. Then open the real page.

| ADR | Choice | In easy words | Refused, and why | Lesson |
|---|---|---|---|---|
| [0001](../../kothok/docs/03-decisions/adr/0001-record-architecture-decisions.md) | Write decisions down | Every big choice gets a short page. Old pages are never edited; a new page replaces them. | Later nobody remembers why. | 04 |
| [0002](../../kothok/docs/03-decisions/adr/0002-direct-to-business-three-verticals.md) | Sell directly, three verticals | Shops, banks, Islamic sites. One engine, three rule packs. | Agencies in between; one general bot. | 01 |
| [0003](../../kothok/docs/03-decisions/adr/0003-rag-not-fine-tuning.md) | Search, don't train | Give the model approved text with every question. | Fine-tuning: old facts stay inside, no sources. | 23 |
| [0004](../../kothok/docs/03-decisions/adr/0004-cascaded-voice-pipeline-livekit.md) | Voice in steps, on LiveKit | Speech → text → same engine → speech. | One speech-to-speech model: we could not check the text first. | 36 |
| [0005](../../kothok/docs/03-decisions/adr/0005-hybrid-llm-hosting.md) | Hosted model live, local model for practice | Real tests use the live model; Ollama only plays the customer or helps development. | Only local: slow, weaker Bangla. Only hosted: free limits stop us. | 29 |
| [0006](../../kothok/docs/03-decisions/adr/0006-grader-different-model.md) | Another model grades | Code checks first, then a different model. | Same model: it does not see its own mistakes. | 31 |
| [0007](../../kothok/docs/03-decisions/adr/0007-tenant-isolation-rls.md) | The database separates tenants | Shared tables, workspace_id, Row-Level Security. | One database per customer: too much work. | 13 |
| [0008](../../kothok/docs/03-decisions/adr/0008-modular-monolith-domain-modules.md) | One program with rooms | Modular monolith, folders by feature, four process types. | Microservices: too heavy for three people. | 11 |
| [0009](../../kothok/docs/03-decisions/adr/0009-fastapi-sqlalchemy-raw-sql-hot-path.md) | FastAPI, ORM, and SQL by hand where speed counts | Easy code for normal pages, full control for search. | Raw SQL everywhere; Django; NestJS. | 11 |
| [0010](../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md) | PostgreSQL does the searching | Vectors and trigrams in one query; exact search for small tenants. | Qdrant: a second database. | 22 |
| [0011](../../kothok/docs/03-decisions/adr/0011-parallel-answer-engine-cache-fact-lookup.md) | Ask helpers in parallel | Cache, facts and search start together; first good one wins. | One after another: slower. | 27 |
| [0012](../../kothok/docs/03-decisions/adr/0012-reranker-with-skip-and-timeout.md) | Reranker with a stopwatch | Skip if there is a clear winner; stop after 120 ms. | Always rerank: breaks the voice budget. | 28 |
| [0013](../../kothok/docs/03-decisions/adr/0013-local-onnx-query-embedding.md) | Embed questions on our own CPU | 10 to 30 ms, no network. | Hosted API: 80 to 200 ms. | 22 |
| [0014](../../kothok/docs/03-decisions/adr/0014-arq-background-jobs.md) | arq for jobs | Small, async, uses Redis. | Celery: bigger, not made for async. | 16 |
| [0015](../../kothok/docs/03-decisions/adr/0015-websocket-chat-transport.md) | WebSocket for chat | Both sides can speak at any time. | SSE: only server to browser. | 24 |
| [0016](../../kothok/docs/03-decisions/adr/0016-crawler-httpx-trafilatura-playwright.md) | Crawl simply first | httpx, and a real browser only when needed. | Browser for all pages: ten times slower. | 18 |
| [0017](../../kothok/docs/03-decisions/adr/0017-s3-storage-seaweedfs.md) | Files through the S3 language | SeaweedFS now, any S3 storage later. | Local folder: hard to move. MinIO: archived. | 15 |
| [0018](../../kothok/docs/03-decisions/adr/0018-google-oauth-own-session.md) | Google login, our own session | No passwords; sign-out works at once. | Clerk or Auth0: cost and dependence. | 14 |
| [0019](../../kothok/docs/03-decisions/adr/0019-langfuse-cloud-tracing.md) | Langfuse Cloud for tracing | See time and content of each step. | Own Langfuse: too heavy for laptops. Needed before real banks. | 26 |
| [0020](../../kothok/docs/03-decisions/adr/0020-nextjs-shadcn-next-intl.md) | One Next.js app | Public pages and dashboard, in two languages. | Two separate frontends. | 33 |
| [0021](../../kothok/docs/03-decisions/adr/0021-widget-preact-shadow-dom.md) | Small widget with a wall | Preact and Shadow DOM, voice code only on click. | iframe; plain JavaScript. | 35 |
| [0022](../../kothok/docs/03-decisions/adr/0022-deployment-contabo-vps-vercel.md) | Laptops first, then one server | Contabo VPS in Singapore after v1.0; Vercel for pages. | Paying from week 1; free hosts that sleep. | 43 |
| [0023](../../kothok/docs/03-decisions/adr/0023-tooling-uv-ruff-pnpm.md) | Fast tools | uv, ruff, mypy, pytest, pnpm. | pip without a lock file; npm. | 40 |
| [0024](../../kothok/docs/03-decisions/adr/0024-docs-as-code-mermaid-ieee-srs.md) | Docs live beside the code | Markdown and Mermaid, changed in the same pull request. | Word files that become old. | 04 |
| [0025](../../kothok/docs/03-decisions/adr/0025-git-flow-main-dev-feature.md) | main, dev, feature branches | main can always be shown. | Only main: risky with a demo each week. | 06 |
| [0026](../../kothok/docs/03-decisions/adr/0026-versioned-approved-knowledge.md) | Knowledge has versions | Approved releases, tied to agent versions. | One shared set: untested changes reach customers. | 21 |

## The five that shape everything

1. **0003 Search, don't train**: so answers can change today and show their source.
2. **0007 RLS**: so one forgotten filter is not a disaster.
3. **0008 One program with rooms**: so three people can move fast.
4. **0011 Parallel answers**: so speed comes from structure, not from tricks.
5. **0026 Knowledge versions**: so "tested" and "live" are the same thing.
