# Commands

## This learning folder

```bash
python3 practice/check.py
```

```bash
python3 practice/check.py auth
```

```bash
python3 practice/check.py auth --solution
```

```bash
python3 tools/check_links.py
```

## mini-kothok (inside `mini-kothok/`)

| I want to | Command |
|---|---|
| Start | `docker compose up -d --build --wait api worker demo-site` |
| See states | `docker compose ps` |
| Read logs | `docker compose logs -f api worker` |
| Ask | `docker compose exec api python ask.py red-shop "delivery?"` |
| Measure | `docker compose exec api python bench.py` |
| Test | `docker compose exec api python -m unittest discover -s tests` |
| Backup drill | `bash backup-drill.sh` |
| Database as admin | `docker compose exec db psql -U admin mini` |
| Database as the weak role | `docker compose exec db psql "postgresql://app:app@127.0.0.1/mini"` |
| Redis | `docker compose exec redis redis-cli` |
| What did step 4 add? | `git diff mini-step-3 mini-step-4 -- .` |
| Stop, keep data | `docker compose down` |
| Stop, **delete mini data** | `docker compose down -v` |

## Real Kothok (inside `kothok/`)

| Command | Does |
|---|---|
| `make up` / `make down` | Start / stop, data stays |
| `make ps` / `make logs` | Look |
| `make migrate` / `make seed` | Update tables / demo data |
| `make test` / `make lint` | Check the code |
| `make api-client` | Make the frontend's API types again |
| `make down-volumes` | Stop and **delete all local data** |

## Docker

| Command | Does |
|---|---|
| `docker compose config` | Show the final, joined settings |
| `docker compose exec api sh` | Go inside a container |
| `docker stats --no-stream` | Memory and CPU now |
| `docker system df` | Disk used by Docker |

## psql, inside the database

`\dt` tables · `\d chunk` one table · `\dp source` rights and policies · `\x` wide rows · `\q` leave

## Git

| Command | Does |
|---|---|
| `git status` / `git diff` | What changed? |
| `git switch -c feat/x` | New branch |
| `git log --oneline --graph --all` | History as a picture |
| `git show <id>` | One commit |
| `git blame <file>` | Who last changed each line, in which commit |
| `git restore <file>` | Throw away unsaved changes (cannot be undone) |
| `git revert <id>` | Undo a commit with a new commit |
| `git stash` / `git stash pop` | Put work aside / bring it back |
