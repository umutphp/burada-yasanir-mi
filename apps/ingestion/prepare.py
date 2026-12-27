"""Build a bounded Istanbul release inside the Compose data volume."""
import argparse
import os
from subprocess import CalledProcessError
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
         "--proto", "=https", "--retry", "1", "--connect-timeout", "15",
         "--max-time", "900", "--output", str(dest), url], check=True)
    with dest.open("rb") as stream:
        prefix = stream.read(512).lstrip()
    if not prefix or (b"OSMHeader" not in prefix if dest.suffix == ".pbf" else not prefix.startswith(b"{")):
        raise ValueError(f"Invalid download: {dest.name}")


def import_rail(stage):
    if (stage / "osm-only").exists():
        return
    import psycopg
    with psycopg.connect(prepare_threshold=None) as db:
        rail.ingest(db, (stage / "rail.json").read_bytes(), None)


def smoke(stage):
    from packages.geo.walk import actor, walk
    engine, _ = actor(str(stage / "graph"))
    if not walk(engine, dict(lat=40.989, lon=29.028), dict(lat=40.9908047, lon=29.0231011)):
        raise ValueError("Kadıköy M4 route unavailable")


def build(stage):
    mode = os.environ.get("IBB_MODE", "auto")
    if mode not in ("auto", "required", "off"):
        raise ValueError("IBB_MODE must be auto, required or off")
    fetch(SOURCES["istanbul.osm.pbf"], stage / "istanbul.osm.pbf")
    combined = mode != "off"
    if combined:
        try:
            for name, url in list(SOURCES.items())[1:]:
                fetch(url, stage / name)
        except (CalledProcessError, ValueError):
            if mode == "required":
                raise
            combined = False
            print("İBB erişilemedi. Yalnız OpenStreetMap verisi kullanılacak.")
    print("Extracting pilot area")
    pbf = stage / "pilot.osm.pbf"
    run(["osmium", "extract", "-s", "complete_ways", "-b", "28.95,40.93,29.10,41.09",
         stage / "istanbul.osm.pbf", "-o", pbf], check=True)
    (stage / "osm.sha256").write_text(releases.digest(pbf))
    run(["python", "apps/ingestion/addresses.py", pbf, stage / "addresses.json"], check=True)
    if combined:
        run(["python", "apps/ingestion/places.py", pbf, stage / "bus.json",
             stage / "parks.json", stage / "places.json"], check=True)
        run(["sh", "apps/ingestion/noise.sh", stage / "night.geojson", stage / "noise.json"], check=True)
    else:
        from apps.ingestion.places import build as osm_places
        (stage / "osm-only").write_text(releases.digest(pbf))
        (stage / "places.json").write_text(json.dumps(osm_places(str(pbf))))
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
            if os.environ.get("IBB_MODE") == "required" and (folder / "osm-only").exists():
                raise ValueError("IBB required. Run prepare --refresh")
            if releases.inspect_bundle(folder) != json.loads((folder / "manifest.json").read_text()):
                raise ValueError("Corrupt release. Run prepare --refresh")
            smoke(folder)
            import_rail(folder)
            print("Using release", folder.name)
            return
        with tempfile.TemporaryDirectory(dir=root) as work:
            stage = Path(work)
            build(stage)
            if active.exists() and not (active / "osm-only").exists() and (stage / "osm-only").exists():
                raise ValueError("Keeping previous combined release")
            print("Published release", releases.publish(releases_dir, stage))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    prepare(ROOT, parser.parse_args().refresh)
