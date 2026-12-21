"""scripts/check_parts.py: every form of import is seen, a new violation or a module
with no part fails, and the recorded list only shrinks (S-461 task 1)."""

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
