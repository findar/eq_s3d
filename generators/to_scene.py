"""
generators/to_scene.py
----------------------
A build as a neutral ``scene.Scene``: the converter from what ``ZoneBuilder.build`` holds just
before packing. It reads the meshes and placements it is handed and changes none of them (the
stages after it use the same objects), and it keeps their full width; an exporter narrows.

It names no EverQuest module. What the archive needs beyond the scene's own fields goes in
``extras["eq"]``, whose keys the ``scene`` package lists.
"""

from __future__ import annotations

import struct
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

import numpy as np

from scene import (ADDS, CUTOUT, HIDDEN, OPAQUE, SEE_THROUGH, Instance, Light, Marker, Material, Mesh,
                   Model, Scene, Texture, Volume)

#: How the client draws each shader the generators use; any other is solid.
SURFACE_OF = {"Chroma_MaxCB1.fx": CUTOUT, "Alpha_MaxCB1.fx": SEE_THROUGH, "Boundary.fx": HIDDEN,
              "AddAlpha_MPLBasicA.fx": ADDS}
#: The shader properties that name a material's picture and a blend's second one.
FIRST_PICTURE, SECOND_PICTURE = "e_TextureDiffuse0", "e_TextureDiffuse1"
_FLOAT, _STRING = 0, 2                  # a property's type; any other is an integer
_PASSABLE = 0x01                        # a triangle's flag: nothing collides with it
_WHITE = 0xFFFFFFFF


def to_scene(spec, ter, *, textures: Mapping[str, bytes], lights: Iterable[Light] = (),
             flips: Optional[Mapping[str, dict]] = None, trees=None, sites=None, decor=None,
             ladders=None, doors=None) -> Scene:
    """The scene of one build.

    ``ter`` is the zone's mesh and ``textures`` its own pictures (DDS by file name), ``flips``
    the painted loops among them (``builder.painted_flips``) and ``lights`` every light in
    order. The rest are the build's layers, each None or an object with ``models`` and
    ``textures`` by file name: its vegetation, Sites, Decor, ladders and door models. Decor's
    ``loops``, where it has any, are its animated pictures: {name: (the frames' names, ms)}."""
    name = spec.name.lower()
    pictures = dict(textures)
    for flip in (flips or {}).values():
        pictures.update({f: data for f, data in flip["files"].items() if f.endswith(".dds")})
    for layer in (trees, sites, decor, ladders, doors):
        if layer is not None:
            pictures.update(layer.textures)
    drawn = {_stem(f): Texture(_stem(f), _pixels(f, data), extras={"eq": {"file": f.lower()}})
             for f, data in pictures.items()}
    for material, flip in (flips or {}).items():
        first = _stem(spec.materials[material].texture)
        drawn[first].frames = (first, *(_stem(f) for f in flip["files"] if f.endswith(".dds")))
        drawn[first].frame_ms = int(flip["ms"])
    # A Prop's own loops (a flame), as its pack has them: by the first picture's name.
    for first, (frames, ms) in getattr(decor, "loops", {}).items():
        drawn[first].frames, drawn[first].frame_ms = frames, ms

    world_file = f"ter_{name}.ter"
    out = Scene(name=name, world=_model("world", world_file, ter, drawn, world_file.upper()),
                textures=drawn)
    if spec.zone_type == "dungeon":     # roofed over: the archive stores its light
        out.world.extras["eq"]["sky"] = "indoor"

    def layer(kind: str, source, placed: List[Tuple[str, str, Any, dict]], listed: bool = True,
              written=str) -> None:
        """Add a layer's models, and ``placed`` as (name, model file, where, turn and size).
        ``listed``: whether the ZON's model list has them, each as ``written`` spells it."""
        for f in sorted(source.models):
            out.models.append(_model(kind, f, source.models[f], drawn,
                                     written(f) if listed else None))
        for label, f, at, turn in placed:
            out.instances.append(Instance(label, _stem(f), (at.x, at.y, at.z),
                                          **{k: float(v) for k, v in turn.items()}))

    # The families in the order the ZON lists them, each numbered on its own.
    if trees is not None:
        layer("tree", trees, [
            (f"veg_{i:04d}", trees.model_index[t.species], t, {"yaw": t.yaw, "scale": t.scale})
            for i, t in enumerate(trees.placement.instances)])
    if sites is not None:
        layer("structure", sites, [(f"site_{i:04d}", f, st, {"yaw": st.yaw})
                                   for i, (f, st) in enumerate(sites.structures)],
              listed=bool(sites.structures))
    if decor is not None:
        layer("prop", decor, [
            (f"decor_{i:04d}", f, p, {"yaw": p.yaw, "roll": p.roll, "scale": p.scale})
            for i, (f, p) in enumerate(decor.placed)], listed=bool(decor.placed))
    if ladders is not None:
        layer("ladder", ladders, [
            (p.name, p.model_name, p,
             {"yaw": p.yaw, "pitch": p.pitch, "roll": p.roll, "scale": p.scale})
            for p in ladders.placed], listed=bool(ladders.placed), written=str.upper)
    if doors is not None:
        layer("door", doors, [], listed=False)

    out.lights = list(lights)
    out.volumes = [Volume(r.id, r.kind, (r.center_x, r.center_y, r.center_z),
                          (r.extent_x, r.extent_y, r.extent_z)) for r in spec.regions]
    out.markers = _markers(spec, sites)
    return out


def _stem(file: str) -> str:
    """A model's or picture's name in the scene: its file's, less the ending."""
    return file.lower().rpartition(".")[0]


def _model(kind: str, file: str, ter, drawn: Mapping[str, Texture],
           listed: Optional[str]) -> Model:
    if [m.index for m in ter.materials] != list(range(len(ter.materials))):
        raise ValueError(f"{file}: a material's index is not its place in the list")
    materials = [_material(m, drawn) for m in ter.materials]
    mesh, rest = _mesh(file, ter, blended=any(m.second for m in materials))
    eq: Dict[str, Any] = {"file": file.lower(), "listed": listed, "version": int(ter.version)}
    if rest is not None:
        eq["blend_rest"] = rest
    return Model(_stem(file), kind, mesh, materials, {"eq": eq})


def _material(m, drawn: Mapping[str, Texture]) -> Material:
    named = {p.name: _stem(p.value_s) for p in m.properties if p.type == _STRING}

    def picture(prop: str) -> Optional[str]:
        return named[prop] if named.get(prop) in drawn else None

    return Material(
        m.name, picture(FIRST_PICTURE), picture(SECOND_PICTURE), SURFACE_OF.get(m.shader, OPAQUE),
        # The lava itself (liquid_lava, wild_lava). A giant's forge has giant_lava_wall: that is rock.
        glows=m.name.endswith("_lava"),
        extras={"eq": {"shader": m.shader, "properties": [
            [p.name, int(p.type), float(p.value_f) if p.type == _FLOAT
             else p.value_s if p.type == _STRING else int(p.value_i)] for p in m.properties]}})


def _mesh(file: str, ter, blended: bool) -> Tuple[Mesh, Optional[np.ndarray]]:
    """The mesh, and the half of its second UV that ``Mesh.blend`` doesn't hold."""
    def columns(*names: str) -> np.ndarray:
        return np.stack([ter.column(n) for n in names], axis=1)

    flags = ter.column("flags")
    if (flags & ~_PASSABLE).any():
        raise ValueError(f"{file}: a triangle has a flag the scene has no field for")
    mesh = Mesh(positions=columns("x", "y", "z"), normals=columns("nx", "ny", "nz"),
                uv=columns("u", "v"), triangles=columns("v1", "v2", "v3"),
                material=ter.column("material"), solid=flags == 0)
    argb = ter.column("color")
    if (argb != _WHITE).any():
        mesh.colour = np.stack([argb >> s & 0xFF for s in (16, 8, 0, 24)], axis=1).astype(np.uint8)
    uv2 = columns("su", "sv")
    if blended:
        mesh.blend = uv2[:, 0].copy()
        return mesh, uv2[:, 1].copy()
    if uv2.any():
        mesh.uv2 = uv2
    return mesh, None


def _pixels(file: str, dds: bytes) -> np.ndarray:
    """The picture in an uncompressed 32-bit DDS, the only kind a build writes, as RGBA."""
    if len(dds) >= 128 and dds[:4] == b"DDS ":
        height, width = struct.unpack_from("<II", dds, 12)
        layout = struct.unpack_from("<IIIII", dds, 88)
        if (layout == (32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
                and len(dds) == 128 + width * height * 4):
            bgra = np.frombuffer(dds, np.uint8, offset=128).reshape(height, width, 4)
            return bgra[..., [2, 1, 0, 3]]
    raise ValueError(f"{file} is not an uncompressed 32-bit DDS")


def _markers(spec, sites) -> List[Marker]:
    out = [Marker("safe_point", "safe_point", spec.safe_point)]
    for g in spec.gates:
        out.append(Marker(g.id, "gate", (g.lock_x, g.lock_y, g.lock_z),
                          {"tier": g.tier, "corridor": g.corridor_id}))
        out.append(Marker(f"{g.id}_key", "key", (g.key_x, g.key_y, g.key_z),
                          {"gate": g.id, "room": g.key_room_id}))
    for room in spec.rooms:
        for k, p in enumerate(room.pois or ()):
            out.append(Marker(f"{room.id}_poi_{k}", "poi", (p.x, p.y, p.z),
                              {"purpose": p.purpose, "label": p.name, "room": room.id}))
    for n, site in enumerate(sites.placement.sites if sites is not None else ()):
        for k, p in enumerate(site.pois):
            out.append(Marker(f"site{n}_poi_{k}", "poi", (p.x, p.y, p.z),
                              {"purpose": p.purpose, "label": p.name, "site": n}))
    return out
