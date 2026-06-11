"""Capture the route map (map.png) for the PDF.
Serve the repo (python3 -m http.server 8766) and have Chrome reachable via CDP at
localhost:29229, then: python3 make_map.py"""
from playwright.sync_api import sync_playwright
import time
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:29229")
    ctx = b.contexts[0]
    pg = ctx.new_page()
    pg.set_viewport_size({"width": 1400, "height": 950})
    pg.goto("http://localhost:8766/mapimg.html")
    time.sleep(5.5)  # let tiles load
    pg.screenshot(path="/home/ubuntu/clipper-speedrun/map.png")
    print("captured")
    pg.close()
