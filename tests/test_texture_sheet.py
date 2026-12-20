"""The texture sheet (the user, Dec 19, 2026: commission art that fits the generator):
``styles/texture_sheet.json`` names every kind of texture a build draws and the layout
numbers the generator reads; ``scripts/texture_brief.py`` writes an artist's brief from it.

This test keeps the sheet whole: a material no slot matches, or a recipe family its slot
leaves out, fails here, so a new kind of texture part (a stair's trim, a decoration's sheet)
is added to the sheet and its brief when it is added to the generator."""
import json

import pytest

from generators.textures.sheet import (SheetError, frame_rules, load_sheet, matched_rules,
                                       parse_sheet, slot_of)

#: Plans across zone types, rule sets, themes and races, a few seeds each: the materials
#: their specs name are what the sheet must cover.
PLANS = ([("dungeon", rs, th, "") for rs in ("classic_eq", "warren")
          for th in ("", "temple", "fortress", "tomb", "wizard_lair", "sunken_ruin", "mine")]
         + [("dungeon", "classic_eq", th, race) for th, race in
            (("temple", "gnoll"), ("tomb", "kobold"), ("fortress", "ogre"), ("", "dragon"))]
         + [("outdoor_dungeon", "classic_eq", "temple", ""), ("city", "classic_eq", "", ""),
            ("wilderness", "classic_eq", "", "")])
SEEDS = (1, 2, 3)


@pytest.fixture(scope="module")
def specs():
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.textures.factory import texture_mode
    out = []
    for zt, rs, th, race in PLANS:
        try:
            plan = ZonePlan(name="sheet", zone_type=zt, rule_set=rs, dungeon_theme=th,
                            dungeon_race=race, room_count=12).validate()
        except Exception:
            continue                      # a combination this build doesn't offer
        for seed in SEEDS:
            for mode in ("procedural", "library"):
                with texture_mode(mode):
                    out.append(((zt, rs, th, race, seed, mode), plan_to_spec(plan, seed=seed)))
    assert len(out) >= 40
    return out


def test_the_sheet_parses():
    doc = load_sheet()
    assert doc["tile_px"] == 256
    with pytest.raises(SheetError):
        parse_sheet({**doc, "slots": doc["slots"] + [dict(doc["slots"][0])]})   # a kind twice


@pytest.mark.slow
def test_every_material_a_build_names_has_a_slot(specs):
    """Add a slot to styles/texture_sheet.json for any material listed here."""
    missing = sorted({name for _key, spec in specs for name in spec.materials if slot_of(name) is None})
    assert not missing, f"no texture-sheet slot matches {missing}: add one to styles/texture_sheet.json"


@pytest.mark.slow
def test_each_slot_holds_its_recipe_families(specs):
    """A material's recipe family is one its slot names: a new family (a stair trim's, a
    decoration's) lands in the catch-all only once someone says how it is laid out."""
    from generators.textures.recipes import resolve
    wrong = set()
    for _key, spec in specs:
        for name in spec.materials:
            slot, rec = slot_of(name), resolve(name)
            if slot and rec and slot.get("families") is not None and rec.family not in slot["families"]:
                wrong.add((name, rec.family, slot["kind"]))
    assert not wrong, (f"recipe families their slot doesn't name {sorted(wrong)}: give them a "
                       f"slot or list the family in styles/texture_sheet.json")


def test_every_recipe_family_has_a_slot():
    """Every recipe family a shipped recipe uses is named by some slot."""
    from generators.textures.recipes import load_recipes
    named = {f for s in load_sheet()["slots"] for f in (s.get("families") or ())}
    used = {e.family for e in load_recipes().entries}
    assert used <= named, f"families no slot names: {sorted(used - named)}"


def test_the_generator_reads_its_numbers_from_the_sheet():
    from generators.textures import matched, recipes
    fr, mt = frame_rules(), matched_rules()
    assert (recipes.FRAME_SCALE, recipes.QUOIN_SHORT, recipes.DRAFT_MIN, recipes.FRAME_MIN_STRIPS) == \
        (fr["scale"], fr["quoin_short"], fr["draft_min"], fr["min_strips"])
    assert (matched.FRIEZE_PX, matched.PANEL_PX, matched.MIN_PITCH, matched.MIN_FIT) == \
        (mt["frieze_px"], mt["panel_px"], mt["min_pitch"], mt["min_fit"])
    assert matched.SIZE == load_sheet()["tile_px"]


@pytest.mark.slow
def test_the_brief_lists_and_pictures_every_material(specs, tmp_path):
    from generators.textures.brief import collect, write_brief
    temple = [s for key, s in specs if key[:4] == ("dungeon", "classic_eq", "temple", "") and key[5] == "procedural"]
    entries = collect(temple)
    path = write_brief(entries, tmp_path, "temple")
    text = path.read_text(encoding="utf-8")
    manifest = json.loads((tmp_path / "slots.json").read_text(encoding="utf-8"))
    names = {e.name for e in entries}
    assert {m["file"] for m in manifest["slots"]} == {f"{n}.png" for n in names}
    for n in names:
        assert f"`{n}.png`" in text
    # The matched tiles name the wall they match, and each painted material has a template.
    assert all(m["matches"] for m in manifest["slots"] if m["kind"] in ("doorframe", "frieze", "panel"))
    pictured = {p.stem for p in (tmp_path / "templates").glob("*.png")}
    for e in entries:
        if e.family:
            assert e.name in pictured


def test_the_style_guide_reads_measured_bands():
    """The style guide's look targets are the profiles' measured bands, never numbers of its
    own, and the brief prints them."""
    from generators.textures.brief import Entry, style_lines
    from generators.textures.conformance import look_band
    st = load_sheet()["style"]
    for k in ("reference", "light", "finish", "wear", "measures"):
        assert st.get(k), k
    assert [w["tier"] for w in st["wear"]] == ["as built", "abandoned", "ruined"]
    slot = slot_of("temple_wall")
    text = "\n".join(style_lines([Entry("temple_wall", slot, "dressed_stone", {}, (1, 2, 3), 24.1)]))
    band = look_band("dungeon")["lum_mean"]
    assert f"{band['p10'] * 100:.1f} to {band['p90'] * 100:.1f}%" in text
