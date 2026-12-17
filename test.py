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
        # Reassign and complete work without changing the risk rating.
        page.click('[data-lens="actions"]')
        assert page.inner_text("#count") == "3"
        page.click("#start")
        assert page.evaluate("document.activeElement.tagName") == "SELECT"
        page.locator("#actions select").last.select_option("Done")
        page.click("#addAction")
        card = page.locator(".actionCard").last
        card.get_by_label("Action", exact=True).fill("Confirm closure")
        card.get_by_label("Assigned to").fill("Followup lead")
        card.get_by_label("Action due").fill("2027-02-15")
        page.fill("[name=rationale]", "Owner confirmed progress.")
        page.click("button[type=submit]")
        assert "20 · Critical" in page.inner_text('#rows [data-id="1"]')
        assert "Followup lead" in page.inner_text('#rows [data-id="1"]')
        page.click('[data-lens="actions"]')
        assert page.inner_text("#count") == "2"
        with page.expect_download() as tasks:
            page.click("#export")
        task_path = tasks.value.path()
        state = json.loads(task_path.read_text(encoding="utf8"))
        assert state["risks"][0]["actions"][-1]["task"] == "Confirm closure"
        assert state["trail"][-1]["before"]["actions"][-1]["status"] == "In progress"
        page.set_input_files("#upload", task_path)
        page.click("#replace")
        page.fill("#q", "Confirm closure")
        assert page.inner_text("#count") == "1"
        for n, day in enumerate(("2027-01-20", "2027-01-19", "2027-01-17")):
            action = state["risks"][0]["actions"][n]
            action.update(status="Planned", due=day)
        page.set_input_files("#upload", {
            "name": "three-actions.json", "mimeType": "application/json",
            "buffer": json.dumps(state).encode(),
        })
        page.click("#replace")
        page.click('[data-lens="actions"]')
        assert page.inner_text('[data-lens="actions"] b') == "5"
        assert page.inner_text("#count") == "3"
        assert "2027-01-17" in page.inner_text("#next")
        page.click("#start")
        assert page.locator("#actions select").last.evaluate("el=>el===document.activeElement")
        page.click("#cancel")
        state["risks"][0]["actions"][0]["due"] = "2027-02-31"
        page.set_input_files("#upload", {
            "name": "malformed.json", "mimeType": "application/json",
            "buffer": json.dumps(state).encode(),
        })
        page.get_by_text("Import failed.", exact=False).wait_for()
        state["version"] = 2
        for risk in state["risks"] + [t["before"] for t in state["trail"]]:
            del risk["actions"]
        page.set_input_files("#upload", {
            "name": "v2.json", "mimeType": "application/json",
            "buffer": json.dumps(state).encode(),
        })
        page.click("#replace")
        page.click('[data-lens="actions"]')
        assert page.inner_text("#count") == "0"
        page.click("#reset")
        page.click("#replace")
        # Owner triage narrows the queue and matrix as well as the register.
        page.select_option("#ownerFilter", "Mira Cruz")
        page.click('[data-lens="late"]')
        assert page.inner_text("#count") == "1"
        assert page.locator("#top .item").count() == 1
        assert sum(int(c or 0) for c in page.locator(".cell").all_text_contents()) == 1
        page.click('[data-lens="evidence"]')
        assert "Contract schedule" in page.inner_text("#next")
        page.click("#start")
        assert page.evaluate("document.activeElement.type") == "checkbox"
        page.click("#cancel")
        page.click('[data-lens="rising"]')
        assert page.inner_text("#count") == "0"
        page.click("#clearDesk")
        assert page.inner_text("#count") == "20"
        # The fixed sample date keeps this test independent of local clocks.
        assert page.input_value("#asof") == "2027-01-24"
        page.select_option("#schedule", "late")
        assert page.inner_text("#count") == "3"
        page.select_option("#ownerFilter", "Mira Cruz")
        assert page.inner_text("#count") == "1"
        page.fill("#asof", "2027-01-18")
        page.locator("#asof").dispatch_event("change")
        assert page.inner_text("#count") == "0"
        page.select_option("#schedule", "today")
        assert page.inner_text("#count") == "1"
        page.select_option("#schedule", "soon")
        assert page.inner_text("#count") == "1"
        page.select_option("#ownerFilter", "")
        page.select_option("#schedule", "")
        page.select_option("#trend", "up")
        assert page.inner_text("#count") == "1"
        assert "Baseline 16" in page.inner_text("#rows")
        page.select_option("#trend", "down")
        assert page.inner_text("#count") == "2"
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
        assert "Baseline 20" in page.inner_text("#projection")
        assert "Proposed 5" in page.inner_text("#projection")
        page.click("button[type=submit]")
        assert page.locator("#editor").is_visible(), "A review reason is required"
        reason = "New evidence reviewed <b>today</b>"
        page.fill("[name=rationale]", reason)
        page.click("button[type=submit]")
        page.click('#rows [data-id="1"] button')
        page.click("#historyLabel")
        assert "Score 20 → 5" in page.inner_text("#timeline")
        assert reason in page.inner_text("#timeline")
        assert page.locator("#timeline b").count() == 0
        with page.expect_download() as item_download:
            page.click("#saveHistory")
        item = json.loads(item_download.value.path().read_text(encoding="utf8"))
        assert len(item["risks"]) == 1
        assert item["trail"][0]["rationale"] == reason
        assert not item["trail"][0]["before"]["evidence"][1]["reviewed"]
        assert item["risks"][0]["evidence"][1]["reviewed"]
        page.select_option("[name=impact]", "4")
        page.fill("[name=rationale]", "Updated impact.")
        page.click("button[type=submit]")
        assert "Baseline 20" in page.inner_text('#rows [data-id="1"]')
        assert "-16" in page.inner_text('#rows [data-id="1"]')

        assert page.inner_text("#top .item:first-child .score") == "20"
        page.select_option("#ownerFilter", "Mira Cruz")
        with page.expect_download() as report:
            page.click("#report")
        notes = report.value.path().read_text(encoding="utf8")
        assert "Baseline   20   |   Current   4" in notes
        assert reason in notes and "Updated impact." in notes
        assert "R-002" not in notes and "R-001" in notes
        assert "[pending] Contract schedule" in notes and "[reviewed] Contract schedule" in notes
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
        assert page.locator("#rows tr:first-child button b").count() == 0
        page.fill("#q", "<b>Sample")
        with page.expect_download() as safe_brief:
            page.click("#brief")
        safe_html = safe_brief.value.path().read_text(encoding="utf8")
        assert "&lt;b&gt;Sample&lt;/b&gt;" in safe_html
        assert "<b>Sample</b>" not in safe_html
        page.fill("#q", "")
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
        assert data["version"] == 3
        assert len(data["trail"]) == 5
        assert page.input_value("#asof") == "2027-01-18"
        page.click('#rows [data-id="1"] button')
        page.click("#historyLabel")
        assert "Score 20 → 5" in page.inner_text("#timeline")
        assert "Score 5 → 4" in page.inner_text("#timeline")
        page.click("#cancel")
        data["risks"][0]["impact"] = 9
        page.set_input_files("#upload", {
            "name": "invalid.json", "mimeType": "application/json",
            "buffer": json.dumps(data).encode(),
        })
        page.get_by_text("Import failed.", exact=False).wait_for()
        assert page.inner_text("#count") == "21"
        data["risks"][0]["impact"] = 4
        page.evaluate("document.getElementById('message').textContent=''")
        data["trail"][0]["before"]["id"] = 555
        page.set_input_files("#upload", {
            "name": "invalid-snapshot.json", "mimeType": "application/json",
            "buffer": json.dumps(data).encode(),
        })
        page.get_by_text("Import failed.", exact=False).wait_for()
        assert not page.locator("#confirm").is_visible()
        # Original v1 imports start with the imported score as the baseline.
        legacy = {"version": 1, "risks": state["risks"][:1]}
        legacy["risks"][0].update(likelihood=1, impact=4)
        page.set_input_files("#upload", {
            "name": "legacy.json", "mimeType": "application/json",
            "buffer": json.dumps(legacy).encode(),
        })
        page.click("#replace")
        assert page.inner_text("#count") == "1"
        assert "Baseline 4" in page.inner_text("#rows")
        page.fill("#asof", "2026-12-19")
        page.locator("#asof").dispatch_event("change")
        page.select_option("#schedule", "soon")
        assert page.inner_text("#count") == "1", "Day 30 belongs to upcoming"
        page.fill("#asof", "2026-12-18")
        page.locator("#asof").dispatch_event("change")
        assert page.inner_text("#count") == "0", "Day 31 belongs to later"
        page.click("#reset")
        page.click("#replace")
        for width in (320, 390, 768, 1024, 1400):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
            page.click("#new")
            assert page.locator("#editor").evaluate("el=>el.scrollWidth<=el.clientWidth")
            page.click("#cancel")
            page.click('#rows [data-id="2"] button')
            page.click("#historyLabel")
            assert page.locator("#editor").evaluate("el=>el.scrollWidth<=el.clientWidth")
            page.click("#cancel")
        assert not errors, errors
        browser.close()
        print("PASS: baselines, trail, dates, filters, edits, evidence, actions, filtered print brief, v1/v2/v3 JSON, escaping and layout")


if __name__ == "__main__":
    main()
