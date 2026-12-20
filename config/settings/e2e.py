"""Disposable settings for real-browser tests.

This profile deliberately refuses to use the normal development database.
"""
import os

from django.core.exceptions import ImproperlyConfigured

from .dev import *  # noqa: F401,F403
from .dev import env

_database_url = os.environ.get("DATABASE_URL", "").strip()
if not _database_url:
    raise ImproperlyConfigured(
        "Browser E2E requires an explicit DATABASE_URL for a dedicated *_e2e database."
    )

DATABASES = {"default": env.db("DATABASE_URL")}
_database = DATABASES["default"]
if _database["ENGINE"] != "django.db.backends.postgresql" or not str(_database["NAME"]).endswith("_e2e"):
    raise ImproperlyConfigured(
        "Browser E2E only accepts PostgreSQL databases whose name ends with '_e2e'."
    )

MEDIA_ROOT = BASE_DIR / ".e2e-media"
TELEGRAM_BOT_TOKEN = ""
TELEGRAM_CHAT_ID = ""
BROWSER_E2E = True
