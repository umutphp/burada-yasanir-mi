"""Burada Yaşanır mı? v0.1 — Python 3.10+, no external dependencies."""

from math import isfinite
from statistics import mean

# Lower is better. First five metrics in walking minutes, last in dB(A).
LIMITS = dict(
    rail=(5, 25),
    bus=(3, 15),
    grocery=(5, 15),
    pharmacy=(5, 20),
    park=(5, 25),
    noise=(45, 70),
)
GENERAL = dict(rail=20, bus=10, grocery=20, pharmacy=10, park=20, noise=20)
PROFILES = dict(
    commuter=dict(GENERAL, rail=45, park=5, noise=10),
    remote=dict(GENERAL, rail=5, bus=5, noise=40),
)
HOMES = dict(
    A=dict(rail=6, bus=3, grocery=5, pharmacy=8, park=17, noise=(60, 65)),
    B=dict(rail=14, bus=6, grocery=6, pharmacy=8, park=5, noise=(45, 50)),
    C=dict(rail=5, bus=3, grocery=5, pharmacy=5, park=5),
)


def valid(x):
    return type(x) in (float, int) and isfinite(x) and x >= 0


def bounds(value):
    if value is None:
        return None
    if valid(value):
        return value, value
    if (
        isinstance(value, (list, tuple))
        and len(value) == 2
        and all(map(valid, value))
        and value[0] <= value[1]
    ):
        return tuple(value)
    raise ValueError(value)


def utility(key, x):
    a, b = LIMITS[key]
    return max(0, min(100, 100 * (b - x) / (b - a)))


def score(home, weights=GENERAL, caps=None, quality=None):
    caps, quality = caps or {}, quality or {}
    if (home.keys() | weights.keys() | caps.keys() | quality.keys()) - LIMITS.keys():
        raise ValueError("Unknown metric")
    if not all(valid(v) for d in (weights, caps, quality) for v in d.values()) or any(
        v > 1 for v in quality.values()
    ):
        raise ValueError("Invalid parameter")
    total = sum(weights.values())
    if not total or not isfinite(total):
        raise ValueError("Invalid weights")
    obs = {k: bounds(v) for k, v in home.items()}
    rules = {}
    for k, t in caps.items():
        v = obs.get(k)
        rules[k] = (
            "unknown"
            if v is None
            else "pass"
            if v[1] <= t
            else "fail"
            if v[0] > t
            else "unknown"
        )
    status = (
        "fail"
        if "fail" in rules.values()
        else "unknown"
        if "unknown" in rules.values()
        else "pass"
    )
    parts = {}
    covered = confidence = 0
    for k, w in weights.items():
        v = obs.get(k)
        a, b = (0, 100) if v is None else (utility(k, v[1]), utility(k, v[0]))
        parts[k] = (a * w / total, b * w / total)
        if v is not None:
            covered += w
            confidence += w * quality.get(k, 0)
    return dict(
        low=sum(a for a, b in parts.values()),
        high=sum(b for a, b in parts.values()),
        coverage=100 * covered / total,
        confidence=100 * confidence / total,
        rules=rules,
        status=status,
        parts=parts,
    )


def family(home, profiles, caps=None, quality=None):
    if not profiles:
        raise ValueError("Missing profiles")
    people = {n: score(home, w, caps, quality) for n, w in profiles.items()}

    def aggregate(key):
        vals = [p[key] for p in people.values()]
        return 0.7 * mean(vals) + 0.3 * min(vals)

    return dict(
        low=aggregate("low"),
        high=aggregate("high"),
        confidence=min(p["confidence"] for p in people.values()),
        status=next(iter(people.values()))["status"],
        people=people,
    )


def prefer(a, b):
    """Return 1 for A, -1 for B, 0 for no robust recommendation."""

    def eligible(r):
        return r["status"] == "pass" and r["confidence"] >= 70

    for x, y, d in ((a, b, 1), (b, a, -1)):
        if eligible(x) and (
            y["status"] == "fail" or (eligible(y) and x["low"] > y["high"] + 1e-9)
        ):
            return d
    return 0


if __name__ == "__main__":
    q = {k: 0.9 for k in LIMITS}
    for name, h in HOMES.items():
        print(name)
        for label, w in [("general", GENERAL), *PROFILES.items(), ("family", None)]:
            r = family(h, PROFILES, quality=q) if w is None else score(h, w, quality=q)
            print(label, *(round(r[k], 2) for k in ("low", "high", "confidence")))
        print(score(h, caps={"rail": 10, "noise": 55})["rules"])
