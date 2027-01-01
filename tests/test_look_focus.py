"""
tests/test_look_focus.py
------------------------
Look focus (step 342, S-342-Req-1), run under node as ``test_lava_light`` does: a look link's
``focus=`` key (``web/src/address.ts``) names a room, corridor, region or point, and
``web/src/scene.ts`` ``focusView`` frames it from the build's sidecar: the box that stays drawn,
the rooms joined to it and the camera's start. An id the build lacks frames nothing.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from ai.schema import VALID_DUNGEON_RACES
from generators import semantics

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if shutil.which("cmd") else "esbuild")

pytestmark = pytest.mark.skipif(shutil.which("node") is None or not ESBUILD.exists(),
                                reason="node or the frontend's esbuild is not installed")


def _bundle(tmp_path: Path, module: str) -> Path:
    out = tmp_path / f"{module}.mjs"
    if not out.exists():
        subprocess.run([str(ESBUILD), str(WEB / "src" / f"{module}.ts"), "--bundle", "--format=esm",
                        "--platform=node", "--log-level=error", f"--outfile={out}"],
                       cwd=WEB, check=True)
    return out


def _node(tmp_path: Path, script: str) -> object:
    run = tmp_path / "run.mjs"
    run.write_text(script, encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True).stdout
    return json.loads(out)


def _views(tmp_path: Path, sidecar: dict, focuses: list[str]) -> dict:
    scene = _bundle(tmp_path, "scene")
    return _node(tmp_path, f"const m = await import({json.dumps(scene.as_uri())});\n"
                           f"const sc = {json.dumps(sidecar)};\n"
                           f"const out = {{}};\nfor (const f of {json.dumps(focuses)}) "
                           "out[f] = m.focusView(sc, f);\nconsole.log(JSON.stringify(out));\n")


def _square(x0, y0, x1, y1):
    return [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]]


# Three rooms in a row joined by two corridors, and a fourth stacked under room_1.
SIDECAR = {
    "rooms": [
        {"id": "room_0", "role": "entrance", "graph_depth": 0, "center": [0.0, 0.0, 0.0]},
        {"id": "room_1", "role": "hub", "graph_depth": 1, "center": [400.0, 0.0, 0.0]},
        {"id": "room_2", "role": "end", "graph_depth": 2, "center": [800.0, 0.0, 20.0]},
        {"id": "room_3", "role": "end", "graph_depth": 2, "center": [400.0, 0.0, -100.0]},
    ],
    "layout": {"engine": "graph", "shape": {}, "rooms": {
        "room_0": {"outline": _square(-100, -100, 100, 100)},
        "room_1": {"outline": _square(300, -150, 500, 150)},
        "room_2": {"outline": _square(700, -100, 900, 100)},
        "room_3": {"outline": _square(320, -80, 480, 80)},
    }},
    "corridors": [{"id": "corr_0", "from_room": "room_0", "to_room": "room_1"},
                  {"id": "corr_1", "from_room": "room_1", "to_room": "room_2"},
                  {"id": "corr_2", "from_room": "room_3", "to_room": "room_1"}],
    "regions": [
        {"name": "ALV_lava_6", "kind": "lava", "center": [800.0, 20.0, 5.0], "extent": [30.0, 20.0, 6.0]},
        {"name": "ALV_lava_6_1", "kind": "lava", "center": [850.0, 20.0, 5.0], "extent": [20.0, 20.0, 6.0]},
        {"name": "AWT_water_2", "kind": "water", "center": [0.0, 0.0, -5.0], "extent": [40.0, 40.0, 5.0]},
    ],
}


def _inside(box, p):
    return all(box[k] <= p[k] <= box[k + 3] for k in range(3))


def test_focus_frames_a_room_corridor_region_and_point(tmp_path):
    v = _views(tmp_path, SIDECAR, ["room_2", "room_1", "corr_1", "lava_6", "AWT_water_2",
                                   "400,0,0", "room_9", "corr_9"])
    room = v["room_2"]
    assert room["kind"] == "room" and room["room"] == "room_2"
    assert room["box"][:2] == [700, -100] and room["box"][3:5] == [900, 100]
    assert room["box"][2] == 20 - 80 and room["box"][5] == 20 + 260   # nothing over or under it
    assert room["neighbours"] == ["room_1"]
    assert room["wideBox"][0] == 300                                    # grown over room_1
    assert _inside(room["box"], room["eye"]) and room["eye"][2] == 20 + 40
    assert room["eye"][1] < room["target"][1] and room["pitch"] < 0     # south of it, looking down to it

    # A room whose lamp says it is 28 high is looked at from inside it, not from over its roof.
    low = {**SIDECAR, "lights": [{"name": "l", "pos": [800.0, 0.0, 41.0], "radius": 60.0}]}
    assert 20 < _views(tmp_path, low, ["room_2"])["room_2"]["eye"][2] < 20 + 28 * 0.75

    # room_1 has room_3 under it: its box stops half way down, room_3's under room_1's floor.
    assert v["room_1"]["box"][2] == -50
    assert v["room_1"]["neighbours"] == ["room_0", "room_2", "room_3"]
    under = _views(tmp_path, SIDECAR, ["room_3"])["room_3"]
    assert under["box"][5] == -2

    corr = v["corr_1"]
    assert corr["kind"] == "corridor" and corr["neighbours"] == ["room_1", "room_2"]
    assert corr["target"] == [600, 0, 10] and _inside(corr["box"], corr["target"])

    lava = v["lava_6"]                                                  # the stem holds both strips
    assert lava["kind"] == "region" and lava["room"] == "room_2"
    assert lava["target"][:2] == [820, 20] and lava["box"][3] == 900
    assert v["AWT_water_2"]["room"] == "room_0"                          # its whole name works too

    point = v["400,0,0"]
    assert point["kind"] == "point" and point["room"] == "room_1" and point["target"] == [400, 0, 0]

    assert v["room_9"] is None and v["corr_9"] is None                  # not in this build


def test_the_clip_keeps_the_focused_rooms_own_walls(tmp_path):
    # room_0's outline was rounded to 0.1, so its west wall stands 0.04 outside it. room_1 has
    # no outline (a rectangle), and its walls are as far out as the widest room any race may draw.
    # room_2 stands 10 over room_1: beside it, not a storey above.
    far = max(semantics.room_bands(race)[0][1] for race in VALID_DUNGEON_RACES) / 2
    sc = {"rooms": [{"id": "room_0", "center": [0.0, 0.0, 0.0]},
                    {"id": "room_1", "center": [60.0, 0.0, -10.0]},
                    {"id": "room_2", "center": [90.0, 0.0, 0.0]}],
          "layout": {"rooms": {"room_0": {"outline": _square(-20, -20, 20, 20)},
                               "room_1": {"outline": None},
                               "room_2": {"outline": _square(80, -10, 100, 10)}}},
          "corridors": [], "regions": []}
    scene = _bundle(tmp_path, "scene")
    got = _node(tmp_path, f"const m = await import({json.dumps(scene.as_uri())});\n"
                          f"const sc = {json.dumps(sc)};\n" + """
// The planes setFocus puts on a material, with no renderer: which of the points they keep.
function kept(id, points) {
  const material = {};
  const empty = { children: [], traverse() {}, userData: {} };
  const self = Object.create(m.ZoneScene.prototype);
  Object.assign(self, { renderer: {}, lightGroup: empty, regionGroup: empty, gateGroup: empty,
    highlightGroup: empty, labelGroup: empty,
    zoneGroup: { userData: {}, traverse: (f) => f({ material }) } });
  self.setFocus(m.focusView(sc, id));
  return points.map(([x, y, z]) => material.clippingPlanes.every(
    (p) => p.normal.x * x + p.normal.y * y + p.normal.z * z + p.constant >= 0));
}
console.log(JSON.stringify({
  outline: kept("room_0", [[-20.04, 0, 5], [20.04, 0, 5], [-23, 0, 5]]),
  bare: kept("room_1", WALLS),
  view: m.focusView(sc, "room_1"),
}));
""".replace("WALLS", json.dumps([[60 - far, 0, 5], [60 + far, 0, 5], [60, -far, 5], [60, far, 5],
                                [60 + 2 * far, 0, 5]])))
    assert got["outline"] == [True, True, False]              # its walls, not what lies past them
    assert got["bare"] == [True, True, True, True, False]
    # Framed as before: only the clip is wider than the box. And no roof cut for room_2.
    view = got["view"]
    assert view["box"][:2] == [30, -30] and view["box"][3:5] == [90, 30]
    assert view["clip"][:2] == [-231, -291] and view["clip"][3:5] == [351, 291]
    assert view["box"][5] == -10 + 260


def test_the_focus_key_reads_and_rides_the_rebuilt_link(tmp_path):
    address = _bundle(tmp_path, "address")
    got = _node(tmp_path, """
globalThis.document = { getElementById: () => ({ value: "", checked: false, min: "", max: "",
  options: [], dispatchEvent() {} }) };
globalThis.location = { pathname: "/" };
const input = () => ({ value: "", dispatchEvent() {} });
""" + f"const m = await import({json.dumps(address.as_uri())});\n" + """
const read = (s) => { const a = m.applyAddress(s, input()); return [a.focus, a.notes.length]; };
console.log(JSON.stringify({
  room: read("?focus=room_2&generate=1"),
  point: read("?focus=120,-40.5,0"),
  spaced: read("?focus=%20lava_6%20"),
  bad: read("?focus=room-2;drop"),
  none: read("?seed=3"),
  link: m.withSeed(new URLSearchParams("room_count=4"), 7, "room_2"),
  plain: m.withSeed(new URLSearchParams("room_count=4"), 7),
}));
""")
    assert got["room"] == ["room_2", 0] and got["point"] == ["120,-40.5,0", 0]
    assert got["spaced"] == ["lava_6", 0]
    assert got["bad"] == [None, 1] and got["none"] == [None, 0]
    assert got["link"] == "/?room_count=4&seed=7&generate=1&focus=room_2"
    assert "focus" not in got["plain"]
