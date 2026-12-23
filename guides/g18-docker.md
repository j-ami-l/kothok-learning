# Guide 18: Docker, zero to deep

**For:** beginners · **Kind:** measured on this laptop, 2026-12-23 · **Practice:** the small app in `first-app/`, mini-kothok

## What

**Docker** runs a program in its own closed room, together with everything the program needs. The room is called a **container**. The packed box from which you make rooms is called an **image**.

## Why

Your program needs Python 3.12, some libraries and some settings. A teammate has Python 3.10. The server has none. Without Docker you repair this three times, by hand. With Docker you pack it once, and it runs the same everywhere.

## Picture

```
 Dockerfile ──build──► IMAGE ──run──► CONTAINER ──► your program
 (recipe, text)        (packed box,   (a room made      │
                        never changes) from the box)    ├── port:    a door to the outside
                                                        ├── network: a street to other containers
                                                        └── volume:  a cupboard that stays
```

| Thing | Like | When you delete the container |
|---|---|---|
| Image | A cake tin | stays |
| Container | One cake | gone |
| Volume | A cupboard outside the room | **stays** |

## Level 1: zero

**1. Run something that you never installed.**

```bash
docker run --rm alpine echo "hello from a container"
```

Docker looks for the image `alpine` (a very small Linux). If it is not here, Docker downloads it. Then it makes a container, runs `echo`, and `--rm` deletes the container at the end. On this laptop that took about **0.5 s**.

**2. A container lives as long as its main program.** `echo` ends, so the container ends. A web server does not end, so its container stays.

**3. Five commands for every day.**

| Command | Question it answers |
|---|---|
| `docker ps` | What is running? (`-a` shows stopped ones too) |
| `docker logs NAME` | What did it say? |
| `docker exec -it NAME sh` | Can I go inside and look? |
| `docker stop NAME` | Please end |
| `docker rm NAME` | Delete the stopped container |

**4. A container is not a small computer.** It is a normal process on your Linux. We looked at the same API from both sides:

```
 inside the container:   process number 1
 on the laptop:          process number 99521     the same program
 Linux version:          6.12.122 on both sides   one shared kernel
```

The *kernel* is the heart of Linux. A virtual machine brings its own, so it is big and slow to start. A container borrows yours and needs half a second.

## Level 2: medium

**5. Build your own image.** This is the whole [Dockerfile](../first-app/step-1/Dockerfile) of our small app:

```dockerfile
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /srv
COPY requirements.txt .
RUN uv pip install --system -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`RUN` happens **once, while building**. `CMD` happens **every time a container starts**. Mixing them up is a classic mistake.

**6. Every line is a layer.** `docker history first-app-api` shows their sizes:

| Line | Size | How often does it change? |
|---|---|---|
| `RUN uv pip install` | 44.1 MB | rarely |
| `COPY . .` | 28.7 kB | every time you save |

That is why the big line comes **first**. When you change your code, Docker reuses the 44 MB and only makes the small layer again.

**7. Ports: open a door.** `-p 127.0.0.1:8400:8000` means: door 8400 of the laptop leads to door 8000 of the container. Two addresses confuse everybody once:

| Address | Where | Meaning |
|---|---|---|
| `--host 0.0.0.0` | **inside** the container | Listen on all doors. With `127.0.0.1` here, nobody outside can reach the program |
| `-p 127.0.0.1:...` | **on the laptop** | Only this laptop may come in, not the whole Wi-Fi |

**8. Networks: containers find each other by name.** Compose makes one private network. We asked the api container who `db` is:

```
 172.19.0.2      db
 172.19.0.3      redis
```

So the address is `db:5432`. Inside a container, `localhost` means the container itself.

**9. Volumes: what must stay.** We wrote a file in a running container, then made the container new. The file was **gone**. The database has a volume, so its rows stayed. Rule: a container may die at any moment, and nothing important lives only inside it.

**10. Settings come from outside.** The same image runs on your laptop and on the server. Only the environment variables differ, for example `DATABASE_URL`. Never write a password into a Dockerfile: everybody who has the image can read it.

## Level 3: deep

**11. How the room is made.** Linux has the tools, Docker only uses them:

| Linux tool | Gives the container |
|---|---|
| Namespaces | Its own view: processes, network, files, host name |
| Cgroups | Limits: how much memory and CPU |
| OverlayFS | Read-only image layers with one thin writable layer on top |

**12. A limit is real.** We gave a container 64 MB and asked Python for 300 MB. Linux killed it at once: **exit code 137**. If you see 137, first think of memory.

**13. Stopping politely.** `docker stop` sends the signal `SIGTERM` ("please end"), waits 10 seconds, then uses `SIGKILL`.

| Main program | Time to stop | Exit code |
|---|---|---|
| Uvicorn | 0.6 s | 0: it said goodbye properly |
| A shell script that ignores the signal | 10.3 s | 137: it was killed |

A killed program cannot finish its requests. That is why `CMD` is written as a list, `["uvicorn", ...]`: then uvicorn itself gets the signal, and no shell stands in between.

**14. Root inside a container.** Our small app runs as `root` inside. It is locked in, but one wall less is one wall less. A server image should have a line `USER app`. Kothok's backend image does not have it yet either: a good question for a review ([lesson 41](../lessons/part-9-ship/41-security.md)).

**15. Docker eats your disk.** Old images, build caches and volumes stay until you delete them.

```bash
docker system df
```

Look first, then delete. `docker image prune` removes only images without a name. `docker volume prune` can delete **data**. Be careful with it.

## When it does not work

| You see | Likely reason | Look here |
|---|---|---|
| `port is already allocated` | Another program uses this door | `docker ps`, or choose another left number |
| `Exited (1)` or `Exited (3)` | The program stopped with an error | `docker logs NAME`, read the **last** lines |
| `Exited (137)` | Too much memory, or killed | `docker stats --no-stream` |
| The browser cannot connect, but it runs | The program listens on `127.0.0.1` inside | `--host 0.0.0.0` |
| `could not translate host name "db"` | Other network, or the service is not running | `docker compose ps` |
| You changed code, nothing changes | The old image still runs | `docker compose up -d --build` |

## In Kothok

- The image: [backend/Dockerfile](../../kothok/backend/Dockerfile). The same order as ours: first the list of libraries, then the code.
- All programs together: [docker-compose.yml](../../kothok/docker-compose.yml), explained in [lesson 09](../lessons/part-2-docker/09-kothok-docker-tour.md).
- On the server: [lesson 43](../lessons/part-9-ship/43-deployment.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g18 -->

## Practice

Work in the folder `kothok-learning/first-app/step-1`.

- 🟢 Start the app, look at it, read what it said:

```bash
docker compose up -d --build --wait
```

```bash
docker compose logs api
```

- 🟡 Change the text `I do not know that` in `main.py` and run the first command again. Which steps say `CACHED`? Then change `requirements.txt` (add an empty line). What is different now, and why?
- 🔴 In the Dockerfile, change `0.0.0.0` to `127.0.0.1` and start again. The container runs, but `curl localhost:8400/docs` fails. Explain it with the picture of doors. Repair it with `git restore Dockerfile`.

Stop and clean up:

```bash
docker compose down
```

## Check yourself

<details><summary>What is the difference between an image and a container?</summary>

The image is the packed box and never changes. A container is a running room made from it. You can make ten containers from one image.
</details>
<details><summary>Why does COPY requirements.txt come before COPY . . ?</summary>

The libraries change rarely and are big. If the code came first, every small change would install all libraries again.
</details>
<details><summary>Your container shows exit code 137. What are the two usual reasons?</summary>

It used more memory than its limit, or it did not end within 10 seconds after `docker stop` and was killed.
</details>

## Summary

An image is a packed box, a container is a running room made from it. Ports are doors, networks are streets, volumes are cupboards that stay. Underneath it is only Linux: a normal process with its own view and limits.
