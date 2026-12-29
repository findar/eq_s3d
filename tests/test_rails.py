"""The rails over a stairwell and along a bridge, and what they are cut from (step 497,
S-497-Req-6)."""

from collections import Counter

import numpy as np
import pytest

import analyzer.traverse as T
import generators.geometry as geometry
import generators.mesh.bridges as rails
import generators.shapes.stairs as stairs
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from analyzer.traverse import AgentModel, build_walk_surface
from generators.mesh import stairs as mesh_stairs
from generators.geometry import (RAIL_CLEAR, RAIL_END_GAP, RAIL_H, MeshBuilder, _well_spans,
                                 bridge_layout, build_mesh, corridor_body_h, stair_layout)
from generators.mesh.bridges import _rail_look
from generators.stonework import (DRESSED, HEWN, TIMBER, add_stone_materials, dressed_of,
                                  has_rail, rail_material, stone_of)
from generators.textures.recipes import INSIDE_PREFIX, plain_rock, resolve
from generators.textures.sheet import load_sheet
from tests.test_bridges import bridge_spec, rooms_of
from tests.test_stair_geometry import stair_spec

FORTRESS = "fortress_doorframe_wall"
TOMB = "tomb_doorframe_wall"
SANCTUM = "corrupted_sanctum_doorframe_wall"
WATER = "water_doorframe_wall"
WIZARD = "wizard_lair_doorframe_wall"

#: (floor, wall, the room's door frame, what a shape is hewn or laid from, the cut stone alone).
#: Every theme's rooms and passages, a race among them.
TABLE = [
    ("fortress_floor", "fortress_wall", FORTRESS, (DRESSED, FORTRESS), FORTRESS),
    ("fortress_floor", "fortress_wall", "", (DRESSED, FORTRESS), FORTRESS),
    # an iron frame is not stone, and iron walls have none of their own: blocks cut from the floor
    ("war_city_floor", "war_city_wall", "craft_door_iron_wall",
     (DRESSED, "doorway_war_city_floor_wall"), "doorway_war_city_floor_wall"),
    ("war_city_rock_floor", "war_city_wall", "", (HEWN, "war_city_rock_floor"), ""),
    ("warren_floor", "warren_wall", "", (HEWN, "warren_wall"), ""),
    ("goblin_warren_floor", "goblin_warren_wall", "", (HEWN, "goblin_warren_wall"), ""),
    ("temple_floor", "temple_wall", "temple_doorframe_wall",
     (DRESSED, "temple_doorframe_wall"), "temple_doorframe_wall"),
    ("tomb_floor", "tomb_wall", TOMB, (DRESSED, TOMB), TOMB),
    ("tomb_floor", "tomb_rock_wall", "", (DRESSED, TOMB), TOMB),
    ("tomb_floor", "craft_ossuary_shelves_wall", TOMB, (DRESSED, TOMB), TOMB),
    ("tomb_floor", "craft_ossuary_shelves_wall", "", (DRESSED, TOMB), TOMB),
    ("wizard_lair_floor", "wizard_lair_wall", WIZARD, (DRESSED, WIZARD), WIZARD),
    ("wizard_lair_rock_floor", "wizard_lair_rock_wall", "",
     (HEWN, "wizard_lair_rock_floor"), ""),
    ("corrupted_sanctum_floor", "corrupted_sanctum_rock_wall", "", (DRESSED, SANCTUM), SANCTUM),
    ("corrupted_sanctum_rock_floor", "corrupted_sanctum_rock_wall", "",
     (HEWN, "corrupted_sanctum_rock_floor"), ""),
    ("mine_delve_floor", "mine_delve_wall", "", (HEWN, "mine_delve_wall"), ""),
    ("water_floor", "water_rock_wall", "", (DRESSED, WATER), WATER),
    ("water_floor", "water_wall", WATER, (DRESSED, WATER), WATER),
    ("water_rock_floor", "water_rock_wall", "", (HEWN, "water_rock_floor"), ""),
    ("lava_floor", "lava_wall", "", (HEWN, "lava_wall"), ""),
    ("ice_rock_floor", "ice_wall", "", (HEWN, "ice_rock_floor"), ""),
    # a laid floor between walls of ice: the shape is the ice's, what is laid is cut from the floor
    ("ice_floor", "ice_wall", "", (HEWN, "ice_wall"), "doorway_ice_floor_wall"),
    ("cave_floor", "cave_wall", "", (HEWN, "cave_floor"), ""),
    # a clay floor under a wall somebody built: laid
    ("warren_floor", "fortress_wall", "", (DRESSED, FORTRESS), FORTRESS),
]


@pytest.mark.parametrize("floor, wall, frame, stone, dressed", TABLE,
                         ids=[f"{row[0]}-{row[1]}-{row[2] or 'unframed'}" for row in TABLE])
def test_what_a_shape_is_cut_from(floor, wall, frame, stone, dressed):
    assert stone_of(floor, wall, frame) == stone
    assert dressed_of(floor, wall, frame) == dressed


# The rails built
# ---------------------------------------------------------------------------

#: (floor, wall) of a passage, and the material its rail then wears.
GROUNDS = {"laid": ("tomb_floor", "tomb_wall", TOMB),
           "rock": ("cave_floor", "cave_wall", TIMBER)}


def _on_ground(spec, ground):
    """``spec``'s one passage over the floor and between the walls of ``GROUNDS[ground]``, its
    rail's material named."""
    floor, wall, _rail = GROUNDS[ground]
    for name in (floor, wall):
        spec.add_material(name, f"{name}.dds")
    for corridor in spec.corridors:
        corridor.floor_material, corridor.wall_material = floor, wall
        corridor.ceiling_material = wall
    add_stone_materials(spec)
    return spec


class Built:
    """A built mesh as triangles, their uvs and their materials' names."""

    def __init__(self, spec):
        self.spec = spec
        self.ter = build_mesh(spec).to_ter("rails")
        vertices = self.ter.vertices
        corners = np.array([[p.v1, p.v2, p.v3] for p in self.ter.polygons])
        self.tris = np.array([(v.x, v.y, v.z) for v in vertices])[corners]
        self.uvs = np.array([(v.u, v.v) for v in vertices])[corners]
        self.names = np.array([self.ter.materials[p.material].name for p in self.ter.polygons])

    def of(self, material):
        return self.names == material


def _open_edges(triangles):
    """The edges of ``triangles`` that no other face runs back along."""
    edges = Counter()
    for triangle in np.round(triangles, 3):
        a, b, c = (tuple(p) for p in triangle)
        edges.update([(a, b), (b, c), (c, a)])
    return [edge for edge, count in edges.items() if edges[edge[::-1]] != count]


def _parts(triangles):
    """``triangles`` in the solids they make: faces that share a corner, together."""
    parts = []
    for i, triangle in enumerate(np.round(triangles, 3)):
        corners, members = {tuple(p) for p in triangle}, [i]
        for part in [p for p in parts if p[0] & corners]:
            corners |= part[0]
            members += part[1]
            parts.remove(part)
        parts.append((corners, members))
    return [triangles[members] for _corners, members in parts]


def _pictured_along(built, rail, material):
    """Every face of a rail shows one plank, or one course of stones: its picture is laid along
    the part, wherever in the world it stands."""
    sheet = load_sheet()["rail"]
    across = (sheet["plank_across"] if material == TIMBER
              else [0, resolve(material).params["frame"]["band"]])
    v = built.uvs[rail][:, :, 1] * 256
    assert v.min() >= across[0] - 1e-3 and v.max() <= across[1] + 1e-3, (v.min(), v.max())


def _no_one_stands_on(built, rail):
    """No floor the walk gate finds lies on a rail's flat top."""
    tops = built.tris[rail]
    normals = np.cross(tops[:, 1] - tops[:, 0], tops[:, 2] - tops[:, 0])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    tops = tops[normals[:, 2] > 0.5]
    surface = build_walk_surface(built.ter, AgentModel())
    floors = surface.centroids[surface.standable]
    inside, height = T._bary_z(floors[:, :2], tops)
    assert not (inside & (np.abs(height - floors[:, 2:3]) < 0.05)).any()


@pytest.mark.parametrize("along_x", [True, False], ids=["along x", "along y"])
@pytest.mark.parametrize("ground", GROUNDS)
def test_a_bridges_rails_stand_outside_its_deck(ground, along_x):
    spec = _on_ground(bridge_spec(along_x=along_x), ground)
    floor, wall, material = GROUNDS[ground]
    bridge = bridge_layout(spec.corridors[0], rooms_of(spec))
    built = Built(spec)
    rail = built.of(material)
    assert rail.any()
    triangles = built.tris[rail]
    along, across = (0, 1) if along_x else (1, 0)
    offset = np.abs(triangles[:, :, across] - bridge.cross)
    assert offset.min() == pytest.approx(bridge.hw), "the deck keeps its width, with no slit"
    assert triangles[:, :, along].min() == pytest.approx(bridge.s0 + RAIL_END_GAP)
    assert triangles[:, :, along].max() == pytest.approx(bridge.s1 - RAIL_END_GAP)
    assert triangles[:, :, 2].max() == pytest.approx(
        bridge.z_at(bridge.s1 - RAIL_END_GAP) + bridge.rail)
    for part in _parts(triangles):
        inner = np.abs(part[:, :, across] - bridge.cross).min() - bridge.hw
        middle_rail = ground == "rock" and np.ptp(part[:, :, 2]) < 6.0 and np.ptp(
            part[:, :, along]) > 10 and part[:, :, 2].min() < bridge.z0 + bridge.rail - 2
        assert inner == pytest.approx(0.0, abs=1e-4) or middle_rail, inner
    assert not _open_edges(triangles)
    _pictured_along(built, rail, material)
    _no_one_stands_on(built, rail)
    # a timber rail's gaps would let a foot through: a clear panel on each edge of the deck
    clear = built.tris[built.of(RAIL_CLEAR)]
    on_edge = [t for t in clear if np.allclose(np.abs(t[:, across] - bridge.cross), bridge.hw)]
    assert bool(on_edge) == (material == TIMBER)


@pytest.mark.parametrize("ground", GROUNDS)
def test_a_stairwells_rail(ground, monkeypatch):
    monkeypatch.setattr(geometry, "well_pick", lambda waypoints: "railed")     # the build's
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: "railed")    # stair_layout's own
    # A laid stair's step fronts wear the rail's stone (step 497): keep them out of this picture.
    monkeypatch.setattr(mesh_stairs, "step_front", lambda *look: None)
    spec = _on_ground(stair_spec(102.0, 60.0, 18.0, 15.0), ground)
    _floor, _wall, material = GROUNDS[ground]
    built = Built(spec)
    rail = built.of(material)
    assert rail.any()
    assert not _open_edges(built.tris[rail])
    _pictured_along(built, rail, material)
    _no_one_stands_on(built, rail)


def _stone_rails(spec, monkeypatch):
    """The triangles of ``spec``'s low stone walls: their corners and their uvs, and which of
    them stand upright."""
    walls = []
    add_rail = rails._add_rail

    def watch(mb, line, h, look):
        first = len(mb.polygons)
        add_rail(mb, line, h, look)
        if not look[1]:
            walls.append((look[0], mb.polygons[first:]))

    monkeypatch.setattr(rails, "_add_rail", watch)
    mb = build_mesh(spec)
    # A later pass may take polygons out, so a wall's faces are known by themselves, not by place.
    mine = {id(p) for material, faces in walls for p in faces if p.material == material}
    faces = [p for p in mb.polygons if id(p) in mine]
    corners = [[mb.vertices[i] for i in (p.v1, p.v2, p.v3)] for p in faces]
    tris = np.array([[(v.x, v.y, v.z) for v in face] for face in corners])
    uvs = np.array([[(v.u, v.v) for v in face] for face in corners])
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    upright = np.abs(normals[:, 2]) < 0.5 * np.linalg.norm(normals, axis=1)
    return tris, uvs, upright


#: The second blind look's temple and sanctum, a sanctum with stair walls, and a sloped bridge.
STONE_RAILS = {"temple": lambda: _dungeon("temple", 1443010777),
               "sanctum": lambda: _dungeon("corrupted_sanctum", 1739833474),
               "sanctum with stairs": lambda: _dungeon("corrupted_sanctum", 2),
               "bridge": lambda: _on_ground(bridge_spec(), "laid"),
               "bridge along y": lambda: _on_ground(bridge_spec(along_x=False), "laid")}


@pytest.mark.parametrize("zone", STONE_RAILS)
def test_a_stone_rails_stones_neither_lean_nor_squeeze(zone, monkeypatch):
    """On every upright face of every stone rail, level or sloped, the picture's two directions
    stay near square and near one scale (P-5-425), and the walls are closed."""
    tris, uvs, upright = _stone_rails(STONE_RAILS[zone](), monkeypatch)
    assert upright.any()
    assert not _open_edges(tris)
    edges = tris[upright][:, 1:] - tris[upright][:, :1]
    steps = uvs[upright][:, 1:] - uvs[upright][:, :1]
    across, down = np.moveaxis(np.linalg.solve(steps, edges), 1, 0)     # u to a repeat
    long_u, long_v = np.linalg.norm(across, axis=1), np.linalg.norm(down, axis=1)
    cosine = np.abs((across * down).sum(axis=1)) / long_u / long_v
    angle = np.degrees(np.arccos(np.minimum(cosine, 1.0)))
    assert angle.min() >= 75, angle.min()
    ratio = np.maximum(long_u, long_v) / np.minimum(long_u, long_v)
    assert ratio.max() <= 1.5, ratio.max()


def test_a_zone_that_names_no_rail_material_wears_its_walls():
    spec = _on_ground(bridge_spec(), "laid")
    del spec.materials[TOMB]
    built = Built(spec)
    assert not built.of(TOMB).any() and not built.of(TIMBER).any()


def test_a_dark_copy_has_its_rocks_rail():
    """A passage's dark copy of a rock (S-502) is rock to the rails: the same stone under the
    same name, and a saved zone that names no rail wears the light rock."""
    for floor, wall, frame, stone, dressed in TABLE:
        dark = INSIDE_PREFIX + wall
        assert stone_of(floor, dark, frame) == stone
        assert dressed_of(floor, dark, frame) == dressed
        assert rail_material(floor, dark) == rail_material(floor, wall)
    spec = _on_ground(bridge_spec(), "laid")
    del spec.materials[TOMB]
    cor = spec.corridors[0]
    cor.wall_material = INSIDE_PREFIX + cor.wall_material
    mb = MeshBuilder()
    mat, _timber = _rail_look(mb, cor, spec, rooms_of(spec))
    assert mb.materials[mat].name == plain_rock(cor.wall_material)


def test_a_zone_with_no_rail_names_nothing():
    spec = bridge_spec(bridge="")
    before = set(spec.materials)
    add_stone_materials(spec)
    assert set(spec.materials) == before


def _dungeon(theme, seed, race=""):
    """The spec of the 16-room graph dungeon of ``theme`` at ``seed``."""
    asked = {"dungeon_race": race} if race else {}
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate", **asked)
    return plan_to_spec(plan.validate(), seed=seed)


@pytest.mark.parametrize("theme, race", [(t.name, "") for t in themes()]
                         + [("warren", "goblin"), ("fortress", "giant")])
def test_no_rail_wears_its_walls_picture(theme, race):
    spec = _dungeon(theme, 1, race)
    rooms = {r.id: r for r in spec.rooms}
    for corridor in spec.corridors:
        if not has_rail(corridor, rooms):
            continue
        name = rail_material(corridor.floor_material, corridor.wall_material)
        assert name not in (corridor.floor_material, corridor.wall_material)
        assert name in spec.materials, corridor.id


@pytest.mark.parametrize("theme, seed, corridor", [("tomb", 6, "corr_6"),
                                                   ("warren", 1, "corr_11")])
def test_no_rail_stands_between_two_floors_of_one_height(theme, seed, corridor):
    """A tower whose lanes meet on level landings: neither rail nor clear panel there, and a
    rail over every other stretch."""
    spec = _dungeon(theme, seed)
    rooms = {r.id: r for r in spec.rooms}
    cor = next(c for c in spec.corridors if c.id == corridor)
    lay = stair_layout(cor, rooms)
    assert lay.tower and lay.well == "railed"
    measure = MeshBuilder()
    measure.ctx.well_measure = True
    measure._add_planned_stair(lay, cor.width / 2, cor.height, 0, 0, 0)
    record, plane = measure.ctx.well_last
    rail = RAIL_H * corridor_body_h(cor.height)
    axis = 0 if lay.along_x else 1
    built = Built(spec)
    near = np.abs(built.tris[:, :, axis] - plane) <= 0.7 * cor.height / 15.0
    near = near.all(axis=1)
    drawn = built.tris[built.of(rail_material(cor.floor_material, cor.wall_material)) & near]
    panel = built.tris[built.of(RAIL_CLEAR) & (np.abs(built.tris[:, :, axis] - plane)
                                               < 1e-4).all(axis=1)]

    def stands(triangles, v, low, high):
        """Whether any of ``triangles`` crosses ``v`` between the two heights."""
        across = triangles[:, :, 1 - axis]
        z = triangles[:, :, 2]
        return bool(((across.min(axis=1) < v) & (across.max(axis=1) > v)
                     & (z.min(axis=1) < high) & (z.max(axis=1) > low)).any())

    level = railed = 0
    for p, q, spans in _well_spans(record, plane):
        for a in spans[-1]:
            for b in spans[1]:
                top, lid = max(a[0][0], b[0][0]), min(*a[1], *b[1])
                if lid < top + rail + lay.plan.riser:
                    continue
                v = (p + q) / 2
                low, high = top + 0.5, top + rail - 0.5
                if abs(a[0][0] - b[0][0]) < 1e-6:
                    assert not stands(panel, v, low, high), (v, top)
                    assert not stands(drawn, v, low, high), (v, top)
                    level += 1
                else:
                    assert stands(panel, v, low, high), (v, top)
                    assert stands(drawn, v, low, top + rail + 0.1), (v, top)
                    railed += 1
    assert level and railed


def test_a_bridges_rails_leave_the_door_its_threshold():
    """The strip of dressed stone on the floor at a framed door (S-301) is still laid where a
    bridge starts behind it: a rail stands past the opening, and its floor-facing corners
    there must not end the threshold's run."""
    from generators.shapes.bridges import bridge_layout

    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16,
                    dungeon_theme="corrupted_sanctum", layout="graph", verticality="moderate")
    spec = plan_to_spec(plan.validate(), seed=5)
    rooms = {room.id: room for room in spec.rooms}
    corridor = next(c for c in spec.corridors if c.id == "corr_2")
    deck = bridge_layout(corridor, rooms)
    ter = geometry.build_mesh(spec).to_ter("c")

    def threshold_area(end: float) -> float:
        """The floor-facing door-frame stone within 9 u of the deck's end at ``end``."""
        total = 0.0
        for polygon in ter.polygons:
            if not ter.materials[polygon.material].name.endswith("doorframe_wall"):
                continue
            corners = np.array([(ter.vertices[i].x, ter.vertices[i].y, ter.vertices[i].z)
                                for i in (polygon.v1, polygon.v2, polygon.v3)])
            along, across = (0, 1) if deck.along_x else (1, 0)
            if (np.abs(corners[:, 2] - deck.z_at(end)).max() < 0.05
                    and np.abs(corners[:, along] - end).max() <= 9.0
                    and np.abs(corners[:, across] - deck.cross).max() <= deck.hw + 0.05):
                a, b = corners[1] - corners[0], corners[2] - corners[0]
                total += abs(np.cross(a, b)[2]) / 2
        return total

    for end in (deck.s0, deck.s1):
        assert threshold_area(end) > 0.5 * (2 * deck.hw) * 4.0, end


def test_the_floor_seam_check_knows_the_rails_timber():
    """The check names the timber for itself (it may not import the generator's rule): the two
    names are one."""
    from analyzer.floor_seams import RAIL_TIMBER

    assert RAIL_TIMBER == TIMBER
