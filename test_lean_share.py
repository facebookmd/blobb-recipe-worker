"""A ground meat's lean share picks USDA's row for it (29 Nov 2026).

"85% lean ground beef" matched "Beef, Australian, imported, grass-fed,
ground, 85% lean / 15% fat, raw" (239 kcal/100 g), not "Ground beef, 85/15,
raw" (215): USDA's standard rows say "85/15" and never "lean", the line's
search found 60 branded "85% LEAN / 15% FAT GROUND BEEF" first, and a row
saying "lean" ranked a tier above. And "85/15 ground beef" took the 80/20
default, whose rule skipped only "85%", "90%", "93%" and "95%". The share
is now read once in any form ("85% lean", "85 lean", "85/15", "85% lean /
15% fat"), searched as USDA says it, and required of the row; the 80/20
default is for a line naming no share.

Run: .venv/bin/python -m pytest -q
"""

import os

import pytest

import recipe_matcher as matcher


def share(text):
    return matcher._lean_share(matcher.normalise(text).split())[0]


@pytest.mark.parametrize("text,expected", [
    ("85% lean ground beef", 85),
    ("85 lean ground beef", 85),
    ("85/15 ground beef", 85),
    ("85% lean / 15% fat ground beef", 85),
    ("ground beef 90/10", 90),
    ("93% lean ground turkey", 93),
    ("Beef, ground, 85% lean meat / 15% fat, raw", 85),
    ("Ground pork, 96% lean, raw", 96),
    ("ground beef", None),
    ("lean ground beef", None),
    # Not a ground meat: milk's 2% is not a lean share.
    ("2% milk", None),
    ("85% dark chocolate", None),
])
def test_share_in_any_form(text, expected):
    assert share(text) == expected


def test_a_row_has_the_share_or_lacks_it():
    query = matcher.food_name_search.Query.parse("85 lean ground beef")
    standard = {"display_name": "Ground beef, 85/15, raw",
                "raw_description": "Beef, ground, 85% lean meat / 15% fat, raw"}
    leaner = {"display_name": "Ground beef, 90/10, raw",
              "raw_description": "Beef, ground, 90% lean meat / 10% fat, raw"}
    plain = {"display_name": "Beef, ground, raw"}
    assert matcher._food_words_lacked(query, standard) == []
    assert matcher._food_words_lacked(query, leaner) == ["85 lean"]
    assert matcher._food_words_lacked(query, plain) == ["85 lean"]


@pytest.mark.parametrize("line", ["85/15 ground beef", "90/10 ground beef",
                                  "93% lean ground beef", "80/20 beef mince"])
def test_the_80_20_default_skips_a_share(line):
    assert matcher.apply_boosts(line, matcher.BUILTIN_BOOSTS)[2] != "174036"


def test_plain_ground_beef_keeps_the_80_20_default():
    assert matcher.apply_boosts("ground beef", matcher.BUILTIN_BOOSTS)[2] == "174036"


LIVE = pytest.mark.skipif(not os.environ.get("SUPABASE_ANON_KEY"),
                          reason="needs SUPABASE_ANON_KEY (live Supabase)")


@LIVE
@pytest.mark.parametrize("line,expected", [
    ("85% lean ground beef", "Ground beef, 85/15, raw"),
    ("85 lean ground beef", "Ground beef, 85/15, raw"),
    ("85/15 ground beef", "Ground beef, 85/15, raw"),
    ("85% lean / 15% fat ground beef", "Ground beef, 85/15, raw"),
    ("90/10 ground beef", "Ground beef, 90/10, raw"),
    ("93% lean ground turkey", "Ground turkey, 93/7, raw"),
    ("96% lean ground pork", "Ground pork, 96% lean, raw"),
    ("ground beef", "Ground beef, 80/20, raw"),
])
def test_live_share_matches(line, expected):
    food = matcher.match_ingredient(line, matcher.BUILTIN_BOOSTS)[0]
    assert food["display_name"] == expected
