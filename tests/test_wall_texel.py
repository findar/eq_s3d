"""Every wall face is textured at its material's one scale and lines up with the faces beside
it on the same wall plane (step 435, S-435-Req-1).

The user's look (2026-12-12, seed 2009 dramatic, Districts fortress:giant and warren:goblin):
a narrow band of a brick wall, floor to roof, whose bricks sat offset from the faces either
side. The giant hall past room_1 was a rough leg (``_add_rough_leg``) whose far wall ran its
pieces one way while counting its texture run the other, so every piece's bricks started a
piece and a half off from where its neighbour's ended.

Two measures over a build's wall faces (a vertical face of a wall material):

- **scale**: the texels per world unit along ``u`` and along ``v``, against the material's
  (``1 / texel_density``); off by more than 5% is a fault;
- **seam**: two coplanar faces of one material sharing an edge whose ``(u, v)`` differ along
  it by other than a whole repeat: the texture breaks there.

A doorway's timber post ends under its beam, and wears its planks upright where the beam's lie
level (step 497): they are two timbers, so the picture breaks where they meet, and only there.

A rock wall's picture is drawn wider or narrower along the wall, so that a whole number of
pictures goes round its room, and round a pillar, plinth or dais in it (S-494-Req-7,
``FeatureMesh._width_round``). A boulder's faces are not walls here: its picture is one
unrolled rock, which ``tests/test_boulders.py`` judges.

The sides of a pillar that reaches its roof (step 497) end its brick on a joint and fit its rock
round it, so they are let off by where they stand. A brick one is held between two thirds and one
and a half of the material's scale. A rock one takes its picture a whole number of times round,
never cut, and as much larger or smaller up it as round it (S-508-Req-3), so between its wide head
and its narrow waist a face may be up to five times smaller than on the wall (a kobold's thinnest
column under a 48 u picture needs 4.4) or 2.2 times larger; the owner agreed to these bounds.

Seeds 1-40 cycle through several races and themes; each is a plain build (no gate), as
the planner makes it from a ZonePlan, so the sweep covers what the generator draws.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np
import pytest

from generators.stonework import TIMBER
from tests.pbt_helpers import face_inside, frame_footprints, post_joints, rail_footprints

#: A face whose texel scale differs from its material's by more than this is off.
SCALE_TOL = 0.05
#: A bone wall is eased in height, once for the whole room, so that the stone band over it cuts
#: no skull (S-487, ``matched.clear_stretch``): by 19% at most in the 81 ossuaries of 40 tombs.
EASE_TOL = 0.2
#: A rock wall's picture along the wall: a whole number of them round a room that takes more
#: than 0.7 of one, so each is between 2/3 and 1/0.7 of its size (S-494-Req-7).
ROUND_SCALE = (2 / 3, 1 / 0.7)
#: Two faces' (u, v) along a shared edge may differ by a whole repeat and this much.
SEAM_TOL = 0.01
#: A wall face stands within this of vertical (|normal z|).
WALL_NZ = 0.3
#: A face whose least height (twice its area over its longest edge) is under this many world
#: units is a sliver (a cut's leftover), too thin to show its texture.
SLIVER = 0.05
#: A brick pillar's side may be this far off the material's scale, and a rock column's this far.
PILLAR_BOUNDS = (2 / 3, 1.5)
ROCK_PILLAR_BOUNDS = (0.45, 5.0)

#: The sweep's plans, a seed's taking ``CONFIGS[seed % len(CONFIGS)]``: the user's look first,
#: then races and themes whose walls come from rooms, halls (rough or square), stairs and
#: Features.
CONFIGS: List[dict] = [
    dict(zone_type="dungeon", layout="graph", verticality="dramatic", room_count=12,
         districts=True, district_relationship="intrusion",
         district_plan=[{"purpose": "fortress", "race": "giant"},
                        {"purpose": "warren", "race": "goblin"}]),
    dict(zone_type="dungeon", dungeon_race="goblin", dungeon_theme="warren"),
    dict(zone_type="dungeon", dungeon_race="giant", dungeon_theme="fortress", verticality="dramatic"),
    dict(zone_type="dungeon", dungeon_race="kobold", dungeon_theme="mine_delve"),
    dict(zone_type="dungeon", dungeon_race="troll", dungeon_theme="cave"),
    dict(zone_type="dungeon", dungeon_race="gnoll", dungeon_theme="temple"),
    dict(zone_type="dungeon", dungeon_race="sarnak", dungeon_theme="tomb", layout="classic"),
    dict(zone_type="dungeon", dungeon_race="ogre", dungeon_theme="ice_keep"),
    dict(zone_type="city"),
    dict(zone_type="dungeon", dungeon_race="dragon", dungeon_theme="wizard_lair"),
]
SEEDS = range(1, 41)


def wall_faces(ter, densities: Dict[str, float], walls: set, rails=(), boulders=(),
               frames=(), framed=frozenset()):
    """Each wall face as (index, material name, corners (3, 3), uvs (3, 2), unit normal,
    its material's UV per world unit). A face inside one of the ``boulders``' boxes, each
    its (low, high) corners, is left out."""
    out = []
    for i, p in enumerate(ter.polygons):
        name = ter.materials[p.material].name
        if name not in walls:
            continue
        vs = [ter.vertices[j] for j in (p.v1, p.v2, p.v3)]
        P = np.array([[v.x, v.y, v.z] for v in vs])
        # A timber rail's planks are laid along each part, finer than a wall: left out by
        # where it stands, since a doorway's timber is the same material.
        if name == TIMBER and face_inside(P, rails):
            continue
        # So is a frame along a passage (``framed``: what the frames are made of): its stones
        # are fitted to each of its parts.
        if name in framed and face_inside(P, frames):
            continue
        n = np.cross(P[1] - P[0], P[2] - P[0])
        area = np.linalg.norm(n)
        longest = max(np.linalg.norm(P[a] - P[a - 1]) for a in range(3))
        if area < 1e-3 or area / longest < SLIVER:
            continue                     # a sliver shows no texture to judge
        if any(np.all(P >= low) and np.all(P <= high) for low, high in boulders):
            continue
        n /= area
        if abs(n[2]) > WALL_NZ:
            continue
        UV = np.array([[v.u, v.v] for v in vs])
        out.append((i, name, P, UV, n, 1.0 / densities[name]))
    return out


def _gradients(P, UV):
    """The world-space gradients of u and of v over triangle P."""
    e1, e2 = P[1] - P[0], P[2] - P[0]
    G = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]])
    k = np.linalg.solve(G, np.array([UV[1] - UV[0], UV[2] - UV[0]]))
    return k[0, 0] * e1 + k[1, 0] * e2, k[0, 1] * e1 + k[1, 1] * e2


def measure(ter, densities: Dict[str, float], walls: set, eased=frozenset(), rails=(),
            rock=frozenset(), boulders=(), frames=(), framed=frozenset(),
            joints=()) -> Tuple[list, list]:
    """(off-scale faces, broken seams) over a TER's wall faces: each off face as (index,
    material, u ratio, v ratio, centre), each seam as (index, index, material, edge midpoint,
    (du, dv) off a whole repeat). The walls in ``eased`` may be off by ``EASE_TOL`` up the wall,
    those in ``rock`` by ``ROUND_SCALE`` along it. The timber on ``rails`` (``rail_footprints``)
    isn't measured, nor what stands on ``frames`` (``frame_footprints``) in a material of
    ``framed``. Nor is the timber's seam where a post meets its beam (``joints``,
    ``post_joints``)."""
    faces = wall_faces(ter, densities, walls, rails, boulders, frames, framed)
    off, seams = [], []
    edges = defaultdict(list)
    for k, (i, name, P, UV, n, s) in enumerate(faces):
        gu, gv = _gradients(P, UV)
        ru, rv = np.linalg.norm(gu) / s, np.linalg.norm(gv) / s
        low, high = ROUND_SCALE if name in rock else (1 - SCALE_TOL, 1 + SCALE_TOL)
        if not low <= ru <= high or abs(rv - 1) > (EASE_TOL if name in eased else SCALE_TOL):
            off.append((i, name, round(float(ru), 3), round(float(rv), 3), P.mean(0).round(1).tolist()))
        keys = [tuple(np.round(c, 2)) for c in P]
        for a in range(3):
            edges[tuple(sorted((keys[a], keys[(a + 1) % 3])))].append(k)
    for (ka, kb), on in edges.items():
        for x in range(len(on)):
            for y in range(x + 1, len(on)):
                A, B = faces[on[x]], faces[on[y]]
                if A[1] != B[1] or A[4] @ B[4] < 0.999 or abs(A[2][0] @ A[4] - B[2][0] @ A[4]) > 0.05:
                    continue
                if A[1] == TIMBER and _post_meets_beam(A[2], B[2], np.array([ka, kb]), joints):
                    continue
                worst = np.zeros(2)
                for c in (np.array(ka), np.array(kb)):
                    d = _uv_at(A, c) - _uv_at(B, c)
                    worst = np.maximum(worst, np.abs(d - np.round(d)))
                if worst.max() > SEAM_TOL:
                    mid = ((np.array(ka) + np.array(kb)) / 2).round(1).tolist()
                    seams.append((A[0], B[0], A[1], mid, worst.round(3).tolist()))
    return off, seams


def _post_meets_beam(P, Q, edge, joints) -> bool:
    """Whether the edge two faces (corners ``P`` and ``Q``) share is where a post ends under its
    beam: level at one of the ``joints``' undersides, one face below it and the other above."""
    for x0, y0, x1, y1, z in joints:
        foot = [(x0, y0, x1, y1)]
        if (np.abs(edge[:, 2] - z) <= 0.02).all() and face_inside(P, foot) and face_inside(Q, foot):
            low, high = sorted((P, Q), key=lambda face: face[:, 2].mean())
            if low[:, 2].max() <= z + 0.02 and high[:, 2].min() >= z - 0.02:
                return True
    return False


def _uv_at(face, c):
    """A face's (u, v) at point ``c`` of its plane (linear over the face)."""
    _, _, P, UV, _, _ = face
    gu, gv = _gradients(P, UV)
    d = c - P[0]
    return UV[0] + np.array([gu @ d, gv @ d])


def _pillar_rings(spec) -> list:
    """The outline no part of a pillar that reaches its roof stands out of, for each of them."""
    from generators.shapes.courses import corners_of
    from generators.shapes.pillars import reach_of, reaches_roof

    return [np.array(reach_of(corners_of(feature.plan)), dtype=float)
            for room in spec.rooms for feature in room.features if reaches_roof(feature)]


def _of_a_pillar(face, rings, rock) -> bool:
    """Whether the off face (``measure``'s) stands on a pillar and is within its bounds; a
    material in ``rock`` is a rock column's."""
    _, name, ru, rv, centre = face
    least, most = ROCK_PILLAR_BOUNDS if name in rock else PILLAR_BOUNDS
    if not (least <= ru <= most and least <= rv <= most):
        return False
    for ring in rings:
        along = np.roll(ring, -1, axis=0) - ring
        to = np.array(centre[:2]) - ring
        if (along[:, 0] * to[:, 1] - along[:, 1] * to[:, 0] >= -0.1 * np.linalg.norm(along, axis=1)).all():
            return True
    return False


def build_and_measure(seed: int, out_dir) -> Tuple[list, list]:
    """Build the sweep's plan for ``seed`` and measure it."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from core.pfs import PfsArchive
    from core.ter import TerFile
    from generators.builder import ZoneBuilder, surface_of

    plan = ZonePlan.from_controls(dict(CONFIGS[seed % len(CONFIGS)], name=f"wt{seed}"), [])
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    result = ZoneBuilder(spec).build(output_dir=out_dir, write_glb=False)
    ter = TerFile.from_bytes(PfsArchive.from_file(result.eqg_path).get(f"ter_{spec.name}.ter"))
    densities = {m.name: (m.texel_density or 100.0) for m in spec.materials.values()}
    from generators.textures.recipes import NATURAL, resolve
    # A trim maps to its band (S-453) and a laid door frame to its strips (S-453): neither
    # keeps the wall's scale, as test_texel_density and test_wall_uvs leave them out too.
    walls = {name for name in densities if surface_of(name)[2] == "wall"
             and not ((rec := resolve(name)) is not None and (rec.family == "trim" or "frame" in rec.params))}
    bones = {name for name in walls if (rec := resolve(name)) is not None and rec.family == "bones"}
    rock = {name for name in walls if (rec := resolve(name)) is not None and rec.family in NATURAL}
    off, seams = measure(ter, densities, walls, bones, rail_footprints(spec), rock, _boulder_boxes(spec),
                         frame_footprints(spec), {cor.frames for cor in spec.corridors if cor.frames},
                         post_joints(spec))
    rings = _pillar_rings(spec)
    return [face for face in off if not _of_a_pillar(face, rings, rock)], seams


def _boulder_boxes(spec) -> list:
    """The box round each boulder of ``spec``'s rooms, as its (low, high) corners."""
    from generators.room_features import BOULDER
    boxes = []
    for room in spec.rooms:
        for feature in room.features:
            if feature.kind != BOULDER:
                continue
            plan = np.array(feature.plan)
            top = room.floor_z + (feature.height or room.height)
            boxes.append(((*(plan.min(axis=0) - 0.1), room.floor_z - 0.1),
                          (*(plan.max(axis=0) + 0.1), top + 0.1)))
    return boxes


@pytest.mark.slow
@pytest.mark.parametrize("block", range(4))
def test_wall_faces_keep_scale_and_line_up(block, tmp_path, no_api_keys):
    """Seeds 1-40 (ten each block): no wall face off its material's scale by more than 5% (a
    bone wall may be eased further in height), and no broken seam between two coplanar faces of
    one wall (S-435-Req-1)."""
    bad = {}
    for seed in list(SEEDS)[block * 10:(block + 1) * 10]:
        off, seams = build_and_measure(seed, tmp_path / str(seed))
        if off or seams:
            bad[seed] = (len(off), len(seams), off[:3], seams[:3])
    assert not bad, bad


def _measure_builder(mb):
    ter = type("T", (), {})()
    ter.polygons, ter.vertices = mb.polygons, mb.vertices
    ter.materials = [type("M", (), {"name": n})() for n in ("floor", "wall", "ceiling")]
    return measure(ter, {"floor": 64.0, "wall": 64.0, "ceiling": 64.0}, {"wall"})


def test_solid_sides_run_on():
    """A Feature's long side is split at ``WALL_ROW`` (``_solid_ring``); its pieces read on as
    one wall."""
    from generators.geometry import MeshBuilder

    mb = MeshBuilder()
    mb._uv_scale = {0: 1 / 64.0, 1: 1 / 64.0, 2: 1 / 64.0}
    mb._add_solid([(0.0, 0.0), (90.0, 0.0), (90.0, 40.0), (0.0, 40.0)], 0.0, 30.0, 1, 0)
    assert sum(p.material == 1 for p in mb.polygons) > 16
    off, seams = _measure_builder(mb)
    assert not off and not seams, (off, seams)


def test_winding_leg_walls_run_on():
    """A winding leg's walls (``_add_winding_leg``) read on across their pieces too."""
    from generators.geometry import MeshBuilder

    mb = MeshBuilder()
    mb._uv_scale = {0: 1 / 64.0, 1: 1 / 64.0, 2: 1 / 64.0}
    assert mb._add_winding_leg([(10.0, 40.0), (100.0, 40.0), (140.0, 80.0), (140.0, 190.0)],
                               5.0, 5.0, 10.0, 30.0, 0.0, 0, 1, 2)
    off, seams = _measure_builder(mb)
    assert not off and not seams, (off, seams)


def test_rough_leg_walls_run_on():
    """A straight rough leg's two walls read on across every piece: each wall's texture is
    one run, world-aligned, on both sides and both axes (the strip's cause)."""
    from generators.geometry import MeshBuilder

    for along_x in (True, False):
        mb = MeshBuilder()
        mb._uv_scale = {0: 1 / 64.0, 1: 1 / 64.0, 2: 1 / 64.0}
        f, t = ((10.0, 40.0), (190.0, 40.0)) if along_x else ((40.0, 10.0), (40.0, 190.0))
        mb._add_rough_leg(f[0], f[1], 5.0, t[0], t[1], 5.0, along_x, 20.0, 30.0, 0.0, 0, 1, 2)
        polys = [p for p in mb.polygons if p.material == 1]
        assert len(polys) > 4                         # several pieces a side
        off, seams = _measure_builder(mb)
        assert not off and not seams, (along_x, off, seams)
        for p in polys:                               # world-aligned: u = (P . right) * scale
            vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
            right = (-vs[0].ny, vs[0].nx)
            for v in vs:
                assert v.u == pytest.approx((v.x * right[0] + v.y * right[1]) / 64.0, abs=1e-9)
                assert v.v == pytest.approx(-v.z / 64.0, abs=1e-9)


def test_a_post_breaks_from_its_beam_and_nowhere_else():
    """The joint of a post and its beam is let break (``_post_meets_beam``); a break part way up
    the post, or between two of its faces side by side, is still a fault."""
    def seams(split_z, joints, side_by_side=False):
        ter = type("T", (), {})()
        ter.materials = [type("M", (), {"name": TIMBER})()]
        ter.vertices, ter.polygons = [], []

        def face(y0, y1, z0, z1, shift):
            base = len(ter.vertices)
            for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1)):
                ter.vertices.append(type("V", (), dict(x=0.0, y=y, z=z, u=y / 64 + shift, v=-z / 64))())
            for k in (1, 2):
                ter.polygons.append(type("P", (), dict(v1=base, v2=base + k, v3=base + k + 1, material=0))())

        if side_by_side:
            face(0.0, 1.0, 0.0, split_z, 0.0)
            face(1.0, 2.0, 0.0, split_z, 0.3)
        else:
            face(0.0, 2.0, 0.0, split_z, 0.0)
            face(0.0, 2.0, split_z, 14.0, 0.3)
        return measure(ter, {TIMBER: 64.0}, {TIMBER}, joints=joints)[1]

    joint = [(-1.0, 0.0, 1.0, 2.0, 10.0)]
    assert seams(10.0, ()) and not seams(10.0, joint)
    assert seams(5.0, joint)
    assert seams(10.0, joint, side_by_side=True)
