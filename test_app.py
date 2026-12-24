import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
import app

client = TestClient(app.app)


class LensTests(unittest.TestCase):
    def test_ui(self):
        self.assertIn("LENS", client.get("/").text)
        self.assertEqual(client.get("/health").json()["status"], "ok")

    def test_missing_page(self):
        with patch.object(app, "page") as page:
            page.is_file.return_value = False
            self.assertEqual(client.get("/health").status_code, 503)

    def test_sample(self):
        payload = {"kind": "sample", "duration_ms": 150}
        self.assertEqual(client.post("/api/events", json=payload).status_code, 202)
        metrics = client.get("/metrics").text
        self.assertIn('lens_detection_seconds_count{source="browser"}', metrics)
        self.assertIn('lens_requests_total{route="/api/events",status="202"}', metrics)

    def test_invalid(self):
        for data in [{"kind": "unknown"}, {"kind": "sample", "duration_ms": -1},
                     {"kind": "launch", "image": "forbidden"}]:
            self.assertEqual(client.post("/api/events", json=data).status_code, 422)
