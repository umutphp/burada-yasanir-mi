from apps.api.releases import current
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


def dataset() -> dict:
    return cached(current() or Path(os.getenv("PILOT_DATA", "data")))


@lru_cache(maxsize=2)
def cached(folder: Path) -> dict:
    path = folder / "addresses.json"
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


class Origin(BaseModel):
    lat: float = Field(ge=40.98, le=41.041)
    lon: float = Field(ge=29.01, le=29.04)


def best(engine, origin, places):
    from packages.geo.walk import matrix, walk

    def dist(p):
        return ((p["lon"] - origin["lon"]) * 84000) ** 2 + (
            (p["lat"] - origin["lat"]) * 111000
        ) ** 2

    candidates = sorted([p for p in places if dist(p) <= 2000**2], key=dist)[:10]
    if not candidates:
        return None
    targets = [dict(lat=p["lat"], lon=p["lon"]) for p in candidates]
    try:
        estimates = matrix(engine, [origin], targets)[0]
    except RuntimeError:
        return None
    for _, i in sorted((v["minutes"], i) for i, v in enumerate(estimates) if v):
        result = walk(engine, origin, targets[i])
        if result:
            return dict(label=candidates[i]["label"], **result)
    return None


@router.post("/v1/access")
def access(body: Origin, response: Response) -> dict:
    return evaluate(body, response, current())


@router.post("/v1/access/pair")
def pair(body: tuple[Origin, Origin], response: Response) -> dict:
    folder = current()
    if folder is None:
        raise HTTPException(503, "Sürümlü veri kesiti gerekiyor")
    return dict(snapshot=folder.name, homes=[evaluate(home, response, folder) for home in body])


def evaluate(body: Origin, response: Response, folder: Path | None) -> dict:
    from packages.geo.walk import actor

    if 41.003 < body.lat < 41.019:
        raise HTTPException(422, "Pilot dışında")
    response.headers["Cache-Control"] = "no-store"
    path = (folder or Path(os.getenv("PILOT_DATA", "data"))) / "places.json"
    if not path.is_file() or (not folder and not os.getenv("GRAPH")):
        raise HTTPException(503, "Graf veya hedefler eksik")
    engine, version = actor(str(folder / "graph") if folder else os.environ["GRAPH"])
    return dict(
        graph=version,
        results={
            k: best(engine, body.model_dump(), v)
            for k, v in json.loads(path.read_text()).items()
        },
    )


@router.get("/v1/night-contours")
def contours() -> dict:
    path = (current() or Path(os.getenv("PILOT_DATA", "data"))) / "noise.json"
    if not path.is_file():
        raise HTTPException(503, "Gürültü katmanı hazırlanmadı")
    features = json.loads(path.read_text())["features"]
    return {
        "period": 2024,
        "address_band": None,
        "lines": [
            [f["properties"]["ISOVALUE"], f["geometry"]["coordinates"]]
            for f in features
            if f.get("geometry") and f["geometry"]["type"] == "LineString"
            and f["properties"].get("ISOVALUE") in (50, 55, 60, 65, 70, 75)
        ],
    }
