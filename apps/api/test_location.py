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
