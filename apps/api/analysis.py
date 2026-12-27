"""One request, one immutable release, two homes."""
import asyncio
import json
from pathlib import Path
from threading import Event, Lock
from time import monotonic
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, model_validator

from apps.api.location import Origin, best
from apps.api.releases import current
from packages.scoring.scoring import GENERAL, PROFILES, HOMES, family, score, prefer

router = APIRouter()
METRICS = list(GENERAL)
SEEDS = dict(general=GENERAL, **PROFILES)
DEMO_TRIPS = {"A": (14, 16), "B": (8, 10), "C": (None, None)}


class Member(BaseModel):
    profile: Literal["general", "remote", "commuter"] = "general"
    factors: dict[str, float] = Field(default_factory=dict)
    caps: dict[str, float] = Field(default_factory=dict)

    def weights(self):
        return {k: w * self.factors.get(k, 1) for k, w in SEEDS[self.profile].items()}

    @model_validator(mode="after")
    def validate_profile(self):
        if (self.factors.keys() | self.caps.keys()) - GENERAL.keys():
            raise ValueError("Bilinmeyen ölçüt")
        if any(v not in (0, .5, 1, 2, 3) for v in self.factors.values()) or not sum(self.weights().values()):
            raise ValueError("En az bir önem seçin")
        if len(self.caps) > 3 or any(not 0 <= v <= 10000 for v in self.caps.values()):
            raise ValueError("En fazla üç geçerli sınır girin")
        return self


class Home(BaseModel):
    sample: Literal["A", "B", "C"] | None = None
    point: Origin | None = None
    rent: int | None = Field(None, ge=0, le=10**12, strict=True)
    dues: int | None = Field(None, ge=0, le=10**12, strict=True)


class RequestData(BaseModel):
    homes: tuple[Home, Home]
    members: list[Member] = Field(min_length=1, max_length=2)
    visits: int = Field(0, ge=0, le=70)
    target: Origin | None = None

    @model_validator(mode="after")
    def validate_pair(self):
        a, b = self.homes
        if any(bool(h.point) == bool(h.sample) for h in self.homes):
            raise ValueError("Konum seçin")
        if bool(a.sample) != bool(b.sample) or (a.sample, a.point) == (b.sample, b.point):
            raise ValueError("İki farklı ev seçin")
        if self.visits and bool(self.target) != bool(a.point):
            raise ValueError("Ortak hedef seçin")
        if any(p and 41.003 < p.lat < 41.019 for p in [a.point, b.point, self.target]):
            raise ValueError("Pilot dışında")
        return self


def expenses(data, trips):
    a, b = data.homes
    diffs = {}
    for k in ("rent", "dues"):
        x, y = getattr(a, k), getattr(b, k)
        if x is not None and y is not None:
            diffs[k] = y - x
    total = sum(diffs.values()) if len(diffs) == 2 else None
    minutes = price = None
    if data.visits and all(v is not None for t in trips for v in t):
        minutes = (sum(trips[0]) - sum(trips[1])) * data.visits * 52 / 12
        if total is not None and minutes * total > 0:
            price = total * 60 / minutes
    return dict(diffs=diffs, total=total, minutes=minutes, hourly=price)


def decision(a, b):
    pick = prefer(a, b)
    if pick:
        reason = "Diğer ev zorunlu bir sınırı aşıyor." if "fail" in (a["status"], b["status"]) else "Puan aralıkları birbirinden ayrılıyor."
        return ("A" if pick == 1 else "B") + " öne çıkıyor. " + reason
    if a["status"] == b["status"] == "fail":
        return "İki ev de zorunlu bir sınırı aşıyor."
    if "unknown" in (a["status"], b["status"]):
        return "Koşul belirsiz. Evi gezerken doğrula."
    if min(a["confidence"], b["confidence"]) < 70:
        return "Güven %70’in altında. Kesin seçim yapılamıyor."
    return "Puan aralıkları örtüşüyor. Kesin seçim yapılamıyor."


def collect(folder, data, output, lock, stop, deadline):
    from packages.geo.walk import actor, walk

    engine, version = actor(str(folder / "graph"))
    if version != json.loads((folder / "manifest.json").read_text())["graph"]:
        return
    places = json.loads((folder / "places.json").read_text())
    for k in METRICS[:-1] + (["out", "back"] if data.visits else []):
        for i, home in enumerate(data.homes):
            if stop.is_set() or monotonic() >= deadline:
                return
            origin = home.point.model_dump()
            try:
                if k in ("out", "back"):
                    target = data.target.model_dump()
                    result = walk(engine, origin, target) if k == "out" else walk(engine, target, origin)
                else:
                    result = best(engine, origin, places[k])
            except Exception:
                # A native routing failure must not discard other measurements.
                result = None
            with lock:
                output[i][k] = result


async def live(folder, data):
    output: list[dict] = [{}, {}]
    lock, stop = Lock(), Event()
    try:
        await asyncio.wait_for(asyncio.to_thread(
            collect, folder, data, output, lock, stop, monotonic() + 8
        ), timeout=8)
    except Exception:
        # Do not log exception payloads containing route endpoints.
        pass
    finally:
        stop.set()
    with lock:
        return [dict(row) for row in output]


def report(values, profiles, caps, quality):
    group = family(values, profiles, caps, quality)
    return dict(values=values, general=score(values, quality=quality), group=group,
                rules=next(iter(group["people"].values()))["rules"])


@router.post("/v1/analyze")
async def analyze(data: RequestData) -> dict:
    profiles = {str(i): m.weights() for i, m in enumerate(data.members)}
    caps: dict[str, float] = {}
    for member in data.members:
        for k, v in member.caps.items():
            caps[k] = min(v, caps.get(k, v))
    demo = bool(data.homes[0].sample)
    folder = None if demo else current()
    if not demo and folder is None:
        raise HTTPException(503, "Etkin kesit yok. Örnek modu kullanın veya veri yayımlayın.")
    dates: dict = {}
    if folder and (folder / "dates.json").is_file():
        dates = json.loads((folder / "dates.json").read_text())
    rows = await live(folder, data) if folder else [{}, {}]
    reports: list[dict] = []
    trips: list[tuple] = []
    trip: tuple
    values: dict
    for h, row in zip(data.homes, rows):
        if h.sample:
            sample = HOMES[h.sample]
            if not isinstance(sample, dict):
                raise HTTPException(503, "Örnek ölçümler yüklenemedi")
            values = sample.copy()
            trip = DEMO_TRIPS[h.sample]
        else:
            values = {k: (row.get(k) or {}).get("minutes") for k in METRICS}
            trip = tuple((row.get(k) or {}).get("minutes") for k in ("out", "back"))
        quality = {k: .9 if demo else .8 for k in values if values[k] is not None}
        item = report(values, profiles, caps, quality)
        item.update(trip=trip if data.visits else None, routes=row, quality=quality)
        reports.append(item)
        trips.append(trip)
    a, b = [r["group"] for r in reports]
    return dict(osm_only=bool(folder and (folder / "osm-only").exists()), dates=dates, snapshot=folder.name if folder else "demo-v1", model="0.1", homes=reports,
                caps=caps, costs=expenses(data, trips), decision=decision(a, b))


@router.get("/", include_in_schema=False)
def compare():
    page = Path(__file__).with_name("compare.html").read_text()
    folder = current()
    if folder:
        if (folder / "osm-only").exists():
            page = page.replace("Yerel İstanbul kesiti · Kadıköy ve Üsküdar", "Yerel İstanbul kesiti · Yalnız OpenStreetMap")
        page = page.replace('value="live"', 'value="live" selected', 1)
    return HTMLResponse(page)
