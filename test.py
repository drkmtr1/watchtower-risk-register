"""Run with Python 3.10+ and Playwright Chromium. No server is required."""
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def main():
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page(viewport={"width": 1400, "height": 950})
        page.set_default_timeout(3500)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((HERE / "index.html").as_uri())
        assert page.locator("#rows tr").count() == 20
        assert page.locator(".cell").count() == 25
        assert sum(int(c or 0) for c in page.locator(".cell").all_text_contents()) == 20
        page.click('[data-l="3"][data-i="4"]')
        assert page.locator("#rows tr").count() == 2
        page.click("#see")
        page.select_option("#severity", "Critical")
        assert page.locator("#rows tr").count() == 3
        page.fill("#q", "Mira")
        assert page.locator("#rows tr").count() == 1
        page.click("#rows button")
        page.select_option("[name=likelihood]", "1")
        page.locator("#files input[type=checkbox]").nth(1).check()
        assert page.inner_text("#rating") == "5 · Moderate"
        page.click("button[type=submit]")
        assert page.inner_text("#top .item:first-child .score") == "20"
        page.click("#new")
        page.fill("[name=title]", "<b>Sample</b>")
        page.fill("[name=owner]", "Review team")
        page.fill("[name=due]", "2027-01-01")
        page.fill("[name=plan]", "Reconcile records.")
        page.click("#add")
        page.fill("#files input[required]", "Review notes")
        page.click("button[type=submit]")
        page.select_option("#sort", "due")
        assert page.inner_text("#rows tr:first-child button") == "<b>Sample</b>"
        assert page.locator("#rows b").count() == 0
        with page.expect_download() as download:
            page.click("#export")
        path = download.value.path()
        data = json.loads(path.read_text(encoding="utf8"))
        assert len(data["risks"]) == 21
        assert data["risks"][0]["evidence"][1]["reviewed"] is True
        page.click("#reset")
        page.click("#replace")
        assert page.inner_text("#count") == "20"
        page.set_input_files("#upload", path)
        page.click("#replace")
        assert page.inner_text("#count") == "21"
        data["risks"][0]["impact"] = 9
        page.set_input_files("#upload", {
            "name": "invalid.json", "mimeType": "application/json",
            "buffer": json.dumps(data).encode(),
        })
        page.get_by_text("Import failed.", exact=False).wait_for()
        assert page.inner_text("#count") == "21"
        for width in (320, 390, 768, 1024, 1400):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
            page.click("#new")
            page.click("#cancel")
        assert not errors, errors
        browser.close()
        print("PASS: scoring, filters, edits, evidence, import/export, escaping and layout")


if __name__ == "__main__":
    main()
