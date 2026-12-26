"""A wall's matched tiles (the user, Dec 19: walls in matching tile sets, as EverQuest's are;
``generators/textures/matched.py``)."""

import copy
import tomllib
from pathlib import Path

import numpy as np
import pytest

from generators.builder import assign_texel_densities
from generators.geometry import MeshBuilder
from generators.textures import brief, packed
from generators.textures.base import TextureSpec
from generators.textures.factory import dds_rgb, generate_with_mode, texture_mode, texture_packs, wall_picture
from generators.textures.matched import carve, courses, layout, matched_name, matched_of
from generators.textures.recipes import resolve
from generators.zone_spec import RoomSpec, ZoneSpec

PACKS = sorted((Path(__file__).parent.parent / "packs").glob("*/pack.toml"))
PIXEL = 1.0 + 1e-6           # "to a pixel", with room for the sums' last digits

WALLS = {"temple_wall": (150, 140, 120), "fortress_wall": (120, 116, 110),
         "tomb_wall": (120, 110, 96), "wizard_lair_wall": (110, 90, 140)}


def test_names_round_trip():
    assert matched_name("gnoll_temple_wall", "frieze") == "gnoll_temple_frieze_wall"
    assert matched_of("gnoll_temple_frieze_wall") == ("gnoll_temple_wall", "frieze")
    assert matched_of("gnoll_temple_panel_wall") == ("gnoll_temple_wall", "panel")
    assert matched_of("temple_wall") is None
    # A matched tile is its wall's own masonry.
    assert resolve("gnoll_temple_frieze_wall") == resolve("gnoll_temple_wall")


@pytest.mark.parametrize("wall", sorted(WALLS))
def test_painted_walls_show_their_courses(wall):
    """Each painted masonry wall's courses are found at the pitch its recipe lays them."""
    with texture_mode("procedural"):
        rgb, _ = wall_picture(wall, WALLS[wall])
    pitch, _off = courses(rgb)
    rows = 256 / pitch
    assert abs(rows - round(rows)) < 1e-6
    bh = resolve(wall).params["block"][1]
    assert abs(pitch - bh) <= bh * 0.35


@pytest.mark.parametrize("wall", sorted(WALLS))
@pytest.mark.parametrize("kind", ["frieze", "panel"])
def test_a_carving_changes_only_its_own_rows(wall, kind):
    """The matched tile is the wall's tile, pixel for pixel, outside its carving, which lies
    between two of the wall's bed joints."""
    if not resolve(wall).params.get(kind):
        pytest.skip("no motif")
    with texture_mode("procedural"):
        rgb, _ = wall_picture(wall, WALLS[wall])
        data, _ = generate_with_mode(TextureSpec(name=matched_name(wall, kind), base_color=WALLS[wall],
                                                 surface_class="wall"))
    tile = dds_rgb(data)
    lay = layout(rgb)
    pitch, off = lay["pitch"][0], lay["offset"][0]
    rect = lay[kind]
    y0, y1 = rect[0], rect[1]
    for y in (y0, y1):
        k = (y - off) / pitch
        assert abs(k - round(k)) < 1e-6           # on a joint
    changed = np.any(tile != rgb, axis=2)
    ys, xs = np.nonzero(changed)
    assert len(ys) > 0
    assert ys.min() >= np.floor(y0) - 1 and ys.max() <= np.ceil(y1) + 1
    if kind == "panel":
        assert xs.min() >= np.floor(rect[2]) - 1 and xs.max() <= np.ceil(rect[3]) + 1


@pytest.mark.parametrize("wall", sorted(WALLS))
def test_a_panels_sides_break_the_joints_over_and_under_it(wall):
    """Neither side of a panel carries on an upright joint of the course over it or under
    it: each is at least a quarter of a course's height from every such joint."""
    if not resolve(wall).params.get("panel"):
        pytest.skip("no motif")
    from generators.textures.matched import perpends
    with texture_mode("procedural"):
        rgb, _ = wall_picture(wall, WALLS[wall])
    lay = layout(rgb)
    pitch = lay["pitch"][0]
    p0, p1, x0, x1 = lay["panel"]
    at = np.concatenate([perpends(rgb, p0 - pitch, p0), perpends(rgb, p1, p1 + pitch)])
    assert len(at) > 0
    clear = np.abs((np.array([x0, x1])[:, None] - at[None, :] + 128) % 256 - 128).min()
    assert clear >= pitch / 4
    assert abs((x0 + x1) / 2 - 128) <= pitch          # still about the tile's middle


def test_plain_pictures_take_no_set():
    """Plaster and rock show no courses: no matched tiles."""
    flat = np.full((256, 256, 3), 128, np.uint8)
    assert courses(flat) is None and layout(flat) is None
    rng = np.random.default_rng(1)
    noise = rng.integers(0, 255, (256, 256, 3)).astype(np.uint8)
    assert courses(noise) is None


def test_rooms_lay_friezes_and_panels_at_the_walls_density():
    """A built temple's masonry rooms take their frieze and panels, on their wall's own texel
    density, and the walk gate passes."""
    import tempfile
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.pipeline import generate_validated
    plan = ZonePlan(name="mw", zone_type="dungeon", dungeon_theme="temple", room_count=6,
                    layout="graph", walls="built").validate()
    with texture_mode("procedural"):
        vb = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon", zone_id="mw",
                                seed=2, output_dir=tempfile.mkdtemp(), write_glb=False, max_attempts=1)
    assert vb.validated
    spec = vb.spec
    rooms = [r for r in spec.rooms if r.wall_frieze or r.wall_panel]
    assert rooms
    for r in rooms:
        wall = spec.materials[r.wall_material]
        for name in (r.wall_frieze, r.wall_panel):
            if name:
                assert spec.materials[name].texel_density == wall.texel_density


def test_crafted_walls_take_no_pack_picture():
    """A skull or bone wall (``craft_*``) is drawn by its recipe in the Default mode too: no
    pack picture is one (the user, Dec 19: "Use wall's picture")."""
    from generators.textures.library import pick
    for name in ("craft_ossuary_wall", "craft_ossuary_cemented_wall", "craft_ossuary_shelves_wall"):
        assert pick(name, "wall") is None


def test_a_saved_zone_that_names_the_wall_of_skulls_still_draws_a_wall():
    """S-497-Req-3 took the wall of skulls away. A zone saved with it rebuilds: its name is one
    nobody knows, so it draws the plain wall a name of its surface falls back to."""
    from generators.textures.factory import texture_with_mode
    from generators.textures.recipes import load_recipes, resolve
    recipe = resolve("craft_skull_wall_wall")
    assert (recipe.family, recipe.source) == (load_recipes().fallback["wall"], "fallback")
    picture, _mode = texture_with_mode("a saved bone wall", (112, 102, 88), name="craft_skull_wall_wall")
    assert picture[:4] == b"DDS "


def test_a_frame_from_the_wall_keeps_the_walls_stone():
    """A Default-mode doorway frame is the wall's own stone (its mean colour) shaded by the
    frame's larger blocks, with no straight joint rows of the wall's left in it."""
    from generators.textures.matched import frame_from_wall
    from generators.textures.procedural import recipe_rgb
    with texture_mode("procedural"):
        wall, _ = wall_picture("temple_wall", WALLS["temple_wall"])
    frame = recipe_rgb("temple_doorframe_wall", WALLS["temple_wall"])
    if frame is None:
        pytest.skip("no frame recipe")
    out = frame_from_wall(frame, wall).astype(np.float64)
    assert out.shape == wall.shape
    assert np.abs(out.mean(axis=(0, 1)) - wall.astype(np.float64).mean(axis=(0, 1))).max() < 12
    # The frame's shade comes from its own blocks: it follows the frame's picture, not the wall's.
    lum = out.mean(axis=2)
    f_lum = frame.astype(np.float64).mean(axis=2)
    w_lum = wall.astype(np.float64).mean(axis=2)
    assert np.corrcoef(lum.ravel(), f_lum.ravel())[0, 1] > np.corrcoef(lum.ravel(), w_lum.ravel())[0, 1]


def _painted_carvings():
    """Each frieze and panel picture of every pack: (pack folder, the material it was painted
    for, a material that wears it). Beside its own material, a race's wall and a ruined one."""
    wearers = {"temple": ("temple", "goblin_temple"), "tomb": ("tomb", "gnoll_tomb", "tomb_ruined")}
    for manifest in PACKS:
        for painted in tomllib.loads(manifest.read_text(encoding="utf-8")).get("textures", {}):
            found = matched_of(painted)
            if found is None:
                continue
            tex_set = found[0].removesuffix("_wall")
            for worn in wearers.get(tex_set, (tex_set,)):
                yield manifest.parent, painted, matched_name(f"{worn}_wall", found[1])


def _walled_room(wall, tile, kind, colour):
    """One large square room of *wall* that takes *tile* as its frieze or panel."""
    room = RoomSpec("a", 0.0, 0.0, width=200.0, depth=200.0, height=60.0, wall_material=wall)
    setattr(room, f"wall_{kind}", tile)
    spec = ZoneSpec(name="carved", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0), rooms=[room])
    for name in (wall, tile, room.floor_material, room.ceiling_material):
        spec.add_material(name, f"{name}.dds", color=colour)
    return spec


@pytest.mark.parametrize("folder, painted, tile", list(_painted_carvings()),
                         ids=lambda v: v.name if isinstance(v, Path) else v)
def test_a_built_piece_shows_the_carving_the_painter_was_asked_for(folder, painted, tile):
    """S-494-Req-4: the part of a painted picture that the wall's carved pieces show is the
    part the brief told its painter to carve, to a pixel."""
    wall, kind = matched_of(tile)
    colour = WALLS.get(matched_of(painted)[0], (128, 128, 128))
    spec = _walled_room(wall, tile, kind, colour)
    with texture_packs((packed.read(folder),)):
        assign_texel_densities(spec)
        mb = MeshBuilder()
        mb.add_room(spec.rooms[0], spec)
    index = next(i for i, m in enumerate(mb.materials) if m.name == tile)
    shown = np.array([(mb.vertices[i].u, mb.vertices[i].v)
                      for p in mb.polygons if p.material == index for i in (p.v1, p.v2, p.v3)])
    assert len(shown), "the room takes no carved piece"

    asked_of = copy.copy(spec)
    asked_of.materials = {}
    asked_of.add_material(painted, f"{painted}.dds", color=colour)
    (entry,) = brief.collect([asked_of])
    x0, y0, x1, y1 = brief.carving(entry)

    low, high = shown.min(axis=0) * 256.0, shown.max(axis=0) * 256.0
    assert (low[1], high[1]) == pytest.approx((y0, y1), abs=PIXEL)
    if kind == "panel":                 # a frieze runs on along the wall
        assert (low[0], high[0]) == pytest.approx((x0, x1), abs=PIXEL)


@pytest.mark.slow
def test_every_panel_of_a_built_tomb_shows_its_carving_and_nothing_beside_it():
    """S-494-Req-4: the stretches of one wall between its openings may each start their
    picture somewhere else. A panel on any of them still shows the carving's part and no
    other (in this tomb a panel of ``room_12`` stands on a second stretch)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.geometry import build_mesh
    from generators.textures.factory import carving_shown, matched_layout

    plan = ZonePlan(name="carved", zone_type="dungeon", dungeon_theme="tomb", room_count=16,
                    layout="graph").validate()
    with texture_mode("procedural"):
        spec = plan_to_spec(plan, seed=2)
        assign_texel_densities(spec)
        mb = build_mesh(spec)
        tiles = sorted({r.wall_panel for r in spec.rooms if r.wall_panel})
        parts = {t: carving_shown(t, spec.materials[t].color,
                                  matched_layout(matched_of(t)[0], spec.materials[matched_of(t)[0]].color))
                 for t in tiles}
    assert tiles, "the tomb takes no panel"
    for tile, (x0, y0, x1, y1) in parts.items():
        corners = {i for p in mb.polygons if mb.materials[p.material].name == tile for i in (p.v1, p.v2, p.v3)}
        shown = np.array([(mb.vertices[i].u, mb.vertices[i].v) for i in corners]) * 256.0
        beside = ((shown < np.array([x0, y0]) - PIXEL) | (shown > np.array([x1, y1]) + PIXEL)).any(axis=1)
        assert not beside.any(), f"{tile}: {int(beside.sum())} of {len(shown)} corners lie beside the carving"
