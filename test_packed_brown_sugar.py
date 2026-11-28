"""Brown sugar counts packed unless the line says otherwise (28 Nov 2026).

SR's brown sugar has 1 tsp packed 4.6 g and unpacked 3 g; the matcher took
the unpacked spoon, a third less than recipes mean. Recipes pack brown
sugar (America's Test Kitchen, King Arthur's 213 g cup) and FNDDS counts an
unqualified cup as the packed 220 g.
"""

import recipe_matcher as matcher

SR = [{"label": label, "gram_weight": grams} for label, grams in (
    ("1 cup packed", 220.0), ("1 tsp packed", 4.6), ("1 cup unpacked", 145.0),
    ("1 tsp unpacked", 3.0), ("1 tsp brownulated", 3.2))]


def _labels(ingredient):
    return [p["label"] for p in matcher._packed_portions(SR, ingredient)]


def test_plain_brown_sugar_is_packed():
    assert _labels("brown sugar") == ["1 cup packed", "1 tsp packed", "1 tsp brownulated"]


def test_unpacked_or_loose_lines_keep_the_unpacked_spoon():
    for line in ("unpacked brown sugar", "loosely packed brown sugar"):
        assert _labels(line) == ["1 cup unpacked", "1 tsp unpacked", "1 tsp brownulated"]


def test_foods_without_both_are_untouched():
    rows = [{"label": "1 cup, packed", "gram_weight": 30.0}, {"label": "1 leaf", "gram_weight": 2.0}]
    assert matcher._packed_portions(rows, "spinach") == rows


def test_tsp_line_takes_the_packed_spoon():
    food = {"source": "usda", "portions": [dict(p, portion_id=str(i)) for i, p in enumerate(SR)]}
    pick = matcher.pick_best_portion(food, "tsp", 4.6, 1.0, "brown sugar")
    assert pick["label"] == "1 tsp packed"
