"""The decorations page's list (``scripts/list_pieces.py``, S-511) holds what the packs a
decorated build reads hold."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import list_pieces  # noqa: E402


def test_the_list_holds_every_piece_of_the_packs_a_build_can_draw(tmp_path):
    from generators.builder import PROP_PACKS
    from generators.decor.placement import HIDE, RUNNER
    from packs import FRONTS, load
    from scene import METRES_PER_UNIT

    assert list_pieces.PACKS == tuple(f.name for f in PROP_PACKS)
    assert (list_pieces.METRES_PER_UNIT, list_pieces.RUNNER, list_pieces.HIDE) == (
        METRES_PER_UNIT, RUNNER, HIDE)

    assert list_pieces.write(tmp_path) > 0
    listed = json.loads((tmp_path / "list.json").read_text(encoding="utf-8"))["pieces"]
    by_key = {f"{e['pack']}.{e['name']}": e for e in listed}
    assert len(by_key) == len(listed) == len({e["name"] for e in listed}), "a name twice"

    models = {}
    for folder in PROP_PACKS:
        models.update(load(folder).models)
    assert set(by_key) <= set(models)
    for key, e in by_key.items():
        m = models[key]
        assert (e["kind"], e["style"], e["mount"], e["upside_down"], FRONTS[e["front"]]) == (
            m.kind, m.set, m.mount, m.upside_down, m.front), key
        for source in list_pieces.files_of(list_pieces.PACKS_HOME / e["file"]):
            assert (tmp_path / source.relative_to(list_pieces.PACKS_HOME)).is_file(), source

    # Only a stand-in is ever left out, and only where an accepted or code-made piece of its
    # kind and place serves every room it would.
    for key in set(models) - set(by_key):
        pack, name = key.split(".")
        m = models[key]
        assert pack == list_pieces.STAND_INS, f"{key} is missing"
        assert any(e["pack"] != pack and (e["kind"], e["mount"]) == (m.kind, m.mount)
                   and e["style"] in (list_pieces.NEUTRAL, m.set) for e in listed), key
