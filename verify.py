"""Check both data paths using Grafana's provisioned data sources."""
import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen


def query(uid, path, **params):
    url = f"http://127.0.0.1:3000/api/datasources/proxy/uid/{uid}/{path}?" + urlencode(params)
    with urlopen(url, timeout=5) as response:
        return json.load(response)["data"]["result"]


for attempt in range(24):
    try:
        counts = query("metrics", "api/v1/query",
                       query='lens_events_total{source="demo",kind="sample"}')
        errors = query("logs", "loki/api/v1/query_range",
                       query='{job="lens"} | json | level="error" | source="demo"', since="5m")
        assert counts and float(counts[0]["value"][1]) >= 25, "missing demo samples"
        kinds = {json.loads(line)["kind"] for stream in errors for stamp, line in stream["values"]}
        assert {"camera_error", "model_error"} <= kinds, "missing error events"
        print("Rustam Amaliev | Prometheus samples", counts[0]["value"][1], "| Loki", sorted(kinds))
        break
    except (OSError, AssertionError, KeyError) as error:
        print("Waiting for data:", error, flush=True)
        if attempt == 23:
            raise
        time.sleep(3)
