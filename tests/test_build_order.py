"""
tests/test_build_order.py
-------------------------
Same seed, same build (races-followups task 2, Req 3): a zone builds the same bytes whether it
is the first build in its process or comes after others.

The leak was the stock importer's process-wide model cache (deleted with the stock import,
S-465): catalogue entries sharing a mesh under other textures took the textures of whichever was
imported first in the process. The packs' models are cached per process too (``builder.shelf``).

Zone B built after zone A in this process equals B built alone in a fresh one: the ``.eqg``
without its time footer (docs/LESSONS.md "Two `.eqg` writes are never byte-identical") and the
``.zone.json``. Builds live in ``tmp_path`` only.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

#: (ZonePlan fields, seed). Built after A, B's decor once took CRATEH's apples for CRATEI's beans.
ZONE_A = (dict(zone_type="dungeon", room_count=12, dungeon_theme="fortress", layout="classic",
               decor="normal"), 5)
ZONE_B = (dict(zone_type="dungeon", room_count=12, dungeon_theme="fortress", layout="graph",
               decor="normal"), 5)

#: B built alone: run in a fresh interpreter, so nothing earlier is left in its process.
_ALONE = """
import sys
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder
from generators.pipeline import _with_decor
fields, seed, out = eval(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
spec = _with_decor(plan_to_spec(ZonePlan(name="order_b", **fields).validate(), seed=seed))
ZoneBuilder(spec).build(output_dir=out, write_glb=False)
"""


def _build(fields, seed, name, out):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.builder import ZoneBuilder
    from generators.pipeline import _with_decor

    spec = _with_decor(plan_to_spec(ZonePlan(name=name, **fields).validate(), seed=seed))
    return ZoneBuilder(spec).build(output_dir=out, write_glb=False)


@pytest.mark.slow
def test_zone_after_another_builds_as_alone(tmp_path):
    _build(*ZONE_A, "order_a", tmp_path / "a")
    after = _build(*ZONE_B, "order_b", tmp_path / "b_after")

    alone_dir = tmp_path / "b_alone"
    subprocess.run([sys.executable, "-c", _ALONE, repr(ZONE_B[0]), str(ZONE_B[1]), str(alone_dir)],
                   cwd=ROOT, check=True, capture_output=True, text=True)

    alone_eqg = (alone_dir / after.eqg_path.name).read_bytes()
    assert after.eqg_path.read_bytes()[:-4] == alone_eqg[:-4], ".eqg differs after another build"
    alone_side = (alone_dir / after.sidecar_path.name).read_text(encoding="utf-8")
    assert after.sidecar_path.read_text(encoding="utf-8") == alone_side, \
        ".zone.json differs after another build"
