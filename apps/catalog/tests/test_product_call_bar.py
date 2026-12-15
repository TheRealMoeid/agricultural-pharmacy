"""Static checks for the progressive product-page call bar behaviour."""
import re
from pathlib import Path

from django.contrib.staticfiles import finders

ROOT = Path(__file__).resolve().parents[3]


def script_text():
    return (ROOT / "static" / "js" / "product-call-bar.js").read_text(encoding="utf-8")


def test_the_product_call_bar_script_is_served_by_django():
    assert finders.find("js/product-call-bar.js")


def test_the_script_uses_intersection_observer_with_a_safe_fallback():
    js = script_text()
    assert '"IntersectionObserver" in window' in js
    assert 'document.getElementById("call-bar")' in js
    assert 'document.querySelector("[data-product-call]")' in js
    assert "new IntersectionObserver" in js
    # The unsupported-browser guard must return before the observer is created.
    guard = js.index('!("IntersectionObserver" in window)')
    observer = js.index("new IntersectionObserver")
    assert guard < observer
    assert "intersectionRatio >= 0.5" in js
    assert "getBoundingClientRect()" in js  # initial state avoids a visible duplicate-action flash


def test_the_script_preserves_keyboard_focus_and_is_plain_es5():
    js = script_text()
    assert 'addEventListener("focusin"' in js
    assert 'addEventListener("focusout"' in js
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", js, flags=re.S)
    assert not re.search(r"=>|\blet\b|\bconst\b|`", code)
