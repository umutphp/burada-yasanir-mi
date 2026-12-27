"""Measure click-to-render. Input via stdin only for live public test points."""
import json
import sys
from time import perf_counter
from playwright.sync_api import sync_playwright


def measure(page, points):
    page.goto("http://127.0.0.1:8000/")
    page.wait_for_selector(".score")
    if points:
        page.select_option("#mode", "live")
    elapsed = []
    missing = errors = 0
    for i in range(100):
        if points:
            for j, idx in enumerate((i % 2, 2 + i // 2 % 2)):
                for axis in ("lat", "lon"):
                    page.fill(f"#{axis}{j}", str(points[idx][axis]))
        page.evaluate("invalidate()")
        start = perf_counter()
        page.click("button.primary")
        page.wait_for_function("document.querySelector('.verdict') || !document.querySelector('#retry').hidden", timeout=15000)
        elapsed.append(perf_counter() - start)
        if not page.locator(".verdict").count() or page.locator(".measure summary", has_text="Ölçüm yok").count() == 12:
            errors += 1
            elapsed[-1] = 99
        else:
            missing += page.locator(".measure summary", has_text="Ölçüm yok").count()
    print(dict(mode="live" if points else "demo", within_5s=sum(t <= 5 for t in elapsed),
               missing_metrics=missing, errors=errors, p95_seconds=round(sorted(elapsed)[94], 3)))


if __name__ == "__main__":
    samples = json.load(sys.stdin) if "--live" in sys.argv else None
    if "--live" in sys.argv and len(samples) != 4:
        raise SystemExit("Four public points required")
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(channel="chrome")
        measure(browser.new_page(), samples)
        browser.close()
