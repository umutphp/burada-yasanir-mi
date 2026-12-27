from unittest import TestCase
from apps.api.location import search


class SearchTest(TestCase):
    def test_districts(self):
        rows = [("İskele", 29.02, y) for y in (40.99, 40.99, 41.03)]
        self.assertEqual(len(search(rows, "iskele")), 2)
        self.assertFalse(search(rows, " "))
        self.assertEqual(
            len(search([(str(i) + " yol", 29.02, 40.99) for i in range(9)], "yol")), 6
        )


class RoutingTest(TestCase):
    def test_barrier(self):
        from unittest.mock import patch
        from apps.api.location import best

        places = [
            dict(lat=40.99, lon=29.021, label="near"),
            dict(lat=40.99, lon=29.022, label="fast"),
        ]
        with (
            patch(
                "packages.geo.walk.matrix",
                return_value=[[dict(minutes=8), dict(minutes=4)]],
            ),
            patch("packages.geo.walk.walk", return_value=dict(minutes=4)),
        ):
            self.assertEqual(
                best(None, dict(lat=40.99, lon=29.02), places)["label"], "fast"
            )
