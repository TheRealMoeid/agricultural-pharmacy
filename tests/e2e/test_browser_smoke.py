"""Opt-in real-browser smoke tests for the public site."""
import re

from playwright.sync_api import expect


def test_home_page_renders_in_browser(page, base_url):
    response = page.goto(base_url)
    assert response is not None and response.status == 200
    expect(page.locator("main")).to_be_visible()
    expect(page.locator('main a[href="/products/"]')).to_be_visible()


def test_home_page_has_no_horizontal_overflow(page, base_url):
    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(base_url)
    dimensions = page.evaluate(
        "() => ({width: document.documentElement.clientWidth, scroll: document.documentElement.scrollWidth})"
    )
    assert dimensions["scroll"] <= dimensions["width"], dimensions


def test_primary_navigation_links_are_usable(page, base_url):
    page.goto(base_url)
    page.locator('main a[href="/products/"]').click()
    expect(page).to_have_url(re.compile(r"/products/$"))
    expect(page.locator("main h1")).to_have_text("محصولات")

    page.locator('header a[href="/consultation/"]').click()
    expect(page).to_have_url(re.compile(r"/consultation/$"))
    expect(page.locator("main h1")).to_be_visible()
