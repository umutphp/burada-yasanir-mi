from apps.api.location import router
from fastapi import FastAPI

app = FastAPI(title="Burada Yaşanır mı?")
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/pilot")
def pilot() -> dict:
    import os
    import psycopg
    from fastapi import HTTPException
    from packages.geo.walk import actor, walk

    if not os.getenv("GRAPH"):
        raise HTTPException(503, "Graf hazır değil")
    with psycopg.connect(connect_timeout=4) as db:
        row = db.execute("""SELECT s.checksum FROM geo.rail r JOIN ingestion.source_versions s ON s.id=r.version
        WHERE station='Kadıköy' AND line LIKE 'M4%%' AND rejection IS NULL
        AND ST_DWithin(point::geography,ST_SetSRID(ST_MakePoint(29.0231011,40.9908047),4326)::geography,150)
        ORDER BY s.id DESC LIMIT 1""").fetchone()
    if not row:
        raise HTTPException(503, "İstasyon doğrulanamadı")
    engine, version = actor(os.environ["GRAPH"])
    target = dict(lat=40.9908047, lon=29.0231011)
    origins = [dict(lat=40.989, lon=29.028), dict(lat=40.995, lon=29.026)]
    return dict(
        station="M4 Kadıköy · Giriş 3",
        rail=row[0],
        graph=version,
        routes=[walk(engine, o, target) for o in origins],
    )
