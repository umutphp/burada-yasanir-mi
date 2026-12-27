from functools import lru_cache
from pathlib import Path
import os
import json
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field

router = APIRouter()


class Query(BaseModel):
    query: str = Field(min_length=1, max_length=240)


def normalize(s: str) -> str:
    return " ".join(s.replace("İ", "i").replace("I", "ı").lower().split())


def search(rows: list, q: str) -> list:
    key = normalize(q)
    if not key:
        return []
    seen = set()
    results = []
    for name, x, y in rows:
        district = "Kadıköy" if y < 41.01 else "Üsküdar"
        label = f"{name} · {district}"
        if key in normalize(label) and label not in seen:
            results.append(dict(label=label, point=dict(lat=y, lon=x)))
            seen.add(label)
            if len(results) == 6:
                break
    return results


@lru_cache(maxsize=1)
def dataset() -> dict:
    path = Path(os.getenv("PILOT_DATA", "data")) / "addresses.json"
    if not path.exists():
        raise HTTPException(503, "Adres dizini hazırlanmadı")
    return json.loads(path.read_text())


@router.post("/v1/search")
def find(body: Query, response: Response) -> list:
    response.headers["Cache-Control"] = "no-store"
    return search(dataset()["rows"], body.query)


@router.get("/v1/streets")
def streets() -> list:
    return dataset()["streets"]
