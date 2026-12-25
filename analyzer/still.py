"""
analyzer/still.py
-----------------
A still picture of a built zone, drawn from its ``.eqg`` with numpy and Pillow: no browser and
no window. A dungeon of the game client's own is drawn by the same code.

    zone = load("output/myzone.eqg")                    # or load_real("befallen")
    eye = stand(zone, x, y, floor_z)                    # None where a player can't stand
    draw(zone, eye, toward=(tx, ty, tz)).save("a.png")  # or open_views(zone, rng, 10) picks them

A real dungeon's pictures are its publisher's: a still of one goes into no repository, test or
page.

A still is the zone's own mesh in its own pictures, lit by one lamp beside the eye. A face seen
from behind is not drawn, as in the client, so a missing wall shows as void. It is for judging
shapes and surfaces side by side, not for judging light.

Left out: every placed model (ladders, doors, props), shadows, the zone's own lights, blending
of two pictures, animation (a liquid is its first frame, drawn solid) and texture filtering.
"""

from __future__ import annotations

import io
import math
import os
import random
from dataclasses import dataclass, replace
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image

from core.pfs import PfsArchive
from core.ter import PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BOUNDARY, TerFile
from core.wld import load_wld
from generators.routing import corridor_route
from generators.textures.dds import dds_alpha, dds_to_rgb

#: The eye over the floor: the walk gate's player is 6 u tall.
EYE = 5.5
#: The size of a still, width by height, and how wide the eye sees, in degrees.
SIZE = (1100, 690)
FIELD_OF_VIEW = 80.0
#: What shows where no face stops the look: the web viewer's near-black.
VOID_COLOUR = (9, 9, 15)
#: What is nearer the eye than this is not drawn.
NEAR = 0.3

#: A floor is looked for from this far over the height a place is said to have.
_FLOOR_SEARCH = 7.0
#: Level looks from an eye that say whether a player has room there, and how near a face may be.
_LOOKS_ROUND = 16
_BODY_ROOM = 4.0
#: An eye that sees this many faces from behind, level, is inside something solid. One is let by:
#: a lone face turned away is a fault of the mesh, not a rock round the eye.
_BEHIND_ALLOWED = 1
#: The lamp: beside the eye, to its left and above it.
_LAMP_LEFT, _LAMP_UP = 6.0, 4.0
#: The light a face gets with no lamp on it, what the lamp adds facing it, the distance at which
#: the lamp is half as bright, and a last lift. Flat enough that every surface reads.
_AMBIENT, _LAMP, _LAMP_REACH, _GAIN = 0.62, 0.5, 110.0, 1.12
#: Pixel and face pairs tested at once, which bounds the memory a still takes.
_AT_ONCE = 1_000_000
#: How far along its longest leg a corridor's eye is tried, in turn.
_ALONG_A_CORRIDOR = (0.25, 0.4, 0.55)
#: A room's eye stands this share of the way from its middle to its wall, and this far round from
#: the asked side, over this many tries.
_OUT_FROM_MIDDLE = (0.45, 0.8)
_TURN_ROUND = 0.5
_TRIES = 40

#: The dungeons of the game's first years that :func:`load_real` draws beside ours, by the name
#: of their archive: under a roof, and no town or palace.
REAL_DUNGEONS = (
    "befallen", "blackburrow", "charasis", "crystal", "dalnir", "droga", "frozenshadow",
    "gukbottom", "guktop", "hole", "kaesora", "kurn", "najena", "paw", "permafrost", "qcat",
    "runnyeye", "sebilis", "sleeper", "soldunga", "soldungb", "soltemple", "veeshan",
    "velketor", "warrens",
)
#: Their pictures (file names without the ending) that are water, slime or lava, or that a
#: surface under them wears: no player stands dry on those.
REAL_LIQUIDS = frozenset("""
    agua1 b1 bonesuwater1 caveuwater1 cw1 falls1 foam1 foambrikfalls1 frozuw1 grateb1 greenagua1
    greengoop1 gukfalls1 gukw5under1 kw1 lava001 lavafall1 marbund1 mosstilefalls1 oily1 pawund1
    pfalls1 redwat01 slime1 slime2trans slimefall1 stonefall1 underagua1 underlava1 underwater1
    undrtil1 unslwall1 veelava1 velavaf1 vewater1 w1 wafl1 watersur1 waterwall1 watrock1
    watwood1 wflr1 wguk1 wmarb1 wr1
""".split())

#: A face this flat is a floor to :func:`open_views` (the z of its normal).
_FLOOR_FLAT = 0.85
#: An open view's eye is this much over the floor point picked, give or take; it has a roof this
#: far over it; it is this far from every eye before it.
_OVER_POINT_SLACK = 0.5
_ROOF_OVER = (1.0, 60.0)
_EYES_APART = 15.0
#: An open view looks level along one of these many ways, along the longest line that is open
#: for a length within these bounds, and down this much (the z of a way one unit long).
_OPEN_LINE = (25.0, 160.0)
_LOOK_DOWN = 0.08
#: Floor points tried for each view asked for before :func:`open_views` gives up.
_TRIES_A_VIEW = 300


@dataclass(frozen=True)
class Zone:
    """The faces of a zone's mesh a player sees, each with its own corners, and the pictures on
    them. Leaves out hidden faces, wholly clear ones (a rail), faces with no area and every
    placed model (ladders, doors, props). A changed copy (:meth:`keep`, ``dataclasses.replace``)
    draws like the original."""

    corners: np.ndarray                 # (F, 3, 3), counter-clockwise from the front
    normals: np.ndarray                 # (F, 3, 3) the corners' normals, which light them
    uv: np.ndarray                      # (F, 3, 2), v down the picture's rows
    material: np.ndarray                # (F,) into ``pictures`` and ``names``
    pictures: Tuple[np.ndarray, ...]    # (H, W, 3) float32, 0 to 1
    names: Tuple[str, ...]              # the materials'

    @property
    def facing(self) -> np.ndarray:
        """(F, 3) each face's unit normal, out of its front."""
        out = np.cross(self.corners[:, 1] - self.corners[:, 0],
                       self.corners[:, 2] - self.corners[:, 0])
        return out / np.linalg.norm(out, axis=1)[:, None]

    @property
    def liquid(self) -> np.ndarray:
        """(F,) whether each face is a liquid's."""
        return np.array([name.startswith("liquid") for name in self.names], dtype=bool)[self.material]

    def keep(self, faces: np.ndarray) -> "Zone":
        """This zone with only ``faces`` (a mask or indices)."""
        return replace(self, corners=self.corners[faces], normals=self.normals[faces],
                       uv=self.uv[faces], material=self.material[faces])


@dataclass(frozen=True)
class Still:
    """A drawn picture, with what each pixel shows. Leaves out what :func:`draw` leaves out
    (ladders, doors, props, shadows)."""

    image: np.ndarray                   # (H, W, 3) uint8
    depth: np.ndarray                   # (H, W) how far ahead of the eye; inf where void
    face: np.ndarray                    # (H, W) the zone's face, -1 where void

    def save(self, path: str | Path) -> None:
        """Write the picture; the file's ending says the format."""
        Image.fromarray(self.image).save(path)


@dataclass(frozen=True)
class View:
    """A place to look from in a room or corridor, and a point to look toward. Leaves out what
    stands in the way: :func:`stand` does not look for ladders, doors or props."""

    place: str                          # the room's or corridor's id
    eye: Tuple[float, float, float]
    toward: Tuple[float, float, float]


# Loading
# ---------------------------------------------------------------------------

def load(eqg: str | Path) -> Zone:
    """The zone in the archive at ``eqg``. Leaves out the placed models (ladders, doors, props),
    lights, the second picture of a blend and every frame of an animation but the first."""
    path = Path(eqg)
    archive = PfsArchive.from_file(path)
    ter = TerFile.from_bytes(archive.get(f"ter_{path.stem}.ter"))

    pictures, names, hidden = [], [], []
    for material in ter.materials:
        file = next((p.value_s for p in material.properties
                     if p.name in (PROP_DIFFUSE, PROP_DIFFUSE1)), None)
        colour, alpha = _picture(archive.get(file)) if file else (np.zeros((1, 1, 3), np.uint8), 0)
        hidden.append(material.shader == SHADER_BOUNDARY or not np.any(alpha))
        pictures.append(colour.astype(np.float32) / 255)
        names.append(material.name)

    def columns(*wanted: str) -> np.ndarray:
        return np.stack([ter.column(name) for name in wanted], axis=1)

    triangles = columns("v1", "v2", "v3")
    material = ter.column("material")
    corners = columns("x", "y", "z")[triangles]
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                   corners[:, 2] - corners[:, 0]), axis=1)
    seen = (material >= 0) & ~np.array(hidden + [True])[material] & (area > 1e-6)
    zone = Zone(corners, columns("nx", "ny", "nz")[triangles], columns("u", "v")[triangles],
                material, tuple(pictures), tuple(names))
    return zone.keep(seen)


def _picture(data: bytes) -> Tuple[np.ndarray, np.ndarray]:
    """A DDS file's colour (H, W, 3) and alpha. The kind a build writes is read directly, which
    Pillow does a pixel at a time."""
    try:
        colour = dds_to_rgb(data)
    except ValueError:
        pixels = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"))
        return pixels[..., :3], pixels[..., 3]
    alpha = dds_alpha(data)
    return colour, np.uint8(255) if alpha is None else alpha


def load_real(name: str, folder: str | Path | None = None) -> Zone:
    """The dungeon of the client's ``<name>.s3d``, faces turned as ours are and named by their
    picture's file, a liquid's with ``liquid_`` before it. ``folder`` is the client's, by
    default the environment's ``EQ_PATH``. Leaves out invisible and see-through faces, every
    placed model (ladders, doors, props), lights and every frame of an animation but the first.
    Raises where the folder, the archive or a picture is missing."""
    folder = folder or os.environ.get("EQ_PATH")
    if not folder:
        raise FileNotFoundError(f"EQ_PATH is not set: it names the folder of the game client "
                                f"that {name}.s3d is read from")
    path = Path(folder) / f"{name}.s3d"
    if not path.is_file():
        raise FileNotFoundError(f"no {path}: EQ_PATH must name the folder of the game client")
    archive = PfsArchive.from_file(path)
    meshes = load_wld(archive.get(f"{name}.wld")).meshes

    numbers: dict = {}                              # a picture's file -> its material here
    corners, uv, material = [], [], []
    for mesh in meshes:
        if not mesh.uvs or not mesh.polygon_textures:
            continue                                # carries nothing to see
        drawn = []                                  # the mesh's materials -> ours, or -1
        for worn in mesh.materials:
            hidden = worn.invisible or worn.see_through or worn.picture is None
            drawn.append(-1 if hidden else numbers.setdefault(worn.picture, len(numbers)))
        mine = np.array(drawn + [-1])[np.minimum(mesh.polygon_textures, len(drawn))]
        # The client winds its faces the other way round from ours.
        triangles = np.array([polygon[:3] for polygon in mesh.polygons])[mine >= 0][:, ::-1]
        corners.append(np.array(mesh.vertices, dtype=float)[triangles])
        uv.append(np.array(mesh.uvs, dtype=float)[triangles])
        material.append(mine[mine >= 0])

    pictures, names = [], []
    for file in numbers:
        data = archive.get(file)
        if data is None:
            raise FileNotFoundError(f"{path} has no picture {file}")
        pictures.append(_picture(data)[0].astype(np.float32) / 255)
        liquid = Path(file).stem in REAL_LIQUIDS
        names.append(f"liquid_{file}" if liquid else file)

    corners, uv, material = np.concatenate(corners), np.concatenate(uv), np.concatenate(material)
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    length = np.linalg.norm(normal, axis=1)
    whole = length > 1e-6
    normal = normal[whole] / length[whole][:, None]
    return Zone(corners[whole], np.repeat(normal[:, None], 3, axis=1), uv[whole],
                material[whole], tuple(pictures), tuple(names))


# Where a player can stand
# ---------------------------------------------------------------------------

def cast(zone: Zone, origin: np.ndarray, direction: np.ndarray) -> Tuple[float, float]:
    """Along one ray (``direction`` of length 1), how far the nearest face turned to it is and the
    nearest turned away; inf where there is none. Every face given counts, liquids too."""
    if not len(zone.corners):
        return math.inf, math.inf
    corner = zone.corners[:, 0]
    side1, side2 = zone.corners[:, 1] - corner, zone.corners[:, 2] - corner
    across = np.cross(direction, side2)
    det = np.einsum("ij,ij->i", side1, across)
    crosses = np.abs(det) > 1e-12
    inverse = np.where(crosses, 1.0 / np.where(crosses, det, 1.0), 0.0)
    from_corner = origin - corner
    u = np.einsum("ij,ij->i", from_corner, across) * inverse
    q = np.cross(from_corner, side1)
    v = (q @ direction) * inverse
    t = np.einsum("ij,ij->i", side2, q) * inverse
    hit = crosses & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-3)
    front = hit & (det > 0)
    back = hit & (det < 0)
    return (float(t[front].min()) if front.any() else math.inf,
            float(t[back].min()) if back.any() else math.inf)


def stand(zone: Zone, x: float, y: float, floor_z: float) -> Optional[np.ndarray]:
    """The eye of a player standing at (x, y) on the floor nearest under ``floor_z``, or None where
    they can't: no floor, against a face, inside something solid, or under a liquid. It knows
    the mesh only, so it does not ask whether the place can be walked to, and it leaves out
    ladders, doors and props."""
    liquid = zone.liquid
    dry = zone.keep(~liquid)
    start = np.array([x, y, floor_z + _FLOOR_SEARCH], dtype=float)
    down, under = cast(dry, start, np.array([0.0, 0.0, -1.0]))
    if not math.isfinite(down) or under < down:
        return None
    eye = start - (0.0, 0.0, down - EYE)
    behind = 0
    for turn in np.linspace(0, 2 * math.pi, _LOOKS_ROUND, endpoint=False):
        front, back = cast(dry, eye, np.array([math.cos(turn), math.sin(turn), 0.0]))
        behind += back < front
        if front < _BODY_ROOM:
            return None
    if behind > _BEHIND_ALLOWED:
        return None
    if min(cast(zone.keep(liquid), eye, np.array([0.0, 0.0, 1.0]))) < math.inf:
        return None                                     # a liquid's surface is over the eye
    return eye


# Drawing
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class _Camera:
    """The eye with its three directions, and the lens: pixels for one unit at one unit off."""

    eye: np.ndarray
    right: np.ndarray
    up: np.ndarray
    ahead: np.ndarray
    focal: float
    width: int
    height: int

    @classmethod
    def toward(cls, eye: np.ndarray, point: np.ndarray, size: Tuple[int, int],
               field_of_view: float) -> "_Camera":
        width, height = size
        ahead = point - eye
        ahead = ahead / np.linalg.norm(ahead)
        right = np.cross(ahead, (0.0, 0.0, 1.0))
        if np.linalg.norm(right) < 1e-6:                # straight up or down
            right = np.cross(ahead, (0.0, 1.0, 0.0))
        right = right / np.linalg.norm(right)
        focal = width / 2 / math.tan(math.radians(field_of_view / 2))
        return cls(eye, right, np.cross(right, ahead), ahead, focal, width, height)

    def project(self, points: np.ndarray) -> np.ndarray:
        """Each point (..., 3) as (column * depth, row * depth, depth), which stays straight
        through the eye's own plane, so no face has to be cut before it is drawn."""
        seen = points - self.eye
        depth = seen @ self.ahead
        return np.stack([self.focal * (seen @ self.right) + self.width / 2 * depth,
                         -self.focal * (seen @ self.up) + self.height / 2 * depth,
                         depth], axis=-1)


def _pixel_boxes(camera: _Camera, projected: np.ndarray) -> np.ndarray:
    """(F, 4) the first and one past the last column and row each face can cover: the box round
    its corners and the points where its sides cross the near plane."""
    start, end = projected, np.roll(projected, -1, axis=1)
    depth_from, depth_to = start[..., 2], end[..., 2]
    crossing = (depth_from >= NEAR) != (depth_to >= NEAR)
    share = (NEAR - depth_from) / np.where(crossing, depth_to - depth_from, 1.0)
    cut = start + (end - start) * share[..., None]
    points = np.concatenate([projected, cut], axis=1)                   # (F, 6, 3)
    there = np.concatenate([projected[..., 2] >= NEAR, crossing], axis=1)
    pixel = points[..., :2] / np.where(there, points[..., 2], 1.0)[..., None]
    low = np.where(there[..., None], pixel, np.inf).min(axis=1)
    high = np.where(there[..., None], pixel, -np.inf).max(axis=1)
    edge = np.array([camera.width, camera.height])
    low = np.clip(np.floor(low), 0, edge)
    high = np.clip(np.ceil(high), 0, edge)
    return np.concatenate([low, high], axis=1).astype(np.int64)


def _nearest_faces(camera: _Camera, zone: Zone) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For every pixel, row by row: how far the nearest face turned to the eye is (inf for none),
    which face it is (-1), and that face's matrix, which takes a pixel to its corners' weights."""
    turned = np.einsum("ij,ij->i", camera.eye - zone.corners[:, 0], zone.facing) > 0
    projected = camera.project(zone.corners)
    in_front = (projected[..., 2] >= NEAR).any(axis=1)
    matrix = projected.transpose(0, 2, 1)               # corners as columns
    solvable = np.abs(np.linalg.det(matrix)) > 1e-9     # not seen edge on
    boxes = _pixel_boxes(camera, projected)
    across, down = boxes[:, 2] - boxes[:, 0], boxes[:, 3] - boxes[:, 1]
    faces = np.nonzero(turned & in_front & solvable & (across > 0) & (down > 0))[0]
    inverse = np.zeros_like(matrix)
    inverse[faces] = np.linalg.inv(matrix[faces])

    depth = np.full(camera.width * camera.height, np.inf)
    owner = np.full(camera.width * camera.height, -1, dtype=np.int64)
    pairs = across[faces] * down[faces]
    batch = (np.cumsum(pairs) - pairs) // _AT_ONCE
    for some in np.split(faces, np.nonzero(np.diff(batch))[0] + 1):
        count = across[some] * down[some]
        face = np.repeat(some, count)
        k = np.arange(len(face)) - np.repeat(np.cumsum(count) - count, count)
        column = boxes[face, 0] + k % across[face]
        row = boxes[face, 1] + k // across[face]
        weight = _weights(inverse, face, column, row)
        total = weight.sum(axis=1)                      # one over the depth
        inside = (total > 0) & (weight >= -1e-6 * total[:, None]).all(axis=1) & (total <= 1 / NEAR)
        face, pixel = face[inside], (row * camera.width + column)[inside]
        far = 1.0 / total[inside]
        nearer = far < depth[pixel]
        face, pixel, far = face[nearer], pixel[nearer], far[nearer]
        np.minimum.at(depth, pixel, far)
        won = far == depth[pixel]
        owner[pixel[won]] = face[won]
    return depth, owner, inverse


def _weights(inverse: np.ndarray, face: np.ndarray, column: np.ndarray,
             row: np.ndarray) -> np.ndarray:
    """(N, 3) each corner's weight over the depth, at the middle of each pixel."""
    at = np.stack([column + 0.5, row + 0.5, np.ones(len(face))], axis=1)
    return np.einsum("nij,nj->ni", inverse[face], at)


def draw(zone: Zone, eye: Sequence[float], toward: Sequence[float],
         size: Tuple[int, int] = SIZE, field_of_view: float = FIELD_OF_VIEW) -> Still:
    """The still of ``size`` (width, height) seen from ``eye`` looking at ``toward``. Leaves out
    ladders, doors, props and every other placed model, shadows, the zone's lights and
    see-through surfaces (a liquid is drawn solid)."""
    camera = _Camera.toward(np.asarray(eye, float), np.asarray(toward, float), size, field_of_view)
    depth, owner, inverse = _nearest_faces(camera, zone)
    image = np.empty((len(owner), 3), dtype=np.uint8)
    image[:] = VOID_COLOUR

    pixel = np.nonzero(owner >= 0)[0]
    face = owner[pixel]
    weight = _weights(inverse, face, pixel % camera.width, pixel // camera.width)
    weight /= weight.sum(axis=1)[:, None]

    def between(corner_values: np.ndarray) -> np.ndarray:
        return np.einsum("ni,nij->nj", weight, corner_values[face])

    point, uv, normal = between(zone.corners), between(zone.uv), between(zone.normals)
    colour = np.empty((len(pixel), 3), dtype=np.float32)
    material = zone.material[face]
    for number in np.unique(material):                  # a handful: one look-up each
        mine = material == number
        picture = zone.pictures[number]
        rows, columns = picture.shape[:2]
        colour[mine] = picture[np.floor(uv[mine, 1] * rows).astype(np.int64) % rows,
                               np.floor(uv[mine, 0] * columns).astype(np.int64) % columns]
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-6)[:, None]
    lamp = camera.eye - _LAMP_LEFT * camera.right + (0.0, 0.0, _LAMP_UP) - point
    far = np.linalg.norm(lamp, axis=1)
    facing = np.clip((normal * lamp).sum(axis=1) / np.maximum(far, 1e-6), 0, 1)
    light = _AMBIENT + _LAMP * facing / (1 + (far / _LAMP_REACH) ** 2)
    image[pixel] = (np.clip(colour * light[:, None] * _GAIN, 0, 1) * 255).astype(np.uint8)

    shape = (camera.height, camera.width)
    return Still(image.reshape(*shape, 3), depth.reshape(shape), owner.reshape(shape).astype(np.int32))


# A zone's views
# ---------------------------------------------------------------------------

def views(zone: Zone, spec, rng: random.Random) -> List[View]:
    """Each room of ``spec`` from two ends and each corridor from one, at eye height, in the
    spec's order. A place with nowhere to stand has fewer views, or none. ``rng`` picks where
    the eye stands. Leaves out ladders, doors and props, so an eye may stand inside one."""
    out: List[View] = []
    for room in spec.rooms:
        out.extend(_room_views(zone, room, rng))
    rooms = {room.id: room for room in spec.rooms}
    for corridor in spec.corridors:
        view = _corridor_view(zone, corridor, rooms)
        if view is not None:
            out.append(view)
    return out


def _view(place: str, eye: np.ndarray, toward: Sequence[float]) -> View:
    return View(place, tuple(float(v) for v in eye), tuple(float(v) for v in toward))


def _room_views(zone: Zone, room, rng: random.Random) -> List[View]:
    """The room seen from two opposite ends, each look through its middle and a little down.
    Leaves out an end with nowhere to stand (ladders, doors and props are not looked for)."""
    out = []
    side = rng.uniform(0, 2 * math.pi)
    for half in (0.0, math.pi):
        for _ in range(_TRIES):
            turn = side + half + rng.uniform(-_TURN_ROUND, _TURN_ROUND)
            share = rng.uniform(*_OUT_FROM_MIDDLE)
            eye = stand(zone, room.center_x + math.cos(turn) * room.width / 2 * share,
                        room.center_y + math.sin(turn) * room.depth / 2 * share, room.floor_z)
            if eye is not None:
                out.append(_view(room.id, eye, (2 * room.center_x - eye[0],
                                                2 * room.center_y - eye[1], eye[2] - 1.5)))
                break
    return out


def _corridor_view(zone: Zone, corridor, rooms) -> Optional[View]:
    """The corridor's longest leg, looked along from near its start. Leaves out the other legs,
    and ladders, doors and props."""
    points = np.array(corridor_route(corridor, rooms).waypoints, dtype=float)[:, :2]
    if len(points) < 2:
        return None
    legs = np.linalg.norm(np.diff(points, axis=0), axis=1)
    longest = int(legs.argmax())
    start, end = points[longest], points[longest + 1]
    before, total = legs[:longest].sum(), legs.sum()
    for share in _ALONG_A_CORRIDOR:
        way = (before + legs[longest] * share) / max(total, 1e-6)  # of the whole route's rise
        floor = corridor.from_z + (corridor.to_z - corridor.from_z) * way
        eye = stand(zone, *(start + (end - start) * share), floor)
        if eye is not None:
            return _view(corridor.id, eye, (end[0], end[1], eye[2] - 1.0))
    return None


# Views chosen by the ground alone
# ---------------------------------------------------------------------------

def open_views(zone: Zone, rng: random.Random, count: int) -> List[View]:
    """Up to ``count`` views chosen with no spec, so a built zone and a real one are chosen for
    alike: an eye over a dry floor picked by area, under a roof, away from every eye before it,
    looking along the longest open line. The same ``rng`` gives the same views; a zone with too
    few such places gives fewer. Leaves out ladders, doors and props, so an eye may stand
    inside one."""
    floors = zone.corners[(zone.facing[:, 2] > _FLOOR_FLAT) & ~zone.liquid]
    areas = np.linalg.norm(np.cross(floors[:, 1] - floors[:, 0],
                                    floors[:, 2] - floors[:, 0]), axis=1)
    so_far = np.cumsum(areas)
    out: List[View] = []
    for _ in range(_TRIES_A_VIEW * count if len(floors) else 0):
        if len(out) == count:
            break
        face = floors[np.searchsorted(so_far, rng.random() * so_far[-1])]
        eye = _open_eye(zone, _point_on(face, rng), [view.eye for view in out])
        if eye is None:
            continue
        toward = _longest_open(zone, eye)
        if toward is not None:
            out.append(_view(f"view_{len(out) + 1:02d}", eye, toward))
    return out


def _point_on(triangle: np.ndarray, rng: random.Random) -> np.ndarray:
    """A point of the (3, 3) triangle, any part as likely as another."""
    a, b = rng.random(), rng.random()
    if a + b > 1:
        a, b = 1 - a, 1 - b
    return triangle[0] + a * (triangle[1] - triangle[0]) + b * (triangle[2] - triangle[0])


def _open_eye(zone: Zone, point: np.ndarray, taken: Sequence) -> Optional[np.ndarray]:
    """The eye of a player on the floor at ``point``, or None where they can't stand on that very
    floor, no roof is over them, or an eye in ``taken`` is near."""
    eye = stand(zone, *point)
    if eye is None or abs(eye[2] - EYE - point[2]) > _OVER_POINT_SLACK:
        return None
    if not _ROOF_OVER[0] < cast(zone, eye, np.array([0.0, 0.0, 1.0]))[0] < _ROOF_OVER[1]:
        return None
    if any(np.linalg.norm(eye - other) < _EYES_APART for other in taken):
        return None
    return eye


def _longest_open(zone: Zone, eye: np.ndarray) -> Optional[np.ndarray]:
    """A point to look toward from ``eye``: along the level line that runs farthest before a
    face, of those neither too short nor too long, and a little down. None where there is none."""
    lines = []
    for turn in np.linspace(0, 2 * math.pi, _LOOKS_ROUND, endpoint=False):
        far = cast(zone, eye, np.array([math.cos(turn), math.sin(turn), 0.0]))[0]
        if _OPEN_LINE[0] < far < _OPEN_LINE[1]:
            lines.append((far, turn))
    if not lines:
        return None
    turn = max(lines)[1]
    return eye + 20.0 * np.array([math.cos(turn), math.sin(turn), -_LOOK_DOWN])

