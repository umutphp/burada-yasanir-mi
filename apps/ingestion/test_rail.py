import json
import unittest
from rail import parse


class TestRail(unittest.TestCase):
    def test_filter(self):
        def feature(x, y, phase):
            return dict(
                geometry=dict(type="Point", coordinates=[x, y]),
                properties=dict(ISTASYON="A", PROJE_ADI="B", PROJE_ASAMA=phase),
            )

        current = "Mevcut Hattaki İstasyon"
        doc = dict(
            type="FeatureCollection",
            features=[
                feature(29, 41, current),
                feature(41, 29, current),
                feature(29, 41, "Plan"),
            ],
        )
        self.assertEqual(
            [r[-1] for r in parse(json.dumps(doc))],
            [None, "invalid_coordinates", "inactive_or_unknown"],
        )
        del doc["features"][0]["properties"]["PROJE_ASAMA"]
        with self.assertRaises(KeyError):
            parse(json.dumps(doc))
