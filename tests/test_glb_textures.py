"""Textured GLB terrain (placeholder textures spec task 4, Req 6.1-6.3, X7).

The GLB's ``terrain`` node draws each material with the DDS packed in the
``.eqg`` and the TER's own UVs; its triangles are the TER's. Read straight from
the glTF (not through trimesh, which flips V on load) so the UVs compared are
the ones the viewer gets.
"""

import io
import json
import struct
import numpy as np
import pytest
from PIL import Image

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.paths import OutputRoot
from core.pfs import PfsArchive
from core.ter import Material, TerFile
from exporters.gltf import preview
from exporters.gltf.preview import BLEND_ATTRIBUTE, CLEAR, GLOW, NEAREST_SAMPLER, WATER
from generators.builder import ZoneBuilder, _diffuse_of, pixel_art
from generators.textures.dds import blend_textures, dds_alpha, dds_to_rgb
from generators.textures.factory import texture_mode
from generators.textures.procedural import painted_frames
from generators.textures.recipes import frame_count, frame_ms
from generators.to_scene import _material

SPECS = {
    "dungeon": lambda: plan_to_spec(ZonePlan(
        name="glbt", room_count=8, dungeon_theme="temple", dungeon_race="gnoll"), seed=7),
    "city": lambda: plan_to_spec(ZonePlan(name="glbt", zone_type="city"), seed=7),
    "wilderness": lambda: plan_to_spec(ZonePlan(name="glbt", zone_type="wilderness"), seed=7,
                                       edges={"N": "zoneline", "E": "river"}),
}

_COMPONENTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
_DTYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def read_glb(data: bytes):
    (json_len,) = struct.unpack_from("<I", data, 12)
    doc = json.loads(data[20:20 + json_len])
    bin_start = 20 + json_len + 8
    return doc, data[bin_start:]


def accessor(doc, blob, idx):
    acc = doc["accessors"][idx]
    view = doc["bufferViews"][acc["bufferView"]]
    n = _COMPONENTS[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    arr = np.frombuffer(blob, dtype=_DTYPES[acc["componentType"]],
                        count=acc["count"] * n, offset=start)
    return arr.reshape(acc["count"], n) if n > 1 else arr


def image_of(doc, blob, material_idx):
    mat = doc["materials"][material_idx]
    tex = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
    if tex is None:
        return None
    view = doc["bufferViews"][doc["images"][doc["textures"][tex["index"]]["source"]]["bufferView"]]
    png = blob[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
    return np.array(Image.open(io.BytesIO(png)).convert("RGB"))


def terrain_primitives(doc, blob):
    """{material name: (corner positions (F,3,3), corner uvs (F,3,2) or None,
    image or None, has COLOR_0)} for the meshes under the ``terrain`` node."""
    terrain = next(n for n in doc["nodes"] if n.get("name") == "terrain")
    out = {}
    for child in terrain.get("children", []):
        mesh = doc["meshes"][doc["nodes"][child]["mesh"]]
        for prim in mesh["primitives"]:
            pos = accessor(doc, blob, prim["attributes"]["POSITION"])
            idx = accessor(doc, blob, prim["indices"]).reshape(-1, 3)
            uv = (accessor(doc, blob, prim["attributes"]["TEXCOORD_0"])
                  if "TEXCOORD_0" in prim["attributes"] else None)
            image = image_of(doc, blob, prim["material"]) if "material" in prim else None
            out[mesh["name"]] = (pos[idx], None if uv is None else uv[idx], image,
                                 "COLOR_0" in prim["attributes"])
    return out


def _by_position(tris, uvs):
    """{exact corner positions of a triangle: [its corner uvs, ...]}."""
    out = {}
    for t, uv in zip(tris, uvs):
        out.setdefault(tuple(np.asarray(t, dtype=np.float32).ravel().tolist()), []).append(uv)
    return out


@pytest.fixture(scope="module", params=sorted(SPECS))
def built(request, tmp_path_factory):
    spec = SPECS[request.param]()
    result = ZoneBuilder(spec).build(output_dir=tmp_path_factory.mktemp(request.param))
    arc = PfsArchive.from_file(result.eqg_path)
    ter = TerFile.from_bytes(arc.get("ter_glbt.ter"))
    doc, blob = read_glb(result.glb_path.read_bytes())
    return result, arc, ter, doc, blob


def test_x7_each_material_carries_its_packed_texture(built):
    result, arc, ter, doc, blob = built
    prims = terrain_primitives(doc, blob)
    # The preview leaves out what the client never draws (S-326: a zone's invisible shell).
    assert set(prims) == {m.name for m in ter.materials
                          if m.name not in CLEAR and any(p.material == m.index for p in ter.polygons)}
    for mat in ter.materials:
        if mat.name not in prims:
            continue
        _, _, image, has_colour = prims[mat.name]
        # A blend's base colour is its first texture (step 268)
        # (a painted liquid's is the liquid it is drawn as, step 421)
        first = blend_textures(mat)[0] if blend_textures(mat) else _diffuse_of(mat)
        expected = dds_to_rgb(arc.get(first))
        assert image is not None and image.shape == expected.shape
        assert np.abs(image.astype(int) - expected.astype(int)).max() <= 2
        assert not has_colour
    assert not result.warnings


def _png(doc, blob, texture_idx):
    view = doc["bufferViews"][doc["images"][doc["textures"][texture_idx]["source"]]["bufferView"]]
    png = blob[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
    return np.array(Image.open(io.BytesIO(png)).convert("RGB"))


def test_blend_holds_both_textures_and_the_weight(built):
    """Step 268: a blend material's primitive carries its first texture as base colour,
    its second as ``extras.blend.texture``, and the TER's weight (``su``) per vertex as
    ``_blend``; nothing else carries either."""
    result, arc, ter, doc, blob = built
    blends = [m for m in ter.materials if blend_textures(m) is not None]
    if result.spec.zone_type != "wilderness":
        assert not blends
        assert all("extras" not in m or "blend" not in m["extras"] for m in doc["materials"])
        return
    assert blends
    by_name = {m["name"]: m for m in doc["materials"]}
    terrain = next(n for n in doc["nodes"] if n.get("name") == "terrain")
    prims = {doc["meshes"][doc["nodes"][c]["mesh"]]["name"]: doc["meshes"][doc["nodes"][c]["mesh"]]
             ["primitives"][0] for c in terrain["children"]}
    for name, prim in prims.items():
        if name not in {m.name for m in blends}:
            assert BLEND_ATTRIBUTE not in prim["attributes"], name
    for mat in blends:
        first, second = blend_textures(mat)
        gm = by_name[mat.name]
        assert "emissiveTexture" not in gm
        base = _png(doc, blob, gm["pbrMetallicRoughness"]["baseColorTexture"]["index"])
        other = _png(doc, blob, gm["extras"]["blend"]["texture"])
        assert np.abs(base.astype(int) - dds_to_rgb(arc.get(first)).astype(int)).max() <= 2
        assert np.abs(other.astype(int) - dds_to_rgb(arc.get(second)).astype(int)).max() <= 2
        prim = prims[mat.name]
        w = accessor(doc, blob, prim["attributes"][BLEND_ATTRIBUTE]).ravel()
        pos = accessor(doc, blob, prim["attributes"]["POSITION"])
        assert set(w.tolist()) == {0.0, 1.0}
        # Each GLB vertex's weight is the TER's at that point on this material
        polys = [p for p in ter.polygons if p.material == mat.index]
        ter_w = {}
        for p in polys:
            for k in (p.v1, p.v2, p.v3):
                v = ter.vertices[k]
                ter_w.setdefault((np.float32(v.x), np.float32(v.y), np.float32(v.z)), set()).add(v.su)
        for xyz, wt in zip(map(tuple, pos), w.tolist()):
            assert wt in ter_w[xyz]


def test_x7_triangles_and_uvs_equal_the_ter(built):
    _, _, ter, doc, blob = built
    prims = terrain_primitives(doc, blob)
    hidden = {m.index for m in ter.materials if m.name in CLEAR}
    assert sum(len(p[0]) for p in prims.values()) == sum(p.material not in hidden for p in ter.polygons)
    for mat in ter.materials:
        polys = [p for p in ter.polygons if p.material == mat.index]
        if not polys or mat.name in CLEAR:
            continue
        want_pos = np.array([[[ter.vertices[i].x, ter.vertices[i].y, ter.vertices[i].z]
                              for i in (p.v1, p.v2, p.v3)] for p in polys])
        want_uv = np.array([[[ter.vertices[i].u, ter.vertices[i].v]
                             for i in (p.v1, p.v2, p.v3)] for p in polys])
        pos, uv, _, _ = prims[mat.name]
        got = _by_position(pos, uv)
        want = _by_position(want_pos, want_uv)
        assert set(got) == set(want), mat.name
        for key, uvs in want.items():
            assert len(got[key]) == len(uvs)
            for w, g in zip(sorted(uvs, key=lambda a: a.ravel().tolist()),
                            sorted(got[key], key=lambda a: a.ravel().tolist())):
                assert np.allclose(w, g, atol=1e-5), (mat.name, w, g)


def test_library_textures_take_the_nearest_sampler(built):
    """S-224: a ``library`` texture is magnified nearest (mipmaps kept) so its
    pixel art stays sharp, and so is lava painted in the pack's style (S-419); every
    other texture keeps the glTF default sampler."""
    result, arc, ter, doc, blob = built
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    library = {e["material"] for e in side["textures"]
               if pixel_art(e["material"], e["texture_mode"], e["texture"])}
    # Step 268: a blend samples as the material whose texture is its first
    library |= {m.name for m in ter.materials
                if blend_textures(m) and blend_textures(m)[0] in {f"{n}.dds" for n in library}}
    nearest = set()
    for mat in doc["materials"]:
        ref = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if ref is None:
            continue
        sampler = doc["textures"][ref["index"]].get("sampler")
        if mat["name"] in library:
            assert doc["samplers"][sampler] == NEAREST_SAMPLER
            nearest.add(mat["name"])
        else:
            assert sampler is None, mat["name"]
    assert nearest == library & {m["name"] for m in doc["materials"]}
    if any(m.name.startswith("wild_") for m in ter.materials):
        assert any(n.startswith("wild_") for n in nearest)


def test_water_is_see_through_and_glossy(built):
    """Step 51: the water surface's material is blended, glossy and two-sided in the
    GLB (its image stays the packed DDS, checked above); every other material is opaque."""
    _, arc, ter, doc, _ = built
    by_name = {m["name"]: m for m in doc["materials"]}
    water = [n for n in by_name if n in WATER]
    if not any(m.name in WATER for m in ter.materials):
        assert not water
    ters = {m.name: m for m in ter.materials}
    for name, mat in by_name.items():
        if name in WATER:
            assert mat["alphaMode"] == "BLEND" and mat["doubleSided"]
            # A see-through painted liquid (step 421) carries its own alpha, the
            # client's; any other water is faded by the factor.
            own = dds_alpha(arc.get(_diffuse_of(ters[name]))) is not None
            assert mat["pbrMetallicRoughness"]["baseColorFactor"][3] == 1.0 if own \
                else mat["pbrMetallicRoughness"]["baseColorFactor"][3] < 1.0
            assert mat["pbrMetallicRoughness"]["roughnessFactor"] <= 0.5
        else:
            assert mat.get("alphaMode", "OPAQUE") == "OPAQUE", name


def test_only_lava_glows(built):
    """Step 251: no material of a lava-less zone is emissive."""
    result, _, _, doc, _ = built
    assert not [m.name for m in result.scene.world.materials if m.glows]
    for mat in doc["materials"]:
        assert "_lava" not in mat["name"]
        assert "emissiveTexture" not in mat and "emissiveFactor" not in mat, mat["name"]


def test_lava_glows_and_the_eqg_is_unchanged(tmp_path):
    """S-251-Req-1: a lava forge's ``liquid_lava`` takes its own texture as its emissive
    map at full strength in the GLB, so the preview draws it lit in a dark room; every
    other material stays unlit, and the ``.eqg`` is the same as a build without the GLB
    (less the archive's 4-byte write-time footer). In ``procedural`` mode, so the lava is ours:
    by default the accepted pack's is drawn (step 503 task 2)."""
    plan = ZonePlan(name="glbt", zone_type="dungeon", dungeon_theme="lava_forge",
                    room_count=10, layout="graph").validate()
    spec = plan_to_spec(plan, seed=1)
    with texture_mode("procedural"):
        with_glb = ZoneBuilder(spec).build(output_dir=tmp_path / "glb")
        without = ZoneBuilder(spec).build(output_dir=tmp_path / "plain", write_glb=False)
    assert with_glb.eqg_path.read_bytes()[:-4] == without.eqg_path.read_bytes()[:-4]
    doc, blob = read_glb(with_glb.glb_path.read_bytes())
    glows = {m.name for m in with_glb.scene.world.materials if m.glows}
    lava = [m for m in doc["materials"] if m["name"] in glows]
    assert [m["name"] for m in lava] == ["liquid_lava"]
    for mat in doc["materials"]:
        if mat in lava:
            assert mat["emissiveTexture"] == mat["pbrMetallicRoughness"]["baseColorTexture"]
            texture = doc["textures"][mat["emissiveTexture"]["index"]]
            assert doc["samplers"][texture["sampler"]] == NEAREST_SAMPLER    # S-419
            # S-419: its frame-flip loop, the first frame its own texture, every frame
            # on the same sampler and the picture the .eqg packs.
            loop = mat["extras"]["frames"]
            assert loop["ms"] == frame_ms("liquid_lava") and len(loop["textures"]) == frame_count("liquid_lava")
            assert loop["textures"][0] == mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            frames = painted_frames("liquid_lava", spec.materials["liquid_lava"].color)
            for index, rgb in zip(loop["textures"], frames):
                assert doc["textures"][index]["sampler"] == texture["sampler"]
                image = doc["images"][doc["textures"][index]["source"]]
                view = doc["bufferViews"][image["bufferView"]]
                png = blob[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
                assert np.array_equal(np.array(Image.open(io.BytesIO(png)).convert("RGB")), rgb)
            assert mat["emissiveFactor"] == GLOW
        else:
            assert "emissiveTexture" not in mat and "emissiveFactor" not in mat, mat["name"]


@pytest.mark.parametrize("name, glows", [
    ("liquid_lava", True), ("wild_lava", True),
    ("lava_wall", False), ("giant_lava_wall", False), ("hidden_lava_wall", False),
    ("doorway_lava_wall", False)])
def test_only_the_lava_itself_glows(name, glows):
    """A giant's forge and a hidden door name their rock ``<word>_lava_wall``: it was drawn lit."""
    assert _material(Material(0, name), {}).glows is glows


def test_vegetation_node_keeps_base_colours(built):
    result, _, _, doc, blob = built
    veg = [n for n in doc["nodes"] if n.get("name") == "vegetation"]
    if result.spec.zone_type != "wilderness":
        assert not veg
        return
    prim = doc["meshes"][veg[0]["mesh"]]["primitives"][0]
    assert "COLOR_0" in prim["attributes"] and "TEXCOORD_0" not in prim["attributes"]


def test_a_material_without_a_picture_falls_back_to_its_base_colour(tmp_path):
    """A scene can't hold a picture that doesn't decode, so what is left to fall back from is a
    material that has none."""
    spec = SPECS["city"]()
    scene = ZoneBuilder(spec).build(output_dir=tmp_path / "src", write_glb=False).scene
    broken = scene.world.materials[0]
    broken.texture = None

    out, = preview.export(scene, spec, OutputRoot(tmp_path / "out"),
                          base_colours={broken.name: (10, 20, 30)})
    assert preview.without_picture(scene) == [broken.name]
    doc, blob = read_glb(out.read_bytes())
    prims = terrain_primitives(doc, blob)
    _, _, image, has_colour = prims[broken.name]
    assert image is None and has_colour
    prim, = next(m for m in doc["meshes"] if m["name"] == broken.name)["primitives"]
    assert (accessor(doc, blob, prim["attributes"]["COLOR_0"]) == (10, 20, 30, 255)).all()
    assert all(p[2] is not None for n, p in prims.items() if n != broken.name)


@pytest.mark.parametrize("bad", [b"", b"PNG", b"DDS " + b"\0" * 124])
def test_dds_to_rgb_rejects_what_it_cannot_read(bad):
    with pytest.raises(ValueError):
        dds_to_rgb(bad)


def test_a_decoration_with_no_picture_or_from_everquest_stays_a_flat_colour():
    """S-509-Req-1: only a Prop with a picture of its own wears one. One without, and one copied
    from EverQuest, whose art no file of ours hands on, are the flat colours they were."""
    from scene import CUTOUT, OPAQUE, Instance, Material as Surface, Mesh, Model, Scene, Texture

    def model(name, texture, surface=OPAQUE):
        mesh = Mesh(positions=[[0, 0, 0], [1, 0, 0], [0, 1, 0]], normals=[[0, 0, 1]] * 3,
                    uv=[[0, 0], [1, 0], [0, 1]], triangles=[[0, 1, 2]], material=[0],
                    solid=[True])
        return Model(name, "prop", mesh, [Surface(f"{name}_m", texture, surface=surface)])

    world = Model("ter", "world", model("w", "wall").mesh, [Surface("wall", "wall")])
    red = np.tile(np.array([200, 0, 0, 255], np.uint8), (4, 4, 1))
    red[0, 0, 3] = 0
    models = [model("prop_own", "own", CUTOUT), model("prop_bare", None),
              model("stock_chest", "theirs")]
    made = Scene("z", world, models,
                 [Instance(f"decor_{n}", m.name, (n * 5.0, 0, 0)) for n, m in enumerate(models)],
                 textures={name: Texture(name, red) for name in ("wall", "own", "theirs")})
    doc, blob = read_glb(preview.glb(made, {}, set(), WATER, CLEAR))
    node = next(n for n in doc["nodes"] if n.get("name") == "decor")
    flat, dressed = doc["meshes"][node["mesh"]]["primitives"]
    assert "COLOR_0" in flat["attributes"] and "material" not in flat
    assert doc["accessors"][flat["attributes"]["POSITION"]]["count"] == 6      # the two others
    assert doc["accessors"][dressed["attributes"]["POSITION"]]["count"] == 3
    assert [i.get("name") for i in doc["images"] if i.get("name")] == ["own"]
    # Its own picture, cut out where it is clear.
    material = doc["materials"][dressed["material"]]
    assert material["alphaMode"] == "MASK"
    picture = doc["images"][doc["textures"][
        material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]
    view = doc["bufferViews"][picture["bufferView"]]
    png = blob[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
    assert np.array_equal(np.array(Image.open(io.BytesIO(png))), red)
