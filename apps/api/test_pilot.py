from unittest import TestCase
from unittest.mock import patch
from apps.api.main import pilot


class PilotTest(TestCase):
    @patch.dict("os.environ", GRAPH="fixture")
    @patch("packages.geo.walk.walk", side_effect=[None, {"meters": 598}])
    @patch("packages.geo.walk.actor", return_value=(None, "graph"))
    @patch("psycopg.connect")
    def test_partial(self, connect, actor, walk):
        connect.return_value.__enter__.return_value.execute.return_value.fetchone.return_value = (
            "source",
        )
        self.assertEqual(pilot()["routes"], [None, {"meters": 598}])
