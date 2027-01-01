"""Theme files and their loader (``ai/themes.py``; re-architecture phase 4d, steps 3 and 4).

A theme is one file, ``<name>.toml``. The loader reads a file and a folder of them: the shipped
folder ``rules/themes/`` and each folder the setting ``EQ_S3D_THEMES`` names. It refuses a bad
file by naming the file and the field.

Tests here call ``load_themes`` with folders of their own; none clears the kept answer of
``themes()``, which other modules read.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from ai import themes as T

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "themes" / "made_up.toml"


def _write(folder: Path, name: str, text: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.toml"
    path.write_text(text, encoding="utf-8")
    return path


def _plain(name_place):
    return f"place = {name_place}\n"


# -- one file ---------------------------------------------------------------------------------

def test_the_made_up_fixture_loads():
    """Step 476's fixture: its place, colours, words, liquids and three rows."""
    t = T.load_theme(FIXTURE)
    assert (t.name, t.place) == ("made_up", 1000)
    assert t.colours_hold == "every zone" and t.tint is None
    assert dict(t.colours) == {
        "floor": ((61, 97, 143), "made-up floor slab, chalk test marks"),
        "wall": ((53, 119, 167), "made-up wall block, painted test bands"),
    }
    assert t.colours["floor"].rgb == (61, 97, 143)
    assert t.colours["wall"].words == "made-up wall block, painted test bands"
    assert dict(t.liquids) == {"water": "mana"}
    assert [(s.surface, s.family) for s in t.surfaces] == [
        ("wall", "dressed_stone"), ("floor", "polished"), ("ceiling", "vault")]
    assert t.rows()[0] == {"theme": "made_up", "surface": "wall", "family": "dressed_stone",
                           "params": {"jitter": 0.25, "grain": 0.6, "frieze": "guilloche"}}
    # What it has beyond its colours (step 4): its water, its wood and the theme it sits beside.
    # It names no flag, profile, pool or theme it stands against: the absent values hold.
    assert (t.islands, t.lava, t.sump_slime, t.torchlit, t.dug, t.races_dig, t.rock_ground) == (
        False, False, False, True, False, False, False)
    assert t.wood == ("planks", (47, 113, 89)) and t.beside == ("fortress",)
    assert (t.profile, t.against, t.pools) == (None, (), ())


def test_a_row_keeps_its_params_as_the_file_gives_them(tmp_path):
    """Key order and each number's kind: a recipe's parameters reach the picture's cache key."""
    path = _write(tmp_path, "kinds", 'place = 5\n[[surfaces]]\nsurface = "floor"\nfamily = "f"\n'
                                     'params = { z = 1, a = 1.0, m = [72, 48] }\n'
                                     '[[surfaces]]\nsurface = "wall"\nfamily = "g"\n')
    rows = T.load_theme(path).rows()
    assert list(rows[0]["params"]) == ["z", "a", "m"]
    assert type(rows[0]["params"]["z"]) is int and type(rows[0]["params"]["a"]) is float
    assert "params" not in rows[1]
    rows[0]["params"]["m"].append(1)                       # a caller's copy is its own
    assert T.load_theme(path).rows()[0]["params"]["m"] == [72, 48]


def test_the_hold_and_the_tint_are_read(tmp_path):
    path = _write(tmp_path, "wet", 'place = 5\ncolours_hold = "multi-District zones"\ntint = "water"\n')
    t = T.load_theme(path)
    assert (t.colours_hold, t.tint, dict(t.colours), t.surfaces) == (
        "multi-District zones", "water", {}, ())


_HAS = '''place = 7
islands = true
lava = true
sump_slime = true
torchlit = false
dug = true
races_dig = true
rock_ground = true
profile = "cave"
beside = ["tomb", "elsewhere"]
against = ["temple"]

[liquids]
water = "mana"
slime = "tar"

[wood]
painter = "planks"
rgb = [104, 78, 54]

[[pools]]
room = "ossuary"
form = "pool"
chance = 0.2

[[pools]]
room = "shrine"
form = "fissure"
chance = 1
'''


def test_what_a_theme_has_is_read(tmp_path):
    """Step 4's fields: the flags, the profile, the liquids, the wood, the pairs and the pools.
    A wood's colour is a tuple of whole numbers and a pool's chance the number as written."""
    t = T.load_theme(_write(tmp_path, "full", _HAS))
    assert (t.islands, t.lava, t.sump_slime, t.torchlit, t.dug, t.races_dig, t.rock_ground) == (
        True, True, True, False, True, True, True)
    assert t.profile == "cave"
    assert (t.beside, t.against) == (("tomb", "elsewhere"), ("temple",))
    assert dict(t.liquids) == {"water": "mana", "slime": "tar"}
    assert t.wood == ("planks", (104, 78, 54)) and t.wood.painter == "planks"
    assert type(t.wood.rgb) is tuple and all(type(x) is int for x in t.wood.rgb)
    assert t.pools == (("ossuary", "pool", 0.2), ("shrine", "fissure", 1))
    assert t.pools[0].room == "ossuary" and t.pools[1].form == "fissure"
    assert type(t.pools[0].chance) is float and type(t.pools[1].chance) is int


def test_a_site_wood_has_no_colour_and_a_plain_file_has_the_absent_values(tmp_path):
    t = T.load_theme(_write(tmp_path, "logs", 'place = 7\n[wood]\npainter = "crude_timber"\n'))
    assert t.wood == ("crude_timber", None)
    plain = T.load_theme(_write(tmp_path, "plain", "place = 8\n"))
    assert {f: getattr(plain, f) for f in T.FLAGS} == dict(T.FLAGS)
    assert T.FLAGS["torchlit"] is True and sum(T.FLAGS.values()) == 1
    assert (plain.profile, plain.wood, plain.beside, plain.against, plain.pools) == (
        None, None, (), (), ())
    assert T.LIQUIDS == ("water", "slime")


# -- folders ----------------------------------------------------------------------------------

def test_themes_come_out_by_place_then_name(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    _write(a, "zeta", _plain(20))
    _write(a, "beta", _plain(30))
    _write(b, "alpha", _plain(30))
    _write(b, "omega", _plain(10))
    assert [t.name for t in T.load_themes([a, b])] == ["omega", "zeta", "alpha", "beta"]
    assert T.load_themes([]) == ()


def test_two_files_of_one_name_are_refused(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    _write(a, "twin", _plain(1))
    _write(b, "twin", _plain(2))
    with pytest.raises(T.ThemeError) as err:
        T.load_themes([a, b])
    assert "twin" in str(err.value) and str(b / "twin.toml") in str(err.value)


def test_two_themes_with_one_tint_are_refused(tmp_path):
    _write(tmp_path, "one", 'place = 1\ntint = "ice"\n')
    _write(tmp_path, "two", 'place = 2\ntint = "ice"\n')
    with pytest.raises(T.ThemeError, match="tint"):
        T.load_themes([tmp_path])


def test_a_folder_that_is_not_there_is_refused(tmp_path):
    with pytest.raises(T.ThemeError, match="nowhere"):
        T.load_themes([tmp_path / "nowhere"])


def test_the_setting_names_more_folders(tmp_path, monkeypatch):
    """A folder named in the setting is read as well as the shipped one."""
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    shutil.copy(FIXTURE, a / FIXTURE.name)
    monkeypatch.setenv(T.THEMES_SETTING, os.pathsep.join([str(a), "", str(b)]))
    folders = T.theme_folders()
    assert folders[-2:] == (a, b)
    assert folders[:-2] == ((T.THEMES_DIR,) if T.THEMES_DIR.is_dir() else ())
    assert "made_up" in [t.name for t in T.load_themes(folders)]

    monkeypatch.delenv(T.THEMES_SETTING)
    assert T.theme_folders() == ((T.THEMES_DIR,) if T.THEMES_DIR.is_dir() else ())


def test_the_setting_is_the_one_the_add_theme_test_sets():
    assert T.THEMES_SETTING == "EQ_S3D_THEMES"
    assert T.THEMES_DIR == ROOT / "rules" / "themes"


# -- bad files --------------------------------------------------------------------------------

_ROW = '[[surfaces]]\nsurface = "wall"\nfamily = "brick"\n'

BAD = [
    # (case, the file's text, the field its message names)
    ("unknown top-level key", 'place = 1\nflags = ["wet"]\n', "flags"),
    ("no place", '[liquids]\nwater = "mana"\n', "place"),
    ("place not whole", "place = 1.5\n", "place"),
    ("place a truth value", "place = true\n", "place"),
    ("colour of four numbers", 'place = 1\n[colours.floor]\nrgb = [1, 2, 3, 4]\nwords = "w"\n',
     "colours.floor.rgb"),
    ("colour over 255", 'place = 1\n[colours.wall]\nrgb = [1, 2, 256]\nwords = "w"\n',
     "colours.wall.rgb"),
    ("colour not whole", 'place = 1\n[colours.wall]\nrgb = [1, 2, 3.5]\nwords = "w"\n',
     "colours.wall.rgb"),
    ("colour with no words", "place = 1\n[colours.floor]\nrgb = [1, 2, 3]\n", "colours.floor.words"),
    ("unknown key in a colour", 'place = 1\n[colours.floor]\nrgb = [1, 2, 3]\nwords = "w"\nhue = 3\n',
     "colours.floor.hue"),
    ("unknown role", 'place = 1\n[colours.roof]\nrgb = [1, 2, 3]\nwords = "w"\n', "colours.roof"),
    ("unknown hold", 'place = 1\ncolours_hold = "some zones"\n', "colours_hold"),
    ("tint not a name", "place = 1\ntint = 3\n", "tint"),
    ("unknown surface", 'place = 1\n[[surfaces]]\nsurface = "door"\nfamily = "brick"\n',
     "surfaces[0].surface"),
    ("row with no family", 'place = 1\n' + _ROW + '[[surfaces]]\nsurface = "floor"\n',
     "surfaces[1].family"),
    ("params not a table", 'place = 1\n' + _ROW + "params = 3\n", "surfaces[0].params"),
    ("unknown key in a row", 'place = 1\n' + _ROW + 'theme = "tomb"\n', "surfaces[0].theme"),
    ("liquid not a name", "place = 1\n[liquids]\nwater = 3\n", "liquids.water"),
    # what a theme has (step 4)
    ("a third kind of liquid", 'place = 1\n[liquids]\noil = "tar"\n', "liquids.oil"),
    ("flag a whole number", "place = 1\nislands = 1\n", "islands"),
    ("flag a word", 'place = 1\nlava = "yes"\n', "lava"),
    ("sump_slime not a truth value", "place = 1\nsump_slime = 0\n", "sump_slime"),
    ("torchlit not a truth value", 'place = 1\ntorchlit = "false"\n', "torchlit"),
    ("dug not a truth value", "place = 1\ndug = 0.5\n", "dug"),
    ("races_dig not a truth value", "place = 1\nraces_dig = []\n", "races_dig"),
    ("rock_ground not a truth value", 'place = 1\nrock_ground = "no"\n', "rock_ground"),
    ("profile not a plain name", 'place = 1\nprofile = "Cave Profile"\n', "profile"),
    ("profile not a name", "place = 1\nprofile = 3\n", "profile"),
    ("beside not a list", 'place = 1\nbeside = "tomb"\n', "beside"),
    ("beside names no plain name", 'place = 1\nbeside = ["tomb", "The Tomb"]\n', "beside[1]"),
    ("against names a number", "place = 1\nagainst = [3]\n", "against[0]"),
    ("its own name beside", 'place = 1\nbeside = ["bad_one"]\n', "beside[0]"),
    ("its own name against", 'place = 1\nagainst = ["tomb", "bad_one"]\n', "against[1]"),
    ("one name in both lists", 'place = 1\nbeside = ["tomb"]\nagainst = ["cave", "tomb"]\n',
     "against[1]"),
    ("wood with no painter", "place = 1\n[wood]\nrgb = [1, 2, 3]\n", "wood.painter"),
    ("wood painter not a plain name", 'place = 1\n[wood]\npainter = "Old Oak"\n', "wood.painter"),
    ("wood colour of two numbers", 'place = 1\n[wood]\npainter = "planks"\nrgb = [1, 2]\n',
     "wood.rgb"),
    ("wood colour over 255", 'place = 1\n[wood]\npainter = "planks"\nrgb = [1, 2, 300]\n',
     "wood.rgb"),
    ("wood colour not whole", 'place = 1\n[wood]\npainter = "planks"\nrgb = [1, 2, 3.0]\n',
     "wood.rgb"),
    ("unknown key in a wood", 'place = 1\n[wood]\npainter = "planks"\ngrain = 2\n', "wood.grain"),
    ("wood not a table", 'place = 1\nwood = "planks"\n', "wood"),
    ("pool of an unknown form", 'place = 1\n[[pools]]\nroom = "shrine"\nform = "lake"\nchance = 0.2\n',
     "pools[0].form"),
    ("pool with no form", 'place = 1\n[[pools]]\nroom = "shrine"\nchance = 0.2\n', "pools[0].form"),
    ("pool chance over 1", 'place = 1\n[[pools]]\nroom = "shrine"\nform = "pool"\nchance = 1.5\n',
     "pools[0].chance"),
    ("pool chance below 0", 'place = 1\n[[pools]]\nroom = "shrine"\nform = "pool"\nchance = -0.1\n',
     "pools[0].chance"),
    ("pool chance a truth value", 'place = 1\n[[pools]]\nroom = "shrine"\nform = "pool"\nchance = true\n',
     "pools[0].chance"),
    ("pool with no chance", 'place = 1\n[[pools]]\nroom = "shrine"\nform = "pool"\n', "pools[0].chance"),
    ("pool room not a plain name",
     'place = 1\n[[pools]]\nroom = "shrine"\nform = "pool"\nchance = 0.2\n'
     '[[pools]]\nroom = "Inner Sanctum"\nform = "pool"\nchance = 0.2\n', "pools[1].room"),
    ("unknown key in a pool", 'place = 1\n[[pools]]\nroom = "shrine"\nform = "pool"\nchance = 0.2\ntheme = "tomb"\n',
     "pools[0].theme"),
    ("pools not rows", "place = 1\npools = [1]\n", "pools"),
]


@pytest.mark.parametrize("text, field", [b[1:] for b in BAD], ids=[b[0] for b in BAD])
def test_a_bad_file_is_refused_by_file_and_field(tmp_path, text, field):
    path = _write(tmp_path, "bad_one", text)
    with pytest.raises(T.ThemeError) as err:
        T.load_theme(path)
    assert str(path) in str(err.value)
    assert f": {field}: " in str(err.value), str(err.value)


def test_a_file_that_is_not_toml_or_not_named_as_a_theme_is_refused(tmp_path):
    with pytest.raises(T.ThemeError, match="broken.toml"):
        T.load_theme(_write(tmp_path, "broken", "place = \n"))
    with pytest.raises(T.ThemeError, match="name"):
        T.load_theme(_write(tmp_path, "Bad-Name", "place = 1\n"))
    assert issubclass(T.ThemeError, ValueError)


# -- the shipped files (rules/themes/) ----------------------------------------------------------

#: The one written pin of the shipped themes and their order. The list of themes is built
#: from the files (step 484), so a shipped file whose ``place`` moves must fail here by name.
_SHIPPED = ("fortress", "war_city", "warren", "temple", "tomb", "wizard_lair", "corrupted_sanctum",
            "mine_delve", "sunken_ruin", "lava_forge", "ice_keep", "cave")


def _shipped():
    return T.load_themes([T.THEMES_DIR])


def test_the_shipped_themes_by_place_are_the_list_of_themes():
    """The shipped files, by ``place``, are the pinned names at places 10, 20, ... 120, and the
    list of themes is the files' names (``ai.schema`` builds it from ``themes()``)."""
    from ai.schema import VALID_DUNGEON_THEMES
    shipped = _shipped()
    assert tuple(t.name for t in shipped) == _SHIPPED
    assert [t.place for t in shipped] == [10 * (i + 1) for i in range(len(_SHIPPED))]
    assert isinstance(VALID_DUNGEON_THEMES, list)
    assert VALID_DUNGEON_THEMES == [t.name for t in T.themes()]
    assert [t.name for t in T.themes() if t.path.parent == T.THEMES_DIR] == list(_SHIPPED)


def test_the_shipped_files_hold_the_palette_tables_values():
    """Every colour and word, which table each theme is in, and each tint's theme."""
    from generators import semantics as S
    shipped = {t.name: t for t in _shipped()}
    every = {n for n, t in shipped.items() if t.colours_hold == "every zone"}
    assert every == set(S._THEME_PALETTES)
    assert set(shipped) - every == set(S._DISTRICT_PALETTES)
    for name, t in shipped.items():
        assert list(t.colours) == ["floor", "wall"], name
        assert {r: tuple(c) for r, c in t.colours.items()} == S.PURPOSE_PALETTES[name], name
    tints = {t.tint: t.name for t in shipped.values() if t.tint}
    assert tints == {"lava": "lava_forge", "ice": "ice_keep", "water": "sunken_ruin"}
    for tint, name in tints.items():
        assert S._TINT_PALETTES[tint] == S._THEME_PALETTES[name]


def test_the_shipped_files_rows_are_the_recipes_the_themes_resolve_to():
    """Each row of a theme's file is the recipe its material resolves to: the row's family,
    found by theme, with the row's parameters over the family's own."""
    from generators.textures.recipes import load_recipes
    book = load_recipes()
    shipped = _shipped()
    counts = {t.name: len(t.surfaces) for t in shipped if t.surfaces}
    assert counts == {"fortress": 3, "war_city": 3, "warren": 3, "temple": 3, "tomb": 3,
                      "wizard_lair": 3, "corrupted_sanctum": 3, "mine_delve": 3, "sunken_ruin": 3, "lava_forge": 2, "ice_keep": 2, "cave": 2}
    for t in shipped:
        assert len({s.surface for s in t.surfaces}) == len(t.surfaces), t.name
        for row in t.rows():
            got = book.resolve(f"{t.name}_{row['surface']}")
            want = {**book.families[row["family"]], **row.get("params", {})}
            assert (got.family, got.source) == (row["family"], "theme"), (t.name, row)
            assert got.params == want and repr(got.params) == repr(want), (t.name, row)


def _roles_lacking(found):
    """{role: the themes of ``found`` that don't list it}, over every role any of them lists;
    empty when every theme lists the same roles."""
    roles = dict.fromkeys(role for t in found for role in t.colours)
    lacking = {role: [t.name for t in found if role not in t.colours] for role in roles}
    return {role: names for role, names in lacking.items() if names}


def test_every_shipped_theme_lists_every_colour_role_any_of_them_lists(tmp_path):
    """Phase 4d step 7: the roles are taken from the shipped files (the union of every file's
    ``colours``), so no role is named here. Each has three whole numbers 0 to 255 and words. A
    role given to one theme fails until all have it: shown on a copy of the files."""
    shipped = _shipped()
    assert any(t.colours for t in shipped)
    assert _roles_lacking(shipped) == {}
    for t in shipped:
        for role, (rgb, words) in t.colours.items():
            assert len(rgb) == 3 and all(type(x) is int and 0 <= x <= 255 for x in rgb), (t.name, role)
            assert isinstance(words, str) and words.strip(), (t.name, role)
    # It can fail: one more role in one file of a copy leaves every other theme lacking it.
    for t in shipped:
        shutil.copy(t.path, tmp_path)
    role = next(r for r in T.ROLES if not any(r in t.colours for t in shipped))
    one = shipped[0].name
    with open(tmp_path / f"{one}.toml", "a", encoding="utf-8") as f:
        f.write(f'\n[colours.{role}]\nrgb = [1, 2, 3]\nwords = "one more role"\n')
    assert _roles_lacking(T.load_themes([tmp_path])) == {role: [n for n in _SHIPPED if n != one]}


#: The surfaces a shipped theme's file has no row for: each takes the recipe file's fallback
#: for that surface, but a ceiling under a natural wall takes the wall's recipe. 3 of the 36. A row added to a theme file, or dropped from one, edits
#: this pin in the same commit. It pins which rows exist, never what a row says.
_NO_ROW = {
    "lava_forge": ("ceiling",),
    "ice_keep": ("ceiling",),
    "cave": ("ceiling",),
}


def test_every_surface_of_every_shipped_theme_has_a_recipe():
    """Phase 4d step 7: every surface of every shipped theme resolves to a recipe of a family
    the book has. Where the theme's file has the row, the recipe is found by theme and is the
    row's family; where it has none, the recipe is the book's fallback for that surface (a
    ceiling whose wall is natural takes the wall's, S-493), and which those are is pinned by
    name."""
    from generators.textures.recipes import NATURAL, load_recipes
    book = load_recipes()
    shipped = _shipped()
    no_row = {}
    for t in shipped:
        rows = {s.surface: s.family for s in t.surfaces}
        for surface in T.SURFACES:
            got = book.resolve(f"{t.name}_{surface}")
            assert got is not None and got.family in book.families, (t.name, surface)
            if surface in rows:
                assert (got.source, got.family) == ("theme", rows[surface]), (t.name, surface)
            else:
                no_row.setdefault(t.name, []).append(surface)
                wall = book.resolve(f"{t.name}_wall")
                if surface == "ceiling" and wall.family in NATURAL:
                    assert got == wall, (t.name, surface)
                    continue
                assert (got.source, got.family) == ("fallback", book.fallback[surface]), (t.name, surface)
                assert got.params == book.families[got.family], (t.name, surface)
    assert {name: tuple(surfaces) for name, surfaces in no_row.items()} == _NO_ROW
    assert (sum(map(len, no_row.values())), len(shipped) * len(T.SURFACES)) == (3, 36)


# -- the themes with stone of their own (S-496) ----------------------------------------------

#: The themes that have walls, floors and roofs of their own since S-496.
_OWN_STONE = ("mine_delve", "warren", "war_city", "corrupted_sanctum")


@pytest.mark.parametrize("seed", (1, 2, 3))
@pytest.mark.parametrize("theme", _OWN_STONE)
def test_a_theme_with_its_own_stone_builds_in_it(theme, seed):
    """S-496-Req-1: in a zone of the theme (graph layout, 16 rooms) no wall, floor or roof is
    the plain dungeon's, and each of the theme's three surfaces is there, drawn by its row."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import pack_baseline
    from generators.textures.recipes import load_recipes
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme,
                                   "layout": "graph", "room_count": 16})
    built = pack_baseline.mesh_materials(plan_to_spec(plan, seed=seed))
    assert [m for m in built if m.startswith("dungeon_") and m.endswith(("_wall", "_floor", "_ceiling"))] == []
    book = load_recipes()
    for surface in T.SURFACES:
        assert f"{theme}_{surface}" in built
        assert book.resolve(f"{theme}_{surface}").source == "theme", surface


def test_every_shipped_theme_has_surfaces_of_its_own():
    """A theme with no ``[[surfaces]]`` of its own would wear the plain dungeon's pictures."""
    assert [t.name for t in _shipped() if not t.surfaces] == []


def test_the_shipped_files_name_each_pair_on_both_sides():
    """A pair holds when either file names it; the shipped files name it in both, so each file
    reads whole. No pair is both beside and against."""
    shipped = {t.name: t for t in _shipped()}
    for key in ("beside", "against"):
        for name, t in shipped.items():
            listed = getattr(t, key)
            assert len(set(listed)) == len(listed), (name, key)
            for other in listed:
                assert other in shipped, (name, key, other)
                assert name in getattr(shipped[other], key), f"{other}.toml: {key} lacks {name!r}"
    for name, t in shipped.items():
        for other in t.beside:
            assert other not in t.against and name not in shipped[other].against, (name, other)

def test_the_rule_editor_lists_and_checks_every_theme_file():
    from generators import rule_schema
    listed = {f.path: f.family for f in rule_schema.rule_files()}
    for t in _shipped():
        rel = f"themes/{t.name}.toml"
        assert listed.get(rel) == "themes"
        assert rule_schema.check_text(rel, (T.THEMES_DIR / f"{t.name}.toml").read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("old, new, field", [
    ("rgb = [85, 82, 78]", "rgb = [85, 82, 78, 255]", "colours.floor.rgb"),
    ('family = "vault"', 'family = "vaults"', "surfaces[2].family"),
    ("block = [48, 48]", "blok = [48, 48]", "surfaces[0].params"),
    ('colours_hold = "every zone"', 'colours_hold = "every zone"\ntint = "water"', "tint"),
], ids=["a colour of four numbers", "a family the recipe file doesn't have",
        "a parameter its family doesn't have", "a tint another theme has"])
def test_the_family_check_refuses_a_bad_theme_file(old, new, field):
    from generators import rule_schema
    text = (T.THEMES_DIR / "tomb.toml").read_text(encoding="utf-8")
    assert old in text
    errors = rule_schema.check_text("themes/tomb.toml", text.replace(old, new, 1))
    assert errors and any(field in e for e in errors), errors


@pytest.mark.parametrize("more, field", [
    ('[liquids]\nwater = "soup"\n', "liquids.water"),
    ('[liquids]\nslime = "lava"\n', "liquids.slime"),
    ('[wood]\npainter = "oak"\n', "wood.painter"),
    ('[wood]\npainter = "planks"\n', "wood.rgb"),
    ('[wood]\npainter = "crude_timber"\nrgb = [96, 76, 56]\n', "wood.rgb"),
    ('profile = "tomb"\n', "profile"),
    ('[[pools]]\nroom = "bathhouse"\nform = "pool"\nchance = 0.2\n', "pools[0].room"),
], ids=["a look that is no painted liquid", "lava is not a zone's slime",
        "a painter that is neither planks nor a Site material", "planks with no colour",
        "a Site material with a colour", "a profile that is no style profile",
        "a pool whose room is no room type"])
def test_the_family_check_refuses_what_the_generators_do_not_know(tmp_path, more, field):
    """What the loader leaves to the rule editor's check: a look, a painter, a profile and a
    pool's room are held to the names the generators know."""
    from generators import rule_schema
    plain = "place = 50\n"
    assert rule_schema.check_text("themes/tomb.toml", plain) == []
    assert T.load_theme(_write(tmp_path, "tomb", plain + more)) is not None        # the loader takes each
    errors = rule_schema.check_text("themes/tomb.toml", plain + more)
    assert errors and any(f": {field}: " in e for e in errors), errors


def test_the_family_check_takes_what_a_theme_has():
    from generators import rule_schema, theme_rules
    assert rule_schema.check_text("themes/cave.toml", _HAS.replace("place = 7", "place = 120")
                                  .replace(', "elsewhere"', "")) == []
    # a theme named beside that no file is: not this check's to refuse
    assert rule_schema.check_text("themes/tomb.toml", 'place = 50\nbeside = ["elsewhere"]\n') == []
    assert theme_rules.style_profiles() == ("cave", "city", "dungeon", "outdoor")

# -- who leans on a default (step 5) ------------------------------------------------------------


def test_the_shipped_themes_lean_on_these_defaults():
    """Step 481: which shipped theme has no row in which table keyed by theme. A shipped theme
    that loses a row (its purposes table, say, and would be built with the default theme's
    rooms) shows here by name."""
    from generators import theme_rules
    shipped = tuple(t.name for t in T.load_themes([T.THEMES_DIR]))
    assert shipped == _SHIPPED
    assert [t.name for t in theme_rules.THEME_TABLES] == [
        "purposes", "topology", "doorways", "scales", "decor weights", "decor layers", "decor sets",
        "lights"]
    assert all(t.no_row and (theme_rules.RULES_DIR / t.file).is_file() for t in theme_rules.THEME_TABLES)
    assert theme_rules.leaning(names=shipped) == {
        "purposes": (), "topology": (), "doorways": (), "scales": (), "lights": (),
        "decor weights": ("tomb", "cave"),
        "decor layers": tuple(n for n in _SHIPPED if n not in ("tomb", "cave", "warren")),
        "decor sets": tuple(n for n in _SHIPPED if n != "warren"),
    }


def test_a_name_with_no_row_leans_on_every_default():
    from generators import theme_rules
    out = theme_rules.leaning(names=("nobody", "tomb"))
    assert set(out) == {t.name for t in theme_rules.THEME_TABLES}
    assert all(names[0] == "nobody" for names in out.values()), out
    # A key beside the themes' rows is no theme's row: "default" and "races" lean too.
    out = theme_rules.leaning(names=("default", "races"))
    assert all(names == ("default", "races") for names in out.values()), out
