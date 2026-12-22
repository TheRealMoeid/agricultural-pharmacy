"""Safety tests for the guarded local-network validation settings profile."""

import importlib
import sys

import pytest
from django.core.exceptions import ImproperlyConfigured

VALID_LAN_HOST = "192.168.1.50"
VALID_DATABASE_URL = "postgres://pharmacy:pharmacy@127.0.0.1:5432/pharmacy_e2e"


def _load_lan_settings(
    monkeypatch,
    *,
    lan_host=VALID_LAN_HOST,
    database_url=VALID_DATABASE_URL,
    extra_environment=None,
):
    for name in (
        "DJANGO_LAN_HOST",
        "DATABASE_URL",
        "DJANGO_TELEGRAM_BOT_TOKEN",
        "DJANGO_TELEGRAM_CHAT_ID",
        "DJANGO_SECRET_KEY",
    ):
        monkeypatch.delenv(name, raising=False)

    if lan_host is not None:
        monkeypatch.setenv("DJANGO_LAN_HOST", lan_host)
    if database_url is not None:
        monkeypatch.setenv("DATABASE_URL", database_url)
    for name, value in (extra_environment or {}).items():
        monkeypatch.setenv(name, value)

    sys.modules.pop("config.settings.lan", None)
    sys.modules.pop("config.settings.e2e", None)
    try:
        return importlib.import_module("config.settings.lan")
    finally:
        sys.modules.pop("config.settings.lan", None)
        sys.modules.pop("config.settings.e2e", None)


@pytest.mark.parametrize(
    "host",
    [
        "10.0.0.1",
        "10.255.255.254",
        "172.16.0.1",
        "172.31.255.254",
        "192.168.0.1",
        "192.168.255.254",
    ],
)
def test_lan_profile_accepts_one_rfc1918_host(monkeypatch, host):
    loaded = _load_lan_settings(monkeypatch, lan_host=host)

    assert loaded.ALLOWED_HOSTS == [host]
    assert "*" not in loaded.ALLOWED_HOSTS
    assert "localhost" not in loaded.ALLOWED_HOSTS
    assert "127.0.0.1" not in loaded.ALLOWED_HOSTS
    assert "[::1]" not in loaded.ALLOWED_HOSTS


@pytest.mark.parametrize(
    "host",
    [
        "0.0.0.0",
        "127.0.0.1",
        "169.254.1.1",
        "224.0.0.1",
        "240.0.0.1",
        "192.0.2.1",
        "198.51.100.1",
        "8.8.8.8",
        "172.15.255.255",
        "172.32.0.1",
        "192.169.0.1",
        "192.168.1.1/24",
        "192.168.1.1:8000",
        "localhost",
        "example.local",
        "*",
        "",
        " ",
        "::1",
        "fe80::1",
        "2001:db8::1",
        "[::1]",
        "::ffff:192.168.1.1",
    ],
)
def test_lan_profile_rejects_everything_except_one_rfc1918_host(monkeypatch, host):
    with pytest.raises(ImproperlyConfigured, match="DJANGO_LAN_HOST"):
        _load_lan_settings(monkeypatch, lan_host=host)


def test_lan_profile_requires_an_explicit_host(monkeypatch):
    with pytest.raises(ImproperlyConfigured, match="requires one explicit DJANGO_LAN_HOST"):
        _load_lan_settings(monkeypatch, lan_host=None)


def test_lan_profile_generates_a_fresh_throwaway_secret_key(monkeypatch):
    configured_secret = "a-real-secret-that-must-not-reach-the-lan-server"
    first = _load_lan_settings(
        monkeypatch,
        extra_environment={"DJANGO_SECRET_KEY": configured_secret},
    )
    second = _load_lan_settings(
        monkeypatch,
        extra_environment={"DJANGO_SECRET_KEY": configured_secret},
    )

    assert first.SECRET_KEY != configured_secret
    assert first.SECRET_KEY != "dev-only-insecure-key-do-not-use-in-production"
    assert second.SECRET_KEY != configured_secret
    assert first.SECRET_KEY != second.SECRET_KEY


@pytest.mark.parametrize(
    ("database_url", "message"),
    [
        (None, "requires an explicit DATABASE_URL"),
        ("postgres://pharmacy:pharmacy@127.0.0.1:5432/pharmacy", "ends with '_e2e'"),
        ("sqlite:///pharmacy_e2e.sqlite3", "only accepts PostgreSQL databases"),
        (
            "postgres://pharmacy:pharmacy@10.0.0.10:5432/pharmacy_e2e",
            "only accepts a local PostgreSQL database",
        ),
    ],
)
def test_lan_profile_restricts_the_database(monkeypatch, database_url, message):
    with pytest.raises(ImproperlyConfigured, match=message):
        _load_lan_settings(monkeypatch, database_url=database_url)


@pytest.mark.parametrize("database_host", ["localhost", "127.0.0.1", "[::1]"])
def test_lan_profile_accepts_local_postgresql_hosts(monkeypatch, database_host):
    loaded = _load_lan_settings(
        monkeypatch,
        database_url=(
            f"postgres://pharmacy:pharmacy@{database_host}:5432/pharmacy_e2e"
        ),
    )

    assert loaded.DATABASES["default"]["NAME"] == "pharmacy_e2e"


def test_lan_profile_preserves_inherited_e2e_safeguards(monkeypatch):
    loaded = _load_lan_settings(
        monkeypatch,
        extra_environment={
            "DJANGO_TELEGRAM_BOT_TOKEN": "must-not-be-used",
            "DJANGO_TELEGRAM_CHAT_ID": "must-not-be-used",
        },
    )

    assert loaded.DEBUG is True
    assert loaded.BROWSER_E2E is True
    assert loaded.MEDIA_ROOT == loaded.BASE_DIR / ".e2e-media"
    assert loaded.TELEGRAM_BOT_TOKEN == ""
    assert loaded.TELEGRAM_CHAT_ID == ""
    assert loaded.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"
    assert loaded.DATABASES["default"]["NAME"] == "pharmacy_e2e"


def test_lan_profile_does_not_modify_the_normal_development_hosts(monkeypatch, settings):
    before = list(settings.ALLOWED_HOSTS)

    _load_lan_settings(monkeypatch)

    assert settings.ALLOWED_HOSTS == before
    assert VALID_LAN_HOST not in settings.ALLOWED_HOSTS
