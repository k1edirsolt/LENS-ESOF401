import json
import os
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(openapi_url=None)
page = Path(__file__).with_name("Lens.html")
requests = Counter("lens_requests", "Completed HTTP requests", ["route", "status"])
latency = Histogram("lens_http_seconds", "Server time to response headers", ["route"])
events = Counter("lens_events", "Accepted client events", ["kind", "source"])
duration = Histogram("lens_detection_seconds", "Sampled browser batch time", ["source"])


def log(level, message, **data):
    record = json.dumps(dict(timestamp=time.time(), student="Rustam Amaliev",
                             level=level, message=message, **data))
    print(record, flush=True)
    if path := os.getenv("LOG_FILE"):
        try:
            with open(path, "a", encoding="utf-8") as stream:
                stream.write(record + "\n")
        except OSError:
            print("Log volume unavailable", flush=True)


@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = getattr(request.scope.get("route"), "path", "other")
        if route != "/metrics":
            requests.labels(route, str(status)).inc()
            latency.labels(route).observe(time.perf_counter() - start)
            if route != "/health" or status >= 400:
                level = "error" if status >= 500 else "warning" if status >= 400 else "info"
                log(level, "http", route=route, status=status)


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    kind: Literal["launch", "ready", "sample", "camera_error", "model_error"]
    duration_ms: int = Field(default=0, ge=0, le=60000)
    source: Literal["browser", "demo"] = "browser"


@app.get("/")
def index():
    return FileResponse(page)


@app.get("/health")
def health(response: Response):
    if not page.is_file():
        response.status_code = 503
        return {"status": "missing_page"}
    return {"status": "ok", "student": "Rustam Amaliev"}


@app.post("/api/events", status_code=202)
def accept(event: Event):
    events.labels(event.kind, event.source).inc()
    if event.kind == "sample":
        duration.labels(event.source).observe(event.duration_ms / 1000)
    log("error" if event.kind.endswith("_error") else "info", "vision", **event.model_dump())
    return {"accepted": True}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})
