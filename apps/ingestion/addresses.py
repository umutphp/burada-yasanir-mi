"""Build a browser-local street and address sample from an OSM PBF."""

import json
import sys
import osmium


def inside(x, y):
    return 29.01 <= x <= 29.04 and (40.98 <= y <= 41.003 or 41.019 <= y <= 41.041)


def build(pbf):
    rows = set()
    streets = []
    for f in (
        osmium.FileProcessor(pbf)
        .with_locations()
        .with_filter(osmium.filter.KeyFilter("addr:street", "highway"))
    ):
        if f.is_relation():
            continue
        if f.is_way():
            if not f.nodes or not f.nodes[0].location.valid():
                continue
            loc = f.nodes[0].location
        else:
            loc = f.location
        if not inside(loc.lon, loc.lat):
            continue
        name = f.tags.get("addr:street")
        if name:
            name += " " + f.tags.get("addr:housenumber", "")
        elif f.is_way() and f.tags.get("highway"):
            line = [[n.lon, n.lat] for n in f.nodes if n.location.valid()]
            if len(line) > 1:
                streets.append(line)
            name = f.tags.get("name")
        if name:
            rows.add((name.strip(), loc.lon, loc.lat))
    return dict(rows=sorted(rows), streets=streets)


if __name__ == "__main__":
    with open(sys.argv[2], "w") as out:
        json.dump(build(sys.argv[1]), out, ensure_ascii=False)
