import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from fastapi import Response
from apps.api import releases as r, location


class Releases(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "releases"
        self.src = s = Path(tmp.name) / "stage"
        (s / "graph/tiles").mkdir(parents=True)
        (s / "graph/tiles/sample.gph").write_bytes(b"tile")
        (s / "graph/config.json").write_text("{}")
        for name in ("graph/READY", "osm.sha256"):
            (s / name).write_text("a" * 64)
        (s / "rail.json").write_text('{"features":[{}]}')
        (s / "addresses.json").write_text('{"rows":[["A",29,41]],"streets":[1]}')
        places = {k: [dict(label=k, lon=29, lat=41)] for k in
                  ("bus", "rail", "park", "grocery", "pharmacy")}
        (s / "places.json").write_text(json.dumps(places))
        line = dict(type="LineString", coordinates=[[29, 41], [29.1, 41]])
        (s / "noise.json").write_text(json.dumps(dict(features=[
            dict(geometry=line, properties=dict(ISOVALUE=55))])))
        self.enterContext(patch.dict("os.environ", PILOT_RELEASES=str(self.root)))
        self.enterContext(patch.object(r, "check_graph"))
        self.first = r.publish(self.root, s)

    def test_reject(self):
        for file, bad in [("graph/READY", "b"*64), ("addresses.json", ""),
                          ("places.json", "{}"), ("noise.json", '{"features":[]}'),
                          ("addresses.json", '{"rows":[["A",41,29]],"streets":[1]}')]:
            path = self.src / file
            original = path.read_text()
            with self.subTest(file=file), self.assertRaises(ValueError):
                path.write_text(bad)
                r.publish(self.root, self.src)
            path.write_text(original)
            self.assertEqual(r.current().name, self.first)

    def test_switch_during_pair_and_rollback(self):
        def compute(home, response, folder):
            if r.current().name == self.first:
                (self.src / "addresses.json").write_text('{"rows":[["B",29,41]],"streets":[1]}')
                r.publish(self.root, self.src)
            return location.cached(folder)["rows"][0][0]

        a = location.Origin(lat=41, lon=29.02)
        b = location.Origin(lat=41, lon=29.03)
        with patch.object(location, "evaluate", side_effect=compute):
            result = location.pair((a, b), Response())
        self.assertEqual(result, dict(snapshot=self.first, homes=["A", "A"]))
        self.assertEqual(location.dataset()["rows"][0][0], "B")
        r.rollback(self.root, self.first)
        self.assertEqual(location.dataset()["rows"][0][0], "A")
        (self.root / self.first / "graph/tiles/sample.gph").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            r.rollback(self.root, self.first)

    def test_osm_only_snapshot_never_invents_ibb_data(self):
        for name in ("rail.json", "noise.json"):
            (self.src / name).unlink()
        with self.assertRaises(FileNotFoundError):
            r.publish(self.root, self.src)
        flag = self.src / "osm-only"
        flag.write_text("b" * 64)
        with self.assertRaises(ValueError):
            r.publish(self.root, self.src)
        flag.write_text("a" * 64)
        snapshot = r.publish(self.root, self.src)
        self.assertEqual(r.current().name, snapshot)
        self.assertFalse((r.current() / "rail.json").exists())
        self.assertFalse((r.current() / "noise.json").exists())
        r.rollback(self.root, self.first)
        self.assertTrue((r.current() / "rail.json").is_file())
