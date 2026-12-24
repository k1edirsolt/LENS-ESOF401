# LENS · ESOF401

Rustam Amaliev · Deployment and observability for a collaboratively developed browser vision app.

The original HTML interface runs TensorFlow.js, COCO-SSD and face-api in the browser. The added FastAPI service serves the page and accepts small telemetry events. No frames, names of detected objects, facial descriptors or camera images are sent by the telemetry code. The page loads third-party scripts, fonts and model weights online. Use localhost for camera access.

## Run locally

Install Docker with Compose v2 or newer. Start the engine in Linux container mode. Clone this repository and open its root. In PowerShell run

```powershell
$env:GRAFANA_PASSWORD = [guid]::NewGuid().ToString()
docker compose up -d --build --wait
docker compose ps
docker compose exec -T app python demo.py
```

For Bash use `export GRAFANA_PASSWORD="$(openssl rand -hex 20)"` instead of the PowerShell line. Keep that shell open. The password stays in the shell environment. Use the anonymous viewer for dashboards. The administrator login is admin with the generated value. Keep the ports on loopback.

1. Open [LENS](http://localhost:8000/) and [health](http://localhost:8000/health). Camera permission is optional for the demo. Check [raw metrics](http://localhost:8000/metrics).
2. Open [targets](http://localhost:9090/targets) and [alerts](http://localhost:9090/alerts). The app target should be UP. Scrapes run every five seconds.
3. Open [Grafana](http://localhost:3000/d/lens/lens). Allow a minute for the initial samples. The script sends 30 health checks and 30 event requests, including 25 simulated timings, two client failures and an invalid event (422). Run it again for a longer graph. Demo timings are synthetic.
4. Sign in as admin for Explore, select Loki, use Code mode and search `{job="lens"} |= "vision"`. Filter with `{job="lens"} | json | level="error"`. For the rejected request use `{job="lens"} | json | level="warning"`. The fifth panel already filters errors.
5. For an optional alert exercise run `docker compose stop app`, wait 45 seconds and inspect LensScrapeFailed. Run `docker compose start app` and confirm recovery.
6. Stop the demo with `docker compose down`. The events volume persists. This short-lived lab setup does not rotate log files or provide production retention.

## Architecture

```mermaid
flowchart LR
  GitHub -->|push| Actions
  Actions -->|build, test, package| Image
  Image -->|Compose| FastAPI
  FastAPI -->|HTML| Browser
  Browser -->|POST /api/events| FastAPI
  Prometheus -->|GET /metrics| FastAPI
  FastAPI -->|JSON lines| Volume
  Volume --> Alloy --> Loki
  Grafana -->|PromQL| Prometheus
  Grafana -->|LogQL| Loki
```

## Verification

Actions runs on push or manual dispatch. The runner builds the image, launches Compose, validates the alert configuration, generates traffic and queries both data sources through Grafana. Download LENS-evidence from a successful run. The temporary deployment ends after the job. No external hosting or registry credentials are required.

For local tests without installing Python packages on the host run

```sh
docker compose run --rm --user 0 -v "./test_app.py:/srv/test_app.py:ro" app sh -c "pip install httpx==0.28.1 && python -m unittest -v"
```

GET /health checks the service and HTML file. Browser model readiness is independent. POST /api/events accepts launch, ready, sample, model_error and camera_error. Optional duration_ms is an integer from 0 to 60000. The browser samples at most one detection batch every five seconds. The source label is self-reported. Unknown fields are rejected. The API is intended for a local lab.

The deployment additions, test suite and documentation were prepared with AI assistance. The upstream course documents and personal identifiers beyond the report author are excluded.
