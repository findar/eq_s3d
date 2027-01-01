"""
scene/types.py
--------------
The scene's data classes. Two are equal when every value is, arrays to the last bit.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

Vec3 = Tuple[float, float, float]

#: An EverQuest unit is a foot: the walk gate's player is 6 of them tall
#: (``AgentModel.player_height``), 1.83 m here, the height of the body engines give a player.
METRES_PER_UNIT = 0.3048

# How a material's surface is drawn (``Material.surface``).
OPAQUE = "opaque"
CUTOUT = "cutout"               # each texel is drawn or not, by its alpha: leaves, a banner
SEE_THROUGH = "see_through"     # blended over what is behind it, by its alpha: water
ADDS = "adds"                   # its light, by its alpha, added to what is behind it: a flame
HIDDEN = "hidden"               # never drawn, only collided with

SURFACES = (OPAQUE, CUTOUT, SEE_THROUGH, ADDS, HIDDEN)

#: How a model copied from an EverQuest install, and its pictures, were named (the stock
#: importer, deleted in S-465). Only a build saved before asset packs holds any.
STOCK_FILE = "stock_"


def stock_name(name: str) -> bool:
    """Whether ``name`` (a model's, or an archive entry's) is one the stock importer gave to
    art copied from EverQuest. No export hands such art on."""
    return name.lower().startswith(STOCK_FILE)


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return (isinstance(a, np.ndarray) and isinstance(b, np.ndarray) and a.dtype == b.dtype
                and a.shape == b.shape and a.tobytes() == b.tobytes())
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a) == list(b) and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and type(a) is type(b):
        return len(a) == len(b) and all(map(_same, a, b))
    return bool(a == b)


class _Data:
    """Equality for a dataclass that holds arrays, which the generated one can't compare."""

    def __eq__(self, other: object) -> bool:
        return type(self) is type(other) and _same(vars(self), vars(other))

    __hash__ = None  # type: ignore[assignment]


@dataclass(eq=False)
class Mesh(_Data):
    """N vertices and M triangles. Positions keep the generator's 64 bits; an exporter narrows."""

    positions: np.ndarray                   # (N, 3) float64
    normals: np.ndarray                     # (N, 3) float64
    uv: np.ndarray                          # (N, 2) float64: v grows down the texture's rows
    triangles: np.ndarray                   # (M, 3) int32, counter-clockwise from the front
    material: np.ndarray                    # (M,) int32: into the model's materials, -1 none
    solid: np.ndarray                       # (M,) bool: whether a player collides with it
    uv2: Optional[np.ndarray] = None        # (N, 2) float64
    colour: Optional[np.ndarray] = None     # (N, 4) uint8 RGBA; None is white
    #: (N,) float64: how much of the material's ``texture`` shows against its ``second``, 1 all
    #: of it. Means nothing on a triangle whose material has no second texture.
    blend: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        for name, kind in (("positions", np.float64), ("normals", np.float64),
                           ("uv", np.float64), ("triangles", np.int32), ("material", np.int32),
                           ("solid", np.bool_), ("uv2", np.float64), ("colour", np.uint8),
                           ("blend", np.float64)):
            value = getattr(self, name)
            if value is not None:
                setattr(self, name, np.asarray(value, dtype=kind))


@dataclass(eq=False)
class Texture(_Data):
    """A picture, by a name materials use. An animated one names its loop's pictures, itself
    first, each a texture of the scene."""

    name: str
    pixels: np.ndarray                      # (H, W, 4) uint8 RGBA, top row first
    frames: Tuple[str, ...] = ()
    frame_ms: int = 0
    extras: Dict[str, dict] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.frames = tuple(self.frames)


@dataclass(eq=False)
class Material(_Data):
    """A surface. With a ``second`` texture, ``Mesh.blend`` mixes the two at each vertex."""

    name: str
    texture: Optional[str] = None           # a texture's name in ``Scene.textures``
    second: Optional[str] = None
    surface: str = OPAQUE                   # one of SURFACES
    glows: bool = False
    extras: Dict[str, dict] = field(default_factory=dict)


@dataclass(eq=False)
class Model(_Data):
    """A mesh with its materials. ``kind`` says what it is: ``world`` (the zone itself),
    ``tree``, ``structure``, ``prop``, ``ladder`` or ``door``."""

    name: str
    kind: str
    mesh: Mesh
    materials: List[Material] = field(default_factory=list)
    extras: Dict[str, dict] = field(default_factory=dict)


@dataclass(eq=False)
class Instance(_Data):
    """One model standing in the zone: scaled, turned by ``roll`` about X, then ``pitch`` about Y,
    then ``yaw`` about Z, then moved."""

    name: str
    model: str                              # a model's name
    position: Vec3
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    scale: float = 1.0
    extras: Dict[str, dict] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.position = _vec3(self.position)


@dataclass(eq=False)
class Light(_Data):
    """A point light."""

    name: str
    position: Vec3
    colour: Vec3                            # red, green, blue, each 0 to 1, linear light
    radius: float
    extras: Dict[str, dict] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.position, self.colour = _vec3(self.position), _vec3(self.colour)


@dataclass(eq=False)
class Volume(_Data):
    """An upright box that is something to be in: ``kind`` is ``water``, ``lava``, ``ice``,
    ``pvp``, ``zoneline`` or ``generic``."""

    name: str
    kind: str
    centre: Vec3
    half_size: Vec3

    def __post_init__(self) -> None:
        self.centre, self.half_size = _vec3(self.centre), _vec3(self.half_size)


@dataclass(eq=False)
class Marker(_Data):
    """A named point: ``kind`` is ``safe_point`` (where a player arrives), ``gate`` (a locked
    door), ``key`` (what opens it) or ``poi``. ``data`` is what else is known of it, as JSON."""

    name: str
    kind: str
    position: Vec3
    data: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.position = _vec3(self.position)


@dataclass(eq=False)
class Scene(_Data):
    """Everything a build made. A model may have no instance (a door is a game server's to
    hang), and a texture may be used by no material. Lists are in the order exports write."""

    name: str
    world: Model                            # the zone's own mesh, at the origin
    models: List[Model] = field(default_factory=list)
    instances: List[Instance] = field(default_factory=list)
    lights: List[Light] = field(default_factory=list)
    volumes: List[Volume] = field(default_factory=list)
    markers: List[Marker] = field(default_factory=list)
    textures: Dict[str, Texture] = field(default_factory=dict)      # by name


def _vec3(v: Any) -> Vec3:
    x, y, z = v
    return float(x), float(y), float(z)
