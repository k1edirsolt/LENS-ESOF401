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
    page.screenshot(path="evidence/dashboard.png", full_page=True)
    page.goto("http://127.0.0.1:3000/d/lens/lens?viewPanel=panel-5&from=now-5m&to=now")
    page.wait_for_timeout(9000)
    page.screenshot(path="evidence/errors.png")
    page.goto("http://127.0.0.1:8000/health")
    page.screenshot(path="evidence/health.png", clip={"x": 0, "y": 0, "width": 700, "height": 140})
    browser.close()
