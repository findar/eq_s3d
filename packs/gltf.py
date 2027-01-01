"""
packs/gltf.py
-------------
One glTF 2.0 file (``.glb``, or ``.gltf`` with its pictures and buffers beside it) as a scene mesh,
its materials and their pictures: :func:`read`.

Node transforms are baked into the mesh. glTF is Y up with a model's front to +Z; here (x, y, z)
becomes (x, -z, y), Z up, so that front is -Y. The caller gives the scale.

A material keeps its base colour, picture and tint alike, whether its picture is cut out or seen
through, and whether it glows. One with no picture gets a small plain one.

Of a material's ``extras``, two things are read, and no others. ``eq.shader`` of
``AddAlpha_MPLBasicA.fx`` on a blended material says its light is added to what is behind it: a
flame. ``frames``, the names of textures in the file, the material's own first, with ``frame_ms``,
each one's time, is an animated picture's loop. A reader that knows neither shows the first picture
still, laid over what is behind it.

The file may be anyone's. Every index, count and path in it is checked before use, and whatever is
wrong with it is a :class:`Refused`. Numpy and Pillow only: the browser page runs it.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import posixpath
import re
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import unquote

import numpy as np
from PIL import Image

from scene import ADDS, CUTOUT, OPAQUE, SEE_THROUGH, Material, Mesh, Texture

from .rules import Limits

_COMPONENT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
_SHAPE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
_COMPRESSED = {"KHR_draco_mesh_compression": "Draco compression",
               "EXT_meshopt_compression": "meshopt compression",
               "KHR_meshopt_compression": "meshopt compression",
               "KHR_texture_basisu": "KTX2 pictures"}
#: Extensions a file may require: read here, or of no matter to a mesh and its base colour.
_KNOWN = {"KHR_mesh_quantization", "KHR_materials_unlit", "KHR_lights_punctual",
          "KHR_materials_emissive_strength"}
#: A plain colour's picture, in pixels a side.
PLAIN = 4
#: How a pack's material says its light is added: the EverQuest shader's name, as the art
#: pipeline writes it in ``extras.eq.shader``. The scene says it in its own word (``ADDS``).
ADDING = "AddAlpha_MPLBasicA.fx"
#: The most pictures a loop has, and the longest each may be shown.
FRAMES_MOST = 64
FRAME_MS_MOST = 10_000


class Refused(ValueError):
    """Why a file can't be used, and what to do about it."""


@dataclass
class Read:
    mesh: Mesh
    materials: List[Material]
    textures: Dict[str, Texture]
    notes: List[str]                    # what of the file is left behind


def inside(folder: Path, name: str, start: str = "") -> Path:
    """The file ``name`` says, from ``start`` within ``folder``; Refused when it leads out of it."""
    path = posixpath.normpath(posixpath.join(start, name))
    if not name or re.search(r"[\\:\0]", name) or path.split("/")[0] in ("", ".."):
        raise Refused(f"{name!r} is not a file inside the pack's folder: write its path from "
                      "there, with / between folders")
    found = folder / path
    if not found.resolve().is_relative_to(folder.resolve()):        # a link that leads out
        raise Refused(f"{name!r} leads out of the pack's folder")
    if not found.is_file():
        raise Refused(f"there is no file {path!r} in the pack's folder")
    return found


def contents(path: Path, limits: Limits) -> bytes:
    if path.stat().st_size > limits.file_mb * 1_000_000:
        raise Refused(f"{path.name} is over {limits.file_mb} MB")
    return path.read_bytes()


def read(folder: Path, name: str, scale: float, prefix: str, limits: Limits) -> Read:
    """The file ``name`` of ``folder``, ``scale`` units to one of its metres. Its materials and
    pictures are named from ``prefix``: a picture two files share gets the same name in both."""
    path = inside(folder, name)
    try:
        with np.errstate(all="ignore"):         # numbers gone wild are caught as not finite
            return _File(folder, name, contents(path, limits), prefix, limits).read(scale)
    except Refused:
        raise
    except (LookupError, TypeError, ValueError, AttributeError, ArithmeticError, RecursionError,
            MemoryError, OSError, struct.error) as e:
        raise Refused(f"the file is broken ({type(e).__name__}: {e}): export it again") from e


class _File:
    def __init__(self, folder: Path, name: str, data: bytes, prefix: str, limits: Limits) -> None:
        self.folder, self.start = folder, posixpath.dirname(name)
        self.prefix, self.limits = prefix, limits
        self.chunk: Optional[bytes] = None
        if data[:4] == b"glTF":
            data = self.unpack(data)
        elif name.lower().endswith(".glb"):
            raise Refused("this is not a .glb file")
        self.doc: Dict[str, Any] = json.loads(data.decode("utf-8-sig"))
        if not str(self.doc["asset"]["version"]).startswith("2."):
            raise Refused("this is not glTF 2.0: export it again as that")
        self.buffers: Dict[int, bytes] = {}
        self.materials: List[Material] = []
        self.slots: Dict[Optional[int], int] = {}       # the file's material -> ours
        self.textures: Dict[str, Texture] = {}
        self.notes: Set[str] = set()

    def unpack(self, data: bytes) -> bytes:
        """A .glb's JSON; its buffer is kept."""
        version, length = struct.unpack_from("<II", data, 4)
        if version != 2 or length > len(data):
            raise Refused("this .glb is cut short, or not glTF 2.0: export it again")
        chunks: Dict[int, bytes] = {}
        at = 12
        while at + 8 <= length:
            size, kind = struct.unpack_from("<II", data, at)
            if at + 8 + size > length:
                raise Refused("this .glb is cut short: export it again")
            chunks.setdefault(kind, data[at + 8:at + 8 + size])
            at += 8 + size
        self.chunk = chunks.get(0x004E4942)
        return chunks[0x4E4F534A]

    # -- the file's lists -------------------------------------------------------------------

    def item(self, kind: str, index: Any) -> Dict[str, Any]:
        things = self.doc.get(kind, [])
        if _whole(index) >= len(things):
            raise Refused(f"the file is broken: it has no {kind}[{index}]")
        return things[index]

    def outside(self, uri: str) -> bytes:
        if uri.startswith("data:"):
            return base64.b64decode(uri.partition(",")[2], validate=True)
        return contents(inside(self.folder, unquote(uri), self.start), self.limits)

    def view(self, index: Any) -> Tuple[bytes, Dict[str, Any]]:
        """A buffer view's bytes, and the view."""
        view = self.item("bufferViews", index)
        number = _whole(view["buffer"])
        if number not in self.buffers:
            uri = self.item("buffers", number).get("uri")
            data = self.outside(uri) if uri else self.chunk if number == 0 else None
            if data is None:
                raise Refused("the file is broken: a buffer has no data")
            self.buffers[number] = data
        start, size = _whole(view.get("byteOffset", 0)), _whole(view["byteLength"])
        if start + size > len(self.buffers[number]):
            raise Refused("the file is broken: a buffer view runs past its buffer")
        return self.buffers[number][start:start + size], view

    def values(self, index: Any, shape: str) -> np.ndarray:
        """An accessor's values, (N, k)."""
        accessor = self.item("accessors", index)
        if "sparse" in accessor or "bufferView" not in accessor:
            raise Refused("it uses sparse data: export it again without")
        if accessor["type"] != shape:
            raise Refused(f"the file is broken: {accessor['type']} where {shape} belongs")
        data, view = self.view(accessor["bufferView"])
        kind, k = np.dtype(_COMPONENT[accessor["componentType"]]), _SHAPE[shape]
        count, start = _whole(accessor["count"], least=1), _whole(accessor.get("byteOffset", 0))
        stride = _whole(view.get("byteStride", kind.itemsize * k), least=kind.itemsize * k)
        if start + (count - 1) * stride + kind.itemsize * k > len(data):
            raise Refused("the file is broken: an accessor counts more than its buffer view holds")
        out: np.ndarray = np.ndarray((count, k), kind, data, start, (stride, kind.itemsize)).copy()
        if accessor.get("normalized") and kind.kind != "f":
            return np.maximum(out / np.iinfo(kind).max, -1.0)
        return out

    # -- the mesh ---------------------------------------------------------------------------

    def read(self, scale: float) -> Read:
        self.refuse()
        parts: List[_Part] = []
        room = self.limits.triangles_most
        for node, turn in self.nodes():
            for primitive in self.item("meshes", node["mesh"])["primitives"]:
                parts.append(self.part(primitive, turn, room))
                room -= len(parts[-1].triangles)
        if not parts:
            raise Refused("it has no triangles")
        first = np.cumsum([0, *(len(p.points) for p in parts)])
        see_through = np.array([m.surface in (SEE_THROUGH, ADDS) for m in self.materials])
        material = np.concatenate([np.full(len(p.triangles), p.material) for p in parts])
        return Read(
            Mesh(positions=_axes(np.concatenate([p.points for p in parts])) * scale,
                 normals=_axes(np.concatenate([p.normals for p in parts])),
                 uv=np.concatenate([p.uv for p in parts]),
                 triangles=np.concatenate([p.triangles + at for p, at in zip(parts, first)]),
                 material=material, solid=~see_through[material]),
            self.materials, self.textures, sorted(self.notes))

    def refuse(self) -> None:
        """What no model of a pack may have."""
        needed = set(self.doc.get("extensionsRequired", ()))
        for name in sorted((needed | set(self.doc.get("extensionsUsed", ()))) & set(_COMPRESSED)):
            raise Refused(f"it uses {_COMPRESSED[name]} ({name}): export it again without")
        for name in sorted(needed - _KNOWN):
            raise Refused(f"it needs {name}, which isn't read here: export it again without")
        if self.doc.get("animations"):
            raise Refused("it is animated: a Prop stands still, so export it without its animation")
        if self.doc.get("skins"):
            raise Refused("it is skinned (it has bones): apply the armature and export it without")

    def nodes(self) -> List[Tuple[Dict[str, Any], np.ndarray]]:
        """Each node with a mesh, and its whole transform."""
        nodes = self.doc.get("nodes", [])
        if self.doc.get("scenes"):
            top = self.item("scenes", self.doc.get("scene", 0)).get("nodes", [])
        else:
            below = {c for n in nodes for c in n.get("children", ())}
            top = [k for k in range(len(nodes)) if k not in below]
        out, seen = [], set()
        todo = [(k, np.eye(4)) for k in reversed(top)]
        while todo:
            index, above = todo.pop()
            node = self.item("nodes", index)
            if index in seen:
                raise Refused("the file is broken: a node is in its tree twice")
            seen.add(index)
            turn = above @ _transform(node)
            if "mesh" in node:
                out.append((node, turn))
            todo += [(c, turn) for c in reversed(node.get("children", ()))]
        return out

    def part(self, primitive: Dict[str, Any], turn: np.ndarray, room: int) -> _Part:
        """A primitive with its node's transform baked in, of at most ``room`` triangles."""
        if primitive.get("mode", 4) != 4:
            raise Refused("it has lines, points or strips: export plain triangles")
        if primitive.get("targets"):
            raise Refused("it changes shape (morph targets, or shape keys): export it without")
        have = primitive["attributes"]
        points = self.values(have["POSITION"], "VEC3").astype(np.float64)
        corners: np.ndarray = np.arange(len(points), dtype=np.uint32)
        if "indices" in primitive:
            corners = self.values(primitive["indices"], "SCALAR").ravel()
        if (corners.dtype.kind != "u" or len(corners) % 3 or not len(corners)
                or corners.max() >= len(points)):
            raise Refused("the file is broken: a triangle has a corner it has no point for")
        which = primitive.get("material")
        source = {} if which is None else self.item("materials", which)
        slot = self.material(which, source)
        # A leaf or a web is seen from behind too, and EverQuest draws a triangle's front alone.
        both = bool(source.get("doubleSided")) and self.materials[slot].surface != OPAQUE
        if len(corners) // 3 * (2 if both else 1) > room:
            raise Refused(f"it has over {self.limits.triangles_most} triangles: a Prop has a few "
                          "hundred")

        uv = np.zeros((len(points), 2))
        picture = source.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if picture is not None:
            wanted = f"TEXCOORD_{_whole(picture.get('texCoord', 0))}"
            if wanted not in have:
                raise Refused("it has a picture but no texture coordinates (UVs) to lay it by")
            uv = self.values(have[wanted], "VEC2").astype(np.float64)
        if "COLOR_0" in have:
            self.notes.add("its vertex colours are left behind: only a material's base colour is kept")
        normals = None
        if "NORMAL" in have:
            normals = self.values(have["NORMAL"], "VEC3").astype(np.float64)
        if len(uv) != len(points) or (normals is not None and len(normals) != len(points)):
            raise Refused("the file is broken: it has not one normal or texture coordinate a point")

        if normals is None:                             # then glTF has each triangle flat
            used, corners = corners, np.arange(len(corners))
        else:
            used, corners = np.unique(corners, return_inverse=True)
        triangles = corners.reshape(-1, 3).astype(np.int64)
        points, uv = points[used] @ turn[:3, :3].T + turn[:3, 3], uv[used]
        if np.linalg.det(turn[:3, :3]) < 0:             # a mirrored node turns fronts to backs
            triangles = triangles[:, ::-1]
        if not (np.isfinite(points).all() and np.isfinite(uv).all()):
            raise Refused("the file is broken: a point is not a number")
        a, b, c = (points[triangles[:, k]] for k in range(3))
        flat = np.zeros_like(points)
        for k in range(3):
            np.add.at(flat, triangles[:, k], np.cross(b - a, c - a))
        if normals is None:
            normals = flat
        else:
            normals = normals[used] @ _cofactors(turn[:3, :3]).T
            good = np.isfinite(normals).all(1) & (np.abs(normals).max(1) > 0)
            normals = np.where(good[:, None], normals, flat)
        normals = _unit(normals)
        if both:
            triangles = np.concatenate([triangles, triangles[:, ::-1] + len(points)])
            points, uv = np.tile(points, (2, 1)), np.tile(uv, (2, 1))
            normals = np.concatenate([normals, -normals])
        return _Part(points, normals, uv, triangles, slot)

    # -- materials --------------------------------------------------------------------------

    def material(self, which: Optional[int], source: Dict[str, Any]) -> int:
        """Our number for the file's material ``which``; None is glTF's plain white."""
        if which in self.slots:
            return self.slots[which]
        if "KHR_materials_pbrSpecularGlossiness" in source.get("extensions", {}):
            raise Refused("its material is of the old specular kind: export it as metallic-roughness")
        surface = {"OPAQUE": OPAQUE, "MASK": CUTOUT, "BLEND": SEE_THROUGH}[
            source.get("alphaMode", "OPAQUE")]
        look = source.get("pbrMetallicRoughness", {})
        tint = np.array(look.get("baseColorFactor", (1, 1, 1, 1)), dtype=np.float64)
        if tint.shape != (4,) or not np.isfinite(tint).all():
            raise Refused("the file is broken: a base colour is not four numbers")
        tint = tint.clip(0.0, 1.0)
        cut = float(source.get("alphaCutoff", 0.5)) if surface == CUTOUT else 0.0
        said_of = str(source.get("name", "")) or str(which)
        extras = source.get("extras")
        extras = extras if isinstance(extras, dict) else {}
        if _adds(extras, said_of):
            if surface != SEE_THROUGH:
                raise Refused(f"its material {said_of!r} adds its light ({ADDING}) and is not "
                              "blended: set its alphaMode to BLEND")
            surface = ADDS
        data = self.picture(look["baseColorTexture"]) if "baseColorTexture" in look else b""
        # Named by what it is made of, not its pixels: a JPEG's differ from machine to machine.
        said = json.dumps([surface, tint.round(6).tolist(), cut]).encode()
        more, frame_ms = self.loop(extras, look, said_of)
        frames = tuple(self.texture(d, said, tint, surface, cut) for d in more)
        name = self.texture(data, said, tint, surface, cut,
                            json.dumps([frames, frame_ms]).encode() if frames else b"")
        if frames:
            own = self.textures[name]
            if any(self.textures[f].pixels.shape != own.pixels.shape for f in frames):
                raise Refused(f"its material {said_of!r} has pictures of different sizes in its "
                              "frames: make them all one size")
            own.frames, own.frame_ms = (name, *frames), frame_ms
        slot = self.slots[which] = len(self.materials)
        label = re.sub(r"[^a-z0-9]+", "_", str(source.get("name", "")).lower()).strip("_")[:24]
        self.materials.append(Material(
            "_".join(filter(None, (self.prefix, str(slot), label))), name, surface=surface,
            glows=any(float(v) > 0 for v in source.get("emissiveFactor", ()))))
        return slot

    def texture(self, data: bytes, said: bytes, tint: np.ndarray, surface: str, cut: float,
                more: bytes = b"") -> str:
        """The name of the picture in ``data`` as a material draws it (``said``), made once.
        ``more``: what else tells it from the same picture standing still."""
        name = f"{self.prefix}_{hashlib.sha1(data + said + more).hexdigest()[:10]}"
        if name not in self.textures:
            got = pixels(data, self.limits) if data else np.full((PLAIN, PLAIN, 4), 255, np.uint8)
            self.textures[name] = Texture(name, _tinted(got, tint, surface, cut))
        return name

    def loop(self, extras: Dict[str, Any], look: Dict[str, Any],
             material: str) -> Tuple[List[bytes], int]:
        """The pictures that follow a material's own in its loop, as their files' bytes, and each
        frame's ms; none and 0 for a still one."""
        if "frames" not in extras and "frame_ms" not in extras:
            return [], 0
        where = f"its material {material!r}"
        if "frames" not in extras or "frame_ms" not in extras:
            raise Refused(f"{where} has one of frames and frame_ms: a loop has both")
        names, ms = extras["frames"], extras["frame_ms"]
        if (not isinstance(names, list) or not 2 <= len(names) <= FRAMES_MOST
                or not all(isinstance(n, str) and n for n in names)):
            raise Refused(f"{where}: its frames are from 2 to {FRAMES_MOST} names of textures")
        if isinstance(ms, bool) or not isinstance(ms, int) or not 1 <= ms <= FRAME_MS_MOST:
            raise Refused(f"{where}: its frame_ms is a whole number from 1 to {FRAME_MS_MOST}")
        if "baseColorTexture" not in look:
            raise Refused(f"{where} has frames and no picture")
        textures = self.doc.get("textures", [])
        found: List[int] = []
        for name in names:
            same = [k for k, t in enumerate(textures) if t.get("name") == name]
            if len(same) != 1:
                raise Refused(f"{where} names the frame {name!r}, and {len(same)} of the file's "
                              "textures have that name: one must")
            found.append(same[0])
        if found[0] != look["baseColorTexture"]["index"]:
            raise Refused(f"{where}: its first frame is its own picture, the base colour's")
        return [self.picture({"index": k}) for k in found[1:]], ms

    def picture(self, info: Dict[str, Any]) -> bytes:
        if "KHR_texture_transform" in info.get("extensions", {}):
            raise Refused("its picture is moved or scaled by the material (KHR_texture_transform): "
                          "apply that to its UVs and export it again")
        source = self.item("textures", info["index"]).get("source")
        if source is None:
            raise Refused("its picture is neither PNG nor JPEG: export it again as one")
        image = self.item("images", source)
        return self.outside(image["uri"]) if "uri" in image else self.view(image["bufferView"])[0]


def pixels(data: bytes, limits: Limits) -> np.ndarray:
    """A PNG or JPEG file's picture as (H, W, 4) RGBA; Refused when it can't be read, a side is
    no power of two, or it is over the limit."""
    most = limits.texture
    try:
        with Image.open(io.BytesIO(data), formats=("PNG", "JPEG")) as image:
            size = f"its picture is {image.width} x {image.height}"
            if max(image.size) > most:
                raise Refused(f"{size}: {most} pixels a side is the most, so shrink it")
            if any(n & (n - 1) for n in image.size):
                raise Refused(f"{size}: each side must be a power of two (64, 128, 256, 512)")
            return np.array(image.convert("RGBA"))
    except Refused:
        raise
    except Exception as e:      # noqa: BLE001 - Pillow raises many things over a bad picture
        raise Refused(f"its picture can't be read as PNG or JPEG ({e})") from e


@dataclass
class _Part:
    points: np.ndarray
    normals: np.ndarray
    uv: np.ndarray
    triangles: np.ndarray
    material: int


def _adds(extras: Dict[str, Any], material: str) -> bool:
    """Whether a material's extras say its light is added; Refused for any other shader."""
    if "eq" not in extras:
        return False
    said = extras["eq"]
    if not isinstance(said, dict):
        raise Refused(f"its material {material!r} has extras.eq that is no table")
    shader = said.get("shader")
    if shader is not None and shader != ADDING:
        raise Refused(f"its material {material!r} names the shader {shader!r}: {ADDING}, a "
                      "flame's, is the only one a pack's material may name")
    return shader == ADDING


def _whole(value: Any, least: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < least:
        raise Refused(f"the file is broken: {value!r} where a whole number from {least} up belongs")
    return value


def _transform(node: Dict[str, Any]) -> np.ndarray:
    if "matrix" in node:
        out = np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T
    else:
        x, y, z, w = _unit(np.array([node.get("rotation", (0, 0, 0, 1))], dtype=np.float64))[0]
        out = np.eye(4)
        out[:3, :3] = np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]) * np.array(node.get("scale", (1, 1, 1)), dtype=np.float64)
        out[:3, 3] = node.get("translation", (0, 0, 0))
    if not np.isfinite(out).all():
        raise Refused("the file is broken: a node's place is not a number")
    return out


def _cofactors(m: np.ndarray) -> np.ndarray:
    """What turns normals where ``m`` turns points: its inverse's transpose but for length, and
    there for a flattened node too."""
    a, b, c = m
    out = np.array([np.cross(b, c), np.cross(c, a), np.cross(a, b)])
    return -out if np.linalg.det(m) < 0 else out


def _unit(vectors: np.ndarray) -> np.ndarray:
    length = np.linalg.norm(vectors, axis=1, keepdims=True)
    return np.divide(vectors, length, out=np.zeros_like(vectors), where=length > 0)


def _axes(v: np.ndarray) -> np.ndarray:
    """Y up to Z up: the way back of ``exporters.gltf``'s."""
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], axis=1)


def _tinted(pixels: np.ndarray, tint: np.ndarray, surface: str, cut: float) -> np.ndarray:
    """The picture times the material's colour, which glTF gives in linear light. Its alpha is
    whole on an opaque surface, and all or nothing on a cut-out."""
    out = pixels / 255.0
    if tint[:3].min() < 1.0:
        rgb = out[..., :3]
        rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4) * tint[:3]
        out[..., :3] = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
    out[..., 3] *= tint[3]
    if surface == OPAQUE:
        out[..., 3] = 1.0
    elif surface == CUTOUT:
        out[..., 3] = out[..., 3] >= cut
    return np.rint(out * 255.0).astype(np.uint8)
