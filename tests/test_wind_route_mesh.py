"""Winding routes task 2 (Requirement 3; design "Mesh"): a corridor with a ``path`` is built as
one winding strip from opening to opening, flat over both run-outs, its rise spread over the
rest, every floor piece rising at most ``MAX_SEG_RISE``; the traversability gate passes.
"""

import functools
import math
from unittest.mock import patch

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.ter import FLAG_PASSABLE
from generators.geometry import (MAX_SEG_RISE, MeshBuilder, _corridor_openings, _ensure_materials, drop_end,
                                 room_mouths)
from generators.layout import ENTRY_MAX
from generators.mesh.passage import mouth as cave_mouth
from generators.routing import strip_corners

#: (theme, seed, rooms, verticality): 10 cave and 5 warren graph builds, 8-30 rooms, each verticality.
BUILDS = [("cave", s, r, v) for s, (r, v) in enumerate(
    [(8, "flat"), (12, "moderate"), (16, "dramatic"), (20, "flat"), (25, "moderate"),
     (30, "dramatic"), (10, "flat"), (14, "moderate"), (22, "dramatic"), (28, "flat")])]
BUILDS += [("warren", 100 + s, r, v) for s, (r, v) in enumerate(
    [(8, "flat"), (14, "moderate"), (20, "dramatic"), (26, "flat"), (30, "moderate")])]
IDS = [f"{t}{s}-{r}-{v}" for t, s, r, v in BUILDS]


@functools.lru_cache(maxsize=None)
def _spec(theme, seed, rooms, verticality):
    from generators.pipeline import _with_decor
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme, "layout": "graph",
                                   "room_count": rooms, "verticality": verticality}, [])
    plan.name = f"wrm_{theme}{seed}"
    return _with_decor(plan_to_spec(plan, seed=seed, warnings=[]))


def _floor_tris(spec, cor):
    """The floor triangles ``add_corridor`` lays for ``cor`` alone: (3 x (x, y, z))."""
    _ensure_materials(spec)
    mb = MeshBuilder()
    # The frames of a long passage (step 497) are no floor, though a beam's top faces up.
    with patch.object(MeshBuilder, "_add_passage_frames", lambda *a, **k: None):
        mb.add_corridor(cor, spec)
    out = []
    for p in mb.polygons:
        if p.flags & FLAG_PASSABLE:
            continue        # a flooded corridor's water (step 318) is no floor
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        if all(v.nz == 1 for v in vs):
            out.append([(v.x, v.y, v.z) for v in vs])
    return out


#: These checks are of a passage that reaches its door's plane, as one without a cave's mouth does
#: (S-505-Req-2; a new mouth is tested in test_rock_mouths.py).
NO_CAVE_MOUTH = patch.object(cave_mouth, "plan_mouth", lambda *args, **kwargs: None)


@pytest.mark.parametrize("case", BUILDS, ids=IDS)
@NO_CAVE_MOUTH
def test_path_strip_pieces_and_ends(case):
    """Every path corridor's floor is one strip: no piece rises more than MAX_SEG_RISE, its
    ends are the straight route's square doorway ends at the rooms' heights, and nothing of it
    lies outside the path's strip (no straight leg, no bend square)."""
    spec = _spec(*case)
    for cor in spec.corridors:
        if not cor.path:
            continue
        tris = _floor_tris(spec, cor)
        assert tris, cor.id
        for tri in tris:
            zs = [p[2] for p in tri]
            assert max(zs) - min(zs) <= MAX_SEG_RISE + 1e-6, (cor.id, tri)
        hw = cor.width / 2
        # Each end's two corners: square across the line, or for an angled end (random
        # placement task 10) cut along the wall it leaves, as ``strip_corners`` lays them.
        # At a flush door the strip is cut at the room's wall plane (step 252): each corner
        # slides along the end's run-out to the plane.
        # A splayed mouth (step 392) slides each corner out along the wall by its splay.
        corners = strip_corners(cor.path, hw)
        rooms = {r.id: r for r in spec.rooms}
        mouths = [m for m in (_mouth(spec, cor, end, rooms.get(rid))
                              for end, rid in (("from", cor.from_room), ("to", cor.to_room))) if m]
        lower = drop_end(cor, rooms)
        for end, pair, z, rid, run in (
                ("from", corners[0], cor.from_z, cor.from_room, (cor.path[0], cor.path[1])),
                ("to", corners[-1], cor.to_z, cor.to_room, (cor.path[-1], cor.path[-2]))):
            for x, y in pair:
                want = list(_at_wall_plane((x, y), z, rooms.get(rid), run, ledge=end == lower))
                for axis, plane, c0, c1, lo, hi, _depth in mouths:
                    if abs(want[axis] - plane) <= 1e-6 and c0 - 1e-6 <= want[1 - axis] <= c1 + 1e-6:
                        want[1 - axis] += -lo if want[1 - axis] <= (c0 + c1) / 2 else hi
                assert any(math.dist(p, want) < 1e-6 for tri in tris for p in tri), (cor.id, want)
        lo, hi = min(cor.from_z, cor.to_z), max(cor.from_z, cor.to_z)
        for tri in tris:
            for x, y, z in tri:
                assert lo - 1e-6 <= z <= hi + 1e-6
                if any(abs((x, y)[axis] - plane) <= depth + 1e-6 and c0 - lo - 1e-6 <= (x, y)[1 - axis] <= c1 + hi + 1e-6
                       for axis, plane, c0, c1, lo, hi, depth in mouths):
                    continue        # in a splayed mouth, its run back to the strip's width
                near = min(_seg_dist((x, y), p, q) for p, q in zip(cor.path, cor.path[1:]))
                # A mitre at a 60 degree turn; an angled end's cap, up to ENTRY_MAX off
                # square, and the mitres of its entry line's turns (random placement task 10).
                most = max(30.0, ENTRY_MAX if cor.entry else 0.0,
                           max(_turns(cor.path)) / 2 if cor.entry else 0.0)
                assert near <= hw / math.cos(math.radians(most)) + 1e-6, (cor.id, x, y)


def _grade(tri):
    """A floor triangle's grade (rise over run, its steepest)."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    return math.hypot(nx, ny) / abs(nz) if abs(nz) > 1e-12 else math.inf


@pytest.mark.parametrize("case", BUILDS, ids=IDS)
def test_path_inner_edges_keep_the_grade(case):
    """S-265-Req-1: a line's rise is spread by each run's span across its strip, the inner edge
    of a bend, so no floor face of a path corridor is steeper than the layout's 0.5 grade
    (it was 1.6 on a held line's short run after a sharp turn)."""
    spec = _spec(*case)
    for cor in spec.corridors:
        if cor.path:
            assert max(map(_grade, _floor_tris(spec, cor))) <= 0.5 + 1e-3, cor.id


def test_cave_seed_3_angled_line_keeps_the_grade():
    """S-265-Req-1: cave graph seed 3's corr_2, an angled line whose centre line climbed at
    0.445 and its inner edge at 0.53, stays at the grade cap or under."""
    spec = plan_to_spec(ZonePlan(name="g", zone_type="dungeon", layout="graph",
                                 dungeon_theme="cave").validate(), seed=3, warnings=[])
    cor = next(c for c in spec.corridors if c.id == "corr_2")
    assert max(map(_grade, _floor_tris(spec, cor))) <= 0.5 + 1e-3


def _mouth(spec, cor, end, room):
    """``cor``'s splayed mouth at ``end`` in ``room`` (step 392, ``room_mouths``): (axis,
    plane, c0, c1, lo, hi, depth), or None for a square one."""
    if room is None:
        return None
    m = room_mouths(room, spec).get((cor.id, end))
    if m is None:
        return None
    (x0, y0, _), (x1, y1, _) = room.bounds
    for _c, e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
        if e == end:
            return (0 if side in "EW" else 1, {"E": x1, "W": x0, "N": y1, "S": y0}[side], c0, c1, m[0], m[1], m[2])
    return None


def _at_wall_plane(pt, z, room, run, ledge=False):
    """``pt`` (an end corner 2 u inside ``room``) slid along ``run`` (the end's run-out, from
    the room outward) to the room's wall plane it leaves by, when the door is flush or a
    drop's ``ledge``; else ``pt`` itself."""
    if room is None or (not ledge and abs(z - room.floor_z) > 0.01):
        return (pt[0], pt[1], z)
    (x0, y0, _), (x1, y1, _) = room.bounds
    (ax, ay), (bx, by) = run
    dx, dy = bx - ax, by - ay
    axis = 0 if abs(dx) >= abs(dy) else 1
    d = (dx, dy)[axis]
    plane = ((x1 if d > 0 else x0), (y1 if d > 0 else y0))[axis]
    t = (plane - pt[axis]) / d
    if t <= 0:
        return (pt[0], pt[1], z)
    return (pt[0] + dx * t, pt[1] + dy * t, z)


def _turns(line):
    """The turn (degrees) at each interior vertex of ``line``."""
    out = []
    for a, b, c in zip(line, line[1:], line[2:]):
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        out.append(abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))))
    return out or [0.0]


def _seg_dist(pt, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(pt[0] - a[0] - t * dx, pt[1] - a[1] - t * dy)


@pytest.mark.slow
@pytest.mark.parametrize("case", BUILDS, ids=IDS)
def test_builds_pass_the_gate(case, tmp_path):
    """The built zone passes the traversability gate with the corridor checks, as the themed
    navigability sweep runs it."""
    from analyzer.traverse import validate
    from generators.builder import ZoneBuilder
    spec = _spec(*case)
    res = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = validate(res.eqg_path, spec=spec, check_corridors=True)
    bad = [f"{r.room_id}: {r.reason or 'unreachable'}" for r in report.rooms if not r.reachable]
    bad += [f"{o.room_id}: {o.reason}" for o in report.outlines if not o.ok]
    bad += [f"corridor {c.corridor_id}: {c.reason}" for c in report.corridors if not c.connected]
    bad += [f"conflict {c}" for c in report.conflicts]
    assert report.passed and report.corridors_passed, bad


def test_most_builds_have_paths():
    """The builds above exercise the path mesh: most rough cave corridors carry a path (warrens,
    whose rooms sit closer, get fewer). A throat (cave clumps task 3: no longer than its width
    door to door) is too short to wind and isn't counted."""
    from generators.routing import corridor_route
    rough = with_path = 0
    for case in BUILDS:
        if case[0] != "cave":
            continue
        spec = _spec(*case)
        rooms = {r.id: r for r in spec.rooms}
        for cor in spec.corridors:
            wps = corridor_route(cor, rooms).waypoints
            if sum(math.dist(a[:2], b[:2]) for a, b in zip(wps, wps[1:])) <= cor.width + 1e-6:
                continue
            if cor.rough > 0 and cor.transition is None:
                rough += 1
                with_path += bool(cor.path)
    assert with_path >= 0.6 * rough, (with_path, rough)
