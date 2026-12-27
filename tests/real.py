"""Verify a live comparison against a local Compose release."""
import json
from urllib.request import urlopen, Request

base = "http://127.0.0.1:8000"
with urlopen(base + "/") as response:
    assert b'value="live" selected' in response.read()
homes = [dict(point=dict(lat=40.989, lon=29.028)), dict(point=dict(lat=40.995, lon=29.026))]
payload = json.dumps(dict(homes=homes, members=[{}])).encode()
req = Request(base + "/v1/analyze", payload, {"Content-Type": "application/json"})
with urlopen(req, timeout=20) as response:
    data = json.load(response)
assert data["snapshot"] != "demo-v1"
for home in data["homes"]:
    assert home["values"]["noise"] is None
    assert home["values"]["rail"] is not None
    print("Available categories", [k for k, v in home["values"].items() if v is not None])
print("Real release", data["snapshot"])
print("Data source", "OSM" if data["osm_only"] else "IBB + OSM")
