"""Opt-in real-browser smoke tests for the public site."""
import pytest
from playwright.sync_api import expect


@pytest.mark.django_db(transaction=True)
def test_home_page_renders_in_browser(page, live_server):
    response = page.goto(live_server.url)
    assert response is not None and response.status == 200
    expect(page.locator("body")).to_be_visible()
    expect(page.locator("h1").first).to_be_visible()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("viewport", [{"width": 360, "height": 800}, {"width": 390, "height": 844}])
def test_home_page_has_no_horizontal_overflow(page, live_server, viewport):
    page.set_viewport_size(viewport)
    page.goto(live_server.url)
    dimensions = page.evaluate(
        "() => ({width: document.documentElement.clientWidth, scroll: document.documentElement.scrollWidth})"
    )
    assert dimensions["scroll"] <= dimensions["width"], dimensions


@pytest.mark.django_db(transaction=True)
def test_primary_navigation_links_are_usable(page, live_server):
    page.goto(live_server.url)
    links = page.locator("header a:visible")
    assert links.count() > 0
    for index in range(links.count()):
        link = links.nth(index)
        expect(link).to_be_enabled()
        assert link.get_attribute("href") is not None
