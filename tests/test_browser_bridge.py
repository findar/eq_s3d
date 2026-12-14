"""server/browser.py: the FastAPI app answered without threads, as on the GitHub Pages site.

The bridge patches ``threading`` and ``subprocess`` for good, so it runs in a child process,
with real threads made to fail as they do under Pyodide.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHILD = r"""
import _thread, asyncio, json, sys
def no_threads(*a, **k):
    raise RuntimeError("can't start new thread")
_thread.start_new_thread = no_threads
if hasattr(_thread, "start_joinable_thread"):
    _thread.start_joinable_thread = no_threads
sys.path.insert(0, sys.argv[1])
from server import browser
browser.patch_numpy_intp(force=True)    # the wrappers the 32-bit page runs

async def main():
    out = {}
    out["health"] = (await browser.handle("GET", "/api/health"))[0]
    body = json.dumps({"mode": "controls", "zone_type": "dungeon",
                       "controls": {"zone_type": "dungeon", "room_count": 4}, "seed": 7}).encode()
    status, headers, data = await browser.handle(
        "POST", "/api/generate", [("content-type", "application/json")], body)
    out["generate"] = status
    if status == 200:
        result = json.loads(data)
        status, headers, glb = await browser.handle("GET", result["glb_url"])
        out["glb"] = [status, dict(headers).get("content-type"), glb[:4].decode("latin-1")]
    else:
        out["error"] = data.decode("utf-8", "replace")[:500]
    print(json.dumps(out))

asyncio.run(main())
"""


def test_generate_and_fetch_glb_without_threads():
    proc = subprocess.run([sys.executable, "-c", CHILD, str(ROOT)], cwd=ROOT,
                          capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, proc.stderr[-2000:]
    out = json.loads(proc.stdout.strip().splitlines()[-1])
    assert out["health"] == 200
    assert out["generate"] == 200, out.get("error")
    assert out["glb"] == [200, "model/gltf-binary", "glTF"]
