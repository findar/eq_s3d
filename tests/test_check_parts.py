"""scripts/check_parts.py: every form of import is seen, a new violation or a module
with no part fails, and the recorded list only shrinks (S-461 task 1). A string constant that
is a theme's name fails unless the map records it, with a count that fails both ways and a
reason (S-485 task 1); the themes here are made up, so no test names a shipped one."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "check_parts", Path(__file__).resolve().parent.parent / "scripts" / "check_parts.py")
check_parts = importlib.util.module_from_spec(_SPEC)
sys.modules["check_parts"] = check_parts   # dataclasses look the module up
_SPEC.loader.exec_module(check_parts)

MAP = """folders = ["pkg"]

# ==== Recorded violations.
# Kept note.
violations = [
    "pkg.low -> pkg.high",
]

[parts.low]
may_import = []
modules = ["pkg", "pkg.low"]  # kept too

[parts.high]
may_import = ["low"]
modules = ["pkg.high", "pkg.sub", "pkg.sub.leaf"]
"""


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "pkg" / "sub").mkdir(parents=True)
    for name, text in {
        "__init__.py": "X = 1\n",
        "low.py": "def f():\n    from . import high\n",
        "high.py": "import os\nfrom pkg.low import f\n",
        "sub/__init__.py": "",
        "sub/leaf.py": "from ..low import f\n",
    }.items():
        (tmp_path / "pkg" / name).write_text(text, encoding="utf-8")
    (tmp_path / "parts.toml").write_text(MAP, encoding="utf-8")
    return tmp_path


def run(tree, *flags):
    return check_parts.main(["--root", str(tree), "--map", str(tree / "parts.toml"), *flags])


def test_the_repo_passes(capsys):
    assert check_parts.main([]) == 0, capsys.readouterr().out


def test_recorded_violation_passes(tree, capsys):
    assert run(tree) == 0
    assert "1 recorded violations" in capsys.readouterr().out


@pytest.mark.parametrize("source, target", [
    ("import pkg.high", "pkg.high"),
    ("from pkg import high", "pkg.high"),
    ("from . import high", "pkg.high"),
    ("from .high import thing", "pkg.high"),
    ("from .sub import leaf", "pkg.sub.leaf"),
    ("from .sub import a_name", "pkg.sub"),
    ("from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from .high import T", "pkg.high"),
    ("def f():\n    from .high import thing", "pkg.high"),
])
def test_every_form_of_import_is_a_new_violation(tree, capsys, source, target):
    (tree / "pkg" / "new.py").write_text(source + "\n", encoding="utf-8")
    map_file = tree / "parts.toml"
    map_file.write_text(MAP.replace('"pkg.low"]', '"pkg.low", "pkg.new"]'), encoding="utf-8")
    assert run(tree) == 1
    assert f"NEW   pkg.new -> {target} " in capsys.readouterr().out
    assert run(tree, "--write") == 1, "--write must not record a new violation"
    assert run(tree, "--record-new") == 0


def test_relative_import_inside_a_package_file(tree, capsys):
    (tree / "pkg" / "__init__.py").write_text("from .high import thing\n", encoding="utf-8")
    assert run(tree) == 1
    assert "NEW   pkg -> pkg.high " in capsys.readouterr().out


def test_module_with_no_part_fails(tree, capsys):
    (tree / "pkg" / "stray.py").write_text("", encoding="utf-8")
    assert run(tree) == 1
    assert "pkg.stray has no part" in capsys.readouterr().out


def test_a_folder_not_in_the_map_fails(tree, capsys):
    """A new part's folder is checked from its first module, or the check would pass over it."""
    folder = tree / "scene"
    folder.mkdir()
    (folder / "api.py").write_text("import json\n", encoding="utf-8")
    assert run(tree) == 1
    assert "scene/ holds modules" in capsys.readouterr().out


def test_a_violation_that_went_fails_until_its_line_goes(tree, capsys):
    (tree / "pkg" / "low.py").write_text("", encoding="utf-8")
    assert run(tree) == 1
    assert "GONE  pkg.low -> pkg.high" in capsys.readouterr().out
    assert run(tree, "--write") == 0
    left = (tree / "parts.toml").read_text(encoding="utf-8")
    assert left == MAP.replace('    "pkg.low -> pkg.high",\n', "")


# -- a theme's name in code (S-485 task 1) -----------------------------------------------------

# The made-up tree's themes are the files of its own ``themes/`` folder: gloomhall and ashpit.
# ``pkg.high`` holds one recorded constant, the name of something else there.
THEME_KEYS = 'theme_files = "themes"\ntheme_also = ["top.py"]\n'
THEME_TABLE = """
# Kept note on the recorded names.
[[theme_names]]
module = "pkg.high"
name = "gloomhall"
count = 1
what = "a room type's name"  # kept
"""
THEME_MAP = THEME_KEYS + MAP + THEME_TABLE
HIGH = 'import os\nfrom pkg.low import f\nROOMS = {"gloomhall": 1}\n'


@pytest.fixture
def themed(tree):
    (tree / "themes").mkdir()
    for name in ("gloomhall", "ashpit"):
        (tree / "themes" / f"{name}.toml").write_text("not read\n", encoding="utf-8")
    (tree / "top.py").write_text("X = 1\n", encoding="utf-8")
    (tree / "pkg" / "high.py").write_text(HIGH, encoding="utf-8")
    (tree / "parts.toml").write_text(THEME_MAP, encoding="utf-8")
    return tree


def test_a_recorded_theme_name_passes(themed, capsys):
    assert run(themed, "--list") == 0
    out = capsys.readouterr().out
    assert "2 theme names looked for; 1 recorded names (1 constants), 0 of them" in out
    assert "theme name 'gloomhall' in pkg.high: 1 recorded (pkg/high.py line 3): a room type's name" in out


@pytest.mark.parametrize("file, module, source, names", [
    ("pkg/low.py", "pkg.low", 'def g(theme):\n    if theme == "ashpit":\n        return 1\n', ["ashpit"]),
    ("pkg/sub/leaf.py", "pkg.sub.leaf", 'T = {"ashpit": 2}\n', ["ashpit"]),
    ("pkg/low.py", "pkg.low", "T = 'gloomhall'\n", ["gloomhall"]),          # recorded in another module only
    ("pkg/low.py", "pkg.low", 'T = "ashpit, gloomhall".split(", ")\n', ["ashpit", "gloomhall"]),
    ("pkg/low.py", "pkg.low", 'T = f"ashpit"\n', ["ashpit"]),
    ("top.py", "top", 'def g(t="ashpit"):\n    pass\n', ["ashpit"]),       # a file of theme_also
], ids=["a comparison", "a table's key", "recorded elsewhere", "a list of names in one string",
        "a piece of an f-string", "a file beside the folders"])
def test_a_theme_name_in_code_fails(themed, capsys, file, module, source, names):
    path = themed / file
    path.write_text(path.read_text(encoding="utf-8") + source, encoding="utf-8")
    before = (themed / "parts.toml").read_bytes()
    assert run(themed) == 1
    out = capsys.readouterr().out
    for name in names:
        assert f"NAME  {module} holds the theme name {name!r} 1 times, 0 recorded ({file} line" in out
    for flag in ("--write", "--record-new"):
        assert run(themed, flag) == 1, f"{flag} must not record a theme's name"
    assert (themed / "parts.toml").read_bytes() == before


@pytest.mark.parametrize("source", [
    '"""gloomhall"""\n',                                       # a module's docstring
    'def g():\n    """ashpit"""\n',
    'X = 1\n"ashpit"\n',                                       # a note under an assignment
    '# if theme == "ashpit":\n',
    "E = 'when = { theme = \"ashpit\" }'\n",                  # example text in a message
    'W = "rough ashpit rock"\n',
    'def g(t):\n    return f"{t} ashpit walls"\n',
    'W = "ash" + "pit"\n',                                     # built at run time: not seen
], ids=["a docstring", "a function's docstring", "a string that is a statement", "a comment",
        "example text", "words of a material", "an f-string with more in it", "built at run time"])
def test_what_is_no_theme_name_passes(themed, capsys, source):
    (themed / "pkg" / "sub" / "leaf.py").write_text(source + "from ..low import f\n", encoding="utf-8")
    assert run(themed) == 0, capsys.readouterr().out


def test_one_more_than_recorded_fails_and_one_fewer_fails(themed, capsys):
    high = themed / "pkg" / "high.py"
    high.write_text(HIGH + 'MORE = {"gloomhall": 2}\n', encoding="utf-8")
    assert run(themed) == 1
    assert ("NAME  pkg.high holds the theme name 'gloomhall' 2 times, 1 recorded "
            "(pkg/high.py lines 3, 4)") in capsys.readouterr().out
    (themed / "parts.toml").write_text(THEME_MAP.replace("count = 1", "count = 2"), encoding="utf-8")
    assert run(themed) == 0
    high.write_text(HIGH, encoding="utf-8")                  # one of the two recorded went
    assert run(themed) == 1
    assert ("GONE  pkg.high holds the theme name 'gloomhall' 1 times, 2 recorded "
            "(pkg/high.py line 3)") in capsys.readouterr().out
    high.write_text("import os\nfrom pkg.low import f\n", encoding="utf-8")
    (themed / "parts.toml").write_text(THEME_MAP, encoding="utf-8")
    assert run(themed) == 1                                   # none left: the table has to go
    assert "0 times, 1 recorded" in capsys.readouterr().out
    (themed / "parts.toml").write_text(THEME_KEYS + MAP, encoding="utf-8")
    assert run(themed) == 0


@pytest.mark.parametrize("old, new, message", [
    ('what = "a room type\'s name"  # kept\n', "", "has no `what`"),
    ('what = "a room type\'s name"', 'what = "  "', "has no `what`"),
    ("count = 1", "count = 0", "needs a `count` of 1 or more"),
    ("count = 1\n", "", "needs a `count` of 1 or more"),
    ('module = "pkg.high"', 'module = "pkg.nowhere"', "pkg.nowhere is not a module the check reads"),
    ('name = "gloomhall"', 'name = "nobody"', "'nobody' is no theme's name in themes/"),
    ('name = "gloomhall"', 'name = "ashpit"', "0 times, 1 recorded"),
    ("# Kept note on the recorded names.", THEME_TABLE, "is recorded twice"),
], ids=["no what", "a blank what", "a count of 0", "no count", "a module that is not there",
        "a name that is no theme", "a name the module does not hold", "recorded twice"])
def test_a_bad_recorded_table_fails(themed, capsys, old, new, message):
    assert old in THEME_MAP
    (themed / "parts.toml").write_text(THEME_MAP.replace(old, new, 1), encoding="utf-8")
    assert run(themed) == 1
    assert message in capsys.readouterr().out


def test_write_keeps_the_theme_keys_and_tables(themed, capsys):
    """``--write`` rewrites the import list only; the keys above it and the tables at the end
    stay as written. ``--record-new`` adds an import, never a theme's name."""
    (themed / "pkg" / "low.py").write_text("", encoding="utf-8")
    assert run(themed, "--write") == 0
    assert (themed / "parts.toml").read_text(encoding="utf-8") == \
        THEME_MAP.replace('    "pkg.low -> pkg.high",\n', "")
    (themed / "pkg" / "low.py").write_text("from . import high\n", encoding="utf-8")
    assert run(themed, "--record-new") == 0
    assert (themed / "parts.toml").read_text(encoding="utf-8") == \
        THEME_MAP.replace("    \"pkg.low", "    # low -> high\n    \"pkg.low")


def test_a_map_with_no_theme_folder_gets_no_theme_check(tree, capsys):
    (tree / "pkg" / "low.py").write_text('T = "gloomhall"\ndef f():\n    from . import high\n',
                                         encoding="utf-8")
    assert run(tree) == 0
    assert "theme name" not in capsys.readouterr().out
