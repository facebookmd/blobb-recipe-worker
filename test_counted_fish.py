"""Fish and canned fish by the count (29 Nov 2026).

A can of a drained food is its drained solids, not the can's whole contents
with the liquid: "2 can light tuna in water" had counted Foundation's
"total can contents" (142 g) of a row that is the drained tuna (107 g a can).
SR's own "can" on a drained row is the standard can; one with its size named
("can (12.5 oz), drained") is a bigger can and comes after it.

A fish counted by the fillet ("4 salmon fillet" parses as 4 fillet of salmon)
looks up the "<fish> fillet" alias first: no USDA row has a serving fillet
(SR's "0.5 fillet" is 198 g), so "salmon fillet" names a branded plain
Atlantic salmon served "1 fillet, raw" (170 g).

Run: .venv/bin/python -m pytest -q
"""

import pytest

import recipe_matcher as matcher


def _p(label, grams, idx=0):
    return {"label": label, "gram_weight": grams, "portion_idx": idx,
            "portion_id": f"x-{idx}"}


FOUNDATION_LIGHT_TUNA = {
    "display_name": "Light tuna, canned in water, drained", "source": "usda",
    "portions": [_p("1 drained solids", 107.0, 1), _p("1 RACC", 85.0, 2),
                 _p("1 total can contents", 142.0, 3)],
}
SR_LIGHT_TUNA_IN_OIL = {
    "display_name": "Light tuna, canned in oil, drained", "source": "usda",
    "portions": [_p("1 cup, solid or chunks", 146.0, 1), _p("1 oz", 28.35, 2),
                 _p("1 can (12.5 oz), drained", 321.0, 3), _p("1 can", 171.0, 4)],
}
CANNED_CORN = {
    "display_name": "Corn, sweet, yellow, canned, whole kernel", "source": "usda",
    "portions": [_p("1 can", 432.0, 1), _p("1 cup", 164.0, 2)],
}


@pytest.mark.parametrize("food,expected", [
    (FOUNDATION_LIGHT_TUNA, ("1 drained solids", 107.0)),
    (SR_LIGHT_TUNA_IN_OIL, ("1 can", 171.0)),
])
def test_a_can_of_a_drained_food_is_its_drained_solids(food, expected):
    p = matcher.pick_best_portion(food, "can", None, 2.0, "light tuna in water")
    assert (p["label"], p["gram_weight"]) == expected


def test_a_food_not_drained_keeps_its_can():
    p = matcher.pick_best_portion(CANNED_CORN, "can", None, 1.0, "canned corn")
    assert p["label"] == "1 can"


SALMON = {"display_name": "ATLANTIC SALMON", "source": "branded",
          "portions": [_p("1 fillet, raw", 170.0, 1)]}


@pytest.fixture
def salmon_alias(monkeypatch):
    aliases = {matcher.tref.template_key("salmon fillet"): {
        "alias": "salmon fillet", "unit": None, "portion": None,
        "food": {"fdc_id": 2114596, "source_set": "branded"}}}
    fetched = []
    monkeypatch.setattr(matcher, "_food_aliases", lambda: aliases)
    monkeypatch.setattr(matcher, "_fetch_food_by_fdc_id",
                        lambda fdc: fetched.append(fdc) or SALMON)
    return fetched


def test_a_fish_by_the_fillet_is_its_fillet_alias(salmon_alias):
    food, portion = matcher._alias_match("salmon", "", "fillet")
    assert food is SALMON and portion is None
    assert salmon_alias == ["B_2114596"]
    assert matcher.pick_best_portion(food, "fillet", None, 1.0, "salmon")["label"] == "1 fillet, raw"


def test_the_fillet_alias_is_not_plain_salmon(salmon_alias):
    assert matcher._alias_match("salmon", "", "oz") is None
