"""Optional real-browser coverage for customer, gallery, header and staff flows."""
import re

from playwright.sync_api import expect


GALLERY_PRODUCT_PATH = "/products/browser-e2e-gallery/"
STOCK_PRODUCT_NAME = "Browser E2E Stock Product"
STAFF_USERNAME = "browser-staff"
STAFF_PASSWORD = "browser-e2e-only-password"
HIDDEN_HEADER_CLASS = re.compile(r"(?:^|\s)-translate-y-full(?:\s|$)")
ZOOMED_CLASS = re.compile(r"(?:^|\s)is-zoomed(?:\s|$)")


def _site_url(base_url, path):
    return f"{base_url.rstrip('/')}{path}"


def _login_as_browser_staff(page, base_url):
    page.goto(_site_url(base_url, "/admin/login/?next=/staff/stock/"))
    page.locator("#id_username").fill(STAFF_USERNAME)
    page.locator("#id_password").fill(STAFF_PASSWORD)
    page.locator("form input[type='submit'], form button[type='submit']").first.click()
    expect(page).to_have_url(re.compile(r"/staff/stock/$"))


def _stock_product_row(page):
    return page.locator("#stock-list > li").filter(has_text=STOCK_PRODUCT_NAME)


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


def test_product_gallery_supports_thumbnail_navigation_zoom_and_escape(page, base_url):
    page.goto(_site_url(base_url, GALLERY_PRODUCT_PATH))

    main_image = page.locator("[data-gallery-main-image]")
    main_link = page.locator("[data-gallery-open]")
    thumbnails = page.locator("[data-gallery-thumbnail]")
    expect(thumbnails).to_have_count(2)

    first_url = page.locator("[data-gallery-source]").nth(0).evaluate("(link) => link.href")
    second_url = page.locator("[data-gallery-source]").nth(1).evaluate("(link) => link.href")

    thumbnails.nth(1).click()
    expect(main_image).to_have_attribute("src", second_url)
    expect(thumbnails.nth(1)).to_have_attribute("aria-pressed", "true")
    expect(thumbnails.nth(0)).to_have_attribute("aria-pressed", "false")

    main_link.click()
    dialog = page.locator("[data-gallery-dialog]")
    viewer_image = page.locator("[data-gallery-viewer-image]")
    expect(dialog).to_be_visible()
    expect(viewer_image).to_have_attribute("src", second_url)

    dialog.locator("[data-gallery-prev]").click()
    expect(viewer_image).to_have_attribute("src", first_url)
    page.keyboard.press("ArrowRight")
    expect(viewer_image).to_have_attribute("src", second_url)

    dialog.locator("[data-gallery-zoom-in]").click()
    expect(viewer_image).to_have_class(ZOOMED_CLASS)
    dialog.locator("[data-gallery-zoom-reset]").click()
    expect(viewer_image).not_to_have_class(ZOOMED_CLASS)

    page.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()
    expect(main_link).to_be_focused()


def test_product_consultation_submission_keeps_product_context(page, base_url):
    page.goto(_site_url(base_url, GALLERY_PRODUCT_PATH))
    page.get_by_role("link", name=re.compile("سؤال درباره این محصول")).click()

    expect(page).to_have_url(re.compile(r"/consultation/\?kind=question&product=\d+$"))
    expect(page.locator("main")).to_contain_text("Browser E2E Gallery Product")
    page.locator("#id_name").fill("مشتری آزمایشی مرورگر")
    page.locator("#id_phone").fill("09000000055")
    page.locator("#id_message").fill("پرسش آزمایشی برای بررسی مسیر ثبت درخواست.")
    page.get_by_role("button", name="ثبت درخواست مشاوره").click()

    expect(page).to_have_url(re.compile(r"/consultation/thank-you/\?product=\d+$"))
    expect(page.locator("main h1")).to_have_text("درخواست شما دریافت شد")
    expect(page.locator("main")).to_contain_text("Browser E2E Gallery Product")


def test_header_hides_on_down_scroll_and_returns_on_up_scroll_or_focus(page, base_url):
    page.set_viewport_size({"width": 390, "height": 700})
    page.goto(_site_url(base_url, "/products/"))
    page.wait_for_function(
        "() => document.documentElement.scrollHeight > window.innerHeight + 250"
    )

    header = page.locator("#site-header")
    page.evaluate("window.scrollTo(0, 500)")
    expect(header).to_have_class(HIDDEN_HEADER_CLASS)

    page.evaluate("window.scrollTo(0, 400)")
    expect(header).not_to_have_class(HIDDEN_HEADER_CLASS)

    page.evaluate("window.scrollTo(0, 500)")
    expect(header).to_have_class(HIDDEN_HEADER_CLASS)
    page.locator('#site-header a[href="/products/"]').focus()
    expect(header).not_to_have_class(HIDDEN_HEADER_CLASS)


def test_staff_stock_toggle_uses_fetch_when_javascript_is_enabled(page, base_url):
    _login_as_browser_staff(page, base_url)
    row = _stock_product_row(page)
    expect(row.locator('[data-badge="available"]')).to_be_visible()

    original_url = page.url
    row.locator("button[type='submit']").click()
    expect(row.locator('[data-badge="unavailable"]')).to_be_visible()
    expect(page).to_have_url(original_url)

    row.locator("button[type='submit']").click()
    expect(row.locator('[data-badge="available"]')).to_be_visible()
    expect(page).to_have_url(original_url)


def test_staff_stock_form_falls_back_to_normal_post_without_javascript(browser, base_url):
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        _login_as_browser_staff(page, base_url)
        row = _stock_product_row(page)
        product_id = row.get_attribute("data-product")
        assert product_id is not None

        row.locator("button[type='submit']").click()
        expect(page).to_have_url(re.compile(fr"/staff/stock/#product-{product_id}$"))
        row = page.locator(f"#product-{product_id}")
        expect(row.locator('[data-badge="unavailable"]')).to_be_visible()

        row.locator("button[type='submit']").click()
        expect(page).to_have_url(re.compile(fr"/staff/stock/#product-{product_id}$"))
        expect(row.locator('[data-badge="available"]')).to_be_visible()
    finally:
        context.close()
