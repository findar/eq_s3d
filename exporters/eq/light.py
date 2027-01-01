"""
exporters/eq/light.py
---------------------
The light a dungeon's file holds. The RoF2 client works no wall's light out: it reads one
colour for each corner of a mesh from a ``.lit`` file beside it. Ours is the page's own sum
(``web/src/scene.ts``), worked out here once: the indoor sky by the way a corner's surface
faces, every lamp of the scene and the glow of every lava pool. See the design:
``docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md``, "What we write".

The sum is in linear light and is stored coded as a picture is (sRGB). The numbers below are
the page's; ``tests/test_file_light.py`` reads them out of ``scene.ts`` and compares.
"""

from __future__ import annotations

import struct
from typing import Dict, Iterable, List, NamedTuple, Tuple

import numpy as np

from scene import ADDS, Instance, Model, Scene, Volume

#: The indoor sky: the ambient light, and two lights from far off, as (colour as the page
#: writes it, strength, and for those two the way to them).
SKY_AMBIENT = (0x4A5566, 1.1)
SKY_DIRECTED = ((0xFFF0E0, 0.45, (300.0, 500.0, 400.0)),       # the sun
                (0x8090B0, 0.25, (-300.0, -200.0, 200.0)))     # the fill
#: A lamp's strength before its colour; it falls to nothing at its reach.
LAMP_INTENSITY = 2.0
#: A lava pool's lamp: its colour, how far over the surface it hangs, its reach by the pool's
#: half-diagonal and between two ends, and its strength, the square of the reach over this.
LAVA_COLOUR = 0xFF7A2A
LAVA_LIFT = 14.0
LAVA_REACH_PER_SIZE = 6.0
LAVA_REACH_MIN, LAVA_REACH_MAX = 120.0, 600.0
LAVA_REACH_SQUARED_PER_INTENSITY = 6.0

_WHITE = 255


class Lamp(NamedTuple):
    """A light that shines from a point. Its colour is linear light. ``inverse_square`` is
    the page's falloff for lava: its strength over the distance squared."""

    position: Tuple[float, float, float]
    colour: np.ndarray
    reach: float
    intensity: float
    inverse_square: bool = False


def srgb(linear: np.ndarray) -> np.ndarray:
    """Linear light coded as a picture is, 0 to 1; brighter than 1 stops at 1."""
    linear = np.clip(linear, 0.0, 1.0)
    return np.where(linear <= 0.0031308, linear * 12.92,
                    1.055 * np.maximum(linear, 1e-12) ** (1 / 2.4) - 0.055)


def _linear_of_hex(colour: int) -> np.ndarray:
    """A colour as the page writes it (``0x4a5566``, sRGB) as linear light."""
    coded = np.array([colour >> shift & 0xFF for shift in (16, 8, 0)]) / 255.0
    return np.where(coded <= 0.04045, coded / 12.92, ((coded + 0.055) / 1.055) ** 2.4)


def lava_lamps(volumes: Iterable[Volume]) -> List[Lamp]:
    """One lamp for each lava pool, as the page's ``lavaPoolLights`` hangs it, but with no
    limit on how many. A pool is laid as strips, ``lava_<n>_<k>``: one lamp for them all."""
    pools: Dict[str, List[Volume]] = {}
    for volume in volumes:
        if volume.kind == "lava":
            pools.setdefault("_".join(volume.name.split("_")[:2]), []).append(volume)
    colour = _linear_of_hex(LAVA_COLOUR)
    out = []
    for strips in pools.values():
        centres = np.array([v.centre for v in strips])
        halves = np.array([v.half_size for v in strips])
        areas = np.maximum(4.0 * halves[:, 0] * halves[:, 1], 1e-6)
        x, y = (areas @ centres[:, :2]) / areas.sum()
        span = (centres + halves).max(axis=0) - (centres - halves).min(axis=0)
        top = (centres[:, 2] + halves[:, 2]).max()
        reach = float(np.clip(np.hypot(span[0], span[1]) / 2 * LAVA_REACH_PER_SIZE,
                              LAVA_REACH_MIN, LAVA_REACH_MAX))
        out.append(Lamp((float(x), float(y), float(top) + LAVA_LIFT), colour, reach,
                        reach * reach / LAVA_REACH_SQUARED_PER_INTENSITY, inverse_square=True))
    return out


def lamps_of(scene: Scene) -> List[Lamp]:
    """Every light that shines on the scene's walls: its lamps, then its lava pools'."""
    own = [Lamp(light.position, np.asarray(light.colour), max(1.0, light.radius), LAMP_INTENSITY)
           for light in scene.lights]
    return own + lava_lamps(scene.volumes)


def light_at(positions: np.ndarray, normals: np.ndarray, lamps: Iterable[Lamp]) -> np.ndarray:
    """The linear light, (N, 3), on points (N, 3) of surfaces that face ``normals`` (N, 3):
    the sky's and each lamp's. A normal of no length faces nowhere and gets the ambient part.
    A lamp is summed only over the points its reach holds."""
    length = np.linalg.norm(normals, axis=1)
    normals = normals / np.where(length > 0, length, 1.0)[:, None]
    colour, strength = SKY_AMBIENT
    out = np.tile(_linear_of_hex(colour) * strength / np.pi, (len(positions), 1))
    for colour, strength, way in SKY_DIRECTED:
        facing = np.maximum(normals @ (np.asarray(way) / np.linalg.norm(way)), 0.0)
        out += facing[:, None] * (_linear_of_hex(colour) * strength / np.pi)

    by_x = np.argsort(positions[:, 0], kind="stable")
    sorted_x = positions[by_x, 0]
    for lamp in lamps:
        first, last = np.searchsorted(sorted_x, (lamp.position[0] - lamp.reach,
                                                 lamp.position[0] + lamp.reach))
        near = by_x[first:last]
        way = np.asarray(lamp.position) - positions[near]
        squared = np.einsum("ij,ij->i", way, way)
        inside = squared < lamp.reach ** 2
        near, way, squared = near[inside], way[inside], squared[inside]
        facing = np.einsum("ij,ij->i", way, normals[near]) / np.sqrt(np.maximum(squared, 1e-12))
        shine = np.maximum(facing, 0.0) * (1.0 - (squared / lamp.reach ** 2) ** 2) ** 2
        if lamp.inverse_square:
            shine /= np.maximum(squared, 0.01)
        out[near] += shine[:, None] * (lamp.colour * lamp.intensity / np.pi)
    return out


def glowing_corners(model: Model) -> np.ndarray:
    """Which of the model's vertices (N,) are corners of triangles only that shine by
    themselves: glowing ones, such as lava's, and a flame's, which adds its light. The page draws
    those at full strength."""
    glows = np.array([m.glows or m.surface == ADDS for m in model.materials]
                     + [False])                                         # -1, no material: last
    of_glowing = glows[model.mesh.material]
    out = np.zeros(len(model.mesh.positions), dtype=bool)
    out[model.mesh.triangles[of_glowing]] = True
    out[model.mesh.triangles[~of_glowing]] = False
    return out


def _standing(model: Model, instance: Instance) -> Tuple[np.ndarray, np.ndarray]:
    """The model's positions and normals where ``instance`` stands it: scaled, turned and
    moved as the walk gate and the client do."""
    from analyzer.footprints import _rotation

    turn = _rotation(instance.yaw, instance.pitch, instance.roll).T
    return (model.mesh.positions @ turn * instance.scale + np.asarray(instance.position),
            model.mesh.normals @ turn)


def _lit_file(colours: np.ndarray) -> bytes:
    """A ``.lit``: ``EQGP``, the count, then blue, green, red and alpha for each vertex.
    Alpha, the share of the sky's light the client adds, is 0: no sky reaches indoors."""
    out = np.zeros((len(colours), 4), dtype=np.uint8)
    out[:, :3] = colours[:, ::-1]
    return struct.pack("<4sI", b"EQGP", len(colours)) + out.tobytes()


def lit_files(scene: Scene, terrain_file: str) -> Dict[str, bytes]:
    """The scene's ``.lit`` files by their archive names: the terrain's, named as
    ``terrain_file``, and one for every object placed, named as the object."""
    models = {model.name: model for model in scene.models}
    names = [terrain_file.rpartition(".")[0]]
    worn = [scene.world]
    positions, normals = [scene.world.mesh.positions], [scene.world.mesh.normals]
    for instance in scene.instances:
        model = models[instance.model]
        at, facing = _standing(model, instance)
        names.append(instance.name)
        worn.append(model)
        positions.append(at)
        normals.append(facing)

    # Summed all at once, then cut back into a file a mesh.
    linear = light_at(np.concatenate(positions), np.concatenate(normals), lamps_of(scene))
    colours = np.rint(srgb(linear) * 255.0).astype(np.uint8)
    ends = np.cumsum([len(part) for part in positions])
    out = {}
    for name, model, part in zip(names, worn, np.split(colours, ends[:-1])):
        part[glowing_corners(model)] = _WHITE
        out[f"{name}.lit".lower()] = _lit_file(part)
    return out
