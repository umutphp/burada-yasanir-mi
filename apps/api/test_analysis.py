from unittest import TestCase
from unittest.mock import patch
from pathlib import Path

from fastapi.testclient import TestClient
from apps.api.main import app


class Compare(TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.data = dict(homes=[dict(sample="A"), dict(sample="B")], members=[{}])

    def post(self, status=200):
        result = self.client.post("/v1/analyze", json=self.data)
        self.assertEqual(result.status_code, status)
        self.assertEqual(result.headers["cache-control"], "no-store")
        return result.json()

    def test_profiles(self):
        before = self.post()["homes"][0]
        self.data["members"] = [dict(profile="commuter", factors=dict(rail=3))]
        after = self.post()["homes"][0]
        self.assertEqual(before["general"], after["general"])
        self.assertNotEqual(before["group"]["low"], after["group"]["low"])
        self.data["members"] = [dict(factors=dict.fromkeys(before["values"], 0))]
        self.post(422)

    def test_bounds(self):
        for limit, state in [(59, "fail"), (60, "unknown"), (65, "pass")]:
            self.data["members"] = [dict(factors=dict(noise=0), caps=dict(noise=limit)),
                                    dict(profile="remote", caps=dict(noise=70))]
            result = self.post()
            home = result["homes"][0]
            self.assertEqual(home["rules"]["noise"], state)
            a, b = home["group"]["people"].values()
            self.assertAlmostEqual(home["group"]["low"], .35*(a["low"]+b["low"])+.3*min(a["low"], b["low"]))
            self.assertEqual(home["group"]["confidence"], min(a["confidence"], b["confidence"]))
        self.data["members"] = [dict(caps=dict(rail=1, park=1, noise=1, bus=1))]
        self.post(422)

    def test_budget(self):
        a, b = self.data["homes"]
        a.update(rent=100000, dues=0)
        b.update(rent=230000)
        self.data["visits"] = 5
        result = self.post()
        self.assertIsNone(result["costs"]["total"])
        self.assertEqual(result["costs"]["diffs"], {"rent": 130000})
        b.update(dues=0)
        costs = self.post()["costs"]
        self.assertEqual(costs["minutes"], 260)
        self.assertEqual(costs["hourly"], 30000)
        b.update(sample="C")
        self.assertIsNone(self.post()["costs"]["hourly"])
        b.update(dues=-1)
        self.post(422)

    def test_distinct_and_private(self):
        self.data["homes"][1]["sample"] = "A"
        self.post(422)
        self.data["homes"][1] = dict(point=dict(lat=41.000123, lon=29.021234))
        self.assertNotIn("41.000123", str(self.post(422)))

    @patch("apps.api.analysis.current", return_value=Path("sample-release"))
    def test_partial(self, current):
        self.data["homes"] = [dict(point=dict(lat=41, lon=x)) for x in (29.02, 29.03)]
        def partial(folder, data, output, *args):
            output[0]["rail"] = dict(minutes=8)
            raise RuntimeError()
        with patch("apps.api.analysis.collect", side_effect=partial):
            result = self.post()
        self.assertEqual(result["homes"][0]["values"]["rail"], 8)
        self.assertIsNone(result["homes"][0]["values"]["bus"])
        self.assertEqual(result["homes"][1]["general"]["coverage"], 0)
        self.assertNotIn("öne çıkıyor", result["decision"])
        current.assert_called_once()

    def test_preference(self):
        self.data["members"] = [dict(caps=dict(rail=10))]
        self.assertIn("A öne", self.post()["decision"])
        self.data["members"] = [dict(caps=dict(park=10))]
        self.assertIn("B öne", self.post()["decision"])
