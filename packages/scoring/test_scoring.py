import unittest
from scoring import GENERAL, LIMITS, PROFILES, HOMES, utility, score, family, prefer

A, B, C = HOMES.values()
Q = dict.fromkeys(LIMITS, 0.9)


class Test(unittest.TestCase):
    def test_monotone(self):
        for k, (a, b) in LIMITS.items():
            v = [utility(k, t) for t in range(101)]
            self.assertEqual(v, sorted(v, reverse=True))
            self.assertEqual((v[a], v[b]), (100, 0))

    def test_missing(self):
        self.assertEqual((score(C)["low"], score(C)["high"]), (80, 100))
        self.assertEqual(score({})["confidence"], 0)

    def test_caps(self):
        for cap, state in [(59, "fail"), (60, "unknown"), (65, "pass")]:
            self.assertEqual(score(A, caps={"noise": cap})["status"], state)
        self.assertEqual(score(C, caps={"noise": 70})["status"], "unknown")

    def test_weights(self):
        self.assertEqual(score(A), score(A, {k: v * 2 for k, v in GENERAL.items()}))

    def test_profiles(self):
        for w, d in zip(PROFILES.values(), (1, -1)):
            self.assertEqual(prefer(score(A, w, quality=Q), score(B, w, quality=Q)), d)

    def test_family(self):
        a, b, c = [family(h, PROFILES, quality=Q) for h in (A, B, C)]
        self.assertAlmostEqual(a["low"], 64.6)
        self.assertEqual(prefer(a, b), -1)
        self.assertEqual(prefer(b, c), 0)

    def test_overlap(self):
        self.assertEqual(prefer(score(B, quality=Q), score(C, quality=Q)), 0)

    def test_veto(self):
        self.assertEqual(
            prefer(score(A, quality=Q), score(B, caps={"rail": 10}, quality=Q)), 1
        )

    def test_no_quality(self):
        self.assertEqual(prefer(score(A), score(B)), 0)

    def test_invalid(self):
        for v in [-1, float("nan"), (50, 40), True]:
            with self.assertRaises(ValueError):
                score({"noise": v})
        with self.assertRaises(ValueError):
            score(A, {})
        with self.assertRaises(ValueError):
            score(A, quality={"rail": 1.1})
