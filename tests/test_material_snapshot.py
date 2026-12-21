"""The golden material snapshot (scripts/material_snapshot.py, texture path step 1).

A step meant to change no build must leave every themed material's name, colour and texture
bytes as recorded; a step that changes some must change only the ones it says. Rewrite the
fixture with ``python scripts/material_snapshot.py`` once a change is meant, and name the
changed cases in the commit.
"""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("material_snapshot", ROOT / "scripts" / "material_snapshot.py")
snap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snap)


def test_the_fixture_covers_every_case():
    recorded = json.loads(snap.FIXTURE.read_text())
    assert set(recorded) == {name for name, _ in snap.cases()}
    assert all(recorded.values()), "every case registers materials"


def test_diff_names_what_changed():
    old = {"tomb": {"a": ["a.dds", [1, 2, 3], "procedural", "x"]}}
    new = {"tomb": {"a": ["a.dds", [1, 2, 3], "procedural", "y"], "b": ["b.dds", [0, 0, 0], "library", "z"]}}
    lines = snap.diff(old, new)
    assert len(lines) == 2 and lines[0].startswith("tomb: a:") and lines[1].startswith("tomb: b: None")


@pytest.mark.slow
def test_builds_match_the_snapshot():
    lines = snap.diff(json.loads(snap.FIXTURE.read_text()), snap.snapshot())
    assert not lines, "materials changed:\n" + "\n".join(lines[:40])
