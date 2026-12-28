from pathlib import Path
from shutil import which
from subprocess import run
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from apps.ingestion import prepare


class GraphBuildTest(TestCase):
    @skipUnless(all(which(tool) for tool in (
        "osmium", "valhalla_build_config", "valhalla_build_tiles"
    )), "Graf üretim araçları kurulu değil")
    def test_native_builder_and_pedestrian_route(self):
        from packages.geo.walk import actor, walk

        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "synthetic.osm"
            source.write_text('''<osm version="0.6">
<node id="1" lat="1" lon="1" version="1"/>
<node id="2" lat="1" lon="1.001" version="1"/>
<way id="1" version="1"><nd ref="1"/><nd ref="2"/>
<tag k="highway" v="footway"/></way></osm>''')
            pbf = root / "synthetic.osm.pbf"
            run(["osmium", "cat", str(source), "-o", str(pbf)], check=True,
                capture_output=True)
            script = Path(__file__).resolve().parents[2] / "infra/valhalla/build.sh"
            graph = root / "graph"
            run(["sh", str(script), str(pbf), str(graph)], check=True,
                capture_output=True)
            engine, checksum = actor(str(graph))
            self.assertEqual(checksum, prepare.releases.digest(pbf))
            route = walk(engine, dict(lat=1, lon=1.0001), dict(lat=1, lon=1.0009))
            self.assertIsNotNone(route)
            self.assertGreater(route["minutes"], 0)
            self.assertGreater(route["meters"], 0)


class PrepareTest(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.old = self.root / "releases" / "old"
        self.old.mkdir(parents=True)
        (self.old / "manifest.json").write_text("{}")
        (self.old.parent / "active").symlink_to("old")

    @patch.object(prepare, "build")
    @patch.object(prepare, "import_rail")
    @patch.object(prepare, "smoke")
    @patch.object(prepare.releases, "inspect_bundle", return_value={})
    def test_reuse(self, inspect, smoke, ingest, build):
        prepare.prepare(self.root)
        build.assert_not_called()
        smoke.assert_called_once_with(self.old.resolve())
        ingest.assert_called_once_with(self.old.resolve())

    @patch.object(prepare, "build", side_effect=ValueError("bad source"))
    def test_refresh_failure(self, build):
        with self.assertRaises(ValueError):
            prepare.prepare(self.root, refresh=True)
        self.assertEqual((self.old.parent / "active").resolve(), self.old.resolve())

    @patch.object(prepare, "run")
    def test_html_is_not_data(self, run):
        path = self.root / "rail.json"
        path.write_text("<html>service unavailable</html>")
        with self.assertRaises(ValueError):
            prepare.fetch("https://example.invalid", path)
