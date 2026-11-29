"""Frying oil is counted as the share the food absorbs, not the pot.

"3 cups vegetable oil for frying" in a karaage logged 3/4 cup of oil a
serving (1,445 kcal). The parser marks frying-oil lines; the matcher swaps
each for the absorbed share: a percent of the fried food's raw weight by
coating (the app project's fry_types table, fry_rates.py; the tests use
conftest.py's), in tbsp, in an "Absorbed
oil" section tagged with the fry type; the rows it is a share of are marked
"fried", so the app can let the user change both.

Run: .venv/bin/python -m pytest -q
"""

from __future__ import annotations

import os

import pytest

import fry_rates
import parse_recipe
import recipe_matcher as matcher

# Oil is rounded to the nearest 1/8 tbsp (13.6 g a tbsp), so a computed
# amount is within half of that of its rate x fried grams.
HALF_EIGHTH_TBSP_G = matcher.OIL_GRAMS_PER_TBSP / 16 + 1e-9


@pytest.mark.parametrize("line, name", [
    ("3 cups vegetable oil for frying", "vegetable oil"),
    ("vegetable oil, for deep frying", "vegetable oil"),
    ("Neutral oil (canola or vegetable), for frying", "vegetable oil"),
    ("Oil for deep-frying", "vegetable oil"),
    ("1 quart peanut oil, for frying", "peanut oil"),
    ("oil for frying, as needed", "vegetable oil"),
    ("canola oil, for the fryer", "canola oil"),
    ("2 cups shortening, for deep frying", "shortening"),
])
def test_frying_oil_lines(line, name):
    parsed = parse_recipe.parse_ingredient_line(line)
    assert parsed["unit"] == parse_recipe.FRYING_OIL_UNIT
    assert parsed["ingredient"] == name


@pytest.mark.parametrize("line", [
    "1/2 cup oil for pan-frying",
    "1/2 cup vegetable oil for pan-frying",
    "1 cup oil, for shallow frying",
])
def test_pan_frying_oil_lines(line):
    assert parse_recipe.parse_ingredient_line(line)["unit"] == parse_recipe.PAN_FRYING_OIL_UNIT


@pytest.mark.parametrize("line, qty, unit, name", [
    # A little oil "for frying" stays in the dish: counted in full.
    ("1 tbsp oil for pan-frying", 1.0, "tbsp", "vegetable oil"),
    ("2 tbsp neutral oil, for frying", 2.0, "tbsp", "vegetable oil"),
    ("2 tbsp vegetable oil", 2.0, "tbsp", "vegetable oil"),
    ("3-4 cups neutral oil", 3.0, "cup", "neutral oil"),
])
def test_other_oil_lines_are_ingredients(line, qty, unit, name):
    parsed = parse_recipe.parse_ingredient_line(line)
    assert (float(parsed["qty"]), parsed["unit"], parsed["ingredient"]) == (qty, unit, name)


def test_deep_fried_food_is_not_frying_oil():
    parsed = parse_recipe.parse_ingredient_line("4 piece deep-fried tofu")
    assert parsed["unit"] != parse_recipe.FRYING_OIL_UNIT


@pytest.mark.parametrize("ingredients, fry_type", [
    (["pork loin chop", "all-purpose flour", "egg", "panko"], "breaded"),
    (["shrimp", "tempura flour", "ice water"], "battered"),
    (["fish fillet", "all-purpose flour", "egg"], "battered"),
    (["chicken thigh", "soy sauce", "potato starch"], "starch-dusted"),
    (["firm tofu", "cornstarch"], "starch-dusted"),
    (["chicken thigh", "salt"], "unbreaded"),
])
def test_fry_type_from_the_coating(ingredients, fry_type):
    assert matcher._fry_type(ingredients) == fry_type


# Live values (Supabase, 16 Oct 2026).
CHICKEN = matcher._build_supabase_usda_food(
    {"id": 1, "fdc_id": 173628, "source_set": "sr_legacy",
     "description": "Chicken, broilers or fryers, thigh, meat and skin, raw",
     "display_name": "Chicken thigh, meat and skin, raw", "calories_100g": 221},
    0, {1: [{"label": "thigh with skin", "grams": 194.0, "sequence_number": 1}]})
STARCH = matcher._build_supabase_usda_food(
    {"id": 2, "fdc_id": 2000001, "source_set": "sr_legacy",
     "description": "Potato starch", "display_name": "Potato starch",
     "calories_100g": 333},
    0, {2: [{"label": "tbsp", "grams": 12.0, "sequence_number": 1}]})
POTATO = matcher._build_supabase_usda_food(
    {"id": 4, "fdc_id": 170026, "source_set": "sr_legacy",
     "description": "Potatoes, russet, flesh and skin, raw",
     "display_name": "Russet potato, raw", "calories_100g": 79},
    0, {4: [{"label": "large", "grams": 369.0, "sequence_number": 1}]})
OIL = matcher._build_supabase_usda_food(
    {"id": 3, "fdc_id": 172370, "source_set": "sr_legacy",
     "description": "Oil, vegetable", "display_name": "Vegetable oil",
     "calories_100g": 884},
    0, {3: [{"label": "tbsp", "grams": 13.6, "sequence_number": 1},
            {"label": "cup", "grams": 218.0, "sequence_number": 2}]})
EGGPLANT = matcher._build_supabase_usda_food(
    {"id": 5, "fdc_id": 169228, "source_set": "sr_legacy",
     "description": "Eggplant, raw", "display_name": "Eggplant, raw",
     "calories_100g": 25},
    0, {5: [{"label": "eggplant, unpeeled", "grams": 458.0, "sequence_number": 1}]})
WRAPPER = matcher._build_supabase_usda_food(
    {"id": 6, "fdc_id": 2000002, "source_set": "sr_legacy",
     "description": "Spring roll wrapper", "display_name": "Spring roll wrapper",
     "calories_100g": 290},
    0, {6: [{"label": "wrapper", "grams": 12.0, "sequence_number": 1}]})
PORK = matcher._build_supabase_usda_food(
    {"id": 7, "fdc_id": 2000003, "source_set": "sr_legacy",
     "description": "Pork, ground, raw", "display_name": "Ground pork, raw",
     "calories_100g": 263},
    0, {7: [{"label": "oz", "grams": 28.35, "sequence_number": 1}]})
TILAPIA = matcher._build_supabase_usda_food(
    {"id": 8, "fdc_id": 2000004, "source_set": "sr_legacy",
     "description": "Fish, tilapia, raw", "display_name": "Tilapia, raw",
     "calories_100g": 96},
    0, {8: [{"label": "fillet", "grams": 116.0, "sequence_number": 1}]})
SWEET_POTATO = matcher._build_supabase_usda_food(
    {"id": 9, "fdc_id": 168482, "source_set": "sr_legacy",
     "description": "Sweet potato, raw, unprepared",
     "display_name": "Sweet potato, raw", "calories_100g": 86},
    0, {9: [{"label": "medium", "grams": 130.0, "sequence_number": 1}]})
TOFU = matcher._build_supabase_usda_food(
    {"id": 10, "fdc_id": 2000005, "source_set": "sr_legacy",
     "description": "Tofu, firm, raw", "display_name": "Firm tofu, raw",
     "calories_100g": 144},
    0, {10: [{"label": "oz", "grams": 28.35, "sequence_number": 1}]})
JACKFRUIT = matcher._build_supabase_usda_food(
    {"id": 11, "fdc_id": 174687, "source_set": "sr_legacy",
     "description": "Jackfruit, raw", "display_name": "Jackfruit, raw",
     "calories_100g": 95},
    0, {11: [{"label": "cup, sliced", "grams": 165.0, "sequence_number": 1}]})
# "sweet potato" before "potato": the first key in the line wins.
FOODS = {"sweet potato": SWEET_POTATO, "chicken": CHICKEN, "starch": STARCH, "oil": OIL, "potato": POTATO,
         "eggplant": EGGPLANT, "wrapper": WRAPPER, "pork": PORK, "tilapia": TILAPIA,
         "tofu": TOFU, "jackfruit": JACKFRUIT,
         # Coatings only: their calories don't matter to the oil.
         "flour": STARCH, "buttermilk": STARCH}


def rows_for(tmp_path, monkeypatch, lines):
    def match(ingredient, *a, **k):
        food = next(f for key, f in FOODS.items() if key in ingredient)
        return food, 1.0, "high", None
    monkeypatch.setattr(matcher, "match_ingredient", match)
    # The live food_aliases name "vegetable oil" (26 Oct 2026); these foods
    # are FOODS'.
    monkeypatch.setattr(matcher, "_alias_match", lambda *a, **k: None)
    monkeypatch.setattr(matcher, "_search_and_build_index", lambda *a, **k: None)
    meta, ings = parse_recipe.parse_single_block(lines, name_hint="recipe")
    csv = tmp_path / "r.csv"
    parse_recipe.write_recipes_csv([(meta, ings)], str(csv), append=False)
    return [r for r in matcher.build_output_rows(str(csv), [], 0.0)
            if r.get("_type") in ("data", "note")]


def test_skinless_karaage_keeps_4_3_percent_of_the_chicken(tmp_path, monkeypatch):
    # Skinless: skin-on coated chicken keeps no net oil (below). MEXT 2020
    # Table 13: skinless thigh karaage +4.3 g per 100 g raw ("dusted meat").
    rows = rows_for(tmp_path, monkeypatch, [
        "Karaage", "Servings: 4",
        "2 bone-in skinless chicken thigh",
        "1/4 cup potato starch",
        "3 cups vegetable oil for frying",
    ])
    [oil] = [r for r in rows if r["section"] == matcher.ABSORBED_OIL_SECTION]
    # 2 thighs (388 g) / 4 servings = 97 g; 4.3% = 4.2 g of oil = 0.31 tbsp.
    assert oil["fry_type"] == "dusted meat"
    assert oil["unit_label"] == "tbsp"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(97 * 0.043, abs=HALF_EIGHTH_TBSP_G)
    # Not the pot: 3 cups / 4 servings would be 163 g.
    assert oil["portion_amt"] * oil["unit_grams"] < 10
    # The chicken is what it's a share of; the starch isn't.
    [chicken] = [r for r in rows if "chicken" in r["component_label"]]
    [starch] = [r for r in rows if "starch" in r["component_label"]]
    assert chicken.get("fried") and not starch.get("fried")


def oil_row(rows):
    [oil] = [r for r in rows if r["section"] == matcher.ABSORBED_OIL_SECTION]
    assert oil["_type"] == "data"
    return oil


def test_fries_are_thick_cut_potato(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Fries", "Servings: 2",
        "2 large russet potato",
        "4 cups oil for frying",
    ])
    oil = oil_row(rows)
    # 1 large potato (369 g) a serving; 5% = 18.5 g of oil.
    assert oil["fry_type"] == "thick-cut"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(369 * 0.05, abs=HALF_EIGHTH_TBSP_G)
    [potato] = [r for r in rows if "potato" in r["component_label"]]
    assert potato.get("fried")


def test_fatty_unbreaded_cut_starts_at_no_oil(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Fried chicken", "Servings: 2",
        "2 bone-in skin-on chicken thigh",
        "oil, for deep frying",
    ])
    # Skin-on cuts lose fat: no oil, nothing marked, the user can pick.
    oil = oil_row(rows)
    assert oil["fry_type"] == "unbreaded"
    assert oil["portion_amt"] == 0
    assert not any(r.get("fried") for r in rows)


@pytest.mark.parametrize("coating", [
    ["1/4 cup potato starch"],                         # karaage
    ["1 cup buttermilk", "1.5 cup all-purpose flour"],  # Southern fried chicken
])
def test_coated_skin_on_chicken_starts_at_no_oil(tmp_path, monkeypatch, coating):
    # MEXT 2020 Table 13: skin-on thigh karaage is -0.7 g fat per 100 g raw
    # after frying; the skin's fat outweighs what the coating takes up.
    rows = rows_for(tmp_path, monkeypatch, [
        "Fried chicken", "Servings: 2",
        "2 bone-in skin-on chicken thigh",
        *coating,
        "3 cups oil for frying",
    ])
    oil = oil_row(rows)
    assert oil["portion_amt"] == 0
    assert not any(r.get("fried") for r in rows)


def test_skin_on_chicken_in_tempura_batter_keeps_its_rate(tmp_path, monkeypatch):
    # MEXT measured no skin-on chicken in a wet batter: the batter rate stands.
    rows = rows_for(tmp_path, monkeypatch, [
        "Chicken tempura", "Servings: 2",
        "2 bone-in skin-on chicken thigh",
        "1/2 cup tempura flour",
        "3 cups oil for frying",
    ])
    oil = oil_row(rows)
    assert oil["fry_type"] == "battered"
    assert oil["portion_amt"] > 0


@pytest.mark.parametrize("lines, fry_type", [
    # Meat dredged in buttermilk and flour, skinless: dusted meat too.
    (["2 boneless skinless chicken thigh", "1 cup buttermilk", "1 cup all-purpose flour"],
     "dusted meat"),
    (["8 oz pork loin", "1/4 cup potato starch"], "dusted meat"),
    # Fish, seafood and tofu keep the dusted rate (MEXT's small whole horse
    # mackerel, flour-dusted: +9.7 g).
    (["2 tilapia fillet", "1/4 cup potato starch"], "starch-dusted"),
    # Meat with fish in the same oil: not all meat.
    (["2 boneless skinless chicken thigh", "2 tilapia fillet", "1/4 cup potato starch"],
     "starch-dusted"),
    # A wet batter isn't a dusting.
    (["2 boneless skinless chicken thigh", "1/2 cup tempura flour"], "battered"),
])
def test_dusted_meat_is_its_own_rate(tmp_path, monkeypatch, lines, fry_type):
    rows = rows_for(tmp_path, monkeypatch, [
        "Fried", "Servings: 2", *lines, "3 cups oil for frying"])
    oil = oil_row(rows)
    assert oil["fry_type"] == fry_type
    assert oil["portion_amt"] > 0


def test_nothing_to_fry_starts_at_no_oil(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Starch crisps", "Servings: 2",
        "1/4 cup potato starch",
        "2 cups oil for frying",
    ])
    oil = oil_row(rows)
    assert oil["fry_type"] == "starch-dusted"
    assert oil["portion_amt"] == 0
    assert not any(r.get("fried") for r in rows)


def test_plain_fried_vegetables_keep_10_percent(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Su-age eggplant", "Servings: 2",
        "1 eggplant",
        "2 cups oil for frying",
    ])
    oil = oil_row(rows)
    # Half an eggplant (229 g) a serving; watery vegetables keep 10%.
    assert oil["fry_type"] == "unbreaded veg"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(229 * 0.10, abs=HALF_EIGHTH_TBSP_G)
    [eggplant] = [r for r in rows if "eggplant" in r["component_label"].lower()]
    assert eggplant.get("fried")


def test_starchy_and_vegetables_fry_together(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Fried sweet potato and eggplant", "Servings: 2",
        "2 medium sweet potato",
        "1 eggplant",
        "2 cups oil for frying",
    ])
    oil = oil_row(rows)
    # Both go in the oil; with a vegetable in the mix, unbreaded veg (10%):
    # (260 g + 458 g) / 2 servings = 359 g a serving.
    assert oil["fry_type"] == "unbreaded veg"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(359 * 0.10, abs=HALF_EIGHTH_TBSP_G)
    fried = {r["component_label"].lower() for r in rows if r.get("fried")}
    assert any("sweet potato" in f for f in fried)
    assert any("eggplant" in f for f in fried)


def test_vegetable_tempura_batters_every_piece(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Vegetable tempura", "Servings: 2",
        "2 medium sweet potato",
        "1 eggplant",
        "1 cup tempura flour",
        "2 cups oil for frying",
    ])
    oil = oil_row(rows)
    # Battered (15%) on the sweet potato and the eggplant, not just the
    # sweet potato: 359 g a serving.
    assert oil["fry_type"] == "battered"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(359 * 0.15, abs=HALF_EIGHTH_TBSP_G)
    fried = {r["component_label"].lower() for r in rows if r.get("fried")}
    assert len(fried) == 2 and not any("flour" in f for f in fried)


def test_meat_is_fried_before_vegetables(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Fried chicken and eggplant", "Servings: 2",
        "2 boneless chicken thigh",
        "1 eggplant",
        "2 cups oil for frying",
    ])
    oil = oil_row(rows)
    # Lean meat, unbreaded: 5% of the chicken only.
    assert oil["fry_type"] == "unbreaded"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(194 * 0.05, abs=HALF_EIGHTH_TBSP_G)


def test_a_bone_in_weight_fries_its_edible_part(tmp_path, monkeypatch):
    # The rates are per 100 g of edible food, like its calories: the oil
    # follows the thigh's edible weight, not the bone (28 Oct 2026).
    rows = rows_for(tmp_path, monkeypatch, [
        "Karaage", "Servings: 4",
        "1 lb bone-in skinless chicken thigh",
        "1/4 cup potato starch",
        "3 cups vegetable oil for frying",
    ])
    [chicken] = [r for r in rows if "chicken" in r["component_label"]]
    assert "bone 17% left out" in chicken["notes"]
    chicken_grams = chicken["portion_amt"] * chicken["unit_grams"]
    oil = oil_row(rows)
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(chicken_grams * 0.043, abs=HALF_EIGHTH_TBSP_G)


def test_no_rates_means_no_guess(tmp_path, monkeypatch):
    def unavailable():
        raise fry_rates.FryTypesUnavailable("fry_types unreadable")
    monkeypatch.setattr(fry_rates, "load_fry_types", unavailable)
    with pytest.raises(fry_rates.FryTypesUnavailable):
        rows_for(tmp_path, monkeypatch, [
            "Karaage", "Servings: 4",
            "2 bone-in skin-on chicken thigh",
            "1/4 cup potato starch",
            "3 cups vegetable oil for frying",
        ])


@pytest.mark.live_fry_types
@pytest.mark.skipif(not os.environ.get("APP_SUPABASE_KEY"),
                    reason="needs APP_SUPABASE_KEY (the app project's fry_types)")
def test_live_fry_types_table():
    try:
        types = fry_rates.load_fry_types(force=True)
    except fry_rates.FryTypesUnavailable as e:
        if "fry_types" in str(e) and ("PGRST205" in str(e) or "404" in str(e)):
            pytest.skip("fry_types isn't created yet (blobbapp migration 20261028120000)")
        raise
    # Every type the matcher can pick, each a share of the food's weight.
    keys = {t["key"] for t in types}
    assert {"breaded", "battered", "starch-dusted", "unbreaded", "unbreaded veg",
            "thick-cut", "thin-sliced"} <= keys
    assert all(0 <= t["rate"] < 1 for t in types)
    assert [t["sort_order"] for t in types] == sorted(t["sort_order"] for t in types)


# ── RECIPE_RULES.md's table is written from fry_types ───────────────────────

def test_the_rules_table_is_written_between_its_markers():
    import sync_fry_rates
    from conftest import FRY_TYPES
    doc = sync_fry_rates.RULES.read_text(encoding="utf-8")
    once = sync_fry_rates.synced(doc, FRY_TYPES)
    assert sync_fry_rates.synced(once, FRY_TYPES) == once
    assert "| starch-dusted | 8% |" in once and "| fatty cut | 0% |" in once
    # Only the table changes.
    start = doc.index(sync_fry_rates.START)
    assert once[:start] == doc[:start]
    assert once[once.index(sync_fry_rates.END):] == doc[doc.index(sync_fry_rates.END):]


@pytest.mark.live_fry_types
@pytest.mark.skipif(not os.environ.get("APP_SUPABASE_KEY"),
                    reason="needs APP_SUPABASE_KEY (the app project's fry_types)")
def test_live_rules_table_matches_fry_types():
    import sync_fry_rates
    try:
        types = fry_rates.load_fry_types(force=True)
    except fry_rates.FryTypesUnavailable as e:
        if "PGRST205" in str(e) or "404" in str(e):
            pytest.skip("fry_types isn't created yet (blobbapp migration 20261028120000)")
        raise
    doc = sync_fry_rates.RULES.read_text(encoding="utf-8")
    assert sync_fry_rates.synced(doc, types) == doc, "run sync_fry_rates.py"


# ── Wrapped and pan-fried fish (28 Oct 2026) ────────────────────────────────

def test_a_wrapper_fries_the_whole_roll(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Lumpia", "Servings: 2",
        "8 oz ground pork",
        "1 eggplant",
        "10 spring roll wrapper",
        "3 cups oil for frying",
    ])
    oil = oil_row(rows)
    fried = [r for r in rows if r.get("fried")]
    # Wrapper and filling: 8% of all of it (USDA FNDDS egg rolls).
    assert oil["fry_type"] == "wrapped"
    assert {r["component_label"] for r in fried} == {"ground pork", "eggplant", "spring roll wrapper"}
    grams = sum(r["portion_amt"] * r["unit_grams"] for r in fried)
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(grams * 0.08, abs=HALF_EIGHTH_TBSP_G)


def test_unbreaded_fish_in_oil_for_pan_frying_is_pan_fried_fish(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Pan-fried tilapia", "Servings: 2",
        "2 tilapia fillet",
        "1/2 cup vegetable oil for pan-frying",
    ])
    oil = oil_row(rows)
    # One fillet (116 g) a serving; 8%.
    assert oil["fry_type"] == "pan-fried fish"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(116 * 0.08, abs=HALF_EIGHTH_TBSP_G)


def test_deep_fried_fish_stays_unbreaded(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Fried tilapia", "Servings: 2",
        "2 tilapia fillet",
        "3 cups vegetable oil for deep frying",
    ])
    oil = oil_row(rows)
    assert oil["fry_type"] == "unbreaded"
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(116 * 0.05, abs=HALF_EIGHTH_TBSP_G)


def test_a_fatty_cut_beside_lean_food_adds_no_oil(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Tokwa't baboy", "Servings: 2",
        "8 oz pork belly",
        "10 oz firm tofu",
        "oil for frying",
    ])
    oil = oil_row(rows)
    fried = [r for r in rows if r.get("fried")]
    # The belly loses fat; the oil is 5% of the tofu alone.
    assert oil["fry_type"] == "unbreaded"
    assert [r["component_label"] for r in fried] == ["firm tofu"]
    grams = fried[0]["portion_amt"] * fried[0]["unit_grams"]
    assert oil["portion_amt"] * oil["unit_grams"] == pytest.approx(grams * 0.05, abs=HALF_EIGHTH_TBSP_G)


def test_jackfruit_fries_in_the_roll(tmp_path, monkeypatch):
    rows = rows_for(tmp_path, monkeypatch, [
        "Turon", "Servings: 2",
        "1 cup sliced jackfruit",
        "4 spring roll wrapper",
        "oil for frying",
    ])
    fried = {r["component_label"] for r in rows if r.get("fried")}
    assert fried == {"jackfruit", "spring roll wrapper"}


@pytest.mark.parametrize("tbsp, rounded", [
    (1.032, 1.0), (0.31, 0.25), (0.10, 0.125), (0.01, 0.125), (0.0, 0.0),
    (1.19, 1.25)])
def test_oil_rounds_to_an_eighth_tbsp(tbsp, rounded):
    assert matcher._eighth_tbsp(tbsp) == rounded
