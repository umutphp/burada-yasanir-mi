"""Build a bounded Istanbul release inside the Compose data volume."""
import argparse
import fcntl
import json
from pathlib import Path
from subprocess import run
import tempfile

from apps.api import releases
from apps.ingestion import rail

ROOT = Path("/data")
IBB = "https://data.ibb.gov.tr/dataset/"
SOURCES = {
    "istanbul.osm.pbf": "https://download.bbbike.org/osm/bbbike/Istanbul/Istanbul.osm.pbf",
    "rail.json": rail.URL,
    "bus.json": IBB + "iett-otobus-duraklari-verisi/resource/4f28ec8d-7c2d-477b-873d-d17ce5b5e3be/geojson_download",
    "parks.json": IBB + "kentsel-acik-ve-yesil-alanlar/resource/41ddb7a6-6931-4176-9614-2c2892da5307/geojson_download",
    "night.geojson": IBB + "ibb-birlestirilmis-gurultu-haritalari/resource/b513e4c8-c90c-4e23-99a7-5973a610be6f/geojson_download",
}


def fetch(url, dest):
    print("Downloading", dest.name, flush=True)
    run(["curl", "--fail", "--silent", "--show-error", "--location",
         "--proto", "=https", "--retry", "3", "--connect-timeout", "30",
         "--max-time", "900", "--output", str(dest), url], check=True)
    with dest.open("rb") as stream:
        prefix = stream.read(512).lstrip()
    if not prefix or (b"OSMHeader" not in prefix if dest.suffix == ".pbf" else not prefix.startswith(b"{")):
        raise ValueError(f"Invalid download: {dest.name}")


def import_rail(stage):
    import psycopg
    with psycopg.connect(prepare_threshold=None) as db:
        rail.ingest(db, (stage / "rail.json").read_bytes(), None)


def smoke(stage):
    from packages.geo.walk import actor, walk
    engine, _ = actor(str(stage / "graph"))
    if not walk(engine, dict(lat=40.989, lon=29.028), dict(lat=40.9908047, lon=29.0231011)):
        raise ValueError("Kadıköy M4 route unavailable")


def build(stage):
    for name, url in SOURCES.items():
        fetch(url, stage / name)
    print("Extracting pilot area")
    pbf = stage / "pilot.osm.pbf"
    run(["osmium", "extract", "-s", "complete_ways", "-b", "28.95,40.93,29.10,41.09",
         stage / "istanbul.osm.pbf", "-o", pbf], check=True)
    (stage / "osm.sha256").write_text(releases.digest(pbf))
    run(["python", "apps/ingestion/addresses.py", pbf, stage / "addresses.json"], check=True)
    run(["python", "apps/ingestion/places.py", pbf, stage / "bus.json",
         stage / "parks.json", stage / "places.json"], check=True)
    run(["sh", "apps/ingestion/noise.sh", stage / "night.geojson", stage / "noise.json"], check=True)
    print("Building pedestrian graph")
    run(["sh", "infra/valhalla/build.sh", pbf, stage / "graph"], check=True)
    smoke(stage)
    import_rail(stage)


def prepare(root, refresh=False):
    releases_dir = root / "releases"
    active = releases_dir / "active"
    with (root / "prepare.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if active.exists() and not refresh:
            folder = active.resolve(strict=True)
            if releases.inspect_bundle(folder) != json.loads((folder / "manifest.json").read_text()):
                raise ValueError("Corrupt release. Run prepare --refresh")
            smoke(folder)
            import_rail(folder)
            print("Using release", folder.name)
            return
        with tempfile.TemporaryDirectory(dir=root) as work:
            stage = Path(work)
            build(stage)
            print("Published release", releases.publish(releases_dir, stage))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    prepare(ROOT, parser.parse_args().refresh)
