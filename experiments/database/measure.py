"""Measure PostgreSQL and Redis with made-up data. The README shows how to start it."""

import asyncio
import random
import statistics
import time

import asyncpg
import redis.asyncio as redis

random.seed(7)
SHOPS, ROWS, DIM = 20, 200_000, 128


async def ms(job, times: int = 30) -> float:
    took = []
    for _ in range(times):
        start = time.perf_counter()
        await job()
        took.append((time.perf_counter() - start) * 1000)
    return statistics.median(took)


def vector() -> str:
    return "[" + ",".join(f"{random.gauss(0, 1):.4f}" for _ in range(DIM)) + "]"


async def plan(db, sql: str, *args) -> str:
    lines = [r[0] for r in await db.fetch("EXPLAIN " + sql, *args)]
    return next(x.strip().removeprefix("->").strip() for x in lines if "Scan" in x).split("  (")[0]


async def indexes(db) -> None:
    await db.execute("CREATE TABLE source (id serial PRIMARY KEY, shop int, title text)")
    await db.execute("INSERT INTO source (shop, title) SELECT i % 2000, 'Source ' || i FROM generate_series(1, $1) i".replace("$1", str(ROWS)))
    await db.execute("CREATE TABLE page (id serial PRIMARY KEY, source_id int, body text)")
    await db.execute(f"INSERT INTO page (source_id, body) SELECT 1 + i % {ROWS}, 'Page ' || i FROM generate_series(1, {ROWS}) i")
    await db.execute("CREATE INDEX ON page (source_id)")
    await db.execute("ANALYZE")
    sql = "SELECT * FROM source WHERE shop = 7"
    print(f"\n{ROWS} rows, find the 100 rows of one shop")
    print(f"  no index    {await ms(lambda: db.fetch(sql)):7.2f} ms   {await plan(db, sql)}")
    await db.execute("CREATE INDEX source_shop ON source (shop)")
    await db.execute("ANALYZE source")
    print(f"  with index  {await ms(lambda: db.fetch(sql)):7.2f} ms   {await plan(db, sql)}")

    async def n_plus_1():
        for row in await db.fetch(sql):
            await db.fetch("SELECT * FROM page WHERE source_id = $1", row["id"])

    async def one_join():
        await db.fetch("SELECT s.title, p.body FROM source s JOIN page p ON p.source_id = s.id WHERE s.shop = 7")

    print("\n100 sources and their pages")
    print(f"  1 + 100 queries {await ms(n_plus_1, 10):6.2f} ms\n  one JOIN        {await ms(one_join):6.2f} ms")


async def vectors(db, per_shop: int) -> None:
    await db.execute("DROP TABLE IF EXISTS chunk")
    await db.execute(f"CREATE TABLE chunk (id serial PRIMARY KEY, shop int, embedding vector({DIM}))")
    pool = [vector() for _ in range(per_shop * SHOPS)]
    await db.execute("CREATE TEMP TABLE raw (shop int, e text)")
    await db.copy_records_to_table("raw", records=[(i % SHOPS, v) for i, v in enumerate(pool)])
    await db.execute("INSERT INTO chunk (shop, embedding) SELECT shop, e::vector FROM raw")
    await db.execute("DROP TABLE raw; CREATE INDEX chunk_shop ON chunk (shop); ANALYZE chunk")
    ask = [vector() for _ in range(20)]
    own = "SELECT id FROM chunk WHERE shop = 3 ORDER BY embedding <=> $1::text::vector LIMIT 10"
    every = "SELECT id FROM chunk ORDER BY embedding <=> $1::text::vector LIMIT 10"
    turn = iter(ask * 10)
    exact_one = await ms(lambda: db.fetch(own, next(turn)), 20)
    exact_all = await ms(lambda: db.fetch(every, next(turn)), 20)
    truth = [{r["id"] for r in await db.fetch(every, q)} for q in ask]
    print(f"\nvectors with {DIM} numbers, {per_shop} chunks per shop, {per_shop * SHOPS} in all")
    print(f"  exact, one shop     {exact_one:7.2f} ms\n  exact, all shops    {exact_all:7.2f} ms")
    start = time.perf_counter()
    await db.execute("CREATE INDEX chunk_hnsw ON chunk USING hnsw (embedding vector_cosine_ops)")
    built = time.perf_counter() - start
    fast = await ms(lambda: db.fetch(every, next(turn)), 20)
    found = [len(t & {r["id"] for r in await db.fetch(every, q)}) for t, q in zip(truth, ask)]
    print(f"  HNSW, all shops     {fast:7.2f} ms   finds {sum(found) / len(found) * 10:.0f} of 100 true neighbours, index built in {built:.0f} s")
    # The old trap: search everything first, throw away the other shops afterwards
    await db.execute("SET hnsw.iterative_scan = off; SET enable_bitmapscan = off; SET enable_sort = off; SET enable_seqscan = off")
    got = [len(await db.fetch(own, q)) for q in ask]
    print(f"  HNSW, then filter   {await plan(db, own, ask[0])}: {sum(got) / len(got):.1f} rows instead of 10")
    await db.execute("SET hnsw.iterative_scan = relaxed_order")
    got = [len(await db.fetch(own, q)) for q in ask]
    print(f"  iterative scan on   {sum(got) / len(got):.1f} rows")
    await db.execute("RESET ALL")


async def redis_trips() -> None:
    r = redis.Redis()
    for i in range(100):
        await r.set(f"k{i}", "Delivery inside Dhaka costs 60 taka")

    async def singles():
        for i in range(100):
            await r.get(f"k{i}")

    async def pipeline():
        async with r.pipeline(transaction=False) as p:
            for i in range(100):
                p.get(f"k{i}")
            await p.execute()

    print("\nRedis, 100 answers")
    print(f"  one GET              {await ms(lambda: r.get('k1'), 200):6.2f} ms\n  100 GETs, one by one {await ms(singles):6.2f} ms\n  100 GETs in one trip {await ms(pipeline):6.2f} ms")
    await r.aclose()


async def main() -> None:
    db = await asyncpg.connect("postgresql://postgres:lab@127.0.0.1/postgres")
    await db.execute("CREATE EXTENSION IF NOT EXISTS vector")
    await indexes(db)
    for per_shop in (500, 2000):
        await vectors(db, per_shop)
    await redis_trips()
    await db.close()


asyncio.run(main())
