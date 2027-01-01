"""
exporters/gltf/preview.py
-------------------------
The browser preview: a scene as the ``<name>.glb`` the page loads. It is a picture of the zone for
our own viewer, not a model to take elsewhere (that is this package's :func:`~exporters.gltf.glb`):
EverQuest units with Z up, no lights and no collision, which the page reads from the sidecar.

**The tree.** ``terrain`` holds the zone, a mesh for each material, textured. Every other family
(:data:`NODE_OF`) is one mesh of all its placements in flat colours: a big zone's trees as separate
nodes, or with their pictures, would load too slowly. Decorations (the ``decor`` node) wear their
own pictures: one part of that mesh for each picture and way of drawing it, of every placement
that wears it, so each picture is in the file once. A decoration with no picture, and one copied
from EverQuest (``scene.types.stock_name``), whose art no file of ours hands on, is a flat colour
in a part of its own.

**What the viewer reads beyond glTF's own fields** (``web/src/scene.ts``), textures by index:

==========================  ===================================================================
Where                       What
==========================  ===================================================================
``_blend`` on a vertex      how much of a blend's own texture shows there, 1 all of it
``extras.blend.texture``    the texture it is mixed with
``extras.frames``           an animated material's loop: ``textures``, the first its own, and
                            ``ms``, each one's time
``extras.adds``             true: the material's light is added to what is behind it (a flame).
                            glTF has no such blend, so it is also blended and glowing, which is
                            what a viewer that reads no extras draws
==========================  ===================================================================

How things look here is the preview's own choice, not the zone's: the keywords of :func:`export`
and the constants below. Nothing here reaches another export.
"""

from __future__ import annotations

import io
import json
import struct
from pathlib import Path
from typing import AbstractSet, Any, Dict, List, Mapping, NamedTuple, Optional, Tuple

import numpy as np
from PIL import Image

from scene import ADDS, CUTOUT, HIDDEN, SEE_THROUGH, Instance, Material, Mesh, Model, Scene
from scene.types import stock_name

from . import _turn
from .glb import Glb

Colour = Tuple[int, int, int]

#: Each family's node, in the order written.
NODE_OF = {"tree": "vegetation", "structure": "sites", "prop": "decor", "ladder": "ladders"}

#: Water, drawn see-through (step 51): flooded rooms', the wilderness's and its falls' (step 421).
#: The page gives it a moving texture (``web/src/water.ts``); any other viewer shows it as water.
WATER = frozenset({"liquid_water", "liquid_waterfall"})
#: Of 255, for water whose picture has no alpha of its own: the floor shows through.
WATER_ALPHA = 180
WATER_ROUGHNESS = 0.2           # glossy: the sun's highlight reads as a sheen

#: Collided with and drawn clear in the client, so left out here: a railed well's panel (step
#: 322), a zone's invisible shell (S-326) and a ladder's slab (step 308).
CLEAR = frozenset({"rail_clear", "zone_shell", "ladder_slab"})

#: Pixel art's sampler (step 224): sharp up close, mipmaps so far ground doesn't shimmer.
NEAREST_SAMPLER = {"magFilter": 9728, "minFilter": 9987,   # NEAREST, LINEAR_MIPMAP_LINEAR
                   "wrapS": 10497, "wrapT": 10497}         # REPEAT

#: A glowing material's own texture lights it at full strength (step 251), so lava shows in a
#: dark room.
GLOW = [1.0, 1.0, 1.0]

#: The vertex weight of a blend. glTF wants a custom attribute's name to start with ``_``.
BLEND_ATTRIBUTE = "_blend"

#: A decoration's picture is drawn smoothed and repeating.
SMOOTH_SAMPLER = {"magFilter": 9729, "minFilter": 9987,   # LINEAR, LINEAR_MIPMAP_LINEAR
                  "wrapS": 10497, "wrapT": 10497}
#: The family whose models wear their pictures.
DRESSED = "prop"

#: A surface with neither a picture nor a base colour, and a vertex no drawn triangle uses.
GREY: Colour = (200, 200, 200)


def export(scene: Scene, spec, out, *, base_colours: Optional[Mapping[str, Colour]] = None,
           pixel_art: AbstractSet[str] = frozenset(), water: AbstractSet[str] = WATER,
           hidden: AbstractSet[str] = CLEAR) -> List[Path]:
    """Write the scene's ``<name>.glb`` (the exporters' one interface: ``exporters``). It needs
    nothing of ``spec``. Nothing is written, and the list is empty, for a zone with no mesh or
    where ``trimesh`` isn't installed.

    ``base_colours`` is the flat colour of a material, by name; one without takes its picture's
    mean. ``pixel_art``, ``water`` and ``hidden`` name the materials drawn with sharp texels,
    see-through, and not at all."""
    try:
        import trimesh  # noqa: F401
    except ImportError:
        return []
    if not len(scene.world.mesh.positions) or not len(scene.world.mesh.triangles):
        return []
    return [out.write_bytes(f"{scene.name}.glb",
                            glb(scene, base_colours or {}, pixel_art, water, hidden))]


def without_picture(scene: Scene, hidden: AbstractSet[str] = CLEAR) -> List[str]:
    """The zone's drawn materials that have no picture to show, by name."""
    return [name for _k, name, material in _drawn(scene.world, hidden)
            if material is None or material.texture is None]


def glb(scene: Scene, base_colours: Mapping[str, Colour], pixel_art: AbstractSet[str],
        water: AbstractSet[str], hidden: AbstractSet[str]) -> bytes:
    """The preview's bytes."""
    import trimesh

    tree = trimesh.Scene()
    tree.graph.update(frame_from=tree.graph.base_frame, frame_to="terrain")
    for k, name, material in _drawn(scene.world, hidden):
        part = _part(scene, k, name, material, base_colours, water)
        tree.add_geometry(part, node_name=f"terrain_{name}", geom_name=name,
                          parent_node_name="terrain")
    for kind, node in NODE_OF.items():
        merged = _merged(scene, kind, base_colours, hidden)
        if merged is not None:
            tree.add_geometry(merged, node_name=node, geom_name=node)
    return _finished(tree.export(file_type="glb"), scene, pixel_art, _dressed(scene, hidden))


# ---------------------------------------------------------------------------
# The zone, textured
# ---------------------------------------------------------------------------

def _drawn(world: Model, hidden: AbstractSet[str]) -> List[Tuple[int, str, Optional[Material]]]:
    """Each material a triangle has and the preview shows: (its number, name, itself). A number
    the zone has no material for (-1) is shown too, as a fault to see."""
    out: List[Tuple[int, str, Optional[Material]]] = []
    for k in np.unique(world.mesh.material).tolist():
        material = world.materials[k] if 0 <= k < len(world.materials) else None
        if material is None:
            out.append((k, f"material_{k}", None))
        elif not _unseen(material, hidden):
            out.append((k, material.name, material))
    return out


def _unseen(material: Material, hidden: AbstractSet[str]) -> bool:
    return material.surface == HIDDEN or material.name in hidden


def _part(scene: Scene, k: int, name: str, material: Optional[Material],
          base_colours: Mapping[str, Colour], water: AbstractSet[str]):
    """One material's triangles as a trimesh, with its picture or else its flat colour."""
    import trimesh

    mesh = scene.world.mesh
    used, inverse = np.unique(mesh.triangles[mesh.material == k].ravel(), return_inverse=True)
    part = trimesh.Trimesh(vertices=mesh.positions[used].astype(np.float32),
                           faces=inverse.reshape(-1, 3),
                           vertex_normals=mesh.normals[used].astype(np.float32), process=False)
    if material is None or material.texture is None:
        part.visual.vertex_colors = np.tile(
            np.array([*base_colours.get(name, GREY), 255], np.uint8), (len(used), 1))
        return part
    look: Dict[str, Any] = {"metallicFactor": 0.0, "roughnessFactor": 1.0}
    pixels = scene.textures[material.texture].pixels
    if material.second is not None and mesh.blend is not None:
        # trimesh has no place for a second picture: it rides as the emissive one, and
        # ``_finished`` moves it.
        look["emissiveTexture"] = _image(scene.textures[material.second].pixels, False)
        look["baseColorTexture"] = _image(pixels, False)
        part.vertex_attributes[BLEND_ATTRIBUTE] = mesh.blend[used].astype(np.float32)
    elif name in water:
        own = _has_alpha(pixels)        # a painted liquid's (step 421), which the client uses too
        look.update(baseColorTexture=_image(pixels, own),
                    baseColorFactor=[255, 255, 255, 255 if own else WATER_ALPHA],
                    alphaMode="BLEND", doubleSided=True, roughnessFactor=WATER_ROUGHNESS)
    else:
        look["baseColorTexture"] = _image(pixels, False)
    # trimesh counts v up from the picture's bottom row and writes 1 - v.
    uv = np.column_stack([mesh.uv[used, 0], 1.0 - mesh.uv[used, 1]])
    part.visual = trimesh.visual.TextureVisuals(
        uv=uv, material=trimesh.visual.material.PBRMaterial(name=name, **look))
    return part


def _has_alpha(pixels: np.ndarray) -> bool:
    return bool(pixels[..., 3].min() < 255)


def _image(pixels: np.ndarray, alpha: bool) -> Image.Image:
    return Image.fromarray(np.ascontiguousarray(pixels[..., :4 if alpha else 3]))


# ---------------------------------------------------------------------------
# Everything that stands in it, in flat colours
# ---------------------------------------------------------------------------

def _merged(scene: Scene, kind: str, base_colours: Mapping[str, Colour],
            hidden: AbstractSet[str]):
    """Every placement of one family's models as a single trimesh in flat colours, in the scene's
    order, or None with none. Of decorations, only the triangles with no picture to wear
    (:func:`_dressed` draws the rest) and the vertices they use."""
    import trimesh

    models = {m.name: m for m in scene.models if m.kind == kind}
    parts = {}
    for name, m in models.items():
        faces = m.mesh.triangles[_seen(m, hidden) & ~_pictured(m)]
        used: Any = slice(None)
        if kind == DRESSED:
            if not len(faces):
                continue
            used, faces = np.unique(faces, return_inverse=True)
            faces = faces.reshape(-1, 3)
        parts[name] = (m.mesh.positions[used], m.mesh.normals[used], faces,
                       _flat_colours(scene, m, base_colours, hidden)[used])
    placed = [i for i in scene.instances if i.model in parts]
    if not placed:
        return None
    counts = np.array([[len(parts[i.model][0]), len(parts[i.model][2])] for i in placed])
    starts = np.cumsum(counts, axis=0) - counts
    total = counts.sum(axis=0)
    points, normals = np.empty((total[0], 3)), np.empty((total[0], 3))
    colours = np.empty((total[0], 4), dtype=np.uint8)
    triangles = np.empty((total[1], 3), dtype=np.int64)
    # A model's placements together: one at a time, a dense forest's take 0.15 s longer (step 96).
    for name, mine in _by_model(placed).items():
        position, normal, faces, colour = parts[name]
        here = [placed[n] for n in mine]
        at = (starts[mine, 0][:, None] + np.arange(len(position))).ravel()
        points[at], normals[at] = _placed(here, position, normal)
        colours[at] = np.tile(colour, (len(mine), 1))
        rows = (starts[mine, 1][:, None] + np.arange(len(faces))).ravel()
        triangles[rows] = (faces[None] + starts[mine, 0][:, None, None]).reshape(-1, 3)

    out = trimesh.Trimesh(vertices=points.astype(np.float32), faces=triangles.astype(np.int32),
                          process=False)
    # Written once and dropped, so its caches never go stale. Unlocked, trimesh checks them by
    # hashing every array: 0.1 s for a huge dense zone's trees (step 113).
    out._cache._lock += 1
    out.visual._cache._lock += 1
    out.vertex_normals = normals.astype(np.float32)
    out.visual.vertex_colors = colours
    return out


def _by_model(placed: List[Instance]) -> Dict[str, List[int]]:
    """Which of ``placed`` are each model's, by number."""
    out: Dict[str, List[int]] = {}
    for n, i in enumerate(placed):
        out.setdefault(i.model, []).append(n)
    return out


def _placed(placements: List[Instance], positions: np.ndarray,
            normals: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """One model's points and normals where each of ``placements`` stands, one after another."""
    turns = np.array([_turn(i) for i in placements]).transpose(0, 2, 1)
    sizes = np.array([i.scale for i in placements])[:, None, None]
    moves = np.array([i.position for i in placements])[:, None, :]
    return ((np.matmul(positions[None], turns) * sizes + moves).reshape(-1, 3),
            np.matmul(normals[None], turns).reshape(-1, 3))


# ---------------------------------------------------------------------------
# Decorations, in their pictures
# ---------------------------------------------------------------------------

class _Worn(NamedTuple):
    """Every triangle of every placed decoration that wears one picture one way."""

    material: Material                  # the first of them, whose name the part takes
    positions: np.ndarray
    normals: np.ndarray
    uv: np.ndarray
    triangles: np.ndarray


def _pictured(model: Model) -> np.ndarray:
    """Which of a model's triangles are drawn with their picture: a decoration's whose material
    has one. None of a model copied from EverQuest."""
    if model.kind != DRESSED or stock_name(model.name):
        return np.zeros(len(model.mesh.triangles), dtype=bool)
    worn = [k for k, m in enumerate(model.materials) if m.texture is not None]
    return np.isin(model.mesh.material, worn)


def _dressed(scene: Scene, hidden: AbstractSet[str]) -> List[_Worn]:
    """The decorations' pictured triangles, placed, together where they are drawn alike: by
    picture, surface and glow, in the order the scene's models first need each."""
    placed = scene.instances
    mine = _by_model(placed)
    groups: Dict[tuple, Tuple[Material, list]] = {}
    for model in scene.models:
        if model.name not in mine:
            continue
        shown = _seen(model, hidden) & _pictured(model)
        here = [placed[n] for n in mine[model.name]]
        for k in np.unique(model.mesh.material[shown]).tolist():
            material = model.materials[k]
            used, faces = np.unique(model.mesh.triangles[shown & (model.mesh.material == k)],
                                    return_inverse=True)
            points, normals = _placed(here, model.mesh.positions[used], model.mesh.normals[used])
            faces = faces.reshape(-1, 3)[None] + len(used) * np.arange(len(here))[:, None, None]
            key = (material.texture, material.surface, material.glows)
            groups.setdefault(key, (material, []))[1].append(
                (points, normals, np.tile(model.mesh.uv[used], (len(here), 1)),
                 faces.reshape(-1, 3)))
    out = []
    for material, parts in groups.values():
        first = np.cumsum([0, *(len(p[0]) for p in parts)])
        out.append(_Worn(
            material, np.concatenate([p[0] for p in parts]),
            np.concatenate([p[1] for p in parts]), np.concatenate([p[2] for p in parts]),
            np.concatenate([p[3] + at for p, at in zip(parts, first)])))
    return out


def _dress(doc: dict, buffer: bytearray, scene: Scene, dressed: List[_Worn]) -> None:
    """Add the decorations' pictured parts to the ``decor`` node's mesh, making either where
    there is none."""
    if not dressed:
        return
    out = Glb({})
    out.doc, out.data = doc, buffer
    sampler = out.add("samplers", dict(SMOOTH_SAMPLER))
    see = {frame for w in dressed if w.material.surface in (CUTOUT, SEE_THROUGH, ADDS)
           for frame in (w.material.texture, *scene.textures[w.material.texture or ""].frames)}
    textures: Dict[str, int] = {}

    def texture(name: str) -> int:
        if name not in textures:
            pixels = scene.textures[name].pixels[..., :4 if name in see else 3]
            textures[name] = out.add("textures",
                                     {"sampler": sampler, "source": out.image(name, pixels)})
        return textures[name]

    parts = []
    for worn in dressed:
        material, name = worn.material, worn.material.texture or ""
        first = texture(name)
        look: Dict[str, Any] = {
            "name": material.name, "pbrMetallicRoughness": {
                "baseColorTexture": {"index": first},
                "metallicFactor": 0.0, "roughnessFactor": 1.0}}
        if material.surface == CUTOUT:
            look["alphaMode"] = "MASK"
        elif material.surface in (SEE_THROUGH, ADDS):
            look["alphaMode"] = "BLEND"
        if material.glows or material.surface == ADDS:
            look.update(emissiveTexture={"index": first}, emissiveFactor=list(GLOW))
        extras: Dict[str, Any] = {}
        if material.surface == ADDS:
            extras["adds"] = True
        picture = scene.textures[name]
        if picture.frames:
            extras["frames"] = {"textures": [texture(f) for f in picture.frames],
                                "ms": picture.frame_ms}
        if extras:
            look["extras"] = extras
        normals = worn.normals.astype(np.float32)
        parts.append({"attributes": {
            "POSITION": out.vertices(worn.positions.astype(np.float32), bounds=True),
            "NORMAL": out.vertices(_unit(normals)), "TEXCOORD_0": out.vertices(worn.uv)},
            "indices": out.indices(worn.triangles), "material": out.add("materials", look)})
    node = next((n for n in doc["nodes"] if n.get("name") == NODE_OF[DRESSED]), None)
    if node is None:
        node = {"name": NODE_OF[DRESSED]}
        doc["scenes"][0]["nodes"].append(out.add("nodes", node))
    if "mesh" in node:
        doc["meshes"][node["mesh"]]["primitives"] += parts
    else:
        node["mesh"] = out.add("meshes", {"name": NODE_OF[DRESSED], "primitives": parts})


def _unit(vectors: np.ndarray) -> np.ndarray:
    """glTF wants a normal of length 1; one of none points up."""
    length = np.linalg.norm(vectors, axis=1, keepdims=True)
    return np.where(length > 0, vectors / np.where(length > 0, length, 1), (0, 0, 1))


def _seen(model: Model, hidden: AbstractSet[str]) -> np.ndarray:
    unseen = [k for k, m in enumerate(model.materials) if _unseen(m, hidden)]
    return ~np.isin(model.mesh.material, unseen)


def _flat_colours(scene: Scene, model: Model, base_colours: Mapping[str, Colour],
                  hidden: AbstractSet[str]) -> np.ndarray:
    """A colour for each vertex: its material's base colour, else its picture's mean."""
    mesh: Mesh = model.mesh
    out = np.full((len(mesh.positions), 4), 255, dtype=np.uint8)
    out[:, :3] = GREY
    for k, material in enumerate(model.materials):
        if _unseen(material, hidden):
            continue
        # A stock Prop's material may have one of our names and is still not ours.
        rgb = base_colours.get(material.name) if model.kind != "prop" else None
        if rgb is None and material.texture is not None:
            rgb = _mean(scene.textures[material.texture].pixels)
        if rgb is not None:
            # A ladder is all one wood, the corners of its unseen slab too: no triangle shows
            # them, and they keep the file's bytes as they were.
            out[... if model.kind == "ladder"
                else mesh.triangles[mesh.material == k].ravel(), :3] = rgb
    return out


def _mean(pixels: np.ndarray) -> Colour:
    """A picture's mean colour over the texels that are drawn at all (a cut-out banner's clear
    ground is not); over every one when none is."""
    seen = pixels[..., 3] > 0
    r, g, b = pixels[seen if seen.any() else ...][..., :3].reshape(-1, 3).mean(axis=0)
    return int(r), int(g), int(b)


# ---------------------------------------------------------------------------
# What trimesh doesn't write
# ---------------------------------------------------------------------------

def _finished(data: bytes, scene: Scene, pixel_art: AbstractSet[str],
              dressed: List[_Worn]) -> bytes:
    """trimesh's file with its samplers, blends, loops and glow, and the decorations that wear
    pictures. Its materials are known by the zone's names, which it keeps."""
    magic, version, _, json_len, json_type = struct.unpack_from("<5I", data, 0)
    doc = json.loads(data[20:20 + json_len])
    bin_len, bin_type = struct.unpack_from("<II", data, 20 + json_len)
    start = 28 + json_len
    buffer = bytearray(data[start:start + bin_len])

    ours = {m.name: m for m in scene.world.materials}
    textured = [(m, ours[m["name"]]) for m in doc.get("materials", [])
                if m.get("name") in ours and _base(m) is not None]
    # A blend of pixel art is pixel art, though it has a name of its own.
    pictures = {m.texture for m in scene.world.materials if m.name in pixel_art}
    _sharpen(doc, [m for m, of in textured
                   if of.name in pixel_art or (of.second and of.texture in pictures)])
    for m, of in textured:
        if of.second and "emissiveTexture" in m:
            _blend(doc, m)
    for m, of in textured:
        if not of.second:
            _loop(doc, buffer, m, scene, of)
    for m, of in textured:
        if of.glows:
            m.update(emissiveTexture=dict(_base(m)), emissiveFactor=list(GLOW))
    _dress(doc, buffer, scene, dressed)

    buffer += b"\0" * (-len(buffer) % 4)
    doc["buffers"][0]["byteLength"] = len(buffer)
    text = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    text += b" " * (-len(text) % 4)
    return (struct.pack("<5I", magic, version, 28 + len(text) + len(buffer), len(text), json_type)
            + text + struct.pack("<II", len(buffer), bin_type) + bytes(buffer))


def _base(material: dict) -> Any:
    return material.get("pbrMetallicRoughness", {}).get("baseColorTexture")


def _sharpen(doc: dict, materials: List[dict]) -> None:
    """Give these materials' textures the nearest sampler. One shared with another material is
    copied, so only these change."""
    if not materials:
        return
    chosen = {id(m) for m in materials}
    shared = {_base(m)["index"] for m in doc["materials"]
              if id(m) not in chosen and _base(m) is not None}
    doc.setdefault("samplers", []).append(dict(NEAREST_SAMPLER))
    copies: Dict[int, int] = {}
    for m in materials:
        ref = _base(m)
        index = ref["index"]
        if index in shared:
            if index not in copies:
                copies[index] = _add(doc, "textures", dict(doc["textures"][index]))
            index = ref["index"] = copies[index]
        doc["textures"][index]["sampler"] = len(doc["samplers"]) - 1


def _blend(doc: dict, material: dict) -> None:
    """Move a blend's second picture from the emissive slot to ``extras.blend``, on its first's
    sampler."""
    second = doc["textures"][material.pop("emissiveTexture")["index"]]
    material.pop("emissiveFactor", None)
    material.setdefault("extras", {})["blend"] = {"texture": _beside(
        doc, _base(material)["index"], second["source"])}


def _loop(doc: dict, buffer: bytearray, material: dict, scene: Scene, of: Material) -> None:
    """Add an animated material's other frames and list them all in ``extras.frames``."""
    picture = scene.textures[of.texture or ""]
    if not picture.frames:
        return
    alpha = _has_alpha(picture.pixels)
    first = _base(material)["index"]
    indices = [first]
    for name in picture.frames[1:]:
        png = io.BytesIO()
        _image(scene.textures[name].pixels, alpha).save(png, format="PNG")
        buffer += b"\0" * (-len(buffer) % 4)
        view = _add(doc, "bufferViews",
                    {"buffer": 0, "byteOffset": len(buffer), "byteLength": png.tell()})
        buffer += png.getvalue()
        indices.append(_beside(doc, first, _add(
            doc, "images", {"bufferView": view, "mimeType": "image/png"})))
    material.setdefault("extras", {})["frames"] = {"textures": indices, "ms": picture.frame_ms}


def _beside(doc: dict, first: int, source: int) -> int:
    """A texture of the picture ``source`` on texture ``first``'s sampler."""
    entry = {"source": source}
    if "sampler" in doc["textures"][first]:
        entry["sampler"] = doc["textures"][first]["sampler"]
    return _add(doc, "textures", entry)


def _add(doc: dict, kind: str, thing: dict) -> int:
    doc.setdefault(kind, []).append(thing)
    return len(doc[kind]) - 1
