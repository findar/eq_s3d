"""
exporters/eq
------------
A scene as an EverQuest ``.eqg``: :func:`entries` gives its files, :func:`archive` packs them and
:func:`export` writes the archive. They are written from the scene alone. ``extras["eq"]`` (listed in the ``scene`` package) says how
a build spelled and ordered things; a scene without it gets plain defaults. A dungeon's
archive also holds its light, a ``.lit`` for its terrain and each placed object (``light.py``).

Positions, normals and UVs are 64-bit in a scene and 32-bit here, rounded to nearest.
"""

from __future__ import annotations

import struct
from pathlib import Path
from typing import Any, Dict, List, Mapping, Tuple

import numpy as np

from core.pfs import PfsArchive
from core.ter import (FLAG_PASSABLE, MAGIC_MODEL, MAGIC_TERRAIN, POLYGON, PROP_DIFFUSE,
                      PROP_DIFFUSE1, PROP_FALLBACK, PROP_TYPE_FLOAT, PROP_TYPE_STRING,
                      SHADER_ADD, SHADER_ALPHA, SHADER_BLEND, SHADER_BOUNDARY, SHADER_CHROMA, SHADER_OPAQUE,
                      VERTEX_V2, VERTEX_V3, MaterialProperty, TerFile)
from core.ter import Material as TerMaterial
from core.zon import (REGION_GENERIC, REGION_ICE, REGION_LAVA, REGION_PVP, REGION_WATER,
                      REGION_ZONELINE, ZonFile, ZonLight, ZonObject, ZonRegion)
from exporters.eq.light import lit_files, srgb
from generators.textures.dds import rgba_to_dds
from scene import (ADDS, CUTOUT, HIDDEN, OPAQUE, SEE_THROUGH, Light, Material, Mesh, Model, Scene,
                   Texture)

_SHADER_OF = {OPAQUE: SHADER_OPAQUE, CUTOUT: SHADER_CHROMA, SEE_THROUGH: SHADER_ALPHA,
              HIDDEN: SHADER_BOUNDARY, ADDS: SHADER_ADD}
#: The client knows a region's kind by its name's first letters.
_PREFIX_OF = {"water": REGION_WATER, "lava": REGION_LAVA, "pvp": REGION_PVP,
              "zoneline": REGION_ZONELINE, "ice": REGION_ICE}
#: Where a TER's vertex and triangle counts are, after its magic, version, string table size
#: and material count.
_COUNTS_AT = 16


def export(scene: Scene, spec, out) -> List[Path]:
    """Write the scene's ``<name>.eqg`` (the exporters' one interface: ``exporters``). It needs
    nothing of ``spec``."""
    return [out.write_bytes(f"{scene.name}.eqg", archive(scene).to_bytes())]


def entries(scene: Scene) -> Dict[str, bytes]:
    """Every file of the scene's archive, by name."""
    out = {f"{scene.name}.zon": _zon(scene).to_bytes()}
    for texture in scene.textures.values():
        file = _texture_file(texture)
        out[file] = rgba_to_dds(texture.pixels[..., :3], texture.pixels[..., 3])
        if texture.frames:              # the list the client reads beside an animated texture
            loop = [_texture_file(scene.textures[name]) for name in texture.frames]
            out[file.rpartition(".")[0] + ".txt"] = ("\r\n".join(
                [str(len(loop)), str(texture.frame_ms), *loop]) + "\r\n").encode("ascii")
    out[_model_file(scene.world)] = _ter(scene.world, scene, MAGIC_TERRAIN)
    for model in scene.models:
        out[_model_file(model)] = _ter(model, scene, MAGIC_MODEL)
    if _stores_light(scene):
        out.update(lit_files(scene, _model_file(scene.world)))
    return out


def model_ter(model: Model, textures: Mapping[str, Texture]) -> Tuple[TerFile, Dict[str, bytes]]:
    """``model`` as the ``.mod`` the archive holds, read back as a ``TerFile`` named by its file,
    and the files of the textures it wears, a loop's later pictures among them (``textures``: by
    name, at least those), by name."""
    worn = {m.texture: textures[m.texture] for m in model.materials if m.texture}
    worn.update({m.second: textures[m.second] for m in model.materials if m.second})
    worn.update({name: textures[name] for t in list(worn.values()) for name in t.frames})
    none = np.zeros((0, 3))
    world = Model("world", "world", Mesh(none, none, none[:, :2], np.zeros((0, 3), np.int32),
                                         np.zeros(0, np.int32), np.zeros(0, bool)))
    files = entries(Scene("model", world, [model], textures=worn))
    name = _model_file(model)
    return (TerFile.from_bytes(files[name], name=name),
            {file: files[file] for file in map(_texture_file, worn.values())})


def archive(scene: Scene) -> PfsArchive:
    """The scene's ``.eqg``, not yet written."""
    arc = PfsArchive()
    for name, data in entries(scene).items():
        arc.add(name, data)
    return arc


def _eq(thing: Any) -> dict:
    return thing.extras.get("eq", {})


def _stores_light(scene: Scene) -> bool:
    """Whether the archive holds the light of the scene's walls: no sky reaches them."""
    return _eq(scene.world).get("sky") == "indoor"


def _texture_file(texture: Texture) -> str:
    return _eq(texture).get("file", f"{texture.name}.dds")


def _model_file(model: Model) -> str:
    return _eq(model).get("file", model.name + (".ter" if model.kind == "world" else ".mod"))


def _ter(model: Model, scene: Scene, magic: bytes) -> bytes:
    """A mesh and its materials as a TER: ``TerFile`` writes the head (its string table is the
    fiddly part) and the arrays go after it whole, where it would pack a vertex at a time."""
    mesh = model.mesh
    eq = _eq(model)
    wide = any(a is not None for a in (mesh.blend, mesh.uv2, mesh.colour))
    version = eq.get("version", 3 if wide else 2)
    head = bytearray(TerFile(
        name=model.name, magic=magic, version=version,
        materials=[_material(k, m, scene) for k, m in enumerate(model.materials)]).to_bytes())
    struct.pack_into("<II", head, _COUNTS_AT, len(mesh.positions), len(mesh.triangles))

    vertices = np.zeros(len(mesh.positions), dtype=VERTEX_V2 if version < 3 else VERTEX_V3)
    _fill(vertices, ("x", "y", "z"), mesh.positions)
    _fill(vertices, ("nx", "ny", "nz"), mesh.normals)
    _fill(vertices, ("u", "v"), mesh.uv)
    if version >= 3:
        vertices["color"] = 0xFFFFFFFF
        if mesh.colour is not None:
            r, g, b, a = mesh.colour.astype(np.uint32).T
            vertices["color"] = a << 24 | r << 16 | g << 8 | b
        _second_uv(vertices, model.name, mesh, eq)

    polygons = np.empty(len(mesh.triangles), dtype=POLYGON)
    _fill(polygons, ("v1", "v2", "v3"), mesh.triangles)
    polygons["material"] = mesh.material
    polygons["flags"] = np.where(mesh.solid, 0, FLAG_PASSABLE)
    return bytes(head) + vertices.tobytes() + polygons.tobytes()


def _fill(records: np.ndarray, names: tuple, columns: np.ndarray) -> None:
    for k, name in enumerate(names):
        records[name] = columns[:, k]


def _second_uv(vertices: np.ndarray, name: str, mesh: Mesh, eq: dict) -> None:
    """A TER has one second UV, which on a blend is its weight."""
    if mesh.blend is not None:
        if mesh.uv2 is not None:
            raise ValueError(f"{name}: a TER can't hold both a blend and a second UV set")
        vertices["su"] = mesh.blend
        vertices["sv"] = eq.get("blend_rest", 1.0 - mesh.blend)
    elif mesh.uv2 is not None:
        _fill(vertices, ("su", "sv"), mesh.uv2)


def _material(index: int, material: Material, scene: Scene) -> TerMaterial:
    eq = _eq(material)
    shader = SHADER_BLEND if material.second else _SHADER_OF[material.surface]
    rows = eq.get("properties")
    if rows is None:
        pictures = [(PROP_DIFFUSE, material.texture)]
        if material.second:
            pictures += [(PROP_DIFFUSE1, material.second), (PROP_FALLBACK, material.texture)]
        rows = [[prop, PROP_TYPE_STRING, _texture_file(scene.textures[name])]
                for prop, name in pictures if name]
    return TerMaterial(index, material.name, eq.get("shader", shader), _properties(rows))


def _properties(rows: List[list]) -> List[MaterialProperty]:
    out = []
    for name, kind, value in rows:
        field = {PROP_TYPE_FLOAT: "value_f", PROP_TYPE_STRING: "value_s"}.get(kind, "value_i")
        out.append(MaterialProperty(name, kind, **{field: value}))
    return out


def _zon(scene: Scene) -> ZonFile:
    zon = ZonFile()
    place: Dict[str, int] = {}
    for model in [scene.world, *scene.models]:
        listed = _eq(model).get("listed", _model_file(model))
        if listed is not None:
            place[model.name] = len(zon.models)
            zon.models.append(listed)
    for i in scene.instances:
        x, y, z = i.position
        zon.objects.append(ZonObject(i.name, place[i.model], x, y, z, yaw=i.yaw, pitch=i.pitch,
                                     roll=i.roll, scale=i.scale))
    for v in scene.volumes:
        zon.regions.append(ZonRegion(
            f"{_PREFIX_OF.get(v.kind, REGION_GENERIC)}_{v.name}", *v.centre,
            extend_x=v.half_size[0], extend_y=v.half_size[1], extend_z=v.half_size[2]))
    stored = _stores_light(scene)
    zon.lights.extend(_zon_light(light, stored) for light in scene.lights)
    return zon


def _zon_light(light: Light, stored: bool) -> ZonLight:
    """A lamp as the client reads it (the design, "How the client lights a zone":
    ``docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md``). Its place is a
    quarter turn from the mesh's, its colour is coded as a picture is, and the third letter of
    its name says whether it lights the walls: ``LIB_`` does, ``LIT_``, for a zone whose walls
    have their light ``stored``, only what moves."""
    x, y, z = light.position
    r, g, b = srgb(np.asarray(light.colour)).tolist()
    return ZonLight(("LIT_" if stored else "LIB_") + light.name, -y, x, z, r, g, b, light.radius)
