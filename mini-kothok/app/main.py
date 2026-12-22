"""mini-kothok API."""

from fastapi import FastAPI

app = FastAPI(title="mini-kothok")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
