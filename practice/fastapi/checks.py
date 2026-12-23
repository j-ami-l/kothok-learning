import asyncio
import json


def check_route(m):
    table = {}

    @m.route(table, "GET", "/health")
    def health():
        return "ok"

    assert table.get(("GET", "/health")) is health, "the table must hold the function"
    assert callable(health) and health() == "ok", "the decorator must return the function"


def check_solve(m):
    calls = []

    def settings():
        calls.append("settings")
        return {"shop": "red"}

    async def user(cfg=m.Depends(settings)):
        calls.append("user")
        return f"owner of {cfg['shop']}"

    async def endpoint(who=m.Depends(user), cfg=m.Depends(settings)):
        return [who, cfg["shop"]]

    assert asyncio.run(m.solve(endpoint)) == ["owner of red", "red"]
    assert calls.count("settings") == 1, "settings ran more than once in one request"
    asyncio.run(m.solve(endpoint))
    assert calls.count("settings") == 2, "a new request must not use the old results"


def check_make_app(m):
    async def sources():
        return [{"title": "Menu"}]

    app = m.make_app({("GET", "/sources"): sources})

    async def ask(method, path):
        sent = []

        async def send(message):
            sent.append(message)

        await app({"type": "http", "method": method, "path": path, "headers": []}, None, send)
        assert [x["type"] for x in sent] == ["http.response.start", "http.response.body"], f"sent {sent}"
        assert all(isinstance(p, bytes) for h in sent[0].get("headers", []) for p in h), "headers must be bytes"
        return sent[0]["status"], json.loads(sent[1]["body"])

    assert asyncio.run(ask("GET", "/sources")) == (200, [{"title": "Menu"}])
    assert asyncio.run(ask("POST", "/sources")) == (404, {"code": "not_found"})
