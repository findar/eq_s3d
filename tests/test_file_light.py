"""The light a dungeon's file holds (step 504, ``exporters/eq/light.py``): a ``.lit`` for the
terrain and each placed object with the page's sum at every vertex, and the lamps where the
client reads them. :func:`scene_lamps` reads a ``.zon``'s lamps back, for the tests that
compare them with a spec's."""

import re
import struct
from pathlib import Path

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.rof2check import check_eqg
from core.pfs import PfsArchive
from core.ter import MAGIC_TERRAIN, TerFile
from core.zon import ZonFile
from exporters.eq import entries, light
from generators.builder import ZoneBuilder
from generators.to_scene import to_scene
from generators.zone_spec import ZoneSpec
from scene import Light, Material, Mesh, Model, Scene, Volume

SCENE_TS = Path(__file__).resolve().parent.parent / "web" / "src" / "scene.ts"
#: A level floor's corner and a level roof's with no lamp, sRGB of 255.
FLOOR, ROOF = (95, 94, 99), (43, 50, 61)


def scene_lamps(zon: ZonFile) -> list:
    """The ``.zon``'s lamps as the scene had them: the quarter turn undone, the name without
    its ``LIT_`` or ``LIB_``, the colour decoded to linear light (to 32 bits' accuracy)."""
    def linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    assert all(lamp.name[:4] in ("LIT_", "LIB_") for lamp in zon.lights)
    return [Light(lamp.name[4:], (lamp.y, -lamp.x, lamp.z),
                  (linear(lamp.r), linear(lamp.g), linear(lamp.b)), lamp.radius)
            for lamp in zon.lights]


# ---------------------------------------------------------------------------
# Made-up scenes
# ---------------------------------------------------------------------------

def _mesh(corners, up: float, material: int = 0) -> Mesh:
    """One triangle at three points, its normals straight up (``up`` 1) or down (-1)."""
    positions = np.asarray(corners, dtype=float)
    return Mesh(positions, np.tile((0.0, 0.0, up), (3, 1)), np.zeros((3, 2)),
                np.array([[0, 1, 2]]), np.array([material]), np.array([True]))


def _scene(corners, up: float = 1.0, *, lights=(), volumes=(), glows=False,
           indoor=True) -> Scene:
    world = Model("ter_t", "world", _mesh(corners, up), [Material("rock", glows=glows)],
                  {"eq": {"sky": "indoor"}} if indoor else {})
    return Scene("t", world, lights=list(lights), volumes=list(volumes))


def _colours(lit: bytes) -> np.ndarray:
    """A ``.lit``'s colours as (N, 3) red, green, blue; its alpha is checked to be 0."""
    magic, count = struct.unpack_from("<4sI", lit)
    assert magic == b"EQGP" and len(lit) == 8 + 4 * count
    bgra = np.frombuffer(lit, np.uint8, offset=8).reshape(count, 4)
    assert not bgra[:, 3].any()
    return bgra[:, [2, 1, 0]].astype(int)


def _stored(scene: Scene) -> np.ndarray:
    return _colours(entries(scene)["ter_t.lit"])


FAR = ((0, 0, 0), (1000, 0, 0), (0, 1000, 0))


def test_a_lamp_is_written_a_quarter_turn_round():
    scene = _scene(FAR, lights=[Light("torch", (10, 20, 5), (1.0, 1.0, 1.0), 40.0)])
    lamp, = ZonFile.from_bytes(entries(scene)["t.zon"]).lights
    assert (lamp.name, lamp.x, lamp.y, lamp.z) == ("LIT_torch", -20.0, 10.0, 5.0)
    assert scene_lamps(ZonFile.from_bytes(entries(scene)["t.zon"]))[0].position == (10, 20, 5)


def test_a_lamps_colour_is_stored_coded_as_a_pictures():
    scene = _scene(FAR, lights=[Light("torch", (0, 0, 9), (0.5, 0.1, 0.02), 40.0)])
    lamp, = ZonFile.from_bytes(entries(scene)["t.zon"]).lights
    coded = [1.055 * c ** (1 / 2.4) - 0.055 for c in (0.5, 0.1, 0.02)]
    assert (lamp.r, lamp.g, lamp.b) == pytest.approx(coded, abs=1e-6)


@pytest.mark.parametrize("up, expected", [(1.0, FLOOR), (-1.0, ROOF)])
def test_the_sky_alone_on_a_level_floor_and_roof(up, expected):
    np.testing.assert_allclose(_stored(_scene(FAR, up)), [expected] * 3, atol=2)


def test_a_lamp_over_a_floor():
    """A white lamp 20 over a floor, reach 60: the corner right under it, the one half its
    reach (30) from it and the one 30 along the floor, by the sum worked out here."""
    half = (np.sqrt(30.0 ** 2 - 20.0 ** 2), 0, 0)
    scene = _scene(((0, 0, 0), half, (0, 30, 0)),
                   lights=[Light("torch", (0, 0, 20), (1.0, 1.0, 1.0), 60.0)])

    def linear(coded):
        return ((coded / 255 + 0.055) / 1.055) ** 2.4

    def expected(distance):
        sky = np.array([linear(c) for c in FLOOR])
        lamp = 2.0 / np.pi * (20.0 / distance) * (1 - (distance / 60.0) ** 4) ** 2
        return (1.055 * np.minimum(sky + lamp, 1.0) ** (1 / 2.4) - 0.055) * 255

    got = _stored(scene)
    np.testing.assert_allclose(got, [expected(20.0), expected(30.0), expected(np.hypot(20, 30))],
                               atol=2)
    np.testing.assert_allclose(got[[0, 2]], [(223, 222, 224), (166, 166, 168)], atol=2)


def test_a_normal_of_no_length_gets_the_ambient_part_alone():
    scene = _scene(FAR, lights=[Light("torch", (0, 0, 20), (1.0, 1.0, 1.0), 60.0)])
    scene.world.mesh.normals[:] = 0.0
    np.testing.assert_allclose(_stored(scene), [ROOF] * 3, atol=2)     # a roof has no more


def test_a_lava_surfaces_corners_are_white():
    assert (_stored(_scene(FAR, -1.0, glows=True)) == 255).all()


def test_a_corner_shared_by_lava_and_rock_keeps_its_sum():
    scene = _scene(FAR)
    scene.world.materials.append(Material("liquid_lava", glows=True))
    mesh = scene.world.mesh
    mesh.positions = np.vstack([mesh.positions, (1000, 1000, 0)])
    mesh.normals = np.vstack([mesh.normals, (0, 0, 1)])
    mesh.uv = np.zeros((4, 2))
    mesh.triangles = np.array([[0, 1, 2], [1, 3, 2]], np.int32)
    mesh.material, mesh.solid = np.array([0, 1], np.int32), np.array([True, True])
    white = (_stored(scene) == 255).all(axis=1)
    assert white.tolist() == [False, False, False, True]


def test_a_pool_of_strips_lights_the_rock_round_it_with_one_lamp():
    strips = [Volume(f"lava_0_{k}", "lava", (10.0 * k, 0.0, -5.0), (5.0, 10.0, 1.0))
              for k in range(2)]
    lamp, = light.lava_lamps(strips)
    # Centroid x 5, the surface at -4, and 14 over it; a half-diagonal under 20 gives the
    # least reach.
    assert lamp.position == pytest.approx((5.0, 0.0, 10.0))
    assert (lamp.reach, lamp.intensity) == (120.0, 2400.0)
    corners = ((5, 0, 0), (5, 500, 0), (5, -500, 0))
    under, far, _ = _stored(_scene(corners, volumes=strips))
    assert under[0] > under[2] and under[0] > FLOOR[0] + 60
    np.testing.assert_allclose(far, FLOOR, atol=2)


def _made(zone_type: str) -> Scene:
    """What ``to_scene`` makes of a one-triangle zone of this type with one lamp."""
    ter = TerFile.from_bytes(entries(_scene(FAR, indoor=False))["ter_t.ter"])
    ter.magic = MAGIC_TERRAIN
    ter.materials[0].properties = []
    return to_scene(ZoneSpec(name="t", zone_type=zone_type), ter, textures={},
                    lights=[Light("torch", (10, 20, 5), (1.0, 1.0, 1.0), 40.0)])


@pytest.mark.parametrize("zone_type", ["city", "wilderness", "outdoor_dungeon"])
def test_a_zone_under_the_sky_stores_no_light(zone_type):
    out, roofed = entries(_made(zone_type)), entries(_made("dungeon"))
    assert not [name for name in out if name.endswith(".lit")]
    assert [name for name in roofed if name.endswith(".lit")] == ["ter_t.lit"]
    assert out["ter_t.ter"] == roofed["ter_t.ter"]
    lamp, = ZonFile.from_bytes(out["t.zon"]).lights
    assert (lamp.name, lamp.x, lamp.y) == ("LIB_torch", -20.0, 10.0)


def test_the_numbers_are_the_pages():
    page = SCENE_TS.read_text(encoding="utf-8")

    def numbers(pattern: str) -> list:
        found = re.search(pattern, page)
        assert found, pattern
        return [float(int(n, 16)) if n.startswith("0x") else float(n) for n in found.groups()]

    number = r"\s*(-?0x[0-9a-fA-F]+|-?[0-9.]+)\s*"
    colour = {name: numbers(rf"private {name} = new THREE\.\w+\({number},")[0]
              for name in ("ambient", "sun", "fill")}
    levels = numbers(rf"SKY_INDOOR[^=]*= \[{number},{number},{number}\]")
    assert [colour["ambient"], levels[0]] == list(light.SKY_AMBIENT)
    for (c, strength, way), name, level in zip(light.SKY_DIRECTED, ("sun", "fill"), levels[1:]):
        assert [c, strength] == [colour[name], level]
        assert numbers(rf"this\.{name}\.position\.set\({number},{number},{number}\)") == list(way)
    assert numbers(rf"ZONE_LIGHT_INTENSITY ={number};") == [light.LAMP_INTENSITY]
    assert numbers(r"new THREE\.PointLight\(0xffffff, 0, 1, (\d)\)") == [0]     # no falloff
    for name, ours in (("LAVA_LIGHT_COLOR", light.LAVA_COLOUR),
                       ("LAVA_LIGHT_LIFT", light.LAVA_LIFT),
                       ("LAVA_REACH_PER_SIZE", light.LAVA_REACH_PER_SIZE),
                       ("LAVA_REACH_MIN", light.LAVA_REACH_MIN),
                       ("LAVA_REACH_MAX", light.LAVA_REACH_MAX)):
        assert numbers(rf"const {name} ={number};") == [ours], name
    assert numbers(r"intensity: \(distance \* distance\) / (\d+),") == [
        light.LAVA_REACH_SQUARED_PER_INTENSITY]
    assert numbers(r"LAVA_LIGHT_COLOR, l\.intensity, l\.distance, (\d)\)") == [2]  # inverse square
    assert re.search(r'INDOOR_ZONE_TYPES[^=]*= \["dungeon"\];', page)


# ---------------------------------------------------------------------------
# Built dungeons
# ---------------------------------------------------------------------------

def _build(out: Path, seed: int, **fields):
    """A built dungeon: its spec and the bytes of its archive."""
    plan = ZonePlan(name="filelight", zone_type="dungeon", **fields).validate()
    spec = plan_to_spec(plan, seed=seed)
    result = ZoneBuilder(spec).build(output_dir=out, write_glb=False)
    return spec, result.eqg_path.read_bytes()


@pytest.fixture(scope="module")
def ladder(tmp_path_factory, shared_results):
    """The corpus's ladder dungeon with Props, so its archive places both kinds of object.
    No shared build has both."""
    return shared_results.get("file_light_ladder", lambda _key: _build(
        tmp_path_factory.mktemp("file_light"), 4, room_count=10, dungeon_theme="fortress",
        verticality="dramatic", rooms_seed=737, decor_seed=204, decor="normal"))


def _entries_of(data: bytes) -> dict:
    return {f.name: f.data for f in PfsArchive.from_bytes(data).files}


@pytest.mark.slow
def test_every_mesh_of_a_dungeon_has_its_light(ladder):
    files = _entries_of(ladder[1])
    zon = ZonFile.from_bytes(files["filelight.zon"])
    meshes = {"ter_filelight": TerFile.from_bytes(files["ter_filelight.ter"])}
    for obj in zon.objects:
        meshes[obj.name.lower()] = TerFile.from_bytes(files[zon.models[obj.model_id].lower()])
    assert {name.split("_")[0] for name in meshes} >= {"ter", "decor", "ladder"}
    assert sorted(f"{name}.lit" for name in meshes) == sorted(
        f for f in files if f.endswith(".lit"))
    for name, mesh in meshes.items():
        assert len(_colours(files[f"{name}.lit"])) == len(mesh.vertices), name


@pytest.mark.slow
def test_a_dungeons_lamps_stand_in_their_rooms(ladder):
    spec, data = ladder
    zon = ZonFile.from_bytes(_entries_of(data)["filelight.zon"])
    assert all(lamp.name.startswith("LIT_") for lamp in zon.lights)
    lamps = {lamp.name: lamp for lamp in scene_lamps(zon)}
    for own in spec.lights:
        x, y, z = lamps[own.id].position
        assert (x, y, z) == pytest.approx((own.x, own.y, own.z), abs=1e-3)
        assert any(abs(x - r.center_x) <= r.width / 2 and abs(y - r.center_y) <= r.depth / 2
                   and r.floor_z <= z <= r.floor_z + r.height for r in spec.rooms), own.id


@pytest.mark.slow
@pytest.mark.parametrize("which, check", [("ter_", "ter_roundtrip"), ("decor_", "zon_model_ref")])
def test_the_format_check_fails_a_light_that_does_not_fit(ladder, tmp_path, which, check):
    spec, data = ladder
    files = _entries_of(data)
    name = next(f for f in files if f.startswith(which) and f.endswith(".lit"))
    count, = struct.unpack_from("<I", files[name], 4)

    def checked(lit: bytes):
        arc = PfsArchive()
        for f, content in files.items():
            arc.add(f, lit if f == name else content)
        path = tmp_path / "filelight.eqg"
        path.write_bytes(arc.to_bytes())
        return next(c for c in check_eqg(path, spec).checks if c.name == check)

    assert checked(files[name]).passed
    short = struct.pack("<4sI", b"EQGP", count - 1) + files[name][8:-4]
    for bad in (short, b"EQGX" + files[name][4:]):
        got = checked(bad)
        assert not got.passed and name in got.messages[0], got.messages


@pytest.mark.slow
def test_a_giants_lava_forge_lights_its_rock(tmp_path):
    """Its walls are named for the lava theme (``giant_lava_wall``) and are rock: only the
    lava itself glows."""
    _spec, data = _build(tmp_path, 2, room_count=10, dungeon_theme="lava_forge",
                         dungeon_race="giant", elemental_tint="lava")
    files = _entries_of(data)
    ter = TerFile.from_bytes(files["ter_filelight.ter"])
    white = (_colours(files["ter_filelight.lit"]) == 255).all(axis=1)
    corners = np.stack([ter.column(c) for c in ("v1", "v2", "v3")], axis=1)
    worn = ter.column("material")

    def of(name: str) -> np.ndarray:
        index, = [m.index for m in ter.materials if m.name == name]
        assert (worn == index).any(), name
        return np.unique(corners[worn == index])

    assert not white[of("giant_lava_wall")].all()
    assert white[of("liquid_lava")].all()
