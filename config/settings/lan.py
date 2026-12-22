"""Guarded settings for physical-device validation over a private LAN.

This profile is for a temporary Android validation session only. It builds on
the isolated browser/performance settings and refuses to start without one
explicit RFC1918 IPv4 address, a local disposable PostgreSQL database and no
Telegram credentials.
"""
import ipaddress
import os

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

from .e2e import *  # noqa: F401,F403

_LAN_NETWORKS = (
    ipaddress.IPv4Network("10.0.0.0/8"),
    ipaddress.IPv4Network("172.16.0.0/12"),
    ipaddress.IPv4Network("192.168.0.0/16"),
)
_LOCAL_DATABASE_HOSTS = {"", "localhost", "127.0.0.1", "::1"}

_lan_host = os.environ.get("DJANGO_LAN_HOST", "").strip()
if not _lan_host:
    raise ImproperlyConfigured(
        "LAN validation requires one explicit DJANGO_LAN_HOST private IPv4 address."
    )

try:
    _address = ipaddress.ip_address(_lan_host)
except ValueError as error:
    raise ImproperlyConfigured(
        "DJANGO_LAN_HOST must be one RFC1918 IPv4 address "
        "(10.0.0.0/8, 172.16.0.0/12 or 192.168.0.0/16)."
    ) from error

if not isinstance(_address, ipaddress.IPv4Address) or not any(
    _address in network for network in _LAN_NETWORKS
):
    raise ImproperlyConfigured(
        "DJANGO_LAN_HOST must be one RFC1918 IPv4 address "
        "(10.0.0.0/8, 172.16.0.0/12 or 192.168.0.0/16)."
    )

ALLOWED_HOSTS = [*ALLOWED_HOSTS, _lan_host]

_database = DATABASES["default"]
if _database.get("HOST", "") not in _LOCAL_DATABASE_HOSTS:
    raise ImproperlyConfigured(
        "LAN validation only accepts a local PostgreSQL database "
        "(localhost, 127.0.0.1, ::1 or a local socket)."
    )

# The E2E settings require a PostgreSQL database name ending in "_e2e" and
# provide .e2e-media/ with blank Telegram credentials. Reassert DEBUG here so
# runserver can serve local static and media files for this temporary profile.
DEBUG = True

# Never use the developer's real .env secret for an HTTP server reachable from
# the LAN. A fresh throwaway key is generated for every server process.
SECRET_KEY = get_random_secret_key()
