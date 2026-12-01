"""A row's own word for one of itself (1 Dec 2026).

"4 Italian sausage" is SR's raw link (101 g), not an 80 g "medium" lent by
another row; "28 slice pepperoni" is SR's sliced pepperoni's 2 g piece, not
its 3 oz.

Run: .venv/bin/python -m pytest -q
"""

import recipe_matcher as matcher


def _p(label, grams, idx=0):
    return {"label": label, "gram_weight": grams, "portion_idx": idx,
            "portion_id": f"x-{idx}"}


ITALIAN_SAUSAGE = {"display_name": "Italian sausage, pork, mild, raw", "source": "usda",
                   "portions": [_p("1 link", 101.0, 1)]}
PEPPERONI = {"display_name": "Pepperoni, beef and pork, sliced", "source": "usda",
             "portions": [_p("1 piece", 2.0, 1), _p("1 oz", 28.0, 2), _p("3 oz", 85.0, 3)]}
CAKE = {"display_name": "Cake, yellow, prepared", "source": "usda",
        "portions": [_p("1 piece", 64.0, 1), _p("1 oz", 28.35, 2)]}


def test_a_sausage_counts_by_its_link():
    assert matcher._has_unit_portion(ITALIAN_SAUSAGE, "") is True
    assert matcher.pick_best_portion(ITALIAN_SAUSAGE, "", None, 4.0, "Italian sausage")["label"] == "1 link"


def test_a_slice_of_a_sliced_food_is_its_piece():
    assert matcher._has_unit_portion(PEPPERONI, "slice") is True
    assert matcher.pick_best_portion(PEPPERONI, "slice", None, 28.0, "pepperoni")["label"] == "1 piece"


def test_a_piece_is_not_a_slice_of_a_food_not_sliced():
    assert matcher._has_unit_portion(CAKE, "slice") is False
