"""server/browser.py: the FastAPI app answered without threads, as on the GitHub Pages site.

The bridge patches ``threading`` and ``subprocess`` for good, so it runs in a child process,
with real threads made to fail as they do under Pyodide.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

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


@pytest.mark.slow
def test_generate_and_fetch_glb_without_threads():
    proc = subprocess.run([sys.executable, "-c", CHILD, str(ROOT)], cwd=ROOT,
                          capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, proc.stderr[-2000:]
    out = json.loads(proc.stdout.strip().splitlines()[-1])
    assert out["health"] == 200
    assert out["generate"] == 200, out.get("error")
    assert out["glb"] == [200, "model/gltf-binary", "glTF"]


CHILD_DECOR = r"""
import _thread, asyncio, io, json, os, sys
def no_threads(*a, **k):
    raise RuntimeError("can't start new thread")
_thread.start_new_thread = no_threads
if hasattr(_thread, "start_joinable_thread"):
    _thread.start_joinable_thread = no_threads
os.environ.pop("EQ_PATH", None)
sys.path.insert(0, sys.argv[1])
from server import browser
browser.patch_numpy_intp(force=True)
import trimesh

async def post(url, doc):
    return await browser.handle("POST", url, [("content-type", "application/json")], json.dumps(doc).encode())

async def main():
    out = {}
    status, _h, data = await post("/api/generate", {
        "mode": "controls", "zone_type": "dungeon", "seed": 7,
        "controls": {"zone_type": "dungeon", "room_count": 4, "decor": "normal"}})
    out["generate"] = status
    if status != 200:
        out["error"] = data.decode("utf-8", "replace")[:500]
        print(json.dumps(out))
        return
    result = json.loads(data)
    _s, _h, glb = await browser.handle("GET", result["glb_url"])
    scene = trimesh.load(io.BytesIO(glb), file_type="glb", force="scene")
    out["zone_decor"] = len(scene.geometry["decor"].faces) if "decor" in scene.geometry else 0
    status, _h, data = await post("/api/room_decor", {"zone": result["id"], "version": result["version"],
                                                      "room": "room_1"})
    out["room"] = status
    if status == 200:
        rep = json.loads(data)
        out["room_props"] = [p["key"] for p in rep["props"]]
        out["boxes"] = [n for n in rep["notes"] if "boxes" in n]
    else:
        out["error"] = data.decode("utf-8", "replace")[:500]
    print(json.dumps(out))

asyncio.run(main())
"""


@pytest.mark.slow
def test_a_decorated_zone_and_room_draw_without_an_install():
    """S-465: the page has no EverQuest install, and its Props come from the packs the Pages
    build carries (``scripts/build_pages.py`` ships ``packs/``): a decorated zone's preview draws
    them, and the room view redraws a room with them, none a box."""
    proc = subprocess.run([sys.executable, "-c", CHILD_DECOR, str(ROOT)], cwd=ROOT,
                          capture_output=True, text=True, timeout=900)
    assert proc.returncode == 0, proc.stderr[-2000:]
    out = json.loads(proc.stdout.strip().splitlines()[-1])
    assert out["generate"] == 200 and out["room"] == 200, out.get("error")
    assert out["zone_decor"] > 0
    carried = ("painted_props.", "made_props.", "fixture.")        # builder.PROP_PACKS
    assert out["room_props"] and all(k.startswith(carried) for k in out["room_props"])
    assert out["boxes"] == []


def test_browser_edits_round_trip(tmp_path):
    """An edited config file is found, exported, imported into a fresh bundle and written
    back; a bundle that changed since is named as a conflict; other paths are refused."""
    import json
    from server import browser_edits as be

    def bundle(root, rule=b"a = 1\n"):
        (root / "rules" / "x").mkdir(parents=True)
        (root / "styles").mkdir()
        (root / "rules" / "x" / "r.toml").write_bytes(rule)
        (root / "styles" / "s.json").write_bytes(b"{}")
        (root / "core").mkdir()
        (root / "core" / "c.py").write_bytes(b"")
        return root

    a = bundle(tmp_path / "a")
    assert be.snapshot_config(a) == 2
    assert json.loads(be.changed_config(a)) == []
    (a / "rules" / "x" / "r.toml").write_bytes(b"a = 2\n")
    (a / "styles" / "s.json").unlink()
    changed = {e["path"]: e for e in json.loads(be.changed_config(a))}
    assert set(changed) == {"rules/x/r.toml", "styles/s.json"} and changed["styles/s.json"]["deleted"]
    zipped = be.export_edits(a)

    b = bundle(tmp_path / "b")
    be.snapshot_config(b)
    result = json.loads(be.apply_edits(be.import_edits(zipped), b))
    assert sorted(result["applied"]) == ["rules/x/r.toml", "styles/s.json"]
    assert result["conflicts"] == [] and result["skipped"] == []
    assert (b / "rules" / "x" / "r.toml").read_bytes() == b"a = 2\n"
    assert not (b / "styles" / "s.json").exists()

    c = bundle(tmp_path / "c", rule=b"a = 3\n")        # a newer deploy changed the file
    be.snapshot_config(c)
    result = json.loads(be.apply_edits(be.import_edits(zipped), c))
    assert result["conflicts"] == ["rules/x/r.toml"]

    bad = json.dumps([{"path": p, "data": "", "base": None}
                      for p in ("core/c.py", "rules/../core/c.py", "rules/x/r.toml\n")])
    assert len(json.loads(be.apply_edits(bad, c))["skipped"]) == 3
    assert (c / "core" / "c.py").read_bytes() == b""


def test_reload_edits_puts_the_bundle_back_then_the_edits(tmp_path):
    """Another tab changed the saved edits: the files go back to the bundle's, then the
    edits are written over them (a file the edits no longer touch is the bundle's again)."""
    import io, json, zipfile
    from server import browser_edits as be

    root = tmp_path / "site"
    (root / "rules" / "x").mkdir(parents=True)
    (root / "styles").mkdir()
    (root / "rules" / "x" / "r.toml").write_bytes(b"a = 1\n")
    (root / "rules" / "x" / "q.toml").write_bytes(b"b = 1\n")
    (root / "styles" / "s.json").write_bytes(b"{}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for p in ("rules/x/r.toml", "rules/x/q.toml", "styles/s.json"):
            zf.writestr(p, (root / p).read_bytes())
        zf.writestr("core/c.py", b"")
    bundle = tmp_path / "bundle.zip"
    bundle.write_bytes(buf.getvalue())

    be.snapshot_config(root)
    (root / "rules" / "x" / "r.toml").write_bytes(b"a = 2\n")     # this page's old edit
    (root / "rules" / "x" / "new.toml").write_bytes(b"c = 1\n")
    edits = [{"path": "rules/x/q.toml", "base": None,
              "data": __import__("base64").b64encode(b"b = 9\n").decode()}]
    result = json.loads(be.reload_edits(str(bundle), json.dumps(edits), root))
    assert result["applied"] == ["rules/x/q.toml"]
    assert (root / "rules" / "x" / "r.toml").read_bytes() == b"a = 1\n"
    assert (root / "rules" / "x" / "q.toml").read_bytes() == b"b = 9\n"
    assert not (root / "rules" / "x" / "new.toml").exists()
    assert not (root / "core").exists()
    assert [e["path"] for e in json.loads(be.changed_config(root))] == ["rules/x/q.toml"]
