from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from apps.ingestion import prepare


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
