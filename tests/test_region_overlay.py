"""
tests/test_region_overlay.py
----------------------------
The Regions overlay (step 344, S-344-Req-1; the user on step 335: "the top of the water column
being a sharp square"), run under node as ``test_lava_light`` does: ``web/src/scene.ts``
``overlayRegions`` keeps every region but water's. A water region is a box, but its water is
drawn in the mesh (a round fall, a pool's surface), so a box over it reads as a square block.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if shutil.which("cmd") else "esbuild")

pytestmark = pytest.mark.skipif(shutil.which("node") is None or not ESBUILD.exists(),
                                reason="node or the frontend's esbuild is not installed")


def test_the_regions_overlay_never_draws_a_water_box(tmp_path):
    bundle = tmp_path / "scene.mjs"
    subprocess.run([str(ESBUILD), str(WEB / "src" / "scene.ts"), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    regions = [{"name": n, "kind": k, "center": [0, 0, 0], "extent": [6, 6, 50]}
               for n, k in (("AWT_shaft_corr_15", "water"), ("AWT_feed_corr_15", "water"),
                            ("ALV_lava_1", "lava"), ("ADR_zone_0", "zoneline"))]
    run = tmp_path / "run.mjs"
    run.write_text(f"const m = await import({json.dumps(bundle.as_uri())});\n"
                   f"console.log(JSON.stringify(m.overlayRegions({json.dumps(regions)})"
                   f".map(r => r.name)));\n", encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True).stdout
    assert json.loads(out) == ["ALV_lava_1", "ADR_zone_0"]
