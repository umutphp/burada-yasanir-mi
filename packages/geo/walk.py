import json
from pathlib import Path
import valhalla


def actor(folder):
    d = Path(folder)
    cfg = json.loads((d / "config.json").read_text())
    cfg["mjolnir"].update(
        tile_dir=str(d.resolve() / "tiles"), tile_extract="", traffic_extract=""
    )
    return valhalla.Actor(cfg), (d / "READY").read_text().strip()


def measure(item, key):
    if item.get(key) is None or item.get("time") is None:
        return None
    return dict(meters=round(item[key] * 1000), minutes=item["time"] / 60)


def matrix(engine, origins, targets):
    data = engine.matrix(
        dict(sources=origins, targets=targets, costing="pedestrian", units="kilometers")
    )
    return [
        [measure(item, "distance") for item in row]
        for row in data["sources_to_targets"]
    ]


def walk(engine, origin, target):
    try:
        trip = engine.route(
            dict(
                locations=[origin, target],
                costing="pedestrian",
                units="kilometers",
                shape_format="geojson",
            )
        )["trip"]
    except valhalla.ValhallaError:
        return None
    return dict(
        **measure(trip["summary"], "length"),
        shape=coordinates(trip["legs"][0]["shape"]),
    )


def coordinates(shape):
    if isinstance(shape, dict):
        return shape["coordinates"]
    it = iter(shape)
    out = []
    lat = lon = 0

    def delta(first):
        n = shift = 0
        c = first
        while True:
            v = ord(c) - 63
            n |= (v & 31) << shift
            if v < 32:
                return (n >> 1) ^ -(n & 1)
            c = next(it)
            shift += 5

    for first in it:
        lat += delta(first)
        lon += delta(next(it))
        out.append([lon / 1e6, lat / 1e6])
    return out
