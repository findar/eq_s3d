"""
tests/test_texture_readout.py
-----------------------------
The page's texture readout (step 277, S-277-Req-1), run under node: ``web/src/api.ts`` is bundled
with the frontend's own esbuild, as ``test_web_panel`` does. ``textureReadout`` gives one row per
entry of the sidecar's Texture_Manifest; a ground blend (step 268) shows as its two textures,
read from the entry's ``blend`` field (step 272), with the mode it took.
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


def _readout(tmp_path: Path, entries: list) -> list:
    bundle = tmp_path / "api.mjs"
    subprocess.run([str(ESBUILD), str(WEB / "src" / "api.ts"), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    (tmp_path / "entries.json").write_text(json.dumps(entries), encoding="utf-8")
    run = tmp_path / "run.mjs"
    run.write_text(
        f"import {{ readFileSync }} from 'node:fs';\n"
        f"const m = await import({json.dumps(bundle.as_uri())});\n"
        f"const entries = JSON.parse(readFileSync({json.dumps(str(tmp_path / 'entries.json'))}, 'utf8'));\n"
        "console.log(JSON.stringify(m.textureReadout(entries)));\n", encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True).stdout
    return json.loads(out)


def _wilderness_manifest(_key):
    """A default wilderness's Texture_Manifest (the spec test_texture_manifest builds)."""
    import tempfile

    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.builder import ZoneBuilder

    spec = plan_to_spec(ZonePlan(name="tex", zone_type="wilderness"), seed=7,
                        edges={"N": "zoneline", "E": "river"})
    with tempfile.TemporaryDirectory() as d:
        result = ZoneBuilder(spec).build(output_dir=Path(d) / "wild", write_glb=False)
        return json.loads(result.sidecar_path.read_text(encoding="utf-8"))["textures"]


def test_a_blend_wilderness_readout_names_both_textures_of_each_blend(tmp_path, no_api_keys,
                                                                      shared_results):
    manifest = shared_results.get(("texture_readout_wilderness", 7), _wilderness_manifest)
    blends = [e for e in manifest if "blend" in e]
    assert blends
    rows = _readout(tmp_path, manifest)
    assert len(rows) == len(manifest)
    words = {"library": "Library", "procedural": "Recipe", "placeholder": "Placeholder",
             "ai": "AI", "vegetation": "Trees", "sites": "Sites", "decor": "Decor"}
    for e, (name, mode) in zip(manifest, rows):
        assert mode == words[e["texture_mode"]]
        if "blend" in e:
            first, second = (f.rsplit(".", 1)[0] for f in e["blend"])
            assert name == f"{first} to {second}"
        else:
            assert name == e["texture"].rsplit(".", 1)[0]
