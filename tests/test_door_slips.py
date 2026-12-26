"""Small slips at doors and corners (step 494 task 12, S-494-Req-7): no frame's picture under
a drop's door, no splay where a passage turns at once and a framed door's posts left their
wall."""

import math
from functools import lru_cache

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry
from generators.geometry import _corridor_openings, corridor_route, door_flares, room_mouths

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
