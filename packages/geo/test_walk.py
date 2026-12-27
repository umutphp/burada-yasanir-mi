import unittest
from walk import measure


class Units(unittest.TestCase):
    def test_missing(self):
        self.assertIsNone(measure(dict(time=None, distance=None), "distance"))

    def test_units(self):
        self.assertEqual(
            measure(dict(time=90, distance=0.25), "distance"),
            dict(minutes=1.5, meters=250),
        )
