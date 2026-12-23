"""The tomb brief against its fixture (S-469-Req-5): ``scripts/texture_brief.py --theme tomb``
writes the four data files of ``tests/fixtures/brief/tomb/`` again, value for value.

Phase 4d's steps 3 to 7 move the palettes, recipe rows and theme lists out of the code. A move
that changes one value builds the same bytes wherever no corpus case draws that theme's material,
so the corpus can't catch it; this test does, at the step that made it."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "brief" / "tomb"
REFRESH = ('python scripts/texture_brief.py --theme tomb --output <scratch>, then copy brief.json, '
           'props.json, slots.json and pack.toml into tests/fixtures/brief/tomb/ and say why in the commit')


def first_difference(want: Any, got: Any, at: str = "") -> Optional[str]:
    """The path of the first value that differs (``props[3].rooms``), or None."""
    if isinstance(want, dict) and isinstance(got, dict):
        for key in list(want) + [k for k in got if k not in want]:
            if key not in want or key not in got:
                return f"{at}.{key}".lstrip(".")
            found = first_difference(want[key], got[key], f"{at}.{key}")
            if found:
                return found.lstrip(".")
        return None
    if isinstance(want, list) and isinstance(got, list):
        for i, (w, g) in enumerate(zip(want, got)):
            found = first_difference(w, g, f"{at}[{i}]")
            if found:
                return found
        return None if len(want) == len(got) else f"{at} (length {len(want)} -> {len(got)})"
    return None if want == got and type(want) is type(got) else (at or "(top)")


@pytest.mark.slow
def test_tomb_brief_matches_the_fixture(tmp_path):
    from scripts import texture_brief

    assert texture_brief.main(["--theme", "tomb", "--output", str(tmp_path)]) == 0
    for name in ("brief.json", "props.json", "slots.json"):
        want = json.loads((FIXTURE / name).read_text(encoding="utf-8"))
        got = json.loads((tmp_path / name).read_text(encoding="utf-8"))
        where = first_difference(want, got)
        assert where is None, f"{name}: {where} differs from the fixture. To refresh it: {REFRESH}"
    # The plain layout pictures aren't in the fixture; each slot's must be there, at tile size.
    from PIL import Image
    slots = json.loads((tmp_path / "slots.json").read_text(encoding="utf-8"))
    for slot in slots["slots"]:
        if slot["layout_file"] is None:
            assert slot["average_color"] is None, f"{slot['file']}: a painted slot with no layout picture"
            continue
        with Image.open(tmp_path / slot["layout_file"]) as im:
            assert (im.size, im.mode) == ((slots["tile_px"],) * 2, "RGB"), slot["layout_file"]
        if slot["structure_file"]:
            assert (tmp_path / slot["structure_file"]).is_file(), slot["structure_file"]
    want = (FIXTURE / "pack.toml").read_text(encoding="utf-8").splitlines()
    got = (tmp_path / "pack.toml").read_text(encoding="utf-8").splitlines()
    line = next((i + 1 for i, (w, g) in enumerate(zip(want, got)) if w != g), None)
    if line is None and len(want) != len(got):
        line = min(len(want), len(got)) + 1
    assert line is None, f"pack.toml: line {line} differs from the fixture. To refresh it: {REFRESH}"
