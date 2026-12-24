import json
import time
from urllib.request import urlopen, Request
from urllib.error import HTTPError

base = "http://127.0.0.1:8000"
for i in range(30):
    with urlopen(base + "/health", timeout=4) as r:
        assert json.load(r)["status"] == "ok"
    kind = {0: "launch", 1: "ready", 5: "camera_error", 15: "invalid",
            23: "model_error"}.get(i, "sample")
    body = {"kind": kind, "source": "demo", "duration_ms": 35 + i * 7 if kind == "sample" else 0}
    try:
        with urlopen(Request(base + "/api/events", json.dumps(body).encode(),
                             {"Content-Type": "application/json"}), timeout=4) as r:
            assert r.status == 202 and kind != "invalid"
    except HTTPError as error:
        if error.code != 422 or kind != "invalid":
            raise
    print(i, kind, flush=True)
    time.sleep(1)
