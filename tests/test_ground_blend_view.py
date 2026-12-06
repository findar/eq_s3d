"""
tests/test_ground_blend_view.py
-------------------------------
Ground blend in the viewer (step 268 task 2, S-268-Req-1), run under node as
``test_lava_light`` does: ``web/src/scene.ts`` ``applyGroundBlend`` finds a loaded GLB's
blend primitives (the ``_blend`` weight attribute and ``extras.blend.texture``), fetches
the second texture and makes the material mix the two by the weight; a plain primitive is
left as it loads.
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

# Two meshes as the GLTF loader leaves them: a blend primitive and a plain one.
_RUN = """
import * as THREE from "three";
import { applyGroundBlend } from "./src/scene.ts";

function mesh(blend) {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3));
  const mat = new THREE.MeshStandardMaterial({ map: new THREE.Texture() });
  mat.map.wrapS = mat.map.wrapT = THREE.RepeatWrapping;
  if (blend) {
    g.setAttribute("_blend", new THREE.Float32BufferAttribute([1, 0, 1], 1));
    mat.userData.blend = { texture: 7 };
  }
  return new THREE.Mesh(g, mat);
}
const model = new THREE.Group();
const fade = mesh(true), plain = mesh(false);
model.add(fade, plain);
const asked = [];
const second = new THREE.Texture();
const changed = await applyGroundBlend(model, async (i) => { asked.push(i); return second; }, 4);

const shaderOf = (m) => {
  const lib = THREE.ShaderLib.standard;
  const shader = { uniforms: {}, vertexShader: lib.vertexShader, fragmentShader: lib.fragmentShader };
  m.material.onBeforeCompile(shader, null);
  return shader;
};
const s = shaderOf(fade);
console.log(JSON.stringify({
  changed, asked,
  weight: Array.from(fade.geometry.getAttribute("blendWeight").array),
  uniform: s.uniforms.blendMap.value === second,
  owned: fade.material.blendMap === second,
  wrap: second.wrapS === THREE.RepeatWrapping && second.anisotropy === 4,
  srgb: second.colorSpace === THREE.SRGBColorSpace,
  vertex: s.vertexShader.includes("attribute float blendWeight")
          && s.vertexShader.includes("vBlendWeight = blendWeight"),
  fragment: s.fragmentShader.includes(
    "mix( texture2D( blendMap, vMapUv ), texture2D( map, vMapUv ), vBlendWeight )")
          && !s.fragmentShader.includes("#include <map_fragment>"),
  key: fade.material.customProgramCacheKey(),
  plainUntouched: plain.geometry.getAttribute("blendWeight") === undefined
                  && plain.material.onBeforeCompile.toString() === new THREE.MeshStandardMaterial().onBeforeCompile.toString(),
}));
"""


def test_blend_primitive_mixes_its_two_textures_by_the_weight(tmp_path):
    bundle = tmp_path / "blend.mjs"
    subprocess.run([str(ESBUILD), "--bundle", "--format=esm", "--platform=node", "--loader=ts",
                    "--sourcefile=blend_test.ts", "--log-level=error", f"--outfile={bundle}"],
                   input=_RUN, cwd=WEB, check=True, encoding="utf-8")
    out = subprocess.run(["node", str(bundle)], capture_output=True, encoding="utf-8",
                         check=True).stdout
    got = json.loads(out)
    assert got["changed"] == 1 and got["asked"] == [7]
    assert got["weight"] == [1, 0, 1]
    for key in ("uniform", "owned", "wrap", "srgb", "vertex", "fragment", "plainUntouched"):
        assert got[key], key
    assert got["key"] == "groundBlend"
