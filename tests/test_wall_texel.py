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

Seeds 1-40 cycle through several races and themes; each is a plain build (no gate), as
the planner makes it from a ZonePlan, so the sweep covers what the generator draws.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np
import pytest

from generators.stonework import TIMBER

#: A face whose texel scale differs from its material's by more than this is off.
SCALE_TOL = 0.05
#: A bone wall is eased in height, once for the whole room, so that the stone band over it cuts
#: no skull (S-487, ``matched.clear_stretch``): by 19% at most in the 81 ossuaries of 40 tombs.
EASE_TOL = 0.2
#: Two faces' (u, v) along a shared edge may differ by a whole repeat and this much.
SEAM_TOL = 0.01
#: A wall face stands within this of vertical (|normal z|).
WALL_NZ = 0.3
#: A face whose least height (twice its area over its longest edge) is under this many world
#: units is a sliver (a cut's leftover), too thin to show its texture.
SLIVER = 0.05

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


def rail_footprints(spec) -> list:
    """Where the rails of ``spec`` stand, as (x0, y0, x1, y1): along each deck's two edges and
    on the plane of each bare well."""
    from generators.geometry import (RAIL_COPING_W, bridge_layout, corridor_body_h, lane_edges,
                                     stair_layout)
    from generators.semantics import DEFAULT_RACE_HEIGHT

    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor in spec.corridors:
        width = RAIL_COPING_W * corridor_body_h(cor.height) / DEFAULT_RACE_HEIGHT
        deck = bridge_layout(cor, rooms) if cor.bridge else None
        if deck is not None:
            for side in (-1, 1):
                edges = sorted((deck.cross + side * deck.hw,
                                deck.cross + side * (deck.hw + width)))
                out.append((deck.along_x, deck.s0, deck.s1, *edges))
        lay = stair_layout(cor, rooms)
        if lay is not None and lay.well != "walled" and not (lay.spiral or lay.pit):
            plane = lane_edges(lay)[1]
            x0, y0, x1, y1 = lay.stairwell
            along = (y0, y1) if lay.along_x else (x0, x1)
            out.append((not lay.along_x, *along, plane - width / 2, plane + width / 2))
    # each as (runs along x, from, to, across from, across to)
    return [(a0, c0, a1, c1) if along_x else (c0, a0, c1, a1)
            for along_x, a0, a1, c0, c1 in out]


def _inside(P, footprints) -> bool:
    """Whether the face with corners ``P`` lies wholly in one of ``footprints``."""
    return any((P[:, 0] >= x0 - 0.01).all() and (P[:, 0] <= x1 + 0.01).all()
               and (P[:, 1] >= y0 - 0.01).all() and (P[:, 1] <= y1 + 0.01).all()
               for x0, y0, x1, y1 in footprints)


def wall_faces(ter, densities: Dict[str, float], walls: set, rails=()):
    """Each wall face as (index, material name, corners (3, 3), uvs (3, 2), unit normal,
    its material's UV per world unit)."""
    out = []
    for i, p in enumerate(ter.polygons):
        name = ter.materials[p.material].name
        if name not in walls:
            continue
        vs = [ter.vertices[j] for j in (p.v1, p.v2, p.v3)]
        P = np.array([[v.x, v.y, v.z] for v in vs])
        # A timber rail's planks are laid along each part, finer than a wall: left out by
        # where it stands, since a doorway's timber is the same material.
        if name == TIMBER and _inside(P, rails):
            continue
        n = np.cross(P[1] - P[0], P[2] - P[0])
        area = np.linalg.norm(n)
        longest = max(np.linalg.norm(P[a] - P[a - 1]) for a in range(3))
        if area < 1e-3 or area / longest < SLIVER:
            continue                     # a sliver shows no texture to judge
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


def measure(ter, densities: Dict[str, float], walls: set, eased=frozenset(),
            rails=()) -> Tuple[list, list]:
    """(off-scale faces, broken seams) over a TER's wall faces: each off face as (index,
    material, u ratio, v ratio, centre), each seam as (index, index, material, edge midpoint,
    (du, dv) off a whole repeat). The walls in ``eased`` may be off by ``EASE_TOL`` up the wall.
    The timber on ``rails`` (``rail_footprints``) isn't measured."""
    faces = wall_faces(ter, densities, walls, rails)
    off, seams = [], []
    edges = defaultdict(list)
    for k, (i, name, P, UV, n, s) in enumerate(faces):
        gu, gv = _gradients(P, UV)
        ru, rv = np.linalg.norm(gu) / s, np.linalg.norm(gv) / s
        if abs(ru - 1) > SCALE_TOL or abs(rv - 1) > (EASE_TOL if name in eased else SCALE_TOL):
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
                worst = np.zeros(2)
                for c in (np.array(ka), np.array(kb)):
                    d = _uv_at(A, c) - _uv_at(B, c)
                    worst = np.maximum(worst, np.abs(d - np.round(d)))
                if worst.max() > SEAM_TOL:
                    mid = ((np.array(ka) + np.array(kb)) / 2).round(1).tolist()
                    seams.append((A[0], B[0], A[1], mid, worst.round(3).tolist()))
    return off, seams


def _uv_at(face, c):
    """A face's (u, v) at point ``c`` of its plane (linear over the face)."""
    _, _, P, UV, _, _ = face
    gu, gv = _gradients(P, UV)
    d = c - P[0]
    return UV[0] + np.array([gu @ d, gv @ d])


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
    from generators.textures.recipes import resolve
    # A trim maps to its band (S-453) and a laid door frame to its strips (S-453): neither
    # keeps the wall's scale, as test_texel_density and test_wall_uvs leave them out too.
    walls = {name for name in densities if surface_of(name)[2] == "wall"
             and not ((rec := resolve(name)) is not None and (rec.family == "trim" or "frame" in rec.params))}
    bones = {name for name in walls if (rec := resolve(name)) is not None and rec.family == "bones"}
    return measure(ter, densities, walls, bones, rail_footprints(spec))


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
