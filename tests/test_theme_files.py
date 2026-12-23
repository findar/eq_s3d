"""Theme files and their loader (``ai/themes.py``; re-architecture phase 4d, step 3).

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

def _shipped():
    return T.load_themes([T.THEMES_DIR])


def test_the_shipped_themes_by_place_are_the_list_of_themes():
    """The files' places give the list's order. (Phase 4d step 6 turns this round: the list
    is then built from the files.)"""
    from ai.schema import VALID_DUNGEON_THEMES
    shipped = _shipped()
    assert [t.name for t in shipped] == list(VALID_DUNGEON_THEMES)
    assert [t.place for t in shipped] == [10 * (i + 1) for i in range(len(shipped))]
    assert [t.name for t in T.themes() if t.path.parent == T.THEMES_DIR] == list(VALID_DUNGEON_THEMES)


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
    assert counts == {"fortress": 3, "temple": 3, "tomb": 3, "wizard_lair": 3, "sunken_ruin": 3,
                      "lava_forge": 2, "ice_keep": 2, "cave": 2}
    for t in shipped:
        assert len({s.surface for s in t.surfaces}) == len(t.surfaces), t.name
        for row in t.rows():
            got = book.resolve(f"{t.name}_{row['surface']}")
            want = {**book.families[row["family"]], **row.get("params", {})}
            assert (got.family, got.source) == (row["family"], "theme"), (t.name, row)
            assert got.params == want and repr(got.params) == repr(want), (t.name, row)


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