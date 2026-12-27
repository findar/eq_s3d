"""Small slips at doors and corners (step 494 task 12, S-494-Req-7): no frame's picture under
a drop's door, no splay where a passage turns at once, a framed door's posts left their wall,
and a rock wall's picture unbroken round its room."""

import math
from functools import lru_cache

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry
from generators.geometry import _corridor_openings, corridor_route, door_flares, room_mouths
from generators.mesh import bridges
from generators.textures.recipes import NATURAL, resolve

TOL = 0.05


@lru_cache(maxsize=None)
def built(theme: str, seed: int):
    """A sixteen-room graph dungeon of ``theme`` at ``seed``: its spec and its mesh."""
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    return spec, geometry.build_mesh(spec)


def faces(mesh):
    """Every face's corners ``(F, 3, 3)``, picture places ``(F, 3, 2)`` and material names."""
    corners = [[mesh.vertices[i] for i in (p.v1, p.v2, p.v3)] for p in mesh.polygons]
    at = np.array([[(v.x, v.y, v.z) for v in face] for face in corners])
    pictures = np.array([[(v.u, v.v) for v in face] for face in corners])
    return at, pictures, np.array([mesh.materials[p.material].name for p in mesh.polygons])


def door_plane(room, side):
    """The wall ``side`` of ``room``: the axis it stands across and where on it."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    return {"N": (1, y1), "S": (1, y0), "E": (0, x1), "W": (0, x0)}[side]


def turns_at_once(room, spec, cor, end) -> bool:
    """Whether ``cor`` turns under ``MOUTH_RUN`` past ``room``'s wall at its ``end``."""
    legs = corridor_route(cor, {r.id: r for r in spec.rooms}).waypoints
    first, then = legs[:2] if end == "from" else legs[:-3:-1]
    for _cor, e, side, *_ in _corridor_openings(room, spec, [cor]):
        if e != end or len(legs) < 3 or cor.path:
            continue
        axis, at = door_plane(room, side)
        return math.dist(first[:2], then[:2]) - abs(first[axis] - at) - cor.width / 2 < geometry.MOUTH_RUN
    return False


def test_no_frame_picture_stands_under_a_drops_door():
    """A drop comes out high in temple seed 1's room_14: between the frame's posts, under the
    doorway's floor, the wall keeps its own picture."""
    spec, mesh = built("temple", 1)
    at, _pictures, names = faces(mesh)
    middle = at.mean(axis=1)
    high = 0
    for room in spec.rooms:
        for _cor, _end, side, c0, c1, _top, floor in _corridor_openings(room, spec):
            if not room.door_surround or floor < room.floor_z + 1.0:
                continue
            high += 1
            axis, plane = door_plane(room, side)
            under = ((names == room.door_surround) & np.all(np.abs(at[:, :, axis] - plane) < TOL, axis=1)
                     & (middle[:, 1 - axis] > c0 + TOL) & (middle[:, 1 - axis] < c1 - TOL)
                     & (middle[:, 2] < floor - 0.1) & (middle[:, 2] > room.floor_z))
            assert not under.any(), (room.id, side)
    assert high, "the seed has no door over its room's floor"


def test_a_passage_that_turns_at_once_has_no_splay():
    """The sanctum at seed 287458798 has eight doors whose passage turns right behind them."""
    spec, _mesh = built("corrupted_sanctum", 287458798)
    turning = []
    for room in spec.rooms:
        mouths, flared = room_mouths(room, spec), door_flares(room, spec)
        for cor, end, *_ in _corridor_openings(room, spec):
            if (cor.id, end) in flared or not turns_at_once(room, spec, cor, end):
                continue
            turning.append((room.id, cor.id))
            lo, hi = mouths.get((cor.id, end), (0.0, 0.0))[:2]
            assert lo == hi == 0.0, (room.id, cor.id, lo, hi)
    assert turning, "the seed has no passage that turns at once"


@pytest.mark.parametrize("theme", ["tomb", "temple"])
def test_a_splay_leaves_a_framed_doors_post_its_wall(theme):
    """Where a framed room's wall without the splay had 6 u beside a door, the splay leaves 5."""
    spec, _mesh = built(theme, 2)
    splayed = 0
    for room in spec.rooms:
        if not room.door_surround:
            continue
        mouths, flared = room_mouths(room, spec), door_flares(room, spec)
        (x0, y0, _), (x1, y1, _) = room.bounds
        for cor, end, side, c0, c1, *_ in _corridor_openings(room, spec):
            if (cor.id, end) not in mouths or (cor.id, end) in flared:
                continue
            lo, hi = mouths[(cor.id, end)][:2]
            axis, plane = door_plane(room, side)
            inward = -1.0 if side in "EN" else 1.0
            least, most = (x0, x1) if axis == 1 else (y0, y1)
            for splay, edge, way, end_of_wall in ((lo, c0, -1.0, least), (hi, c1, 1.0, most)):
                if splay == 0.0:
                    continue
                splayed += 1
                wall = abs(end_of_wall - edge)
                if room.outline is not None:
                    steps = [k * 0.25 for k in range(1, int(wall / 0.25) + 1)]
                    points = [(plane + inward * 0.5, edge + way * s) if axis == 0
                              else (edge + way * s, plane + inward * 0.5) for s in steps]
                    holds = room.outline.contains(np.array(points))
                    wall = next((s - 0.25 for s, ok in zip(steps, holds) if not ok), wall)
                if wall >= 6.0:
                    assert wall - splay >= 5.0, (room.id, cor.id, wall, splay)
    assert splayed, "the seed has no splay in a framed room"


def on_the_outline(outline, corner) -> bool:
    """Whether ``corner`` stands on one of the walls of ``outline``."""
    point = np.asarray(corner[:2])
    for loop in outline.wall_loops():
        for i, j in zip(loop, loop[1:] + loop[:1]):
            a, b = np.asarray(outline.verts[i]), np.asarray(outline.verts[j])
            share = np.clip((point - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0.0, 1.0)
            if np.linalg.norm(a + share * (b - a) - point) < TOL:
                return True
    return False


def breaks_round(room, spec, mesh) -> list:
    """The corners of ``room``'s wall, clear of its doors, where the picture jumps: two faces
    of the wall meet on an upright line there and lay it more than 0.05 of a picture apart."""
    at, pictures, names = faces(mesh)
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    middle = at.mean(axis=1)
    normal = np.cross(at[:, 1] - at[:, 0], at[:, 2] - at[:, 0])
    upright = np.abs(normal[:, 2]) < 0.2 * np.linalg.norm(normal, axis=1)
    inside = (names == room.wall_material) & upright \
        & np.all((middle >= (x0 - TOL, y0 - TOL, z0 - TOL)) & (middle <= (x1 + TOL, y1 + TOL, z1 + TOL)), axis=1)
    doors = []
    for _cor, _end, side, c0, c1, *_ in _corridor_openings(room, spec):
        axis, plane = door_plane(room, side)
        doors.append((axis, plane, c0 - 6.0, c1 + 6.0))
    seen = {}
    for f in np.flatnonzero(inside):
        for corner, place in zip(at[f], pictures[f]):
            seen.setdefault(tuple(np.round(corner, 2)), []).append(place[0])
    out = []
    for corner, places in seen.items():
        by_door = any(abs(corner[axis] - plane) < TOL and lo <= corner[1 - axis] <= hi
                      for axis, plane, lo, hi in doors)
        apart = [p - places[0] for p in places]
        # A whole picture apart is the same picture.
        if not by_door and on_the_outline(room.outline, corner) and max(abs(a - round(a)) for a in apart) > TOL:
            out.append(corner)
    return out


@pytest.mark.parametrize("theme", ["cave", "warren"])
def test_a_rock_walls_picture_is_unbroken_round_its_room(theme):
    spec, mesh = built(theme, 1)
    rock = [r for r in spec.rooms if r.outline is not None and resolve(r.wall_material).family in NATURAL]
    assert rock, "the seed has no shaped room of rock"
    broken = {room.id: breaks_round(room, spec, mesh) for room in rock}
    assert not any(broken.values()), {k: v[:3] for k, v in broken.items() if v}


@lru_cache(maxsize=None)
def packed(theme: str, seed: int):
    """``built``'s dungeon with its pictures as dense as a texture pack's (24 pixels a u),
    which sizes the frames' stones as the judged builds had them."""
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    for material in spec.materials.values():
        material.texel_density = 24.1
    return spec, geometry.build_mesh(spec)


#: How far out of a door a threshold is looked for (u): the pack's thresholds are about 8 u
#: deep, and past this a room's platform or plinth wears the same stone.
THRESHOLD_REACH = 20.0


def threshold_depth(theme, seed, rid, cid):
    """How far out of ``rid``'s door of ``cid`` the passage's floor wears the frame's stone
    (u), 0 with no threshold; the door must have its frame."""
    spec, mesh = packed(theme, seed)
    at, _pictures, names = faces(mesh)
    room = next(r for r in spec.rooms if r.id == rid)
    (_cor, _end, side, c0, c1, _top, floor), = [
        o for o in _corridor_openings(room, spec) if o[0].id == cid]
    axis, plane = door_plane(room, side)
    outward = 1.0 if side in "EN" else -1.0
    stone = names == room.door_surround
    framed = stone & np.all(np.abs(at[:, :, axis] - plane) < TOL, axis=1)
    middle = at.mean(axis=1)
    assert room.door_surround and (framed & (middle[:, 1 - axis] > c0 - 40.0)
                                   & (middle[:, 1 - axis] < c1 + 40.0)).any()
    sill = (stone & np.all(np.abs(at[:, :, 2] - floor) < 0.5, axis=1)
            & (middle[:, 1 - axis] > c0 - 0.5) & (middle[:, 1 - axis] < c1 + 0.5)
            & (outward * (middle[:, axis] - plane) > 0.0) & (outward * (middle[:, axis] - plane) < THRESHOLD_REACH))
    return float((outward * (at[sill][:, :, axis] - plane)).max()) if sill.any() else 0.0


def test_a_floor_far_below_a_door_leaves_it_its_threshold():
    """S-494-Req-8: tomb room_13's passage turns 10 u out; a floor 97 u under it and far to
    the side used to end its straight run 3 u out, so it had no threshold."""
    assert threshold_depth("tomb", 1806349952, "room_13", "corr_9") > geometry.SILL_MIN


def test_a_passage_that_turns_at_once_takes_no_threshold():
    """Tomb room_7's passage turns under 1 u out of its door."""
    assert threshold_depth("tomb", 1806349952, "room_7", "corr_12") == 0.0


def floor_under(at, x, y, foot):
    """Whether a face that looks up lies under (or within 3 u over) the point at ``foot``."""
    a, b, c = at[:, 0, :2], at[:, 1, :2], at[:, 2, :2]

    def cross(u, v):
        return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]

    area = cross(b - a, c - a)
    up = area > 1e-9
    weights = [cross(q[up] - p[up], np.array((x, y)) - p[up]) / area[up]
               for p, q in ((b, c), (c, a), (a, b))]
    inside = np.all([w >= -1e-6 for w in weights], axis=0)
    heights = sum(w * at[up, k, 2] for k, w in enumerate(weights))[inside]
    return bool(((heights >= foot - 0.05) & (heights <= foot + 3.0)).any())


@pytest.mark.parametrize("theme, seed, shape", [("ice_keep", 1085328031, "_timber"),
                                                ("war_city", 1349040787, "_low_wall")])
def test_a_stairwells_rail_stands_whole_on_its_floor(theme, seed, shape):
    """S-494-Req-8: every post, or stretch of low wall, of a stairwell's rail has floor under
    all four corners of its foot; half of each used to hang over the drop."""
    feet = []
    real = getattr(bridges, shape)

    def record(line, *args):
        solids, width = real(line, *args)
        if not line.outward:
            # A low wall's first solid is its coping; a timber rail's two bars are not posts.
            for solid in solids[1 if shape == "_low_wall" else 2:]:
                corners = {c for face, _uvs in solid for c in face}
                for x, y in {c[:2] for c in corners}:
                    mine = [c for c in corners if c[:2] == (x, y)]
                    middle = np.mean([c[:2] for c in corners], axis=0)
                    inward = (middle - (x, y)) * 0.02
                    feet.append((x + inward[0], y + inward[1], min(c[2] for c in mine)))
        return solids, width

    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(bridges, shape, record)
        at, _pictures, _names = faces(geometry.build_mesh(spec))
    over = [foot for foot in feet if not floor_under(at, *foot)]
    assert len(feet) > 20, "the seed has no stairwell rail"
    assert not over, f"{len(over)} of {len(feet)} corners hang over the drop"


def head_top(spec, mesh, room, side, door):
    """How high the frame's stones stand over the door ``door`` (``c0``, ``c1``, ``top``) on
    ``room``'s wall ``side``."""
    at, _pictures, names = faces(mesh)
    axis, plane = door_plane(room, side)
    (x0, y0, _), (x1, y1, z1) = room.bounds
    low, high = ((x0, x1), (y0, y1))[1 - axis]
    on = ((names == room.door_surround) & np.all(np.abs(at[:, :, axis] - plane) < TOL, axis=1)
          & np.all((at[:, :, 1 - axis] >= low - TOL) & (at[:, :, 1 - axis] <= high + TOL), axis=1)
          & np.all((at[:, :, 2] >= room.floor_z - 1.0) & (at[:, :, 2] <= z1 - 0.01), axis=1))
    corners = at[on].reshape(-1, 3)
    c0, c1, top = door
    over = corners[(corners[:, 1 - axis] >= c0 - 0.1) & (corners[:, 1 - axis] <= c1 + 0.1)
                   & (corners[:, 2] > top + 0.5)]
    return float(over[:, 2].max())


def test_two_doorways_side_by_side_share_one_head_height():
    """S-494-Req-8: sanctum room_2's two south doors stand 13 u apart, closer than their
    frames reach, and their heads stood 1.5 u apart in height with a scrap between."""
    spec, mesh = packed("corrupted_sanctum", 2137956492)
    room = next(r for r in spec.rooms if r.id == "room_2")
    doors = [(c0, c1, top) for _cor, _end, side, c0, c1, top, _floor in _corridor_openings(room, spec)
             if side == "S"]
    assert len(doors) == 2 and room.door_surround
    first, second = (head_top(spec, mesh, room, "S", door) for door in doors)
    assert first == pytest.approx(second, abs=0.02)

