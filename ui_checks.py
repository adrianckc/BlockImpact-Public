def check(page, exported):
    assert exported["allowed"] == 112 and exported["enforcement"] is False
    page.get_by_role("button", name="Invoices", exact=False).click()
    assert page.locator(".hits tbody tr").count() == 3
    page.get_by_role("button", name="Clear filter", exact=False).click()
    page.get_by_label("Advance days").fill("3")
    page.get_by_role("button", name="Recalculate impact").click()
    page.locator(".topline").get_by_text("Indicator expired").wait_for()
    assert page.locator(".metrics b").first.inner_text() == "112"
    page.get_by_label("Indicator type").select_option("domain")
    page.get_by_label("Indicator", exact=True).fill("invoice.vendor.example")
    page.get_by_label("Advance days").fill("0")
    page.get_by_role("button", name="Recalculate impact").click()
    page.locator(".topline").get_by_text("Review active exceptions").wait_for()
    assert page.locator(".metrics b").first.inner_text() == "57"
    page.get_by_role("button", name="Endpoints", exact=True).click()
    assert page.locator(".dependencies button").count() == 2
    page.get_by_label("Scenario", exact=True).select_option(label="04 Incomplete scope")
    page.get_by_text("No matching allowed activity.", exact=False).wait_for()
    assert page.locator(".hits tbody tr").count() == 0
