"""In a room of raw rock, earth or ice a platform is a swell of the floor, a mound, and there are
no boulders (S-505-Req-3).

Plans for the rules (the five bare rock themes at three seeds, and the temple and the war city,
whose laid rooms are held to what they were), and one built cave for the shape."""

import collections
import math

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.still import load
from analyzer.traverse import AgentModel, validate
from generators import room_layouts
from generators.builder import ZoneBuilder
from generators.room_features import BOULDER, DAIS, HEAPED, PILLAR
from generators.shapes import mound
from generators.textures.recipes import NATURAL, resolve
from generators.zone_spec import ZoneSpec

SEEDS = (1, 2, 3)
ROCK_THEMES = ("cave", "warren", "mine_delve", "ice_keep", "lava_forge")
LAID_THEMES = ("temple", "war_city")
#: An upright face off the walls is no taller than this: where a wall turns between two of a
#: mound's lines, its end can show this much.
LIP = 0.25
#: A cave whose rooms hold mounds, one of them against its walls.
BUILT = ("cave", 248730870)


def _spec(theme: str, seed: int):
    plan = ZonePlan(name="rock_floors", zone_type="dungeon", room_count=16, size="medium",
                    layout="graph", dungeon_theme=theme, decor="none")
    return plan_to_spec(plan, seed=seed)


def _is_rock(room) -> bool:
    recipe = resolve(room.wall_material)
    return recipe is not None and recipe.family in NATURAL


def _open_edges(faces) -> list:
    """The edges only one face uses, the corners read as the gate reads a built mesh: held as
    float32 and rounded to 0.01 u."""
    used = collections.Counter()
    for face in faces:
        at = [tuple(np.round(np.float32(c).astype(float), 2) + 0.0) for c in face.corners]
        used.update(tuple(sorted((at[k], at[k - 1]))) for k in range(3))
    return [edge for edge, count in used.items() if count == 1 and edge[0] != edge[1]]


def _mounds(spec):
    return [(room, feat) for room in spec.rooms for feat in room.features
            if feat.kind == DAIS and not feat.steps_side]


@pytest.mark.parametrize("theme", ROCK_THEMES)
def test_a_rock_room_has_no_boulder_and_no_platform_with_an_edge(theme):
    mounds = 0
    for seed in SEEDS:
        spec = _spec(theme, seed)
        for room in filter(_is_rock, spec.rooms):
            where = f"{theme} seed {seed} {room.id}"
            assert not [f for f in room.features if f.kind == BOULDER], where
            assert not [f for f in room.features if f.kind == DAIS and f.steps_side not in ("", HEAPED)], where
            for poi in room.pois:
                assert poi.feature is None or poi.feature < len(room.features), where
        for room, feat in _mounds(spec):
            assert not _open_edges(mound.faces(room, feat.plan, feat.height, 1.0)), f"{theme} seed {seed} {room.id}"
        mounds += len(_mounds(spec))
    assert mounds, f"{theme}: no mound at any seed, so the rule was read on nothing"


@pytest.mark.parametrize("theme", LAID_THEMES)
def test_a_laid_room_is_as_it_was(monkeypatch, theme):
    for seed in SEEDS:
        now = _spec(theme, seed).to_dict()["rooms"]
        with monkeypatch.context() as patch:
            patch.setattr(room_layouts, "_wear_to_rock", lambda *args: None)
            before = _spec(theme, seed)
        for room, old, then in zip(before.rooms, before.to_dict()["rooms"], now):
            if not _is_rock(room):
                assert then == old, f"{theme} seed {seed} {room.id}"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """The built cave: its spec and its mesh."""
    spec = _spec(*BUILT)
    result = ZoneBuilder(spec).build(output_dir=tmp_path_factory.mktemp("rock_floors"), write_glb=False)
    return spec, result.eqg_path


def _on_a_wall(room, corners) -> bool:
    walls = mound.wall_lines(room)
    return all(min(mound._to_segment((x, y), a, b)[1] for a, b in walls) < 0.05 for x, y, _z in corners)


def test_a_built_mound_rises_to_its_height_and_is_walked_all_over(built):
    spec, eqg = built
    assert validate(eqg, spec=spec).passed
    mesh = load(eqg).corners
    middles = mesh.mean(axis=1)
    steepest = math.cos(math.radians(AgentModel().walkable_slope_deg))
    cut_by_a_wall = 0
    assert _mounds(spec)
    for room, feat in _mounds(spec):
        faces = mound.faces(room, feat.plan, feat.height, 1.0)
        for face in faces:
            middle = np.mean(face.corners, axis=0)
            assert np.linalg.norm(middles - middle, axis=1).min() < 0.01, f"{room.id}: a face not built"
            a, b, c = np.asarray(face.corners)
            normal = np.cross(b - a, c - a)
            up = normal[2] / np.linalg.norm(normal)
            if abs(up) < steepest:                      # upright: only an end inside a wall
                tall = np.ptp(np.asarray(face.corners)[:, 2])
                assert tall < LIP or _on_a_wall(room, face.corners), f"{room.id}: an upright face in the room"
                cut_by_a_wall += 1
        assert max(z for face in faces for _x, _y, z in face.corners) == pytest.approx(room.floor_z + feat.height)
    assert cut_by_a_wall, "no mound of this cave meets a wall, so the ends were read on nothing"


def test_the_same_mound_is_drawn_every_time(built):
    spec, _eqg = built
    again = ZoneSpec.from_dict(_spec(*BUILT).to_dict())
    for (room, feat), (other, same) in zip(_mounds(spec), _mounds(again), strict=True):
        assert mound.faces(room, feat.plan, feat.height, 1.0) == mound.faces(other, same.plan, same.height, 1.0)


def test_a_point_under_a_mound_stands_on_it():
    spec = _spec(*BUILT)
    room, feat = _mounds(spec)[0]
    x, y = np.mean(feat.plan, axis=0)
    assert mound.height_at(room, feat.plan, feat.height, x, y) == feat.height
    far = max(math.dist((x, y), p) for p in mound.foot(room, feat.plan, feat.height))
    assert mound.height_at(room, feat.plan, feat.height, x + 3 * far, y) == 0.0
    for room, feat in _mounds(spec):
        for poi in room.pois:
            stands = room.floor_z + mound.height_at(room, feat.plan, feat.height, poi.x, poi.y)
            assert poi.z >= stands - 0.01, f"{room.id}: the {poi.purpose} POI is inside its mound"


# ---------------------------------------------------------------------------
# A collapsed gallery of raw rock shows that it fell in (S-506-Req-1)
# ---------------------------------------------------------------------------

#: A cave with a large collapsed gallery, its heaps against its walls.
FALLEN = ("cave", 4)


def _heaps(spec):
    return [(room, feat) for room in spec.rooms for feat in room.features
            if feat.kind == DAIS and feat.steps_side == HEAPED]


def _galleries(spec, rock: bool):
    return [room for room in spec.rooms
            if room.semantic_type == room_layouts.FALLEN_IN and _is_rock(room) == rock]


@pytest.mark.parametrize("theme", ("mine_delve", "tomb", "warren"))
def test_rock_galleries_take_one_to_three_heaps(theme):
    rooms = heaped = 0
    for seed in SEEDS:
        spec = _spec(theme, seed)
        for room in _galleries(spec, rock=True):
            heaps = [f for f in room.features if f.steps_side == HEAPED]
            assert len(heaps) <= 3, f"{theme} seed {seed} {room.id}"
            rooms, heaped = rooms + 1, heaped + bool(heaps)
        for room, feat in _heaps(spec):
            where = f"{theme} seed {seed} {room.id}"
            # A gallery's, or one of a large rock room's that is neither built nor sacred (S-507-Req-2).
            assert _is_rock(room) and room.semantic_type not in room_layouts.HEAPLESS_TYPES, \
                f"{where}: a heap in a laid, built or sacred room"
            assert not _open_edges(mound.faces(room, feat.plan, feat.height, 1.0, True)), where
    # A small gallery with a doorway in every wall can hold none; nearly all the others do.
    assert rooms and heaped >= 0.8 * rooms, f"{theme}: {heaped} of {rooms} galleries hold a heap"


def test_a_large_rock_gallery_has_a_column_of_its_rock():
    spec = _spec(*FALLEN)
    large = [room for room in _galleries(spec, rock=True)
             if len([f for f in room.features if f.steps_side == HEAPED]) > 1]
    assert large
    for room in large:
        assert [f for f in room.features if f.kind == PILLAR], room.id


@pytest.fixture(scope="module")
def fallen(tmp_path_factory):
    """The cave with a fallen gallery: its spec and its mesh."""
    spec = _spec(*FALLEN)
    result = ZoneBuilder(spec).build(output_dir=tmp_path_factory.mktemp("fallen_rock"), write_glb=False)
    return spec, result.eqg_path


def test_a_built_heap_is_walked_all_over_and_has_no_flat_top(fallen):
    spec, eqg = fallen
    assert validate(eqg, spec=spec).passed
    middles = load(eqg).corners.mean(axis=1)
    steepest = math.cos(math.radians(AgentModel().walkable_slope_deg))
    assert _heaps(spec)
    for room, feat in _heaps(spec):
        level = up_area = 0.0
        for face in mound.faces(room, feat.plan, feat.height, 1.0, True):
            corners = np.asarray(face.corners)
            assert np.linalg.norm(middles - corners.mean(axis=0), axis=1).min() < 0.01, f"{room.id}: a face not built"
            normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            area = np.linalg.norm(normal)
            up = normal[2] / area
            if abs(up) < steepest:                      # upright: only an end inside a wall
                assert np.ptp(corners[:, 2]) < LIP or _on_a_wall(room, face.corners), f"{room.id}: an upright face"
            if up > 0 and corners[:, 2].max() > room.floor_z + 0.5:
                up_area += area
                level += area * (up > 0.999)
        # A lump's crest may lie level here and there; the heap as a whole has no flat top.
        assert level < 0.05 * up_area, f"{room.id}: a heap with a flat top"
        lumps = [z - room.floor_z for face in mound.faces(room, feat.plan, feat.height, 1.0, True)
                 for _x, _y, z in face.corners]
        assert max(lumps) <= room_layouts._heap_top(feat.height) + 0.01, f"{room.id}: a lump over the headroom"


def test_a_heap_leaves_a_player_his_headroom(fallen):
    spec, _eqg = fallen
    from generators.semantics import body_height, room_race
    for room, feat in _heaps(spec):
        h = body_height(room_race(spec, room))
        ground = mound.foot(room, feat.plan, feat.height, True)
        high = max(z for face in mound.faces(room, feat.plan, feat.height, 1.0, True)
                   for _x, _y, z in face.corners) - room.floor_z
        assert high + room_layouts._head_over(room, ground, h) <= room.height + 0.02, room.id


def test_a_gallery_of_laid_stone_takes_no_heap(monkeypatch):
    for theme in LAID_THEMES:
        for seed in SEEDS:
            spec = _spec(theme, seed)
            assert not [room.id for room, _feat in _heaps(spec) if not _is_rock(room)]
