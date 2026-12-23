# Experiments you can run

Small programs that show or measure real things. The FastAPI and database ones use temporary containers: when you stop them, nothing stays. They need the image `kothok-api`, which Docker made when you first ran `make up` in `kothok/`.

```
 start a container ──► run the measurement ──► stop it ──► nothing is left
```

Run everything in this folder (`kothok-learning/experiments`).

## State, the idea of React ([guide 14](../guides/g14-typescript-react.md))

One page, no Docker and no internet. It opens in your browser:

```bash
xdg-open react/index.html
```

## Sound and turns ([guide 20](../guides/g20-voice.md))

Only Python, no microphone and no internet. It makes its own sound and needs about 2 seconds:

```bash
python3 voice/turn.py
```

## FastAPI ([guides 02 to 04](../guides/g02-fastapi-zero.md))

Terminal 1 starts the lab. `Ctrl+C` stops and removes it:

```bash
docker run --rm -it --name lab-api -p 127.0.0.1:8300:8300 -v "$PWD/fastapi:/lab:ro" -w /lab kothok-api uvicorn main:app --host 0.0.0.0 --port 8300 --reload
```

Open http://localhost:8300/docs. Then, in terminal 2:

```bash
python3 fastapi/measure.py 100
```

```bash
docker exec lab-api python -m unittest -v test_main
```

## Database, vectors and Redis ([guides 06 to 11](../guides/g06-postgresql.md))

```bash
docker run -d --rm --name lab-db --memory 700m --shm-size 256m -e POSTGRES_PASSWORD=lab pgvector/pgvector:0.8.7-pg17-trixie
```

```bash
docker run -d --rm --name lab-redis --network container:lab-db redis:8.12.2-alpine
```

```bash
docker run --rm --network container:lab-db -v "$PWD/database:/lab:ro" kothok-api python /lab/measure.py
```

Look around by hand with `docker exec -it lab-db psql -U postgres`. Stop both:

```bash
docker stop lab-redis lab-db
```
