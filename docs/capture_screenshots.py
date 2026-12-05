"""Capture screenshots of every dashboard tab (needs the app running on :8511)."""
import sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8511"
TABS = ["Overview", "Technicals", "Risk & Returns", "Fundamentals", "Data"]

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1500, "height": 1900}, device_scale_factor=1.5)
    page.goto(URL)
    page.wait_for_selector("text=Market Pulse Dashboard", timeout=90000)
    page.wait_for_timeout(12000)
    for i, tab in enumerate(TABS, 1):
        page.get_by_role("tab", name=tab).click()
        page.wait_for_timeout(5000 if tab != "Fundamentals" else 15000)
        page.screenshot(path=f"docs/screenshots/{i}_{tab.split()[0].lower()}.png")
        print("saved", tab)
    browser.close()
