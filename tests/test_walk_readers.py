"""Step 76 task 2 (S-76-Req-2): every script that builds a generated zone's walk surface passes
its spec, so a shown Feature top (a plinth's, a boulder's; step 43) is not read as floor, as the
gate reads it; without one it refuses.

The readers: ``wall_survey.measure``, ``room_feature_survey.measure_rooms``,
``room_scale_survey.measure_scales``, ``decor_survey.measure_zone`` (each with
``floors_up=True``, a generated zone's winding) and ``stock_room_shapes.floor_tris`` on a built
``.eqg`` (``--eqg``, the spec beside it). Stock zones (``floors_up=False``, or faces given) are
read as before. Each reader's floor triangles are caught where they enter the chamber split.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import decor_survey  # noqa: E402
import room_feature_survey  # noqa: E402
import room_scale_survey  # noqa: E402
import stock_room_shapes  # noqa: E402
import wall_survey  # noqa: E402
from ai.expand import plan_to_spec  # noqa: E402
from ai.schema import ZonePlan  # noqa: E402
from analyzer.traverse import AgentModel, build_walk_surface  # noqa: E402
from generators.geometry import build_mesh, feature_top_faces  # noqa: E402


class _Caught(Exception):
    pass


@pytest.fixture(scope="module")
def zone():
    """A hewn temple whose Features show 48 top faces, and its TER."""
    spec = plan_to_spec(ZonePlan(name="wr", zone_type="dungeon", room_count=5, layout="graph", walls="hewn",
                                 dungeon_theme="temple", features="normal", verticality="flat").validate(),
                        seed=1)
    ter = build_mesh(spec).to_ter("wr")
    surf = build_walk_surface(ter, AgentModel(), floors_up=True)
    tops = feature_top_faces(surf.verts[surf.faces], surf.normals[:, 2] > 0, spec)
    assert (surf.standable & tops).sum() > 0, "without the spec a Feature top reads as floor"
    return spec, ter


def _tops(tri, spec) -> int:
    tri = np.asarray(tri).reshape(-1, 3, 3)
    return int(feature_top_faces(tri, np.ones(len(tri), bool), spec).sum())


READERS = {
    "wall_survey.measure": (wall_survey, "Floor", lambda m, ter, a, **kw: m.measure(ter, a, floors_up=True, **kw)),
    "room_feature_survey.measure_rooms": (
        room_feature_survey, "Floor", lambda m, ter, a, **kw: m.measure_rooms(ter, a, floors_up=True, **kw)),
    "room_scale_survey.measure_scales": (
        room_scale_survey, "Floor", lambda m, ter, a, **kw: m.measure_scales(ter, a, floors_up=True, **kw)),
    "decor_survey.measure_zone": (
        decor_survey, "floor_pieces", lambda m, ter, a, **kw: m.measure_zone(ter, a, [], [], floors_up=True, **kw)),
}


@pytest.mark.parametrize("name", sorted(READERS))
def test_a_feature_top_is_not_floor(zone, monkeypatch, name):
    spec, ter = zone
    mod, at, call = READERS[name]
    caught = []

    def catch(tris, *_a, **_k):
        caught.append(np.asarray(tris))
        raise _Caught

    monkeypatch.setattr(mod, at, catch)
    with pytest.raises(_Caught):
        call(mod, ter, AgentModel(), spec=spec)
    assert len(caught[0]) and _tops(caught[0], spec) == 0
    with pytest.raises(ValueError, match="needs its spec"):
        call(mod, ter, AgentModel())


def test_a_built_eqg_is_read_with_its_spec(zone, monkeypatch, tmp_path):
    spec, ter = zone
    monkeypatch.setattr(stock_room_shapes, "_mesh", lambda _eq, _zone: (ter, True))
    eqg = tmp_path / "wr.eqg"
    with pytest.raises(SystemExit, match="no wr.spec.json"):
        stock_room_shapes.floor_tris(tmp_path, str(eqg), AgentModel())
    (tmp_path / "wr.spec.json").write_text(json.dumps(spec.to_dict()), encoding="utf-8")
    floor = stock_room_shapes.floor_tris(tmp_path, str(eqg), AgentModel())
    assert len(floor) and _tops(floor, spec) == 0
