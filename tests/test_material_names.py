"""Material names by set and surface (placeholder textures spec task 1).

X3 (Req 1.5, 7.1): renaming materials changes no geometry and no material
assignment. The goldens below hash each pinned build's TER vertex positions,
normals and colours and each polygon's (v1, v2, v3, flags, material index),
leaving out every name, shader, texture string and UV. First recorded before
the rename (task 1, with UVs); re-recorded without UVs before task 11 fixed
the wall UVs, so they show only UVs moved. The three themed dungeon goldens
were re-recorded once more for interesting textures task 9, which on purpose
gives corridors their rooms' theme material (their hashes without material
indices were unchanged).
"""

import hashlib
import re
import struct

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from analyzer.rof2check import KNOWN_SHADERS
from core.ter import PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BLEND, TerFile
from generators.builder import ZoneBuilder
from generators.textures.recipes import painted
from generators.textures.library import HIDDEN_MATERIAL

def _classic(plan):
    """The plan on the classic engine: the goldens were recorded on it, and
    graph is the default since graph-layout task 21."""
    plan.layout = "classic"
    return plan


# (label, how to build the spec) -> golden geometry hash
CASES = {
    "dungeon_plain": lambda: plan_to_spec(ZonePlan(name="names", zone_type="dungeon",
                                                   layout="classic"), seed=7),
    "dungeon_gnoll_temple": lambda: plan_to_spec(_classic(
        ZonePlan(
            name="names", room_count=8, dungeon_theme="temple", dungeon_race="gnoll")), seed=7),
    "dungeon_kobold_tomb_lava": lambda: plan_to_spec(_classic(
        ZonePlan(
            name="names", room_count=6, dungeon_theme="tomb", dungeon_race="kobold",
            elemental_tint="lava", regions=["lava"])), seed=11),
    "dungeon_temple_no_race": lambda: plan_to_spec(_classic(
        ZonePlan(name="names", room_count=6, dungeon_theme="temple")), seed=5),
    "city": lambda: plan_to_spec(ZonePlan(name="names", zone_type="city"), seed=7),
    "wilderness": lambda: plan_to_spec(ZonePlan(name="names", zone_type="wilderness"),
                                       seed=7, edges={"N": "zoneline", "E": "river"}),
}

# Room-graph geometry recaptured once, deliberately, by verticality step 7
# task 17 (stock room scale). The city and the plain dungeon now hash alike:
# same seed, same classic layout, and both are sized at the human's bands.
# The two temples recaptured by step 116 task 1: their sunk rooms keep their sink.
# All five recaptured by S-252 task 1: corridor end floors cut at the door's wall plane (2 u x width less per flush door).
# Again by S-256 task 1: corridor walls and ceilings cut at the door's wall plane, rough walls square to it.
# The city and three dungeons again by S-301 task 1: corridor faces split on a door sill's line.
# The four dungeons again by S-346 task 2: the entryway's corridor and end wall (the city has
# none, so it no longer hashes like the plain dungeon).
# The four dungeons again by S-369 task 1: the entryway's new shape and bends.
# The five room builds recaptured by S-397 task 1 (each race's own room height: rooms lower, so
# their walls and ceilings, the Levels' heights and the ramps and stairs between them move).
# The gnoll temple and kobold tomb recaptured by S-401 task 1 (doors off their walls' middles by
# race, one place for both ends): the gnolls' corr_1 to corr_6 and the kobolds' corr_0 and corr_3
# run straight across at their new door places, and room_6, room_7 (gnoll) and room_1, room_5
# (kobold) sit at new heights; nothing else moves. The gnoll temple again: two fan diagonals'
# cuts under ``WALL_BAND_MIN`` apart fold into one vertex where corr_1's and corr_4's walls are
# cut at their sills (the 0.07 u sliver ``test_wall_uvs`` caught); nothing else moves.
# The gnoll temple and kobold tomb recaptured by S-406 tasks 1-2: their plain doors are cut the
# race's width (gnoll 4.1 H, kobold 4.3 H) and their passages splay out to them; the gnolls' roofs
# fall by their varied profile. Rooms, corridors and layout otherwise unchanged.
# The gnoll temple's roofs went to flat panels at S-409 task 1 and back at S-418 task 1 (the user
# rejected the blocks): step 406's slope in Outline rooms, flat in Box rooms, its golden as before.
# dungeon_gnoll_temple recaptured by S-494 task 2: its doors' sills are thresholds of the frames'
# stone, or gone, so its faces are cut and named otherwise.
GOLDEN = {
    # The two dungeons recaptured by S-489 task 2 (a y-running passage's roof meets its mouth): the
    # roof faces at the mouths alone.
    "city": "81328f1be18c236d5399a338",
    # 2026-12-16: the temple roofs its rooms with its own vault (ceiling polygons
    # take that material's id; positions, normals, colours and triangles unchanged).
    # S-453 (2026-12-17): a finished wall frames each doorway in a dressed stone surround
    # painted on the room's own wall; its faces are split round the doorways, nothing moves.
    # Later that day a temple's frame became an architrave, turned on the jambs (they split
    # where the head meets them).
    # Then the head became a lintel resting on the jambs, deeper and bearing past them.
    # 2026-12-18: the head became a flat arch of upright stones, a temple corridor took the
    # temple's ceiling (the shared ceiling's faces renamed), and the frame cuts weld to the
    # walk gate's 0.01 u reading.
    # Recaptured 2026-12-21 for d41ac698 (larger frame stones, wrapped into the opening): the pin
    # that commit set was recorded on another machine and never matched here.
    # Recaptured by S-483 task 11 (a doorway frame's two sides step alike): with the old
    # `_surround_doors` it is 163ed249 again.
    # Recaptured by S-489 task 3: a door's cut never folds a wall's sloping foot.
    # Recaptured by S-502 task 10: a framed doorway's stone lining crosses a sloping rock roof.
    # Recaptured by S-494 task 14: no strip of frame stone on a doorway's floor.
    "dungeon_gnoll_temple": "9f98ddaa0d8b1dee27159301",
    # 2026-12-17: its ossuary lines its walls with bones (S-452); the wall over that room's
    # doorway splits where the bone wall meets the passage's stone (8 new corner points,
    # same surface and area). S-453: that room's walls are cut into bands on the same flat
    # wall (the dungeon's own wall below, a brick shelf, the bones, a moulding under the
    # ceiling); its faces are split, nothing moves. Later the same day the cornice under the
    # ceiling became 3 u deep (bone ends under a stone lip), so the cut line moved down.
    # 2026-12-19: its masonry rooms take their wall's matched tiles (a carved band over the
    # doors, carved panels between them), cut into the same flat walls; nothing moves.
    # S-487 task 8: its three bone rooms' stone band runs whole and level (59784887 before).
    "dungeon_kobold_tomb_lava": "d0bb3bd8b53969883afcd0cc",
    "dungeon_plain": "d11bac136c92576b8bd7b286",
    # S-453 (2026-12-17): a finished wall frames each doorway in a dressed stone surround
    # painted on the room's own wall; its faces are split round the doorways, nothing moves.
    # Later that day a temple's frame became an architrave, turned on the jambs.
    # Recaptured for 6446e2dd (S-453, laid walls frame their doors in their own courses): the
    # frame is the wall's own stone, cut on its bed joints, so the faces split elsewhere; its
    # own pin (02ed37e1) never matched its tree. With 6446e2dd^ (d167552e) it is 1a7e0d44 again.
    # Recaptured 2026-12-21: moved by d41ac698 alone, as the gnoll temple's.
    "dungeon_temple_no_race": "a4f289e9c92e86924a811839",
    # step 35 task 2: no lava patch; task 6: the plan's area, seed 7 unset 4650 x 4500 u;
    # S-248 task 1: ground lines jittered (polygon material ids alone); S-254 task 1: region
    # edges wander (heights near the cliff band and the ground ids; XY and triangles unchanged);
    # S-258 task 1: ground lines warped by place (polygon material ids alone);
    # S-268 task 1: ground blend (a fading quad's corner copies after the grid, the
    # blend materials' ids, every vertex coloured 0xFF808080 in version 3);
    # S-274 task 1: the ground beside the zone line's road fades into it (196 more corner
    # copies, those quads' blend ids; polygons and positions unchanged; with the path
    # blend off, the old hash); S-283 task 1: no unused vertex (a grid vertex only fading
    # quads touch takes its first copy's place and weight; the other copies renumbered);
    # S-321 task 1: dirt at a wall's foot (those quads' and their blends' ids) and each wall
    # triangle on its own corner copies (more vertices, renumbered); positions unchanged; with
    # wall_foot and wall_axes switched off, the old hash; S-326 task 2: the invisible shell
    # appended after the ground (442 polygons on 884 vertices of their own, in the hidden
    # material); with the shell left out, the old hash; S-334 task 1: the ground fades into a
    # cliff's and the rim's rock under a wall (those quads' blend ids, their corner copies;
    # positions unchanged); with rock_edge and ROCK_REGIONS off, the old hash; S-345 task 1:
    # no lone square of ground (those quads' blend ids and corner copies; positions unchanged);
    # S-352 task 1: a quad that gives way to the ground round it fades between the two layers
    # its corners show (those quads' blend ids; positions unchanged); with that off, the old hash;
    # S-358 task 1: no quad shows three layers it can't fade between, the wall's dirt band
    # wanders (those quads' blend ids and corner copies; positions unchanged);
    # S-367 task 1: a patch meets one layer of a family all round (likewise)
    "wilderness": "aedd4c47934f2a744868b05f",
}


def _build_ter(tmp_path, label):
    spec = CASES[label]()
    result = ZoneBuilder(spec).build(output_dir=tmp_path / label, write_glb=False)
    arc = PfsArchive.from_file(result.eqg_path)
    return spec, arc, TerFile.from_bytes(arc.get(f"ter_{spec.name}.ter"))


def geometry_hash(ter: TerFile) -> str:
    """sha256 over vertex positions, normals and colours, and each polygon's
    (v1, v2, v3, flags, material); no names and no UVs (task 11 moves wall
    UVs on purpose)."""
    h = hashlib.sha256()
    for v in ter.vertices:
        h.update(struct.pack("<6fI", v.x, v.y, v.z, v.nx, v.ny, v.nz, v.color))
    for p in ter.polygons:
        h.update(struct.pack("<IIIIi", p.v1, p.v2, p.v3, p.flags, p.material))
    return h.hexdigest()[:24]


@pytest.mark.parametrize("label", sorted(CASES))
def test_x3_rename_moves_no_geometry(tmp_path, label):
    _, _, ter = _build_ter(tmp_path, label)
    assert geometry_hash(ter) == GOLDEN[label]


NAME_RE = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)*$")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("names")
    return {label: _build_ter(d, label) for label in CASES}


@pytest.mark.parametrize("label", sorted(CASES))
def test_x1_names_are_well_formed_and_name_their_texture(built, label):
    _, arc, ter = built[label]
    names = [m.name for m in ter.materials]
    assert len(names) == len(set(names))
    packed = {n.lower() for n in arc.list_files()}
    plain = {m.name for m in ter.materials if m.shader != SHADER_BLEND}
    for mat in ter.materials:
        assert NAME_RE.match(mat.name) and len(mat.name) <= 40, mat.name
        diffuse = next(p.value_s for p in mat.properties if p.name == PROP_DIFFUSE)
        if mat.shader == SHADER_BLEND:
            # Step 268: ``<low>2<high>`` blends the two ground materials' own textures
            second = next(p.value_s for p in mat.properties if p.name == PROP_DIFFUSE1)
            low, high = diffuse[:-len(".dds")], second[:-len(".dds")]
            assert mat.name == f"{low}2{high}" and {low, high} <= plain, mat.name
            assert second in packed
        else:
            # A zone's water or slime is drawn as its painted liquid (step 421).
            assert diffuse == f"{mat.name}.dds" or (
                mat.name.startswith("liquid_") and painted(diffuse[:-len(".dds")])), mat.name
        assert diffuse in packed


EXPECTED_NAMES = {
    "dungeon_plain": {"dungeon_floor", "dungeon_wall", "dungeon_ceiling"},
    # Themed dungeons: corridors take their rooms' theme floor and wall
    # (interesting textures task 9), so only the shared ceiling remains.
    # A theme whose recipe has a ceiling of its own (the temple's barrel vault,
    # 2026-12-16) roofs its rooms with it, and its corridors with it too (2026-12-18),
    # so the shared ceiling goes.
    "dungeon_gnoll_temple": {"gnoll_temple_floor",
                             "gnoll_temple_wall", "gnoll_temple_ceiling",
                             "gnoll_temple_doorframe_wall"},
    "dungeon_kobold_tomb_lava": {"kobold_dungeon_ceiling", "kobold_lava_floor",
                                 "kobold_lava_wall", "craft_ossuary_cemented_wall",
                                 "craft_trim_sill_wall", "craft_trim_skulls_wall"},
    "dungeon_temple_no_race": {"temple_floor", "temple_wall",
                               "temple_ceiling", "temple_doorframe_wall"},
    "city": {"city_floor", "city_wall", "city_ceiling"},
}


@pytest.mark.parametrize("label", sorted(EXPECTED_NAMES))
def test_x2_room_graph_sets_and_surfaces(built, label):
    _, _, ter = built[label]
    assert {m.name for m in ter.materials} == EXPECTED_NAMES[label]


def test_x2_wilderness_keeps_its_names(built):
    _, arc, ter = built["wilderness"]
    names = {m.name for m in ter.materials}
    # The water and the invisible shell (S-326) are named for what they are, not the set.
    shared = {"liquid_water", HIDDEN_MATERIAL}
    assert names - shared and all(n.startswith("wild_") for n in names - shared)
    assert {n for n in arc.list_files() if n.endswith(".mod")} >= {"veg_broadleaf.mod"}


@pytest.mark.parametrize("label", sorted(CASES))
def test_x4_no_placeholder_shader(built, label):
    _, arc, ter = built[label]
    meshes = [ter] + [TerFile.from_bytes(arc.get(n)) for n in arc.list_files() if n.endswith(".mod")]
    for mesh in meshes:
        assert all(m.shader in KNOWN_SHADERS for m in mesh.materials)
    assert "<fixed-function>" not in KNOWN_SHADERS
