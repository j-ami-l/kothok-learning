# Every dependency, and why it is there

A *dependency* is code written by others that we use. Each one saves work, and each one must be updated and trusted. So each needs a reason.

```
 "Do we need it?" ─► can the standard library do it? ─► is it maintained? ─► add ─► lock the version
```

🧱 = in the project today · 📐 = chosen in the design, arrives with its feature.

## Backend (Python)

| Package | Why | Without it |
|---|---|---|
| 🧱 fastapi | API, checks input, writes OpenAPI by itself | Write all checks and API docs by hand |
| 🧱 uvicorn | Runs the FastAPI program | No server |
| 🧱 pydantic-settings | Reads and checks environment variables | Errors appear late, in the middle of work |
| 🧱 sqlalchemy | Tables as Python classes | Every simple query by hand |
| 🧱 asyncpg | Fast async driver for PostgreSQL | Blocked event loop |
| 🧱 alembic | Migrations in order | Tables differ on each laptop |
| 🧱 arq | Background jobs on Redis | Slow requests |
| 🧱 authlib | OAuth, correctly | A home-made login: dangerous |
| 🧱 httpx | HTTP client: Google, crawler, model APIs | — |
| 🧱 aioboto3 | Talks S3 to file storage | — |
| 🧱 pypdf, python-docx | Read PDF and Word | — |
| 🧱 python-multipart | Receives uploaded files | Uploads fail |
| 🧱 structlog | Logs as JSON with request id | Hard to search logs |
| 📐 trafilatura | Main text of a web page | Menus and footers in every chunk |
| 📐 playwright / Crawl4AI | Real browser for JavaScript pages | Some sites look empty |
| 📐 onnxruntime | Runs the embedding model on our CPU | 80 to 200 ms per question |
| 📐 livekit-agents | Voice: VAD, turns, interruptions | Months of sound programming |

**Only for developers:** pytest, pytest-asyncio, pytest-cov (tests), ruff (style), mypy (types).

## Frontend (TypeScript)

| Package | Why |
|---|---|
| 🧱 next, react, react-dom | Pages and components |
| 🧱 next-intl | Bangla and English |
| 🧱 openapi-fetch, openapi-typescript | API client and types from the backend |
| 🧱 tailwindcss, clsx, tailwind-merge | Styles, and joining them cleanly |
| 🧱 lucide-react | Icons |
| 🧱 @fontsource/inter, noto-sans-bengali | Fonts from our own server, with good Bangla joined letters |
| 🧱 typescript, eslint, prettier | Types, mistakes, format |
| 🧱 vitest, testing-library, jsdom | Tests without a real browser |
| 📐 shadcn/ui, TanStack Query and Table | Ready parts, server data, big tables |
| 📐 react-hook-form, zod | Forms and their rules |
| 📐 recharts | Charts |
| 📐 playwright | Clicks through the whole product |
| 📐 preact (widget) | React's style in a few KB |
| 📐 livekit-client (widget) | Calls; loaded only after a click |

## Services

| Service | Why this one | Refused |
|---|---|---|
| 🧱 PostgreSQL + pgvector + pg_trgm | Data, vectors and spelling search in one place | Qdrant: a second system to protect |
| 🧱 Redis | Queue, cache, rate limits | — |
| 🧱 SeaweedFS | S3 storage on our own machine | MinIO: project archived |
| 📐 LiveKit | Voice server we can host ourselves | Own sound system |
| 📐 Caddy | HTTPS by itself | — |
| 📐 Langfuse Cloud | Time and content of every model call | Own copy: too heavy for laptops |
| 📐 Vercel, Contabo VPS | Frontend / everything else | Render free: it sleeps |

## Lock files

`pyproject.toml` says "FastAPI 0.115 or newer, but below 1.0". `uv.lock` says exactly which version, for every package and *their* packages. Everybody, CI and the server install the same. So: **always commit the lock file**.

Sources: [pyproject.toml](../../kothok/backend/pyproject.toml) · [package.json](../../kothok/frontend/package.json) · [architecture §2](../../kothok/docs/02-architecture/architecture.md)
