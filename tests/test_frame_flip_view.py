"""
tests/test_frame_flip_view.py
-----------------------------
Frame-flip lava in the viewer (S-419), run under node as ``test_ground_blend_view``
does: ``web/src/scene.ts`` ``applyFrameFlips`` finds a loaded material's
``extras.frames`` (exporters/gltf/preview.py ``_loop``), fetches its other frames with the
first's wrapping and filtering, and shows each frame in turn, its glow with it; a plain
material is left as it loads.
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

_RUN = """
import * as THREE from "three";
import { applyFrameFlips } from "./src/scene.ts";

let now = 1000;
Object.defineProperty(globalThis, "performance", { value: { now: () => now }, configurable: true });

function mesh(frames) {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3));
  const mat = new THREE.MeshStandardMaterial({ map: new THREE.Texture() });
  mat.map.wrapS = mat.map.wrapT = THREE.RepeatWrapping;
  mat.map.magFilter = THREE.NearestFilter;
  mat.map.colorSpace = THREE.SRGBColorSpace;
  if (frames) {
    mat.emissiveMap = mat.map;
    mat.userData.frames = { textures: [0, 5, 6], ms: 100 };
  }
  return new THREE.Mesh(g, mat);
}
const model = new THREE.Group();
const lava = mesh(true), plain = mesh(false);
model.add(lava, plain);
const first = lava.material.map;
const asked = [], made = {};
const changed = await applyFrameFlips(model, async (i) => {
  asked.push(i); made[i] = new THREE.Texture(); return made[i];
}, 4);
const at = (t) => { now = 1000 + t; lava.onBeforeRender(); return lava.material.map; };
const seq = [at(50) === first, at(150) === made[5], at(250) === made[6], at(350) === first];
at(150);
console.log(JSON.stringify({
  changed, asked, seq,
  glow: lava.material.emissiveMap === made[5],
  copied: made[5].wrapS === THREE.RepeatWrapping && made[5].magFilter === THREE.NearestFilter
          && made[5].colorSpace === THREE.SRGBColorSpace && made[5].anisotropy === 4,
  owned: Array.isArray(lava.material.frameMaps) && lava.material.frameMaps.length === 3,
  plainUntouched: plain.material.map !== first && plain.onBeforeRender.toString()
                  === new THREE.Mesh().onBeforeRender.toString(),
}));
"""


def test_a_frame_loop_flips_its_textures_in_turn(tmp_path):
    bundle = tmp_path / "flip.mjs"
    subprocess.run([str(ESBUILD), "--bundle", "--format=esm", "--platform=node", "--loader=ts",
                    "--sourcefile=flip_test.ts", "--log-level=error", f"--outfile={bundle}"],
                   input=_RUN, cwd=WEB, check=True, encoding="utf-8")
    out = subprocess.run(["node", str(bundle)], capture_output=True, encoding="utf-8",
                         check=True).stdout
    got = json.loads(out)
    assert got["changed"] == 1 and got["asked"] == [5, 6]
    assert got["seq"] == [True, True, True, True]
    for key in ("glow", "copied", "owned", "plainUntouched"):
        assert got[key], key


_FLAME = """
import * as THREE from "three";
import { applyAddedLight, applyFrameFlips } from "./src/scene.ts";

let now = 1000;
Object.defineProperty(globalThis, "performance", { value: { now: () => now }, configurable: true });

const g = new THREE.BufferGeometry();
g.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3));
const mat = new THREE.MeshStandardMaterial({ map: new THREE.Texture(), transparent: true });
mat.emissiveMap = mat.map;
mat.userData = { adds: true, frames: { textures: [0, 5], ms: 100 } };
const stone = new THREE.MeshStandardMaterial();
const flame = new THREE.Mesh(g, mat), wall = new THREE.Mesh(g, stone);
const model = new THREE.Group();
model.add(flame, wall);
const first = mat.map;
const changed = applyAddedLight(model);
const m = flame.material;
const flat = { adds: m.blending === THREE.AdditiveBlending, unlit: m.isMeshBasicMaterial,
  depth: !m.depthWrite, clear: m.transparent, fog: !m.fog, late: flame.renderOrder > 1,
  kept: m.map === first, wall: wall.material === stone };
const second = new THREE.Texture();
await applyFrameFlips(model, async () => second, 4);
now = 1150; flame.onBeforeRender();
console.log(JSON.stringify({ changed, ...flat, flips: m.map === second }));
"""


def test_a_flame_adds_its_light_and_flickers(tmp_path):
    """S-509-Req-2: ``applyAddedLight`` draws a material whose ``extras.adds`` is true unlit and
    added to the picture, and ``applyFrameFlips`` flips its loop."""
    bundle = tmp_path / "flame.mjs"
    subprocess.run([str(ESBUILD), "--bundle", "--format=esm", "--platform=node", "--loader=ts",
                    "--sourcefile=flame_test.ts", "--log-level=error", f"--outfile={bundle}"],
                   input=_FLAME, cwd=WEB, check=True, encoding="utf-8")
    got = json.loads(subprocess.run(["node", str(bundle)], capture_output=True,
                                    encoding="utf-8", check=True).stdout)
    assert got.pop("changed") == 1
    assert all(got.values()), got
