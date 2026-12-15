"""Small display helpers for templates. `{% load persian %}`."""
import re

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

_TO_PERSIAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

# Two or more numbers joined by dashes: 0-46-40, 0 - 46 - 40, 2-1.5, ۰-۴۶-۴۰.
# A number may have a decimal part. Only spaces may surround a dash, never a
# line break, so lines that start with a dash stay apart.
_NUMBER = r"[0-9\u06f0-\u06f9]+(?:[./\u066b][0-9\u06f0-\u06f9]+)?"
_NUMBER_RUN_RE = re.compile(rf"{_NUMBER}(?:[ \t\u00a0]*[-\u2013\u2212][ \t\u00a0]*{_NUMBER})+")


@register.filter
def persian_digits(value):
    """12 -> ۱۲. Any other character is left as it is."""
    return str(value).translate(_TO_PERSIAN)


@register.filter
def jalali_date(value):
    """A stored Gregorian date -> "۱۴۰۴/۰۱/۰۱". None in, empty string out."""
    if value is None:
        return ""
    from apps.core.jalali import gregorian_to_jalali

    jy, jm, jd = gregorian_to_jalali(value)
    return persian_digits(f"{jy:04d}/{jm:02d}/{jd:02d}")


@register.filter
def ltr_numbers(value):
    """Keep a run of numbers like the 0-46-40 of a fertilizer in the order it was typed (D52).

    In right-to-left text the browser lays such a run out from right to left,
    so "0-46-40" next to Persian letters shows as "40-46-0". The run is wrapped
    in a left-to-right span, which keeps it as typed. The rest of the text is
    escaped and left alone.
    """
    if value is None:
        return ""
    text = escape(str(value))
    return mark_safe(_NUMBER_RUN_RE.sub(lambda m: f'<span dir="ltr">{m.group(0)}</span>', text))
