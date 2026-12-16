"""The committed texture pictures (assets/textures/generated/, scripts/texture_gallery.py)
show every texture the generator paints, and show it as it paints it now.

The quick test reads only the manifest: every room, doorway and liquid material the tables
hold has a picture. The slow one draws everything again (about 4 minutes) and compares
pixels, so a changed painter, recipe, palette or pack picture fails until
``python scripts/texture_gallery.py`` is run and its files committed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import texture_gallery as tg  # noqa: E402


def _manifest() -> dict:
    return json.loads((tg.OUT / "manifest.json").read_text(encoding="utf-8"))


def _names(group: str) -> set:
    return {it["name"] for g in _manifest()["groups"] if g["id"] == group for it in g["items"]}


def test_every_catalogued_material_has_a_picture():
    from generators import material_zone as mz
    from generators.textures.recipes import PAINTED

    want = set(mz.expected_materials(mz.catalogue()))
    rooms = {m for m in want if not m.startswith("doorway_")}
    assert rooms <= _names("rooms"), sorted(rooms - _names("rooms"))
    assert rooms <= _names("rooms-painted"), sorted(rooms - _names("rooms-painted"))
    assert want - rooms <= _names("doorways"), sorted(want - rooms - _names("doorways"))
    assert set(PAINTED) == _names("liquids"), sorted(set(PAINTED) ^ _names("liquids"))


def test_every_manifest_file_is_there_with_its_frames():
    for g in _manifest()["groups"]:
        for it in g["items"]:
            path = tg.OUT / it["file"]
            assert path.is_file(), it["file"]
            frames = tg.decode(path.read_bytes())
            assert len(frames) == it["frames"], it["file"]
            assert frames[0].shape[:2] == (tg.SIZE, tg.SIZE), it["file"]


def test_same_pixels_lets_rounding_through_but_not_a_change():
    rng = np.random.default_rng(1)
    a = rng.integers(0, 256, (64, 64, 3), dtype=np.uint8)
    nudged = a.copy()
    nudged[::17, ::13] = np.clip(nudged[::17, ::13].astype(int) + 1, 0, 255).astype(np.uint8)
    assert tg.same_pixels([a], [nudged])
    assert not tg.same_pixels([a], [255 - a])
    assert not tg.same_pixels([a], [a, a])


@pytest.mark.slow
def test_committed_pictures_are_current():
    problems = tg.stale(tg.collect())
    assert not problems, f"run `{tg.REFRESH}` and commit the result:\n" + "\n".join(problems)
