from playwright.sync_api import sync_playwright

with sync_playwright() as runtime:
    browser = runtime.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.goto("http://127.0.0.1:8000/")
    assert page.input_value("#mode") == "live"
    page.click("#examplePair")
    with page.expect_response("**/v1/analyze") as response:
        page.click("button.primary")
    report = response.value.json()
    assert report["snapshot"] != "demo-v1"
    assert report["snapshot"] in page.inner_text(".verdict")
    assert page.locator(".scores article").count() == 2
    assert all(h["values"]["rail"] is not None for h in report["homes"])
    browser.close()
