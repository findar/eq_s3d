"""
tests/test_roomview_list.py
---------------------------
The page's room list (S-59-Req-1): ``web/src/roomview.ts`` ``roomEntries`` lists each room, then
each Site as ``site<n>`` (the id ``POST /api/room_decor`` opens it by, ``room_view.room_record``),
named in plain words. The module is bundled with the frontend's own esbuild and run under node.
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

SIDECAR = {
    "rooms": [{"id": "room_0", "semantic_type": "hall", "props": [{}, {}]}, {"id": "room_1"}],
    "sites": {"sites": [{"kind": "ruined_tower", "props": [{}]}, {"kind": "camp"}, {}]},
}


def test_the_room_list_offers_each_site(tmp_path):
    bundle = tmp_path / "roomview.mjs"
    subprocess.run([str(ESBUILD), str(WEB / "src" / "roomview.ts"), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    run = tmp_path / "run.mjs"
    run.write_text(f"import {{ roomEntries }} from {json.dumps(bundle.as_uri())};\n"
                   f"console.log(JSON.stringify(roomEntries({json.dumps(SIDECAR)})));\n", encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True).stdout
    entries = json.loads(out)
    assert [(e["id"], e["label"], e["props"]) for e in entries] == [
        ("room_0", "room_0", 2), ("room_1", "room_1", 0),
        ("site0", "Site 1 — ruined tower", 1), ("site1", "Site 2 — camp", 0), ("site2", "Site 3", 0)]
