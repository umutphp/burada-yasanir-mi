import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from fastapi import HTTPException
from apps.api.location import contours


class NoiseTest(TestCase):
    def test_no_inferred_value(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ", PILOT_DATA=d):
            with self.assertRaises(HTTPException):
                contours()
            line = dict(geometry=dict(type="LineString", coordinates=[[29,41],[29.01,41]]),
                        properties=dict(ISOVALUE=55))
            Path(d,"noise.json").write_text(json.dumps(dict(features=[line])))
            data = contours()
            self.assertEqual(data["lines"][0][0],55)
            self.assertIsNone(data["address_band"])
