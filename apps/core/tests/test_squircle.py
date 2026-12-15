"""The shared squircle surface style always has a conventional radius fallback."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_squircle_has_a_border_radius_fallback_and_native_enhancement():
    source = (ROOT / "static" / "css" / "input.css").read_text(encoding="utf-8")
    assert ".squircle {" in source
    assert "border-radius: 0.875rem;" in source
    assert "@supports (corner-shape: squircle)" in source
    assert "corner-shape: squircle;" in source


def test_built_stylesheet_contains_the_squircle_fallback_and_enhancement():
    built = (ROOT / "static" / "css" / "site.css").read_text(encoding="utf-8")
    assert ".squircle" in built
    assert "border-radius:.875rem" in built
    assert "corner-shape:squircle" in built
