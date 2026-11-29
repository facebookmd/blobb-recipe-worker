"""A plain pasta shape is USDA's plain pasta (29 Nov 2026).

"dry spaghetti" matched "Spaghetti, spinach, dry", and "cooked linguine"
and "cooked fettuccine" branded dry products measured in ounces, because
only some shapes had aliases. A plain shape now goes to its family's
aliased shape: cooked when the line says so, dry otherwise, by the cup of
its family (linguine the spaghetti cup, ziti and rigatoni the penne cup).
And a line's alias survives the search's retries without a state word:
"uncooked spaghetti" had lost "Pasta, dry, enriched" that way. Spinach,
whole wheat, fresh, egg and gluten-free pasta, sauces and salads keep
their own words; lasagna is counted in sheets and stays out.

Run: .venv/bin/python -m pytest -q
"""

import os

import pytest

import recipe_matcher as matcher


@pytest.mark.parametrize("line,expected", [
    ("dry spaghetti", "uncooked spaghetti"),
    ("spaghetti", "uncooked spaghetti"),
    ("cooked spaghetti", "cooked spaghetti"),
    ("cooked linguine", "cooked spaghetti"),
    ("uncooked fettuccine", "uncooked spaghetti"),
    ("cooked angel hair pasta", "cooked spaghetti"),
    ("cooked ziti", "cooked penne"),
    ("dry rigatoni", "uncooked penne"),
    ("cooked elbow macaroni", "cooked elbow macaroni"),
    ("uncooked macaroni", "uncooked elbow macaroni"),
    ("cooked farfalle", "cooked bow tie pasta"),
    ("cooked shells", "cooked pasta shells"),
    # Other foods keep their words.
    ("spinach spaghetti", "spinach spaghetti"),
    ("whole wheat spaghetti", "whole wheat spaghetti"),
    ("fresh fettuccine", "fresh fettuccine"),
    ("spaghetti sauce", "spaghetti sauce"),
    ("macaroni salad", "macaroni salad"),
    ("cooked egg noodles", "cooked egg noodles"),
    ("lasagna noodles", "lasagna noodles"),
])
def test_a_plain_shape_is_its_family(line, expected):
    assert matcher._plain_pasta_shape(line, False) == expected


def test_a_cooked_line_by_the_flag():
    assert matcher._plain_pasta_shape("linguine", True) == "cooked spaghetti"


LIVE = pytest.mark.skipif(not os.environ.get("SUPABASE_ANON_KEY"),
                          reason="needs SUPABASE_ANON_KEY (live Supabase)")


@LIVE
@pytest.mark.parametrize("line,unit,expected,portion", [
    ("dry spaghetti", "oz", "Pasta, dry, enriched", None),
    ("uncooked spaghetti", "oz", "Pasta, dry, enriched", None),
    ("uncooked elbow macaroni", "cup", "Pasta, dry, enriched", "1 cup elbows"),
    ("cooked linguine", "cup", "Pasta, cooked, enriched, unsalted", "1 cup spaghetti not packed"),
    ("cooked fettuccine", "cup", "Pasta, cooked, enriched, unsalted", "1 cup spaghetti not packed"),
    ("cooked ziti", "cup", "Pasta, cooked, enriched, unsalted", "1 cup penne"),
    ("spinach spaghetti", "oz", "Spaghetti, spinach, dry", None),
])
def test_live_pasta_matches(line, unit, expected, portion):
    matcher._MATCH_CACHE.clear()
    food = matcher.match_ingredient(line, matcher.BUILTIN_BOOSTS, 0.45, "Italian", unit)[0]
    assert food["display_name"] == expected
    if portion:
        family = matcher._plain_pasta_shape(line, False)
        assert matcher.pick_best_portion(food, unit, None, 1.0, family)["label"] == portion
