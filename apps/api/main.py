from apps.api.releases import current
import json
from apps.api.location import router
from fastapi import FastAPI
from apps.api.analysis import router as analysis_router
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI(title="Burada Yaşanır mı?")
app.include_router(router)
app.include_router(analysis_router)


@app.middleware("http")
async def privacy(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail": "Girdileri ve pilot sınırlarını kontrol edin."}, status_code=422)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/pilot")
def pilot() -> dict:
    import os
    import psycopg
    from fastapi import HTTPException
    from packages.geo.walk import actor, walk

    folder = current()
    if folder and (folder / "osm-only").exists():
        raise HTTPException(503, "İBB istasyon verisi yok")
    checksum = json.loads((folder / "manifest.json").read_text())["sha256"]["rail.json"] if folder else None
    if not folder and not os.getenv("GRAPH"):
        raise HTTPException(503, "Graf hazır değil")
    with psycopg.connect(connect_timeout=4) as db:
        row = db.execute("""SELECT s.checksum FROM geo.rail r JOIN ingestion.source_versions s ON s.id=r.version
        WHERE (%s::text IS NULL OR s.checksum=%s) AND station='Kadıköy' AND line LIKE 'M4%%' AND rejection IS NULL
        AND ST_DWithin(point::geography,ST_SetSRID(ST_MakePoint(29.0231011,40.9908047),4326)::geography,150)
        ORDER BY s.id DESC LIMIT 1""", (checksum, checksum)).fetchone()
    if not row:
        raise HTTPException(503, "İstasyon doğrulanamadı")
    engine, version = actor(str(folder / "graph") if folder else os.environ["GRAPH"])
    target = dict(lat=40.9908047, lon=29.0231011)
    origins = [dict(lat=40.989, lon=29.028), dict(lat=40.995, lon=29.026)]
    return dict(
        station="M4 Kadıköy · Giriş 3",
        rail=row[0],
        graph=version,
        routes=[walk(engine, o, target) for o in origins],
    )
