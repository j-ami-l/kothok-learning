from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
facts: dict[str, str] = {}  # only in memory


class FactIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    value: str = Field(min_length=1, max_length=200)


@app.post("/facts", status_code=201)
async def save_fact(fact: FactIn) -> FactIn:
    facts[fact.name] = fact.value
    return fact


@app.get("/facts/{name}")
async def read_fact(name: str) -> dict[str, str]:
    if name not in facts:
        raise HTTPException(404, "I do not know that")
    return {"name": name, "value": facts[name]}
