"""A tunnel mouth in bare rock reads as the cave going on (S-505-Req-2).

Two planned rock dungeons are built once and each new mouth is read off the mesh: its opening
holds the doorway it replaced, it opens to the room's roof where the room is low enough, and its
first units wear the room's rock. A doorway with something built at it is left as it was."""

import copy
from functools import lru_cache

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry as G
from generators.mesh.passage import mouth as rock_mouth
from generators.pipeline import generate_validated
from generators.zone_spec import HiddenWall, Transition

ZONES = (("ice_keep", 3), ("cave", 1))
#: The room's rock goes at least this far into a mouth that runs that far (u).
LIT = 6.0


def _spec(theme: str, seed: int):
    plan = ZonePlan(name="rock_mouths", zone_type="dungeon", room_count=16, size="medium",
                    layout="graph", dungeon_theme=theme, decor="none")
    return plan_to_spec(plan, seed=seed)


def _doorways(spec):
    """Every doorway of the zone, as ``(room, corridor, end, side, c0, c1, floor)``."""
    for room in spec.rooms:
        for cor, end, side, c0, c1, _top, floor in G._corridor_openings(room, spec):
            yield room, cor, end, side, c0, c1, floor


@lru_cache(maxsize=None)
def _built(theme: str, seed: int):
    """The zone, its triangles and their materials, and each new mouth the passage was built
    behind, as ``(room, corridor, plan, the floor's two corners where the passage stopped)``."""
    spec, laid = _spec(theme, seed), []
    real = rock_mouth.lay_rock_mouth

    def noting(mb, cor, spec_, site, splayed):
        real(mb, cor, spec_, site, splayed)
        if site.back is not None:
            laid.append((site.room, cor, site.plan, np.array(site.back)))

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(rock_mouth, "lay_rock_mouth", noting)
        mesh = G.build_mesh(spec)
    faces = np.array([[(mesh.vertices[i].x, mesh.vertices[i].y, mesh.vertices[i].z)
                       for i in (p.v1, p.v2, p.v3)] for p in mesh.polygons])
    names = np.array([mesh.materials[p.material].name for p in mesh.polygons])
    # Water lies over a flooded passage's floor, mouth and all: a player walks through it.
    solid = ~np.char.startswith(names, "liquid")
    return spec, faces[solid], names[solid], laid


#: A face in the ceiling's picture flatter than this is upright: within 30 degrees of plumb.
UPRIGHT_NZ = 0.5
#: The most a head's two ends may differ (u), and the least a jamb may be wide at its head (u).
MOST_LEAN, LEAST_JAMB = 2.0, 2.0


def mouth_faults(spec) -> dict:
    """Over each mouth of the zone that was laid: how many faces in the ceiling's picture stand
    upright, how many heads lean without following the room's roof, how many jambs run to a
    point, and how many stand more than ``MOST_OVER`` over their passage's roof. ``mouths``
    counts them all."""
    found = {"mouths": 0, "upright": 0, "leaning": 0, "points": 0, "tall": 0}
    real = rock_mouth._lay_loft

    def measuring(mb, cor, spec_, site, frame, head, floor):
        first = len(mb.polygons)
        real(mb, cor, spec_, site, frame, head, floor)
        found["mouths"] += 1
        ceilings = ({site.room.ceiling_material, cor.ceiling_material}
                    - {site.room.wall_material, cor.wall_material})
        places = []
        for polygon in mb.polygons[first:]:
            corners = np.array([(v.x, v.y, v.z) for v in
                                (mb.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3))])
            normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            upright = abs(normal[2]) < UPRIGHT_NZ * np.linalg.norm(normal)
            found["upright"] += bool(upright and mb.materials[polygon.material].name in ceilings)
            places += [frame.place(corner) for corner in corners]
        over = head[1:-1]                   # the outline without its two feet
        found["leaning"] += (abs(over[0][1] - over[-1][1]) > MOST_LEAN
                             and not _follows(over, rock_mouth._roof_over(mb, spec_, site)))
        passage = min(point[2] for point in site.back) - site.floor + site.plan.height
        found["tall"] += max(z for _s, z in over) > max(passage + rock_mouth.MOST_OVER,
                                                        site.plan.height) + 0.05
        back = sorted(frame.place(point)[1] for point in site.back)
        for (s, z), behind in zip((over[0], over[-1]), back):
            low, high = min(s, behind) - 0.05, max(s, behind) + 0.05
            wide = max((d for d, at, height in places
                        if low <= at <= high and abs(height - z) < 0.05), default=0.0)
            found["points"] += wide < LEAST_JAMB - 1e-6

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(rock_mouth, "_lay_loft", measuring)
        G.build_mesh(spec)
    return found


def _follows(head: list, roof) -> bool:
    """Whether the ``head``'s points and the middle of each of its pieces lie on the room's
    ``roof``, or level at the head's highest where the roof is higher."""
    level = max(z for _s, z in head)
    middles = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(head, head[1:])]
    return all(abs(z - min(roof.at(s), level)) < 0.05 for s, z in [*head, *middles])


def _world(plan, floor: float, depth: float, s: float, z: float) -> np.ndarray:
    point = np.array([0.0, 0.0, floor + z])
    point[plan.axis] = plan.plane - plan.inward * depth
    point[1 - plan.axis] = s
    return point


def _deep(plan, back) -> float:
    """How far behind the door the passage stopped."""
    return min(-plan.inward * (p[plan.axis] - plan.plane) for p in back)


def _hit(faces: np.ndarray, start: np.ndarray, end: np.ndarray) -> bool:
    """Whether a face stands between ``start`` and ``end``."""
    way = end - start
    one, two = faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0]
    across = np.cross(way, two)
    det = np.einsum("ij,ij->i", one, across)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    offset = start - faces[:, 0]
    u = np.einsum("ij,ij->i", offset, across) * inv
    q = np.cross(offset, one)
    v = q @ way * inv
    t = np.einsum("ij,ij->i", two, q) * inv
    return bool(np.any(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)))


@pytest.mark.parametrize("theme,seed", ZONES)
def test_a_new_mouth_holds_the_doorway_it_replaced(theme, seed):
    spec, faces, _names, laid = _built(theme, seed)
    bare = [d for d in _doorways(spec) if rock_mouth._takes_a_mouth(d[0], spec, d[1], d[2], d[6])]
    # Most bare doorways: not those where the passage turns or is too short for two mouths.
    assert len(laid) >= 0.7 * len(bare) > 0
    for room, cor, plan, back in laid:
        where = f"{theme} {room.id} {cor.id}"
        assert plan.a <= plan.c0 + 1e-3 and plan.b >= plan.c1 - 1e-3, where
        assert plan.gap is None or plan.gap >= plan.height - 0.05, where
        # Nothing stands in the way from the doorway to where the passage takes over, which
        # may lie a little to one side: the passage winds.
        for share in np.linspace(0.05, 0.95, 5):
            s = plan.c0 + (plan.c1 - plan.c0) * share
            there = back[0] + (back[1] - back[0]) * share
            for z in np.linspace(3.0, plan.height - 3.0, 3):
                start = _world(plan, room.floor_z, -1.0, s, z)
                end = start + (there + (0.0, 0.0, z) - start) * 0.99     # short of the back
                assert not _hit(faces, start, end), f"{where}: something in the way at {s:.1f}, {z:.1f}"


@pytest.mark.parametrize("theme,seed", ZONES)
def test_a_new_mouth_is_open_to_the_roof_of_a_low_room(theme, seed):
    _spec_, faces, _names, laid = _built(theme, seed)
    open_ones = 0
    for room, cor, plan, back in laid:
        roof = room.bounds[1][2] - room.floor_z - max(room.outline.drop, default=0.0)
        if plan.gap is not None or roof < plan.height + 2.0:
            continue
        open_ones += 1
        # No wall on the door's plane over the passage's head, up to the room's lowest roof.
        middle = (plan.c0 + plan.c1) / 2
        for z in np.linspace(plan.height + 0.5, roof - 0.5, 3):
            start = _world(plan, room.floor_z, -0.5, middle, z)
            end = _world(plan, room.floor_z, 0.05, middle, z)
            assert not _hit(faces, start, end), f"{theme} {room.id} {cor.id}: wall at {z:.1f}"
    assert open_ones


@pytest.mark.parametrize("theme,seed", [*ZONES, ("lava_forge", 1), ("warren", 1)])
def test_no_mouth_has_a_hood_a_leaning_head_a_pointed_jamb_or_a_tall_niche(theme, seed):
    found = mouth_faults(_spec(theme, seed))
    assert found.pop("mouths")
    assert found == {"upright": 0, "leaning": 0, "points": 0, "tall": 0}


#: A jamb that stands this much further in than the wall just behind it shows as a thin slab (u).
MOST_SET_BACK = 3.0


def set_backs(spec, faces: np.ndarray) -> list:
    """Each side of a doorway, as ``(room, corridor, side, u)``, where the clear width from the
    door's middle drops by more than ``MOST_SET_BACK`` in half a unit on the way out of the
    passage. A junction or a bend behind the door, wider than the passage, is not counted."""
    found = []
    for room, cor, _end, side, c0, c1, floor in _doorways(spec):
        axis, bound, inward = rock_mouth._side(side)
        plane, middle = room.bounds[bound][axis], (c0 + c1) / 2
        for way in (-1.0, 1.0):
            widths = []
            for deep in np.arange(0.5, 8.5, 0.5):
                start = np.array([0.0, 0.0, floor + 4.0])
                start[axis], start[1 - axis] = plane - inward * deep, middle
                widths.append(_clear(faces, start, 1 - axis, way))
            drop = max((behind - here for here, behind in zip(widths, widths[1:])
                        if behind <= cor.width / 2 + 4.0), default=0.0)
            if drop > MOST_SET_BACK:
                found.append((room.id, cor.id, way, round(float(drop), 1)))
    return found


def _clear(faces: np.ndarray, start: np.ndarray, axis: int, way: float) -> float:
    """How far from ``start`` along ``axis``, toward ``way``, the first face stands."""
    near, far = 0.0, 60.0
    for _ in range(12):
        middle = (near + far) / 2
        end = start.copy()
        end[axis] += way * middle
        near, far = (near, middle) if _hit(faces, start, end) else (middle, far)
    return far


#: The dungeon of the cave's mouth the fourth blind look marked: a passage that leaves a
#: breached door aslant.
ASLANT = ("cave", 299320389)


@pytest.mark.parametrize("theme,seed", [*ZONES, ASLANT])
def test_no_jamb_stands_out_from_its_passage_as_a_thin_slab(theme, seed):
    spec, faces, _names, _laid = _built(theme, seed)
    assert set_backs(spec, faces) == []


@pytest.mark.parametrize("theme,seed", ZONES)
def test_the_first_units_of_a_mouth_wear_the_rooms_rock(theme, seed):
    _spec_, faces, names, laid = _built(theme, seed)
    middles = faces.mean(axis=1)
    for room, cor, plan, back in laid:
        depth = -plan.inward * (middles[:, plan.axis] - plan.plane)
        along = middles[:, 1 - plan.axis]
        over = middles[:, 2] - room.floor_z
        near = ((depth > 0.05) & (depth < min(LIT, _deep(plan, back)) - 0.05)
                & (along > plan.c0 - 0.05) & (along < plan.c1 + 0.05)
                & (over > 1.0) & (over < plan.height + 0.05))
        worn = set(names[near])
        assert worn <= {room.wall_material, room.ceiling_material, cor.floor_material}, \
            f"{theme} {room.id} {cor.id}: {worn}"


@pytest.mark.parametrize("theme,seed", ZONES)
def test_the_same_seed_gives_the_same_mouths(theme, seed):
    def plans(spec):
        return [(room.id, key, mouth.plan) for room in spec.rooms
                for key, mouth in G.room_mouths(room, spec).items()
                if isinstance(mouth, rock_mouth.RockMouth)]

    assert plans(_spec(theme, seed)) == plans(_built(theme, seed)[0]) != []


def _frame_at(spec, room, cor, end, plan, form):
    """A stone frame, or a breach, standing at the doorway."""
    at = [0.0, 0.0]
    at[plan.axis], at[1 - plan.axis] = plan.plane, (plan.c0 + plan.c1) / 2
    cor.transition = Transition(x=at[0], y=at[1], z=room.floor_z, along_x=plan.axis == 0, form=form,
                                material=room.wall_material)
    if form == "breach":
        return G.breach_rim_end(cor, spec) == end
    return True


def _laid_stone(spec, room, cor, end, plan):
    cor.wall_material = next(r.wall_material for r in _spec("fortress", 1).rooms)
    spec.materials.update(_spec("fortress", 1).materials)
    return True


def _hidden(spec, room, cor, end, plan):
    cor.hidden = HiddenWall(end=end)
    return True


def _bridged(spec, room, cor, end, plan):
    cor.bridge = True
    return True


def _off_the_floor(spec, room, cor, end, plan):
    cor.from_z, cor.to_z = cor.from_z + 6.0, cor.to_z + 6.0
    return True


CHANGES = {
    "framed": lambda *d: _frame_at(*d, "frame"),
    "breached": lambda *d: _frame_at(*d, "breach"),
    "laid": _laid_stone,
    "hidden": _hidden,
    "bridged": _bridged,
    "off the floor": _off_the_floor,
}


@pytest.mark.parametrize("change", sorted(CHANGES))
def test_a_doorway_with_something_built_at_it_is_as_it_was(change):
    spec = _spec(*ZONES[0])
    tried = 0
    for room, cor, end, *_rest in list(_doorways(spec)):
        mouth = G.room_mouths(room, spec).get((cor.id, end))
        if not isinstance(mouth, rock_mouth.RockMouth):
            continue
        changed = copy.deepcopy(spec)
        there = next(r for r in changed.rooms if r.id == room.id)
        passage = next(c for c in changed.corridors if c.id == cor.id)
        if not CHANGES[change](changed, there, passage, end, mouth.plan):
            continue
        tried += 1
        after = G.room_mouths(there, changed).get((cor.id, end))
        assert not isinstance(after, rock_mouth.RockMouth), f"{room.id} {cor.id}"
        if tried == 3:
            break
    assert tried


def test_a_dungeon_of_laid_stone_has_no_such_mouth():
    spec = _spec("fortress", 1)
    assert not [m for room in spec.rooms for m in G.room_mouths(room, spec).values()
                if isinstance(m, rock_mouth.RockMouth)]


def test_a_passage_with_both_doors_on_one_line_of_wall_can_be_walked(tmp_path):
    """A passage knows its doors' mouths by their line of wall, so of two mouths on one line only
    one was laid: the other room's wall stood open and a stretch of floor was missing behind it.
    This dungeon's second passage leaves and enters by two south walls in line."""
    plan = ZonePlan(name="rock_mouths", zone_type="dungeon", room_count=5, dungeon_theme="fortress",
                    layout="graph", rule_set="classic_eq")
    built = generate_validated(lambda seed: plan_to_spec(plan, seed=seed), zone_type="dungeon",
                               zone_id="rock_mouths", seed=1013818839, output_dir=tmp_path,
                               write_glb=False, failure_log=None)
    assert built.validated


def test_the_walk_gate_holds_a_new_mouth_to_its_feet_where_a_race_cuts_the_door_wider():
    plan = ZonePlan(name="rock_mouths", zone_type="dungeon", room_count=16, size="medium",
                    layout="graph", dungeon_race="ogre", decor="none")
    spec = plan_to_spec(plan, seed=2031)
    wider = 0
    for room in spec.rooms:
        mouths = G.room_mouths(room, spec)
        strips = G.mouth_strips(room, spec)
        for cor, end, side, c0, c1, _top, _floor in G._corridor_openings(room, spec):
            mouth = mouths.get((cor.id, end))
            if not isinstance(mouth, rock_mouth.RockMouth):
                continue
            wider += mouth.plan.c1 - mouth.plan.c0 > c1 - c0 + 0.1
            assert any(s == side and abs(low - mouth.plan.a) < 1e-6 and abs(high - mouth.plan.b) < 1e-6
                       for s, low, high in strips), f"{room.id} {cor.id}"
    assert wider      # the zone has a mouth at a door its race cuts wider


def _square_corners(spec) -> list:
    """Over the zone's mouths that couldn't flare and have the room's wall over them, how many
    top corners are square: the jamb runs up into a level head."""
    found = []
    real = rock_mouth._lay_wall

    def measuring(mb, spec_, site, frame, head, floor, roof):
        real(mb, spec_, site, frame, head, floor, roof)
        plan, over = site.plan, head[1:-1]
        if (site.back is None or max(plan.c0 - plan.a, plan.b - plan.c1) > 0.01
                or not any(roof.at(s) > z + 0.5 for s, z in over)):
            return
        found.append(sum(
            roof.at(end[0]) > end[1] + 0.5 and abs(end[0] - foot) < 0.01
            and abs(turn[1] - end[1]) < 0.2 * abs(turn[0] - end[0])
            for end, turn, foot in ((over[0], over[1], plan.a), (over[-1], over[-2], plan.b))))

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(rock_mouth, "_lay_wall", measuring)
        G.build_mesh(spec)
    return found


def test_a_mouth_with_wall_over_it_and_no_flare_is_not_a_square_hole():
    found = _square_corners(_spec(*ZONES[1]))
    assert found and set(found) == {0}
