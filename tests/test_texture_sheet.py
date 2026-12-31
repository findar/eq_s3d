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
from generators.textures.sheet import liquid_rules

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
    from generators.textures.sheet import vault_panels
    assert [vault_panels(layout) for layout in ("rib", "coffered", "barrel")] == [2, 4, 1]
    assert liquid_rules()["dungeon_repeat"] == 40
    with pytest.raises(SheetError, match="liquid.dungeon_repeat"):
        parse_sheet({**load_sheet(), "liquid": {"about": "no number"}})
    from generators.textures.painters import crafted
    bones = load_sheet()["ossuary"]
    assert crafted.SILL == bones["sill"] and crafted.SHELVES == bones["shelves"] and crafted.SKULL_COURSE == tuple(bones["skull_course"].values())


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


def test_the_checker_passes_todays_pictures_and_fails_a_wrong_one(tmp_path):
    """``scripts/check_textures.py`` (copied beside each brief) passes the generator's own
    pictures and fails one off its band, of the wrong size or with alpha."""
    import subprocess
    import sys
    import numpy as np
    from PIL import Image
    from generators.textures.brief import Entry, write_brief
    from generators.textures.procedural import recipe_rgb
    from generators.textures.recipes import resolve
    names = {"tomb_wall": (120, 110, 96), "tomb_floor": (60, 58, 60)}
    entries = [Entry(n, slot_of(n), resolve(n).family, dict(resolve(n).params), c, 24.1)
               for n, c in names.items()]
    write_brief(entries, tmp_path / "brief", "tomb")
    pics = tmp_path / "pics"
    pics.mkdir()
    for n, c in names.items():
        Image.fromarray(recipe_rgb(n, c)).save(pics / f"{n}.png")
    run = lambda: subprocess.run([sys.executable, str(tmp_path / "brief" / "check_textures.py"), str(pics)],  # noqa: E731
                                 capture_output=True, text=True)
    r = run()
    assert r.returncode == 0, r.stdout
    Image.new("RGBA", (128, 128), (230, 230, 230, 255)).save(pics / "tomb_wall.png")
    r = run()
    assert r.returncode == 1 and "NO tomb_wall.png" in r.stdout
    assert "wants 256 x 256" in r.stdout and "no alpha" in r.stdout and "brightness" in r.stdout
    # A tile whose edges don't meet when it repeats.
    ramp = (np.linspace(40, 120, 256)[None, :, None] * np.array([1.0, 0.9, 0.8])).repeat(256, 0)
    Image.fromarray(ramp.astype(np.uint8)).save(pics / "tomb_wall.png")
    r = run()
    assert r.returncode == 1 and "don't meet" in r.stdout
    # A slots.json without its look bands is refused, not half checked.
    doc = json.loads((tmp_path / "brief" / "slots.json").read_text(encoding="utf-8"))
    doc.pop("look_bands")
    (tmp_path / "brief" / "slots.json").write_text(json.dumps(doc), encoding="utf-8")
    assert run().returncode == 2


def test_a_laid_walls_finish_is_measured_on_its_own_stones():
    """The finish table replays the painter's own layout: its joints come out darker than its
    stone faces, and its numbers are the painter's joint and bevel."""
    from generators.textures.brief import Entry, finish
    from generators.textures.recipes import resolve
    rec = resolve("tomb_wall")
    f = finish(Entry("tomb_wall", slot_of("tomb_wall"), rec.family, dict(rec.params), (120, 110, 96), 24.1))
    assert f["joint_px"] == rec.params["joint"] + 1 and f["bevel_px"] == rec.params["bevel"]
    assert sum(f["joint_rgb"]) < sum(f["face_rgb"]) - 30
    assert 0 < f["stone_tone_pct"] < 10 and 0 < f["grain_pct"] < 10


def test_the_brief_writes_a_pack_manifest_the_pack_check_passes(tmp_path, capsys):
    """``pack.toml`` beside ``slots.json``: ``[pack]`` for the owner to fill, a ``[textures]``
    line per file with its slot (none for a slot that draws no picture); filled in, with a plain
    ``tile_px`` picture for each file, ``scripts/check_pack.py`` passes the folder."""
    import sys
    import tomllib
    from pathlib import Path
    from PIL import Image
    from generators.textures.brief import Entry, write_brief
    from generators.textures.recipes import resolve
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import check_pack
    names = {"tomb_wall": (120, 110, 96), "tomb_floor": (60, 58, 60), "liquid_water": (30, 60, 110),
             "zone_shell": (0, 0, 0)}
    entries = [Entry(n, slot_of(n), (resolve(n).family if resolve(n) else None),
                     dict(resolve(n).params) if resolve(n) else {}, c, 24.1) for n, c in names.items()]
    folder = tmp_path / "brief"
    write_brief(entries, folder, "tomb")
    text = (folder / "pack.toml").read_text(encoding="utf-8")
    doc = tomllib.loads(text)
    slots = json.loads((folder / "slots.json").read_text(encoding="utf-8"))["slots"]
    assert doc["pack"]["name"] == "" and doc["pack"]["licence"] == ""
    assert doc["textures"] == {m["file"][:-4]: {"slot": m["kind"]} for m in slots
                               if m["layout"] != "none"}
    assert "zone_shell" not in doc["textures"] and doc["textures"]["tomb_wall"] == {"slot": "surface"}
    assert check_pack.main([str(folder)]) == 1          # [pack] still to fill
    capsys.readouterr()
    filled = (text.replace('name = ""', 'name = "tomb_art"').replace('source = ""', 'source = "a test"')
              .replace('author = ""', 'author = "a test"').replace('licence = ""', 'licence = "CC0-1.0"'))
    (folder / "pack.toml").write_text(filled, encoding="utf-8")
    tile = load_sheet()["tile_px"]
    for name in doc["textures"]:
        Image.new("RGB", (tile, tile), names[name]).save(folder / f"{name}.png")
    assert check_pack.main([str(folder)]) == 0, capsys.readouterr().out


def test_raw_rock_of_the_mine_and_cave_is_drawn_as_large_as_the_sheet_says():
    """S-508: a raw rock wall or roof of the named sets spans ``raw_rock.repeat`` units, or what
    a big builder's race already makes it; floors, laid work and other themes' rock do not."""
    from types import SimpleNamespace

    from generators.builder import material_density

    def density(name):
        return material_density(SimpleNamespace(dungeon_race="default"), name)

    large = load_sheet()["raw_rock"]["repeat"]
    for name in ("cave_wall", "cave_ceiling", "inside_cave_wall", "mine_delve_ceiling",
                 "ogre_mine_delve_abandoned_wall"):
        assert density(name) == large
    assert density("giant_cave_wall") > large
    for name in ("cave_floor", "mine_delve_floor", "warren_wall", "temple_wall",
                 "mine_delve_doorframe_wall"):
        assert density(name) < large
