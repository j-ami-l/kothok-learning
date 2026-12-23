# Lesson 07: Docker basics

**Feature:** F0-2 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 18: Docker, zero to deep](../../guides/g18-docker.md)

## What

**Docker** packs a program with everything it needs into an **image**. A running image is a **container**.

```
 Dockerfile ──build──► Image ──run──► Container
  (recipe)             (frozen meal)   (hot meal on the table)
```

## Why

Kothok needs PostgreSQL with pgvector, Redis, file storage, Python and Node, all in exact versions. Without Docker, each teammate installs them by hand and gets a different result: "it works on my machine".

A container is **not** a full virtual computer. It is a normal process on your Linux, but it sees its own files, network and process list. That is why it starts in about a second.

## Picture

<!-- viz:07 -->

## Step by step: a Dockerfile

This is mini-kothok's [Dockerfile](../../mini-kothok/Dockerfile):

| Line | Meaning |
|---|---|
| `FROM ghcr.io/astral-sh/uv:python3.12-...` | Start from a ready image that has Python and uv |
| `WORKDIR /srv` | Work in this folder |
| `COPY pyproject.toml uv.lock ./` | Copy only the dependency list |
| `RUN uv sync --frozen` | Install exactly the versions in the lock file |
| `COPY . .` | Now copy our code |
| `CMD ["uvicorn", ...]` | The program to start |

## Try it here

<!-- viz:07-layers -->

## The one trick to remember: layers

Each line makes a **layer**, and Docker keeps old layers. If a line's input did not change, it reuses the layer. After the first changed line, **everything below is done again**.

```
 Good order                     Bad order
 1 FROM            cached       1 FROM           cached
 2 COPY lock file  cached       2 COPY . .       changed!
 3 install         cached       3 install        again, every time
 4 COPY code       changed
```

We measured it here: the first build and start took **5.7 s** (with the base image and packages already downloaded). After changing one line of code, the build took **0.8 s**.

## Four words more

| Word | Meaning |
|---|---|
| Volume | A folder that survives when the container is removed |
| Port mapping `8100:8000` | Door 8100 on your laptop goes to door 8000 in the container |
| Registry | A shop for images (Docker Hub, ghcr.io) |
| Tag | The version, like `redis:8.12.2-alpine` |

Kothok uses exact tags, never `latest`: tomorrow's `latest` may be different.

## Do it: mini step 1

In `kothok-learning/mini-kothok`:

```bash
docker compose up -d --build --wait api
```

```bash
docker compose ps
```

```bash
docker compose exec api sh -c "whoami; ls; python --version"
```

The last command goes *inside* the container. Its files are not your files.

## In Kothok

[backend/Dockerfile](../../../kothok/backend/Dockerfile) uses the same order. One backend image runs `api` and `worker`; only the start command differs.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-07 -->

## Practice

- 🟢 Run the three commands. Which user are you inside? Which folder?
- 🟡 Change a text in `app/static/index.html` and build again: `docker compose build api`. Find the word `CACHED` in the output. Which steps ran again?
- 🔴 In the Dockerfile, move `COPY . .` above the install line. Change one code line, build, and compare the time. Then put it back with `git restore Dockerfile`.

## Check yourself

<details><summary>You remove the database container. Is the data gone?</summary>

Not if it is in a volume. `docker compose down` keeps volumes. `down -v` deletes them.
</details>
<details><summary>Why have a `.dockerignore` file?</summary>

It keeps files like `.env` (secrets) and `.venv` (big) out of the image.
</details>

## Summary

A Dockerfile is a recipe, an image is the result, a container is the running copy. Put things that change rarely at the top, and builds stay fast.

**Go deeper, from zero:** [Guide 18: Docker, zero to deep](../../guides/g18-docker.md)

---

← [06 Git, step by step](../part-1-planning/06-git.md) · [Syllabus](../../SYLLABUS.md) · [08 Docker Compose](../part-2-docker/08-compose.md) →
