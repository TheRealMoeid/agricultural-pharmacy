"""Telling the store that a new request has arrived (D3, D42).

The request is stored first and is the source of truth: the staff inbox always
has it, whether or not a Telegram message goes out. This module formats the
Persian message and reports the result so the caller can store it on the request.
"""
import json
import logging
from http.client import HTTPException
from typing import NamedTuple
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings

from apps.core.jalali import format_jalali_datetime
from apps.core.phone import format_display

from .models import ConsultationRequest

logger = logging.getLogger(__name__)

NotificationStatus = ConsultationRequest.NotificationStatus
TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"
TIMEOUT = 5
DETAIL_MAX_LENGTH = 200

TITLE = "🔔 درخواست تازه از سایت"
NOT_CONFIGURED = "تلگرام تنظیم نشده است؛ اطلاع‌رسانی خاموش است"
UNREACHABLE = "به تلگرام دسترسی نبود"
UNREADABLE = "پاسخ تلگرام خوانا نبود"
REJECTED = "تلگرام پیام را نپذیرفت"
CRASHED = "خطا در اطلاع‌رسانی"


class NotificationOutcome(NamedTuple):
    """What to store on the request: one of the three notification states, plus a reason."""

    status: str
    detail: str = ""


class NotificationError(Exception):
    """Why a message did not go out. Short, in Persian, and never the token."""


def is_configured() -> bool:
    return bool(settings.TELEGRAM_BOT_TOKEN.strip()) and bool(settings.TELEGRAM_CHAT_ID.strip())


def format_message(consultation) -> str:
    """Format the request, including the product selected on its product page."""
    lines = [
        TITLE,
        "",
        f"نوع: {consultation.get_kind_display()}",
        f"نام: {consultation.name}",
        f"تلفن: {format_display(consultation.phone)}",
    ]
    if consultation.product_id:
        lines.append(f"محصول: {consultation.product.trade_name} (شناسه: {consultation.product_id})")
    if consultation.crop_id:
        lines.append(f"گیاه: {consultation.crop.name}")
    if consultation.village_or_address:
        lines.append(f"روستا یا نشانی: {consultation.village_or_address}")
    if consultation.message:
        lines += ["متن پیام:", consultation.message]
    lines.append(f"زمان: {format_jalali_datetime(consultation.created_at)}")
    return "\n".join(lines)


def post_to_telegram(text: str) -> None:
    """Send one HTTPS POST to the Bot API; only this function opens a connection."""
    request = Request(
        TELEGRAM_API.format(token=settings.TELEGRAM_BOT_TOKEN),
        data=urlencode({"chat_id": settings.TELEGRAM_CHAT_ID, "text": text}).encode(),
        method="POST",
    )
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            status = response.getcode()
            body = response.read()
    except HTTPError as exc:
        raise NotificationError(f"تلگرام پاسخ {exc.code} داد") from None
    except (OSError, HTTPException):
        raise NotificationError(UNREACHABLE) from None

    if status != 200:
        raise NotificationError(f"تلگرام پاسخ {status} داد")
    try:
        answer = json.loads(body or b"{}")
    except ValueError:
        raise NotificationError(UNREADABLE) from None
    if not isinstance(answer, dict) or not answer.get("ok"):
        description = answer.get("description", "").strip() if isinstance(answer, dict) else ""
        raise NotificationError(_clip(f"{REJECTED}: {description}" if description else REJECTED))


def send_consultation_notification(consultation) -> NotificationOutcome:
    """Try to tell the store about a request and report what happened."""
    if not is_configured():
        logger.warning(
            "Telegram is not configured (token or chat id empty); request %s was stored without a notification",
            consultation.pk,
        )
        return NotificationOutcome(NotificationStatus.NOT_ATTEMPTED, NOT_CONFIGURED)

    try:
        post_to_telegram(format_message(consultation))
    except NotificationError as exc:
        logger.warning("The Telegram notification for request %s failed: %s", consultation.pk, exc)
        return NotificationOutcome(NotificationStatus.FAILED, str(exc))

    logger.info("The Telegram notification for request %s was sent", consultation.pk)
    return NotificationOutcome(NotificationStatus.SENT, "")


def _clip(text: str) -> str:
    """Keep Telegram's explanation to a short reason."""
    return text if len(text) <= DETAIL_MAX_LENGTH else text[: DETAIL_MAX_LENGTH - 1] + "…"
