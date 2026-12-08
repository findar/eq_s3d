"""
tests/test_feature_gallery.py
-----------------------------
Feature gallery (step 342, S-342-Req-2): ``scripts/feature_gallery.py`` finds a feature kind in a
build's sidecar, cuts each room that carries it out of the build's GLB (its ceiling off), and
writes a ``gallery.json``; ``/api/gallery/<name>[/<tile>.glb]`` serves them to the page.
"""

from __future__ import annotations

import json

import numpy as np
import pytest
import trimesh
from fastapi.testclient import TestClient

import server.app as app_mod
from scripts import feature_gallery as fg


def _square(x0, y0, x1, y1):
    return [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]]


SIDECAR = {
    "rooms": [{"id": "room_0", "center": [0.0, 0.0, 0.0]},
              {"id": "room_1", "center": [400.0, 0.0, 0.0]}],
    "layout": {"rooms": {"room_0": {"outline": _square(-100, -100, 100, 100), "features": ["plinth"]},
                         "room_1": {"outline": _square(300, -100, 500, 100), "features": []}},
               "transitions": [{"corridor": "corr_0", "form": "breach", "breach_into": "room_1",
                                "x": 300.0, "y": 0.0, "z": 0.0},
                               {"corridor": "corr_1", "form": "none"}],
               "connectors": {"corr_0": {"kind": "stair", "stair": "water_column"}}},
    "corridors": [{"id": "corr_0", "from_room": "room_0", "to_room": "room_1"}],
    "regions": [{"name": "ALV_fissure_6", "kind": "lava", "center": [420.0, 0.0, -3.0], "extent": [5.0, 30.0, 3.0]},
                {"name": "ALV_fissure_6_1", "kind": "lava", "center": [440.0, 0.0, -3.0], "extent": [5.0, 30.0, 3.0]},
                {"name": "ALV_lava_1", "kind": "lava", "center": [0.0, 0.0, -10.0], "extent": [20.0, 20.0, 5.0]}],
    "hidden_walls": [{"corridor": "corr_0", "room": "room_1", "rect": [290, -9, 0, 290, 9, 15]}],
}


def test_each_kind_is_found_where_it_stands():
    fissure = fg.find(SIDECAR, "fissure")
    assert [(h["focus"], h["room"]) for h in fissure] == [("fissure_6", "room_1")]
    assert fissure[0]["box"][0] == 300 - fg.DOOR_PAD                  # the room and its doorways
    assert [h["focus"] for h in fg.find(SIDECAR, "lava")] == ["lava_1"]
    assert [h["focus"] for h in fg.find(SIDECAR, "plinth")] == ["room_0"]
    assert [(h["focus"], h["room"]) for h in fg.find(SIDECAR, "breach")] == [("300,0,0", "room_1")]
    assert [h["focus"] for h in fg.find(SIDECAR, "water_column")] == ["corr_0"]
    assert [h["focus"] for h in fg.find(SIDECAR, "hidden_wall")] == ["290,0,0"]
    assert fg.find(SIDECAR, "island") == [] and fg.find(SIDECAR, "basin") == []
    assert fg.parse_seeds("1-3,7") == [1, 2, 3, 7]


@pytest.fixture
def small_gallery(tmp_path_factory):
    """One small build through the script (the server's generate path) and its gallery."""
    root = tmp_path_factory.mktemp("gallery")
    mp = pytest.MonkeyPatch()
    mp.setattr(app_mod, "OUTPUT_DIR", root / "web")
    mp.setattr(app_mod, "FAILURE_LOG", root / "failures.jsonl")
    try:
        code = fg.main(["pillar", "--seeds", "1-3", "--rooms", "5", "--max", "2", "--name", "t_pillar"])
        yield root, code
    finally:
        mp.undo()


def test_the_script_cuts_rooms_out_and_writes_the_gallery(small_gallery):
    root, code = small_gallery
    manifest = json.loads((root / "gallery" / "t_pillar" / "gallery.json").read_text(encoding="utf-8"))
    assert manifest["kind"] == "pillar" and 1 <= manifest["searched"] <= 3
    assert code == (0 if manifest["tiles"] else 1)
    for tile in manifest["tiles"]:
        assert tile["link"].startswith("/?mode=controls&") and f"focus={tile['focus']}" in tile["link"]
        assert f"seed={tile['seed']}" in tile["link"]
        build = root / "web" / tile["zone"] / "v1"
        sc = json.loads((build / f"{tile['zone']}.zone.json").read_text(encoding="utf-8"))
        box = fg.room_box(sc, tile["room"])
        cut = trimesh.load(str(root / "gallery" / "t_pillar" / tile["glb"]), force="scene").to_geometry()
        whole = trimesh.load(str(build / f"{tile['zone']}.glb"), force="scene").to_geometry()
        assert 0 < len(cut.faces) == tile["triangles"] < len(whole.faces)
        mid = cut.triangles_center
        assert np.all(mid[:, :2] >= np.array(box[:2]) - fg.DOOR_PAD - 1e-3)
        assert np.all(mid[:, :2] <= np.array(box[3:5]) + fg.DOOR_PAD + 1e-3)
        floor = next(r for r in sc["rooms"] if r["id"] == tile["room"])["center"][2]
        assert not np.any((cut.face_normals[:, 2] < -0.5) & (mid[:, 2] > floor + 8.0))   # no ceiling


def test_the_gallery_route_serves_the_manifest_and_tiles(small_gallery, monkeypatch):
    root, _ = small_gallery
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", root / "web")
    client = TestClient(app_mod.app)
    got = client.get("/api/gallery/t_pillar")
    assert got.status_code == 200 and got.json()["name"] == "t_pillar"
    for tile in got.json()["tiles"]:
        glb = client.get(f"/api/gallery/t_pillar/{tile['glb']}")
        assert glb.status_code == 200 and glb.content[:4] == b"glTF"
    assert client.get("/api/gallery/nope").status_code == 404
    assert client.get("/api/gallery/t_pillar/nope.glb").status_code == 404
    assert client.get("/api/gallery/t_pillar/gallery.json").status_code == 400   # tiles only
    assert client.get("/api/gallery/t%20pillar").status_code == 400
