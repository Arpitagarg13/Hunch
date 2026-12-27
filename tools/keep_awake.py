"""Keep the Hunch app awake on Streamlit Community Cloud, and warm its caches.

Streamlit puts free apps to sleep after about 12 hours without visitors, and the next visitor then waits
a minute or more while it wakes up. Run every few hours by .github/workflows/keep-awake.yml, this script
opens the app in a headless browser like a visitor would, presses "Yes, get this app back up!" if the app
is asleep, and then opens the pages whose first load is slow (models, forecasts, live index data), so
their results are already saved when a real visitor arrives.

    python tools/keep_awake.py                       # the live app
    APP_URL=http://localhost:8501 python tools/keep_awake.py
"""
from __future__ import annotations

import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

APP_URL = os.environ.get("APP_URL", "https://hunch-nmims.streamlit.app").rstrip("/")
# Home first, then the pages that are slow the first time (each result is saved for every later visitor)
PAGES = ["", "ml", "forecasts", "indices", "portfolio", "risk", "signals", "compare", "macro", "what-if"]
WAKE_BUTTON = re.compile(r"get this app back up", re.I)


def app_frame(page):
    """The frame that holds the Streamlit app (Community Cloud wraps it in an iframe; locally it is the page)."""
    for frame in page.frames:
        try:
            if frame.locator('[data-testid="stSidebarNav"]').count():
                return frame
        except Exception:
            pass
    return None


def wait_until_ready(page, limit: float) -> bool:
    """Wait until the app has drawn its sidebar and finished running (no "Running…" indicator for 3 s)."""
    end, quiet = time.time() + limit, 0
    while time.time() < end:
        frame = app_frame(page)
        if frame is not None:
            running = frame.locator('[data-testid="stStatusWidget"]').count()
            quiet = 0 if running else quiet + 1
            if quiet >= 6:
                return True
        page.wait_for_timeout(500)
    return False


def main() -> int:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 900})
        page.goto(APP_URL + "/", wait_until="domcontentloaded", timeout=120_000)
        page.wait_for_timeout(8_000)
        wake = page.get_by_role("button", name=WAKE_BUTTON)
        if wake.count():
            print("The app was asleep: pressing the wake-up button.")
            wake.first.click()
        if not wait_until_ready(page, 600):
            print("The app did not come up within 10 minutes.")
            return 1
        print("The app is awake.")
        for path in PAGES:
            start = time.time()
            page.goto(f"{APP_URL}/{path}", wait_until="domcontentloaded", timeout=120_000)
            page.wait_for_timeout(2_000)
            ok = wait_until_ready(page, 240)
            print(f"  /{path or ''}: {'ready' if ok else 'still loading'} after {time.time() - start:.0f} s")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
