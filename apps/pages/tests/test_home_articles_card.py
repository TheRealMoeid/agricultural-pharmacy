"""The home page's articles card (D46): a full-width card under the four-card grid.

It looks like the cards above it and appears only once an article is published
(D11). Nothing here needs a new Tailwind class: it reuses the grid cards' own.
"""
import re

import pytest

from apps.articles.models import Article

pytestmark = pytest.mark.django_db

TITLE = "\u0645\u0642\u0627\u0644\u0627\u062a \u0641\u0635\u0644\u06cc \u06a9\u0627\u0631\u0634\u0646\u0627\u0633\u0627\u0646"  # مقالات فصلی کارشناسان
LIST = "/articles/"


def main_of(client):
    html = client.get("/").content.decode()
    return re.search(r"<main[^>]*>(.*?)</main>", html, re.S).group(1)


def publish():
    return Article.objects.create(title="live", season="spring", body="x", is_published=True)


def test_there_is_no_articles_card_until_something_is_published(client):
    Article.objects.create(title="draft", season="spring", body="x")
    assert f'href="{LIST}"' not in main_of(client)


def test_the_card_is_a_full_width_card_after_the_four_card_grid(client):
    publish()
    main = main_of(client)
    grid = re.search(r"<section.*?</section>", main, re.S)
    assert grid.group(0).count("<a ") == 4  # the grid is unchanged
    after = main[grid.end():]
    card = re.search(rf'<a href="{LIST}" class="([^"]*)">(.*?)</a>', after, re.S)
    assert card, "the articles card is missing after the grid"
    assert TITLE in card.group(2)
    assert "\u0646\u06a9\u062a\u0647\u200c\u0647\u0627\u06cc \u0641\u0635\u0644\u06cc" in card.group(2)  # نکته‌های فصلی


def test_the_card_looks_like_the_cards_in_the_grid(client):
    publish()
    main = main_of(client)
    grid = re.search(r"<section.*?</section>", main, re.S)
    grid_card = re.search(r'<a href="[^"]*" class="([^"]*)">', grid.group(0)).group(1).split()
    articles_card = re.search(rf'<a href="{LIST}" class="([^"]*)">', main[grid.end():]).group(1).split()
    assert set(grid_card) <= set(articles_card)  # same border, background, padding, hover and focus
    assert "underline" not in articles_card  # no longer a text link
