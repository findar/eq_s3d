"""
tests/test_lava_light.py
------------------------
Lava light (step 253, S-253-Req-1), run under node as ``test_web_panel`` does: ``web/src/scene.ts``
``lavaPoolLights`` reads a build's sidecar ``regions`` and gives one warm light per lava pool (a
pool's strips share its ``lava_<n>`` stem), over the lava's surface, at most ``LAVA_LIGHTS_MAX``;
a zone without lava gets none.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if shutil.which("cmd") else "esbuild")

pytestmark = pytest.mark.skipif(shutil.which("node") is None or not ESBUILD.exists(),
                                reason="node or the frontend's esbuild is not installed")


def _lights(tmp_path: Path, regions: list, max_lights: int | None = None) -> list:
    """``lavaPoolLights(regions[, max])`` from ``web/src/scene.ts``, bundled for node."""
    bundle = tmp_path / "scene.mjs"
    if not bundle.exists():
        subprocess.run([str(ESBUILD), str(WEB / "src" / "scene.ts"), "--bundle", "--format=esm",
                        "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                       cwd=WEB, check=True)
    args = json.dumps(regions) + ("" if max_lights is None else f", {max_lights}")
    run = tmp_path / "run.mjs"
    run.write_text(f"const m = await import({json.dumps(bundle.as_uri())});\n"
                   f"console.log(JSON.stringify(m.lavaPoolLights({args})));\n", encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True).stdout
    return json.loads(out)


def _stem(name: str) -> str:
    """generators/semantics.py ``lava_stem`` of a sidecar name (``ALV_lava_<n>[_<k>]``)."""
    return "_".join(name.removeprefix("ALV_").split("_")[:2])


def _sidecar(tmp_path: Path, theme: str) -> dict:
    plan = ZonePlan(name="lavalt", zone_type="dungeon", dungeon_theme=theme,
                    room_count=10, layout="graph").validate()
    result = ZoneBuilder(plan_to_spec(plan, seed=1)).build(output_dir=tmp_path / theme,
                                                           write_glb=False)
    return json.loads(Path(result.sidecar_path).read_text(encoding="utf-8"))


def test_a_lava_forge_lights_each_pool_and_a_plain_dungeon_none(tmp_path):
    forge = _sidecar(tmp_path, "lava_forge")["regions"]
    lava = [r for r in forge if r["kind"] == "lava"]
    pools = {_stem(r["name"]) for r in lava}
    assert pools, "a lava forge on seed 1 seats at least one pool"
    lights = _lights(tmp_path, forge)
    assert len(lights) == min(len(pools), 4)
    assert {l["pool"] for l in lights} <= pools
    for l in lights:
        strips = [r for r in lava if _stem(r["name"]) == l["pool"]]
        x, y, z = l["pos"]
        assert z > max(r["center"][2] + r["extent"][2] for r in strips)  # over the lava
        for k, v in ((0, x), (1, y)):                    # over the pool in plan
            assert min(r["center"][k] - r["extent"][k] for r in strips) <= v
            assert v <= max(r["center"][k] + r["extent"][k] for r in strips)
        assert 120 <= l["distance"] <= 600 and l["intensity"] > 0

    plain = _sidecar(tmp_path, "")["regions"]
    assert not any(r["kind"] == "lava" for r in plain)
    assert _lights(tmp_path, plain) == []


def test_strips_join_one_pool_and_the_cap_keeps_the_largest(tmp_path):
    def box(name, cx, cy, ex, ey, kind="lava"):
        return {"name": name, "kind": kind, "center": [cx, cy, -20.0], "extent": [ex, ey, 8.0]}

    regions = [box("ALV_lava_1", 0, 0, 10, 10), box("ALV_lava_1_1", 20, 0, 10, 10),
               box("AWT_water_0", 500, 500, 50, 50, "water")] + \
              [box(f"ALV_lava_{n}", 100 * n, 0, n, n) for n in range(2, 7)]
    lights = _lights(tmp_path, regions)
    assert len(lights) == 4                              # a few at most
    first = lights[0]
    assert first["pool"] == "lava_1"                     # two strips, one light
    assert first["pos"] == pytest.approx([10.0, 0.0, -12.0 + 14.0])
    assert [l["pool"] for l in lights[1:]] == ["lava_6", "lava_5", "lava_4"]
    assert _lights(tmp_path, regions, 1)[0]["pool"] == "lava_1"
