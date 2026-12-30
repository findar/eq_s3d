"""Step 43 task 1 (S-43-Req-1, S-43-Req-2): a Feature shorter than its room shows a top from
above, textured with its material, and nothing that reads floor (the walk gate, the room
context, decor through it) takes that top for floor. A dais is unchanged.

A boulder and a plinth have shapes of their own since step 497 (``tests/test_boulders.py``,
``tests/test_plinths.py``), so the flat-top checks here are for short pillars.
"""

import random

import numpy as np
import pytest

import generators.geometry as G
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from core.ter import FLAG_PASSABLE, TerFile
from generators.geometry import build_mesh, feature_top_faces
from generators.room_context import contexts
from generators.room_features import DAIS, FORMS, PILLAR, PLINTH, Feature, solid_plan
from tests.test_feature_mesh import HEIGHT, _spec

AGENT = AgentModel()
SHORT = (PILLAR,)             # a pillar is short when it's given a height (on a dais)
HEIGHTS = (1.0, 2.5, 6.0, 17.0, HEIGHT - 0.5)


def _built(spec):
    """The built TER, round-tripped through bytes as the gate reads an ``.eqg``."""
    return TerFile.from_bytes(build_mesh(spec).to_ter("f").to_bytes(), "f")


def _arrays(ter):
    v = np.array([(p.x, p.y, p.z) for p in ter.vertices])
    f = np.array([(p.v1, p.v2, p.v3) for p in ter.polygons])
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return tri, n[:, 2] / np.linalg.norm(n, axis=1)


@pytest.mark.parametrize("kind", SHORT)
@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("height", HEIGHTS)
def test_a_short_feature_has_a_textured_top_facing_up(kind, form, height):
    plan = solid_plan(form, -35.0, 0.0, 10.0, random.Random(7))
    spec = _spec([Feature(kind, plan, height=height)])
    ter = _built(spec)
    tri, nz = _arrays(ter)
    z = spec.rooms[0].floor_z + height
    xs, ys = [p[0] for p in plan], [p[1] for p in plan]
    on_top = ((np.abs(tri[:, :, 2] - z) < 1e-3).all(axis=1)
              & (tri[:, :, 0] >= min(xs) - 1e-3).all(axis=1) & (tri[:, :, 0] <= max(xs) + 1e-3).all(axis=1)
              & (tri[:, :, 1] >= min(ys) - 1e-3).all(axis=1) & (tri[:, :, 1] <= max(ys) + 1e-3).all(axis=1))
    up = on_top & (nz > 0.999)
    ring = len(G._solid_ring(plan))
    assert up.sum() == ring, "the whole top faces up, one fan"
    assert (on_top & (nz < -0.999)).sum() == ring, "the lid under it still faces down"
    area = sum(0.5 * abs(np.cross(t[1] - t[0], t[2] - t[0])[2]) for t in tri[up])
    plan_area = 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(plan, plan[1:] + plan[:1])))
    assert area == pytest.approx(plan_area, rel=1e-4), "it covers the plan"
    wall = spec.materials[spec.rooms[0].wall_material].name
    polys = [ter.polygons[i] for i in np.nonzero(up)[0]]
    assert {ter.materials[p.material].name for p in polys} == {wall}, "textured with its material"
    assert not any(p.flags & FLAG_PASSABLE for p in polys), "collidable, as the lid is"
    uv = np.array([(ter.vertices[i].u, ter.vertices[i].v) for p in polys for i in (p.v1, p.v2, p.v3)])
    assert np.ptp(uv[:, 0]) > 0 and np.ptp(uv[:, 1]) > 0, "a texture laid on it"
    assert feature_top_faces(tri, nz > 0, spec).sum() == ring, "the readers find every face of it"


def test_a_full_height_feature_and_a_dais_add_nothing():
    plan = solid_plan("square", -35.0, 0.0, 10.0, random.Random(1))
    dais = Feature(DAIS, [(-30.0, 22.0), (10.0, 22.0), (10.0, 40.0), (-30.0, 40.0)], height=6.0, steps_side="S")
    for feats in ([Feature(PILLAR, plan)], [Feature(PLINTH, plan, height=HEIGHT)], [dais]):
        spec = _spec(feats)
        with_tops = build_mesh(spec)
        hidden = pytest.MonkeyPatch()
        hidden.setattr(G, "_shows_top", lambda *_: False)
        try:
            before = build_mesh(spec)
        finally:
            hidden.undo()
        assert with_tops.polygons == before.polygons and with_tops.vertices == before.vertices


@pytest.mark.parametrize("walls, seed", [("", 1), ("built", 3)])      # hewn rooms keep no block (S-507-Req-1)
def test_every_top_seen_from_above_faces_up_in_a_temple_build(walls, seed):
    """S-100-Req-2 (P-5-41), on a built temple, not a hand-made room: every short pillar
    has a top facing up over its whole plan, with its down lid under it (the readers' solid,
    S-100 decision 2), and every block of cut stone a level top at least as wide, its cap's
    edge (step 497); a full-height Feature meets its ceiling, so no top of it is seen from
    above."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    spec = plan_to_spec(ZonePlan(name="t", zone_type="dungeon", room_count=12, layout="graph", walls=walls,
                                 features="dense", dungeon_theme="temple", verticality="dramatic").validate(),
                        seed=seed)
    ter = _built(spec)
    tri, nz = _arrays(ter)
    short = full = 0
    for room in spec.rooms:
        for feat in room.features:
            if feat.kind not in (PILLAR, PLINTH):
                continue
            if not G._shows_top(feat, room):
                assert feat.height <= 0 or feat.height >= room.height, (room.id, feat.kind)
                full += 1
                continue
            short += 1
            z = room.floor_z + feat.height
            xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
            out = 0.5 if feat.kind == PLINTH else 1e-3
            on = ((np.abs(tri[:, :, 2] - z) < 1e-3).all(axis=1)
                  & (tri[:, :, 0] >= min(xs) - out).all(axis=1) & (tri[:, :, 0] <= max(xs) + out).all(axis=1)
                  & (tri[:, :, 1] >= min(ys) - out).all(axis=1) & (tri[:, :, 1] <= max(ys) + out).all(axis=1))
            area = lambda m: sum(0.5 * abs(np.cross(t[1] - t[0], t[2] - t[0])[2]) for t in tri[m])
            plan_area = 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1]
                                      for a, b in zip(feat.plan, feat.plan[1:] + feat.plan[:1])))
            if feat.kind == PLINTH:
                assert area(on & (nz > 0.999)) >= plan_area * (1 - 1e-4), (room.id, "a block's top")
                continue
            assert area(on & (nz > 0.999)) == pytest.approx(plan_area, rel=1e-4), (room.id, feat.kind, "up")
            assert area(on & (nz < -0.999)) == pytest.approx(plan_area, rel=1e-4), (room.id, feat.kind, "lid")
    assert short and full, "the temple builds a short Feature and a full one"


FEATURES = [Feature(PILLAR, solid_plan("cut", -35.0, 0.0, 10.0, random.Random(2)), height=2.0),
            Feature(PILLAR, solid_plan("rough", 20.0, -25.0, 14.0, random.Random(3)), height=9.0),
            Feature(DAIS, [(-30.0, 22.0), (10.0, 22.0), (10.0, 40.0), (-30.0, 40.0)], height=6.0, steps_side="S"),
            Feature(PILLAR, solid_plan("square", -10.0, 31.0, 6.0, random.Random(4)), height=10.0)]


@pytest.mark.parametrize("shaped, relief", [(False, False), (True, False), (True, True)])
def test_the_readers_see_the_room_as_they_did_before_the_tops(shaped, relief, monkeypatch):
    spec = _spec(FEATURES, shaped=shaped, relief=relief, seed=3)
    ter = _built(spec)
    surf = build_walk_surface(ter, AGENT, spec=spec)
    ctx = [c.to_dict() for c in contexts(spec, ter)]
    verdict = check_features(surf, spec.rooms[0], spec, AGENT)
    tri, nz = _arrays(ter)
    tops = feature_top_faces(tri, nz > 0, spec)
    assert tops.any()
    n = len(tops)                   # the mesh's faces; the floor pieces cut (step 103) follow
    assert not surf.standable[:n][tops].any() and not surf.solid[:n][tops].any()

    monkeypatch.setattr(G, "_shows_top", lambda *_: False)
    # The readers' feature_tops lives in shapes.tops since step 468 and reads its own name.
    import generators.shapes.tops as tops_mod
    monkeypatch.setattr(tops_mod, "_shows_top", lambda *_: False)
    old = _built(spec)
    old_surf = build_walk_surface(old, AGENT, spec=spec)
    # The same faces, the tops aside: the same floor, the same solids, the same verdict.
    keep = np.nonzero(~tops)[0]
    m = len(old.polygons)
    assert len(keep) == m
    assert np.array_equal(surf.standable[keep], old_surf.standable[:m])
    assert np.array_equal(surf.solid[keep], old_surf.solid[:m])
    assert np.array_equal(surf.verts[surf.faces[n:]], old_surf.verts[old_surf.faces[m:]])
    assert np.array_equal(surf.standable[n:], old_surf.standable[m:])
    assert check_features(old_surf, spec.rooms[0], spec, AGENT) == verdict
    assert [c.to_dict() for c in contexts(spec, old)] == ctx
