"""The list of themes comes from the theme files (re-architecture phase 4d, step 6).

``ai.schema.VALID_DUNGEON_THEMES`` is built from ``ai.themes.themes()`` when ``ai/schema.py``
loads, and every reader takes that one list. Four things are held here, and no zone is built:

1. the list is the files' names, a ``list``, and ``ai/schema.py`` writes no theme's name out;
2. the web page's Theme list (``/api/controls``) and the command line's choices are the shipped
   files' names in the order of their ``place``;
3. the GitHub Pages bundle takes every shipped theme file (its own skip rule; it is not built);
4. in a fresh process whose ``EQ_S3D_THEMES`` names a folder with one more theme file, every
   reader of the list holds that theme, last, and each rule-file check takes the shipped file's
   data with one row added under its name.

The fourth is a new process because modules take the list when they load: a patch here would
test the patch (as ``tests/test_add_theme.py``, which builds the zone). ``tests/conftest.py``
drops the setting, so this process sees the shipped themes whatever the caller's shell holds.
Slice: ``docs/pillars/P-9-engineering/slices/S-484-theme-list``.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ai import themes as T

ROOT = Path(__file__).resolve().parent.parent          # this checkout, a worktree's own
FIXTURE = ROOT / "tests" / "fixtures" / "themes" / "made_up.toml"

#: Settings of the caller's that the child process does not take (as the "add one theme" test).
_DROPPED = ("EQ_S3D_PACKS", "EQ_S3D_TEXTURE_PROVIDER", T.THEMES_SETTING)

#: A name no theme file has: each rule-file check must refuse the same row under it.
NOBODY = "no_such_theme"


def _shipped_names():
    return [t.name for t in T.load_themes([T.THEMES_DIR])]


def quoted_themes(text: str, names) -> list:
    """The lines of ``text`` that hold one of ``names`` in quotes, as ``line <n>: <the line>``."""
    quoted = re.compile("|".join(f"[\"']{re.escape(n)}[\"']" for n in names))
    return [f"line {i}: {ln.strip()}" for i, ln in enumerate(text.splitlines(), 1) if quoted.search(ln)]


def _theme_option(parser):
    """The ``--dungeon-theme`` option of ``main``'s ``generate`` command."""
    import argparse
    for act in parser._actions:
        if isinstance(act, argparse._SubParsersAction):
            return next(a for a in act.choices["generate"]._actions if a.dest == "dungeon_theme")
    raise AssertionError("main has no generate command")


# -- 1. the list is the files -------------------------------------------------------------------

def test_the_list_is_the_theme_files_and_no_name_is_written_out():
    from ai import schema
    assert isinstance(schema.VALID_DUNGEON_THEMES, list)
    assert schema.VALID_DUNGEON_THEMES == [t.name for t in T.themes()]
    names = _shipped_names()
    assert len(names) >= 12
    assert quoted_themes('x = ["%s"]\n' % names[0], names) == ['line 1: x = ["%s"]' % names[0]]
    written = quoted_themes(Path(schema.__file__).read_text(encoding="utf-8"), names)
    assert not written, "ai/schema.py writes a theme's name out:\n" + "\n".join(written)


# -- 2. the page's list and the command line's --------------------------------------------------

def test_the_pages_theme_list_is_the_shipped_files_by_place():
    from fastapi.testclient import TestClient
    import main
    import server.app as app_mod
    names = _shipped_names()
    got = TestClient(app_mod.app).get("/api/controls").json()
    assert got["dungeon_theme"]["values"] == names
    assert all(got["words"].get(n) for n in names), got["words"]
    assert list(_theme_option(main.build_parser()).choices) == [""] + names


# -- 3. the Pages bundle ------------------------------------------------------------------------

def test_the_pages_bundle_takes_every_shipped_theme_file():
    """``scripts/build_pages.py`` zips every file under ``PY_DIRS`` that its skip rule keeps;
    the page's Python reads the theme files from that bundle."""
    from scripts import build_pages as B
    files = sorted(T.THEMES_DIR.glob("*.toml"))
    assert [f.stem for f in files] == sorted(_shipped_names())
    for path in files:
        rel = path.relative_to(B.ROOT)
        assert rel.parts[0] in B.PY_DIRS, rel
        assert not B.SKIP_DIRS.intersection(rel.parts) and path.suffix not in B.SKIP_SUFFIXES, rel


# -- 4. every reader, in a fresh process --------------------------------------------------------

#: Run with ``-c`` from the repository root: argv is ``readers`` or ``list``, the theme's name
#: and a folder to write rule files in. It patches nothing. Its last line is ``RESULT <json>``.
DRIVER = r'''
import copy, json, shutil, sys, tomllib
from pathlib import Path

mode, THEME, NOBODY, tmp = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
import ai.schema as schema
out = {"list": list(schema.VALID_DUNGEON_THEMES)}


def text_of(path):
    return Path(path).read_text(encoding="utf-8")


def put(name, file, text):
    path = tmp / name / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def once(text, old, new):
    assert text.count(old) == 1, f"{old!r} stands {text.count(old)} times"
    return text.replace(old, new)


def purposes(name):
    from generators.purposes import PURPOSES_FILE, parse_purposes
    from generators.semantics import ROOM_TYPES
    data = tomllib.loads(text_of(PURPOSES_FILE))
    data["purposes"][name] = copy.deepcopy(data["purposes"][data["default"]])
    return name in parse_purposes(data, tuple(ROOM_TYPES)).themes


def scales(name):
    from generators.room_scales import SCALES_FILE, load_scales
    row = f"\n[themes.{name}]\nfinish = {{ peak = 7, spread = 3 }}\n"
    return name in load_scales(put(name, "scales.toml", text_of(SCALES_FILE) + row)).themes


def decor(name):
    from generators.decor import rules as D
    folder = tmp / name / "decor"
    shutil.copytree(D.DECOR_DIR, folder)
    layer = sorted(p.stem for p in (folder / D.LAYERS_DIR).glob("*.toml"))[0]
    for file, change in (
            ("rooms.toml", lambda t: t + f"\n[weights.themes.{name}]\nlight = 1.5\n"),
            ("sets.toml", lambda t: once(t, "\n[themes]\n", f'\n[themes]\n{name} = ["goblin"]\n')),
            (D.THEMES_FILE, lambda t: f'{name} = {{ layers = ["{layer}"] }}\n' + t)):
        (folder / file).write_text(change(text_of(folder / file)), encoding="utf-8")
    rules = D.load_decor(folder)
    return (name in rules.weights["themes"] and rules.sets.themes[name] == ("goblin",)
            and D.load_decor_themes(folder).themes[name] == (layer,))


def theme_map(name):
    from generators.topology import ruleset
    file = ruleset.TOPOLOGY_DIR / "themes.toml"
    row = f'\n{name} = {{ base = "classic_eq" }}\n\n[races]\n'
    path = put(name, "themes.toml", once(text_of(file), "\n[races]\n", row))
    return name in ruleset.load_theme_map(path).entries


def doors(name):
    from generators import doors as M
    row = f'\n[themes]\n{name} = {{ zones = ["befallen"], kin = ["{schema.VALID_DUNGEON_THEMES[0]}"] }}\n'
    return name in M.load_door_themes(put(name, "doors.toml", once(text_of(M.THEMES), "\n[themes]\n", row)))


def tags(name):
    from generators.tags import TAGS_FILE, parse_tags
    data = tomllib.loads(text_of(TAGS_FILE))
    tag = next(n for n, t in data["tags"].items() if t.get("implied_by", {}).get("themes"))
    data["tags"][tag]["implied_by"]["themes"].append(name)
    return name in parse_tags(data).tags[tag].themes


if mode == "readers":
    import argparse
    import main
    import server.app as app
    from generators import rule_registry, rule_schema
    from generators.topology import ruleset
    out["when"] = list(ruleset._WHEN_TEXT["theme"])
    out["core"] = list(rule_registry.core_names()["theme"])
    out["recipes"] = next(f["values"] for f in rule_schema.room_recipes_schema()["item"]["line"]
                          if f["key"] == "themes")
    out["scales"] = next(s["names"] for s in rule_schema.room_scales_schema()["sections"]
                         if s["key"] == "themes")
    listing = app.list_controls()
    out["page"] = listing["dungeon_theme"]["values"]
    out["words"] = listing["words"].get(THEME)
    out["controls"] = list(app._CONTENT_CONTROLS["dungeon_theme"])
    sub = next(a for a in main.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    out["choices"] = list(next(a for a in sub.choices["generate"]._actions
                               if a.dest == "dungeon_theme").choices)
    out["checks"] = {}
    for check in (purposes, scales, decor, theme_map, doors, tags):
        got = {}
        for who, name in (("theme", THEME), ("nobody", NOBODY)):
            try:
                got[who] = check(name)
            except Exception as err:
                got[who] = f"{type(err).__name__}: {err}"
        out["checks"][check.__name__] = got
print("RESULT " + json.dumps(out))
'''


def _child(mode: str, tmp_path: Path, themes_folder=None) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in _DROPPED}
    if themes_folder is not None:
        env[T.THEMES_SETTING] = str(themes_folder)
    work = tmp_path / f"rules_{mode}"
    work.mkdir()
    run = subprocess.run([sys.executable, "-c", DRIVER, mode, FIXTURE.stem, NOBODY, str(work)],
                         cwd=ROOT, env=env, capture_output=True, text=True)
    assert run.returncode == 0, f"the child stopped:\n{run.stdout}\n{run.stderr}"
    return json.loads(run.stdout.strip().splitlines()[-1].removeprefix("RESULT "))


def test_every_reader_holds_a_settings_theme_in_a_fresh_process(tmp_path):
    themes = tmp_path / "themes"
    themes.mkdir()
    shutil.copy(FIXTURE, themes / FIXTURE.name)
    name, shipped = FIXTURE.stem, _shipped_names()
    assert name not in shipped and T.load_theme(FIXTURE).place > max(
        t.place for t in T.load_themes([T.THEMES_DIR]))

    # Without the setting the same child's list is the shipped themes.
    assert _child("list", tmp_path)["list"] == shipped

    got = _child("readers", tmp_path, themes)
    with_it = shipped + [name]
    for reader in ("list", "when", "core", "recipes", "scales", "page", "controls"):
        assert got[reader] == with_it, f"{reader}: {got[reader]}"
    assert got["choices"] == [""] + with_it
    assert got["words"], "the listing has no plain words for the theme"

    # Each rule-file check takes the shipped data with one row under the theme's name, and
    # refuses the same row under a name no file has: so it is the list that lets the row in.
    assert set(got["checks"]) == {"purposes", "scales", "decor", "theme_map", "doors", "tags"}
    for check, res in got["checks"].items():
        assert res["theme"] is True, f"{check} did not take the theme's row: {res['theme']}"
        refused = res["nobody"]
        assert isinstance(refused, str) and refused.startswith("RuleSetError") and NOBODY in refused, (
            f"{check} did not refuse the row under {NOBODY!r}: {refused}")
