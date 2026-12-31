"""Optional Chromium smoke test. Run server.py --port 8765 in another terminal."""
import json,csv,io,os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None,headless=True)
    page=browser.new_page(viewport={"width":1400,"height":900},accept_downloads=True)
    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(os.getenv("STUDIO_BASE_URL","http://127.0.0.1:8765"))
    page.get_by_role("button",name="Load synthetic sample").click()
    page.wait_for_function("document.querySelector('#transcript').value.includes('Amina:')")
    page.get_by_role("button",name="Analyze transcript").click()
    page.wait_for_selector("#results:not([hidden])")
    assert "Actions (5)" in page.locator("#tab-actions").inner_text()
    assert page.locator("#summaryPanel").is_visible()
    page.get_by_role("button",name="Detailed",exact=True).click()
    assert page.locator("#summaryBlocks").inner_text()
    page.get_by_role("button",name="Quick takeaways",exact=True).click()
    with page.expect_download() as di:page.get_by_role("button",name="Download draft .txt").click()
    assert "UNREVIEWED DRAFT" in Path(di.value.path()).read_text(encoding="utf-8")
    page.get_by_role("button",name="Executive",exact=True).click()
    page.get_by_role("tab",name="Actions (5)").click()
    first=page.locator(".finding").first
    assert first.get_by_role("textbox",name="Owner for L004").input_value()=="Amina"
    first.get_by_role("button",name="L004 · Amina").click()
    assert "highlight" in page.locator("#src-L004").get_attribute("class")
    first.get_by_role("button",name="Approve").click()
    first.get_by_role("textbox",name="Owner for L004").fill("Reviewer corrected")
    assert page.get_by_role("button",name="CSV actions").is_disabled()
    first.get_by_role("button",name="Approve").click()
    page.locator(".finding").nth(1).get_by_role("button",name="Reject").click()
    with page.expect_download() as di:page.get_by_role("button",name="CSV actions").click()
    rows=list(csv.DictReader(io.StringIO(Path(di.value.path()).read_text())))
    assert len(rows)==1 and rows[0]["owner_human_edited"]=="true" and rows[0]["owner"]=="Reviewer corrected"
    with page.expect_download() as di:page.get_by_role("button",name="JSON",exact=True).click()
    assert len(json.loads(Path(di.value.path()).read_text())["actions"])==1
    page.locator("#transcript").fill("Amina: <img src=x onerror=window.injected=1> I will send notes by Friday.")
    assert page.locator("#results").is_hidden()
    page.get_by_role("button",name="Analyze transcript").click()
    page.wait_for_selector("#results:not([hidden])")
    assert page.evaluate("window.injected===undefined")
    assert not errors,errors
    browser.close()
print("Chromium smoke passed")
