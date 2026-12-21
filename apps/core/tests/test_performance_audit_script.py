"""Tests for scripts/performance_audit.py. No browser or database needed."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def audit():
    spec = importlib.util.spec_from_file_location(
        "performance_audit_under_test", ROOT / "scripts" / "performance_audit.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def shifts(*pairs):
    return [
        {"startTime": start, "value": value, "sources": []}
        for start, value in pairs
    ]


# --- CLS session windows ---


def test_no_layout_shifts_has_zero_cls(audit):
    assert audit._session_window_cls([]) == 0.0


def test_single_layout_shift_is_its_own_session(audit):
    assert audit._session_window_cls(shifts((100.0, 0.12))) == 0.12


def test_shifts_less_than_one_second_apart_sum_in_one_session(audit):
    entries = shifts((100.0, 0.05), (1099.0, 0.07), (2098.0, 0.03))
    assert audit._session_window_cls(entries) == pytest.approx(0.15)


def test_gap_of_exactly_one_second_starts_a_new_session(audit):
    entries = shifts((100.0, 0.05), (1100.0, 0.07))
    assert audit._session_window_cls(entries) == pytest.approx(0.07)


def test_shift_just_under_five_seconds_joins_the_same_session(audit):
    entries = shifts(
        (100.0, 0.01),
        (1000.0, 0.01),
        (1900.0, 0.01),
        (2800.0, 0.01),
        (3700.0, 0.01),
        (4600.0, 0.01),
        (4999.0, 0.07),
    )
    assert audit._session_window_cls(entries) == pytest.approx(0.13)


def test_window_of_exactly_five_seconds_starts_a_new_session(audit):
    entries = shifts(
        (100.0, 0.01),
        (1000.0, 0.01),
        (1900.0, 0.01),
        (2800.0, 0.01),
        (3700.0, 0.01),
        (4600.0, 0.01),
        (5100.0, 0.07),
    )
    assert audit._session_window_cls(entries) == pytest.approx(0.07)


def test_maximum_session_is_chosen_across_separate_sessions(audit):
    entries = shifts((100.0, 0.02), (400.0, 0.03), (2000.0, 0.05), (2400.0, 0.04))
    assert audit._session_window_cls(entries) == pytest.approx(0.09)


def test_unsorted_entries_are_ordered_by_start_time(audit):
    entries = shifts((2000.0, 0.09), (100.0, 0.02), (400.0, 0.03))
    assert audit._session_window_cls(entries) == pytest.approx(0.09)


# --- CLS source capture ---


def test_top_cls_sources_keeps_five_largest_shifts_with_start_times(audit):
    entries = [
        {
            "startTime": float(index * 10),
            "value": index / 100,
            "sources": [{"nodeTag": "DIV"}],
        }
        for index in range(1, 8)
    ]
    top = audit._top_cls_sources(entries)
    assert [item["value"] for item in top] == pytest.approx(
        [0.07, 0.06, 0.05, 0.04, 0.03]
    )
    assert top[0]["startTime"] == 70.0
    assert top[0]["sources"] == [{"nodeTag": "DIV"}]


# --- execution environment ---


def test_execution_environment_reports_local_environment(audit, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(audit.platform, "system", lambda: "Windows")
    assert audit._execution_environment() == "Local environment (Windows)"


def test_execution_environment_reports_github_actions_runner(audit, monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("RUNNER_OS", "Linux")
    assert audit._execution_environment() == "GitHub Actions runner (Linux)"
