"""Linux pilot releases. Publish from a frozen staging directory."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from uuid import uuid4


def current() -> Path | None:
    root = os.getenv("PILOT_RELEASES")
    if not root:
        return None
    from fastapi import HTTPException

    try:
        return (Path(root) / "active").resolve(strict=True)
    except OSError:
        raise HTTPException(503, "Etkin veri kesiti yok")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def point(x, y):
    if not (28 < x < 30 and 40 < y < 42):
        raise ValueError("İstanbul koordinatı bekleniyor")


def source_files(folder):
    common = ["addresses.json", "places.json"]
    return common + (["osm-only"] if (folder / "osm-only").exists() else ["noise.json", "rail.json"])


def inspect_bundle(folder):
    graph = folder / "graph"
    version = (graph / "READY").read_text().strip()
    expected = (folder / "osm.sha256").read_text().strip()
    if len(version) != 64 or version != expected or not all(c in "0123456789abcdef" for c in version):
        raise ValueError("OSM ve graf uyumsuz")
    tiles = sorted((graph / "tiles").rglob("*.gph"))
    if not tiles or any(not p.stat().st_size for p in tiles):
        raise ValueError("Eksik graf")
    files = [folder / name for name in source_files(folder)]
    addresses, places = [json.loads(p.read_bytes()) for p in files[:2]]
    osm_only = (folder / "osm-only").exists()
    if osm_only:
        if (folder / "osm-only").read_text().strip() != version:
            raise ValueError("OSM source mismatch")
        noise = {"features": []}
    else:
        noise, rail = [json.loads(p.read_bytes()) for p in files[2:]]
        if not rail["features"]:
            raise ValueError("Boş raylı sistem kaynağı")
    if not addresses["rows"] or not addresses["streets"]:
        raise ValueError("Boş kaynak")
    for _, x, y in addresses["rows"]:
        point(x, y)
    if set(places) != {"rail", "bus", "park", "grocery", "pharmacy"} or any(not v for k, v in places.items() if not (osm_only and k == "park")):
        raise ValueError("Eksik hedef")
    for rows in places.values():
        for row in rows:
            point(row["lon"], row["lat"])
            if not row["label"]:
                raise ValueError("Eksik hedef adı")
    lines = [f["geometry"]["coordinates"] for f in noise["features"]
             if (f.get("geometry") or {}).get("type") == "LineString"
             and f["properties"].get("ISOVALUE") in (50, 55, 60, 65, 70, 75)]
    if (not osm_only and not lines) or any(len(line) < 2 for line in lines):
        raise ValueError("Geçersiz gürültü katmanı")
    for line in lines:
        for coords in line:
            point(*coords[:2])
    if (folder / "dates.json").is_file():
        from datetime import date
        dates = json.loads((folder / "dates.json").read_text())
        for key, value in dates.items():
            if key not in places:
                raise ValueError("Bilinmeyen kaynak")
            date.fromisoformat(value)
        files.append(folder / "dates.json")
    return dict(graph=version, counts={k: len(v) for k, v in places.items()},
                sha256={str(p.relative_to(folder)): digest(p)
                        for p in [*files, graph / "config.json", *tiles]})


def switch(root, folder):
    link = root / (".next-" + uuid4().hex)
    link.symlink_to(folder.name)
    os.replace(link, root / "active")


def check_graph(folder):
    from packages.geo.walk import actor
    actor(str(folder / "graph"))


def publish(root, source):
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp) / "bundle"
        folder.mkdir()
        for name in [*source_files(source), "osm.sha256"]:
            shutil.copyfile(source / name, folder / name)
        if (source / "dates.json").is_file():
            shutil.copyfile(source / "dates.json", folder / "dates.json")
        shutil.copytree(source / "graph", folder / "graph")
        manifest = inspect_bundle(folder)
        check_graph(folder)
        (folder / "manifest.json").write_text(json.dumps(manifest, sort_keys=True))
        dest = root / uuid4().hex
        folder.rename(dest)
        switch(root, dest)
        return dest.name


def rollback(root, key):
    if len(key) != 32 or not all(c in "0123456789abcdef" for c in key):
        raise ValueError("Geçersiz sürüm")
    folder = root / key
    if inspect_bundle(folder) != json.loads((folder / "manifest.json").read_text()):
        raise ValueError("Kesit değişmiş")
    check_graph(folder)
    switch(root, folder)


if __name__ == "__main__":
    _, command, directory, value = sys.argv
    if command == "publish":
        print(publish(Path(directory), Path(value)))
    elif command == "rollback":
        rollback(Path(directory), value)
    else:
        raise SystemExit("publish | rollback")
