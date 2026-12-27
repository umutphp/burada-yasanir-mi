"""Extract pilot candidates. Use public entrances only for parks."""

import json
import sys
import osmium
from shapely.geometry import shape, Point


def build(pbf, bus=None, parks=None):
    result = {k: [] for k in ["bus", "rail", "park", "grocery", "pharmacy"]}
    polygons = []
    if not parks:
        from shapely.geometry import box as rectangle
        box = rectangle(28.99, 40.96, 29.06, 41.06)
        for way in osmium.FileProcessor(pbf).with_locations().with_filter(
            osmium.filter.KeyFilter("leisure")
        ):
            if not way.is_way() or way.tags.get("leisure") != "park":
                continue
            if way.tags.get("access") in ("private", "no") or not way.is_closed():
                continue
            if len(way.nodes) >= 4 and all(n.location.valid() for n in way.nodes):
                from shapely.geometry import Polygon
                poly = Polygon([(n.lon, n.lat) for n in way.nodes])
                if poly.is_valid and poly.intersects(box):
                    polygons.append((poly, way.tags.get("name", "Park")))
    for f in (json.load(open(parks))["features"] if parks else []):
        p = f["properties"]
        if p["TUR"] == "Park" and p["ILCE"] in ("KADIKÖY", "ÜSKÜDAR"):
            polygons.append((shape(f["geometry"]), p["MAHALLE"]))

    def add(k, x, y, name):
        if 28.99 < x < 29.06 and 40.96 < y < 41.06:
            result[k].append(dict(lon=x, lat=y, label=name or k))

    for f in (json.load(open(bus))["features"] if bus else []):
        p = f["properties"]
        if p["DURUMU"] == "1":
            add(
                "bus",
                *f["geometry"]["coordinates"][:2],
                p["ADI"] + " · " + str(p["YON_BILGISI"]),
            )
    for n in osmium.FileProcessor(pbf, osmium.osm.NODE).with_filter(
        osmium.filter.KeyFilter("highway", "railway", "amenity", "shop", "barrier", "entrance")
    ):
        x, y = n.location.lon, n.location.lat
        if not (28.99 < x < 29.06 and 40.96 < y < 41.06):
            continue
        t = n.tags
        if t.get("access") in ("private", "no") or t.get("foot") == "no":
            continue
        if not bus and t.get("highway") == "bus_stop":
            add("bus", x, y, t.get("name", "Otobüs durağı"))
        if t.get("shop") in ("convenience", "supermarket"):
            add("grocery", x, y, t.get("name"))
        if t.get("amenity") == "pharmacy":
            add("pharmacy", x, y, t.get("name"))
        if (
            n.id in (2445328007, 2449461112, 2451186856, 2451186858)
            and t.get("railway") == "subway_entrance"
        ):
            add("rail", x, y, "M4 Kadıköy · " + str(t.get("name")))
        if t.get("barrier") in ("gate", "entrance") or t.get("entrance") in (
            "main",
            "yes",
        ):
            for poly, name in polygons:
                point = Point(x, y)
                if (
                    t.get("barrier") in ("gate", "entrance")
                    and poly.boundary.distance(point) < 0.00005
                ):
                    add("park", x, y, name)
    return result


if __name__ == "__main__":
    data = build(*sys.argv[1:4])
    print({k: len(v) for k, v in data.items()})
    with open(sys.argv[4], "w") as out:
        json.dump(data, out)
