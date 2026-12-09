"""
tests/test_view_lights.py
-------------------------
View lights (step 370, S-370-Req-1, S-370-Req-2), run under node as ``test_lava_light`` does:
``web/src/scene.ts`` lights the 3D view by the zone's own ZON lights nearest the camera, at
most ``ZONE_LIGHTS_MAX`` (``nearestZoneLights``), dims the sky under a roof (``skyLevels``), and
makes the GLB's materialless meshes (decor, Sites, trees) take light as the terrain does
(``dielectricDefaults``: GLTFLoader's default material is a full metal, which no diffuse light
reaches).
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


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    """Run a JS expression against ``web/src/scene.ts`` (bundled as ``m``, with three as
    ``m.T``); its JSON value."""
    tmp = tmp_path_factory.mktemp("view_lights")
    bundle = tmp / "scene.mjs"
    subprocess.run([str(ESBUILD), "--bundle", "--format=esm", "--platform=node",
                    "--log-level=error", "--loader=ts", f"--outfile={bundle}"],
                   input='export * from "./src/scene.ts"; export * as T from "three";',
                   encoding="utf-8", cwd=WEB, check=True)
    count = iter(range(1_000_000))

    def go(expr: str):
        script = tmp / f"run{next(count)}.mjs"
        script.write_text(f"const m = await import({json.dumps(bundle.as_uri())});\n"
                          f"console.log(JSON.stringify({expr}));\n", encoding="utf-8")
        out = subprocess.run(["node", str(script)], capture_output=True, encoding="utf-8",
                             check=True).stdout
        return json.loads(out)
    return go


def _light(name, x, y, z, radius):
    return {"name": name, "pos": [x, y, z], "color": [1.0, 0.6, 0.2], "radius": radius}


def test_the_lights_whose_reach_holds_the_camera_come_first_and_the_count_is_capped(run):
    lights = [_light(f"light_{k}", 200.0 * k, 0.0, 20.0, 60.0) for k in range(12)]
    lights.append(_light("big_far", 500.0, 0.0, 20.0, 480.0))   # far, but its reach holds the eye
    eye = [10.0, 0.0, 30.0]
    picked = run(f"m.nearestZoneLights({json.dumps(lights)}, {eye}).map(l => l.name)")
    cap = run("m.ZONE_LIGHTS_MAX")
    assert 1 <= cap <= 8                                         # a bounded few (S-370-Req-2)
    assert len(picked) == cap
    assert picked[:2] == ["light_0", "big_far"]                  # both reach the eye; nearer first
    assert picked[2:] == [f"light_{k}" for k in range(1, cap - 1)]   # then by how far outside
    assert run(f"m.nearestZoneLights({json.dumps(lights)}, {eye}, 3).length") == 3
    assert run(f"m.nearestZoneLights([], {eye})") == []


def test_the_sky_dims_under_a_roof_only(run):
    indoor = run("m.skyLevels('dungeon')")
    outdoor = run("m.SKY_OUTDOOR")
    assert indoor[1] < outdoor[1] and indoor[2] < outdoor[2]     # sun and fill dimmed indoors
    for zt in ("wilderness", "outdoor_dungeon", "city", None):
        assert run(f"m.skyLevels({json.dumps(zt)})") == outdoor


def test_materialless_meshes_become_dielectric_and_the_glb_materials_stay(run):
    expr = """(() => {
      const make = (metal) => new m.T.MeshStandardMaterial({ metalness: metal });
      const def = make(1), own = make(1), plain = make(0);
      const g = new m.T.Group();
      for (const mat of [def, def, own, plain]) g.add(new m.T.Mesh(new m.T.BufferGeometry(), mat));
      const n = m.dielectricDefaults(g, (mat) => mat === own);
      return { n, def: def.metalness, own: own.metalness, plain: plain.metalness };
    })()"""
    got = run(expr)
    assert got == {"n": 1, "def": 0, "own": 1, "plain": 0}
