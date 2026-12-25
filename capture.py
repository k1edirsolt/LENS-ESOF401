"""Run in CI after both real data sources pass verify.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright

Path("evidence").mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1560, "height": 1250})
    page.goto("http://127.0.0.1:3000/d/lens/lens?from=now-2m&to=now")
    page.get_by_text("HTTP requests by status", exact=False).first.wait_for(timeout=60000)
    page.wait_for_timeout(8000)
    page.get_by_text("HTTP 202", exact=False).first.wait_for(timeout=45000)
    page.screenshot(path="evidence/dashboard.png")
    page.goto("http://127.0.0.1:3000/d/lens/lens?viewPanel=panel-5&from=now-5m&to=now")
    page.wait_for_timeout(9000)
    page.screenshot(path="evidence/errors.png")
    page.goto("http://127.0.0.1:3000/d/lens/lens?viewPanel=panel-6&from=now-5m&to=now")
    page.wait_for_timeout(8000)
    page.screenshot(path="evidence/search.png")
    page.goto("http://127.0.0.1:8000/health")
    page.screenshot(path="evidence/health.png", clip={"x": 0, "y": 0, "width": 700, "height": 140})
    # Archive the public, completed reference run separately from the live job.
    reference = "https://github.com/k1edirsolt/LENS-ESOF401/actions/runs/51690315040"
    for name, url in [("pipeline", reference), ("steps", reference + "/job/159786890806")]:
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            page.wait_for_timeout(4000)
            page.screenshot(path=f"evidence/{name}-51690315040.png")
        except Exception as exc:
            print("Public reference page unavailable:", exc)
    browser.close()
