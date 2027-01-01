"""
exporters/gltf
--------------
A scene as one binary glTF 2.0 file, for a game engine or a modelling tool: :func:`glb` makes its
bytes and :func:`export` writes them. Godot is the engine it is tried in, and needs no add-on.

**Axes and scale.** A scene is Z up and glTF is Y up, both right-handed, so (x, y, z) becomes
(x, z, -y): a quarter turn, which mirrors nothing and keeps every triangle's front. Lengths are
metres (``scene.METRES_PER_UNIT``). Texture v runs down the picture in both.

**The top of the tree** is ``world``, the drawn zone; a node for each kind of placed model
(``trees``, ``structures``, ``ladders``), every placement a node on its model's one shared mesh;
``lights``, ``volumes`` and ``markers``; and :data:`COLLISION`, the solid triangles of all of it.

**What glTF has no field for** is in ``extras``, in metres and Y up like the rest:

=========  ====================================================================================
On         Keys
=========  ====================================================================================
asset      ``metres_per_unit``; ``left_out``, the ``models`` and ``placements`` of stock art
material   ``second``, the texture its ``texture`` is mixed with, by name: ``COLOR_0``'s alpha is
           how much of the first shows. ``frames``, its loop's textures by name, and ``frame_ms``.
           ``adds``, true: its light is added to what is behind it (a flame), which glTF has no
           blend for, so it is also blended and glowing
volume     ``kind`` (``scene.Volume``) and ``size``, the box's full lengths
marker     ``kind`` (``scene.Marker``) and its data
=========  ====================================================================================

A model with no placement (a door) is in the file as a mesh no node uses. A Prop copied from
EverQuest (a ``prop`` whose file is ``stock_...``, in a build made before asset packs) is
EverQuest's art and never exported: :func:`left_out` counts them. A pack's Prop is exported.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from scene import (ADDS, CUTOUT, HIDDEN, METRES_PER_UNIT, OPAQUE, SEE_THROUGH, Instance, Material, Mesh,
                   Model, Scene)
from scene.types import stock_name

from .glb import Glb

#: Godot's importer makes a static collider of a mesh so named and does not draw it
#: ("Node type customization using name suffixes" in its manual).
COLLISION = "collision-colonly"

#: A full-strength light's candela for each metre it reaches. EverQuest's lights fall evenly to
#: nothing at their radius and never pass full strength; an engine's fall with the square of the
#: distance, and Godot takes candela as its energy. So a white one that reaches 15 m shows a
#: surface's own colours at 7.6 m, about a room's half width, and one that reaches 40 m at 12 m.
#: Growing with the square of the reach, as the falloff asks, burns out the floor of a wide, low
#: room. It was 5 while a lamp's colour, linear already, was decoded again. 3.9 keeps the mean
#: strength (the brightest channel times this and the reach) over the lamps of a built temple,
#: tomb and cave, so a room's floor under its lamp stays as bright.
LIGHT_PER_METRE = 3.9

#: How solid a see-through surface is when its picture has no alpha of its own: the painted
#: water, shown as the browser preview shows it (180 of 255).
SHEET_ALPHA = 180 / 255

#: Copied from an EverQuest install (a build saved before asset packs, S-465): a model of this
#: kind whose file is named ``scene.types.STOCK_FILE``. The EverQuest Export refuses a build that
#: holds one (``generators.export``), by the same name.
STOCK = "prop"


def _stock(model: Model) -> bool:
    return model.kind == STOCK and stock_name(model.name)


def export(scene: Scene, spec, out) -> List[Path]:
    """Write the scene's ``<name>.glb`` (the exporters' one interface: ``exporters``). It needs
    nothing of ``spec``. The browser preview has the same name: give this a folder of its own."""
    return [out.write_bytes(f"{scene.name}.glb", glb(scene))]


def left_out(scene: Scene) -> Dict[str, int]:
    """How many stock ``models`` the file leaves out, and how many ``placements`` of them."""
    stock = {m.name for m in scene.models if _stock(m)}
    return {"models": len(stock), "placements": sum(i.model in stock for i in scene.instances)}


def glb(scene: Scene) -> bytes:
    """The scene as a ``.glb``."""
    return _Writer(scene).file.to_bytes()


class _Writer:
    """One file as it is filled. Textures and materials go in when a mesh first uses them, so no
    picture of a model left out is in the file."""

    def __init__(self, scene: Scene) -> None:
        self.scene = scene
        self.file = Glb({"generator": "eq_s3d", "extras": {
            "metres_per_unit": METRES_PER_UNIT, "left_out": left_out(scene)}})
        self.textures: Dict[Tuple[str, bool], int] = {}
        self.materials: Dict[tuple, int] = {}
        self.models = {m.name: m for m in scene.models if not _stock(m)}
        self.placed = [i for i in scene.instances if i.model in self.models]

        self.top: List[int] = [self.node("world", **self.mesh(scene.world))]
        meshes = {name: self.mesh(m) for name, m in self.models.items()}
        groups: Dict[str, List[int]] = {}
        for i in self.placed:
            groups.setdefault(f"{self.models[i.model].kind}s", []).append(
                self.node(i.name, **meshes[i.model], **_stand(i)))
        for name, nodes in groups.items():
            self.group(name, nodes)
        self.lights()
        self.group("volumes", [
            self.node(v.name, translation=_points(v.centre), extras={
                "kind": v.kind, "size": np.abs(_points(2.0 * np.asarray(v.half_size))).tolist()})
            for v in scene.volumes])
        self.group("markers", [
            self.node(m.name, translation=_points(m.position), extras={**m.data, "kind": m.kind})
            for m in scene.markers])
        self.collision()
        self.file.doc["scene"] = self.file.add("scenes", {"name": scene.name, "nodes": self.top})

    def node(self, name: str, **fields: Any) -> int:
        return self.file.add("nodes", {"name": name, **{
            k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in fields.items()}})

    def group(self, name: str, nodes: List[int]) -> None:
        if nodes:
            self.top.append(self.node(name, children=nodes))

    def lights(self) -> None:
        """A scene's light colour is linear, as glTF wants it. It goes out at full brightness
        and the strength holds the rest."""
        nodes = []
        for light in self.scene.lights:
            colour = np.asarray(light.colour)
            peak = float(colour.max())
            reach = light.radius * METRES_PER_UNIT
            source = {"type": "point", "name": light.name,
                      "color": (colour / peak if peak > 0 else colour).tolist(),
                      "intensity": peak * LIGHT_PER_METRE * reach}
            if reach > 0:
                source["range"] = reach
            nodes.append(self.node(light.name, translation=_points(light.position), extensions={
                "KHR_lights_punctual": {"light": len(nodes)}}))
            self.file.doc.setdefault("extensions", {}).setdefault(
                "KHR_lights_punctual", {"lights": []})["lights"].append(source)
        if nodes:
            self.file.doc["extensionsUsed"] = ["KHR_lights_punctual"]
        self.group("lights", nodes)

    def mesh(self, model: Model) -> Dict[str, int]:
        """The model as a mesh of one part per material, as a node's fields: none when nothing of
        it is drawn. A triangle with no material, or a hidden one, is not drawn."""
        parts = []
        for k, material in enumerate(model.materials):
            triangles = model.mesh.triangles[model.mesh.material == k]
            if len(triangles) and material.surface != HIDDEN:
                parts.append(self.part(model.mesh, triangles, material))
        if not parts:
            return {}
        return {"mesh": self.file.add("meshes", {"name": model.name, "primitives": parts})}

    def part(self, mesh: Mesh, triangles: np.ndarray, material: Material) -> dict:
        used, inverse = np.unique(triangles, return_inverse=True)
        triangles = inverse.reshape(-1, 3)
        points = _points(mesh.positions[used])
        fields = {"POSITION": self.file.vertices(points, bounds=True),
                  "NORMAL": self.file.vertices(_normals(mesh.normals[used], points, triangles)),
                  "TEXCOORD_0": self.file.vertices(mesh.uv[used])}
        if mesh.uv2 is not None:
            fields["TEXCOORD_1"] = self.file.vertices(mesh.uv2[used])
        colour = _colour(mesh, used, blended=material.second is not None)
        if colour is not None:
            fields["COLOR_0"] = self.file.vertices(colour)
        return {"attributes": fields, "indices": self.file.indices(triangles),
                "material": self.material(material)}

    def material(self, m: Material) -> int:
        """Models share a material when they mean the same surface."""
        key = (m.name, m.texture, m.second, m.surface, m.glows)
        if key not in self.materials:
            self.materials[key] = self.file.add("materials", self._material(m))
        return self.materials[key]

    def _material(self, m: Material) -> dict:
        look: Dict[str, Any] = {"metallicFactor": 0.0, "roughnessFactor": 1.0}
        out: Dict[str, Any] = {"name": m.name, "pbrMetallicRoughness": look}
        extras: Dict[str, Any] = {}
        alpha = m.surface in (CUTOUT, SEE_THROUGH, ADDS)
        if m.surface == CUTOUT:
            out["alphaMode"] = "MASK"
        elif m.surface == SEE_THROUGH:      # water is one sheet: seen from under it too
            out.update(alphaMode="BLEND", doubleSided=True)
        elif m.surface == ADDS:             # both faces of a flame are triangles of their own
            out["alphaMode"] = "BLEND"
            extras["adds"] = True
        elif m.surface != OPAQUE:
            raise ValueError(f"{m.name}: no such surface as {m.surface!r}")
        if m.texture:
            picture = self.scene.textures[m.texture]
            look["baseColorTexture"] = {"index": self.texture(m.texture, alpha)}
            if m.surface == SEE_THROUGH and picture.pixels[..., 3].min() == 255:
                look["baseColorFactor"] = [1.0, 1.0, 1.0, SHEET_ALPHA]
            if m.glows or m.surface == ADDS:
                out["emissiveTexture"] = dict(look["baseColorTexture"])
                out["emissiveFactor"] = [1.0, 1.0, 1.0]
            if picture.frames:
                for name in picture.frames:
                    self.texture(name, alpha)
                extras.update(frames=list(picture.frames), frame_ms=picture.frame_ms)
        if m.second:
            self.texture(m.second, alpha)
            extras["second"] = m.second
        return {**out, "extras": extras} if extras else out

    def texture(self, name: str, alpha: bool) -> int:
        """A picture as a PNG, repeating and smoothed; its alpha only where a surface reads it."""
        if (name, alpha) not in self.textures:
            if "samplers" not in self.file.doc:
                self.file.add("samplers", {"magFilter": 9729, "minFilter": 9987,    # trilinear
                                           "wrapS": 10497, "wrapT": 10497})         # repeat
            pixels = self.scene.textures[name].pixels[..., :4 if alpha else 3]
            self.textures[name, alpha] = self.file.add("textures", {
                "name": name, "sampler": 0, "source": self.file.image(name, pixels)})
        return self.textures[name, alpha]

    def collision(self) -> None:
        """Every solid triangle, drawn or hidden, of the zone and each placed model, in one mesh.
        Its material is wholly clear, for a viewer that doesn't know the name."""
        points = [self.scene.world.mesh.positions]
        triangles = [self.scene.world.mesh.triangles[self.scene.world.mesh.solid]]
        count = len(points[0])
        for i in self.placed:
            mesh = self.models[i.model].mesh
            triangles.append(mesh.triangles[mesh.solid] + count)
            points.append(i.scale * mesh.positions @ _turn(i).T + i.position)
            count += len(mesh.positions)
        used, inverse = np.unique(np.concatenate(triangles), return_inverse=True)
        if not len(used):
            return
        clear = self.file.add("materials", {
            "name": "collision", "alphaMode": "MASK",
            "pbrMetallicRoughness": {"baseColorFactor": [1.0, 1.0, 1.0, 0.0]}})
        self.top.append(self.node(COLLISION, mesh=self.file.add("meshes", {
            "name": "collision", "primitives": [{
                "attributes": {"POSITION": self.file.vertices(
                    _points(np.concatenate(points)[used]), bounds=True)},
                "indices": self.file.indices(inverse.reshape(-1, 3)), "material": clear}]})))


def _axes(vectors: Any) -> np.ndarray:
    """Z up to Y up."""
    x, y, z = np.moveaxis(np.asarray(vectors, dtype=np.float64), -1, 0)
    return np.stack([x, z, -y], axis=-1)


def _points(positions: Any) -> np.ndarray:
    return _axes(positions) * METRES_PER_UNIT


def _turn(i: Instance) -> np.ndarray:
    """A placement's turn in the scene's own axes: roll about X, then pitch about Y, then yaw
    about Z."""
    (cr, sr), (cp, sp), (cy, sy) = ((math.cos(a), math.sin(a)) for a in (i.roll, i.pitch, i.yaw))
    return (np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
            @ np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
            @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]))


def _stand(i: Instance) -> Dict[str, Any]:
    """A placement as a node's fields. The model's own mesh is already Y up, so the turn is the
    same quaternion with its axis turned like any other vector."""
    (cr, sr), (cp, sp), (cy, sy) = ((math.cos(a / 2), math.sin(a / 2))
                                    for a in (i.roll, i.pitch, i.yaw))
    axis = _axes([cy * cp * sr - sy * sp * cr, cy * sp * cr + sy * cp * sr,
                  sy * cp * cr - cy * sp * sr])
    return {"translation": _points(i.position),
            "rotation": [*axis.tolist(), cy * cp * cr + sy * sp * sr],
            "scale": [i.scale] * 3}


def _normals(normals: np.ndarray, points: np.ndarray, triangles: np.ndarray) -> np.ndarray:
    """Unit normals, Y up; a vertex with none takes its triangle's."""
    out = _axes(normals)
    length = np.linalg.norm(out, axis=1)
    if (length < 1e-6).any():
        a, b, c = (points[triangles[:, k]] for k in range(3))
        face = np.zeros_like(out)
        face[triangles] = np.cross(b - a, c - a)[:, None]
        out = np.where((length < 1e-6)[:, None], face, out)
        length = np.linalg.norm(out, axis=1)
        out[length == 0] = (0.0, 1.0, 0.0)
        length[length == 0] = 1.0
    return out / length[:, None]


def _colour(mesh: Mesh, used: np.ndarray, blended: bool) -> Optional[np.ndarray]:
    """``COLOR_0``: the vertex colour, and a blend's weight in the alpha, which an opaque surface
    ignores; in the colour itself it would darken the picture in every viewer. One colour over a
    whole mesh is EverQuest's neutral grey, not a tint."""
    tinted = mesh.colour is not None and bool((mesh.colour != mesh.colour[0]).any())
    if not tinted and not blended:
        return None
    out = np.ones((len(used), 4))
    if tinted:
        assert mesh.colour is not None
        out = mesh.colour[used] / 255.0
        out[:, :3] = _linear(out[:, :3])
    if blended and mesh.blend is not None:
        out[:, 3] = mesh.blend[used]
    return np.rint(np.clip(out, 0.0, 1.0) * 0xFFFF).astype("<u2")


def _linear(colour: np.ndarray) -> np.ndarray:
    """sRGB, as pictures and EverQuest's colours are stored, to linear light."""
    return np.where(colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4)
