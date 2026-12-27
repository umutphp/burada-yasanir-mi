"""Load one IBB GeoJSON snapshot. Connection uses standard PG environment."""

import hashlib
import json
import sys
from pathlib import Path

URL = "https://data.ibb.gov.tr/dataset/rayli-sistem-istasyon-noktalari-verisi/resource/3dc8203f-3613-48a8-85e9-24fffb7821ad/geojson_download"


def parse(raw):
    doc = json.loads(raw)
    if doc["type"] != "FeatureCollection":
        raise ValueError("Expected FeatureCollection")
    rows = []
    for i, f in enumerate(doc["features"], 1):
        p = f["properties"]
        name, line, phase = (
            p[k].strip() for k in ("ISTASYON", "PROJE_ADI", "PROJE_ASAMA")
        )
        rejection = None
        try:
            geom = f["geometry"] or {}
            x, y = map(float, geom.get("coordinates", []))
            if geom.get("type") != "Point" or not (27.9 < x < 30.1 and 40.7 < y < 41.7):
                raise ValueError()
            if (
                abs(float(p.get("X", x)) - x) > 0.0001
                or abs(float(p.get("Y", y)) - y) > 0.0001
            ):
                raise ValueError()
        except (ValueError, TypeError):
            x = y = None
            rejection = "invalid_coordinates"
        if not name or not line:
            rejection = "missing_identity"
        elif phase != "Mevcut Hattaki İstasyon":
            rejection = rejection or "inactive_or_unknown"
        rows.append((i, name, line, x, y, rejection))
    if not any(r[-1] is None for r in rows):
        raise ValueError("No active stations")
    return rows


def ingest(db, raw, date):
    rows = parse(raw)
    checksum = hashlib.sha256(raw).hexdigest()
    with db.transaction():
        db.execute(Path("packages/database/002_rail.sql").read_text())
        db.execute(
            """INSERT INTO ingestion.source_versions
        (provider,resource,data_date,checksum,parser_version,licence_url)
        VALUES ('IBB',%s,%s,%s,'rail-1','https://data.ibb.gov.tr/license')
        ON CONFLICT DO NOTHING""",
            (URL, date, checksum),
        )
        version = db.execute(
            """SELECT id FROM ingestion.source_versions WHERE
        provider='IBB' AND resource=%s AND checksum=%s AND parser_version='rail-1'""",
            (URL, checksum),
        ).fetchone()[0]
        with db.cursor() as cur:
            cur.executemany(
                """INSERT INTO geo.rail VALUES
            (%s,%s,%s,%s,ST_SetSRID(ST_MakePoint(%s::float8,%s::float8),4326),%s)
            ON CONFLICT DO NOTHING""",
                [(version, *r) for r in rows],
            )
    return version


if __name__ == "__main__":
    import psycopg

    with psycopg.connect(prepare_threshold=None) as db:
        print(ingest(db, Path(sys.argv[1]).read_bytes(), sys.argv[2]))
