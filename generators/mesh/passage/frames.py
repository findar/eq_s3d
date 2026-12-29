"""The frames of a long passage: a modifier over its whole length (step 497).

Its functions: ``_add_passage_frames``, which ``add_corridor`` calls once the passage stands.
Where the frames stand is ``shapes.passage_frames``'s; here is what each is built of and how it
wears its picture.

A frame is the faces a player sees and no more: its backs, feet and head end on the passage's own
planes. A face that ran on past them would show in whatever stands behind: a stair tower's well
shares its passage's wall, and a room's wall can stand 0.5 behind one.

Inside one frame a point is (along, aside, up): along the passage from the frame's middle, aside
from the passage's middle line, and up from its floor.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it
imports the generator's names inside its bodies, when they run.
``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Tuple

if TYPE_CHECKING:
    from ...shapes.passage_frames import PassageFrame
    from ...zone_spec import CorridorSpec, ZoneSpec

AHEAD, ASIDE, UP = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
DOWN = (0.0, 0.0, -1.0)


def _add_passage_frames(mb, cor: CorridorSpec, spec: ZoneSpec, passage) -> None:
    """Build the corridor's frames, but for one that would stand in a cave's mouth."""
    if not passage.frames:
        return
    from ..bridges import _normal
    material = mb.material_id(spec.materials[cor.frames])
    strip = _strip_of(cor.frames)
    for frame in passage.frames:
        faces = _frame_faces(frame, strip)
        if _in_a_mouth(frame, faces, passage):
            continue
        for corners, uvs in faces:
            mb._add_face(corners, uvs, _normal(corners), material)


def _in_a_mouth(frame: "PassageFrame", faces: list, passage) -> bool:
    """Whether any of ``frame``'s ``faces`` stands where a cave's mouth leans out from the
    passage (S-505-Req-2): its sides don't run along the passage there, so a post would leave a
    slot behind it."""
    for mouth in passage.mouths.values():
        site = getattr(mouth, "site", None)
        if site is None or site.back is None:
            continue
        plan = site.plan
        if frame.along_x != (plan.axis == 0):
            continue
        back = max(-plan.inward * (point[plan.axis] - plan.plane) for point in site.back)
        if any(0.0 <= -plan.inward * (corner[plan.axis] - plan.plane) < back + 0.01
               for corners, _uvs in faces for corner in corners):
            return True
    return False


# Their pictures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class _Strip:
    """A strip of a picture laid along a part: pieces ``along`` pixels long from the pixel
    ``start``, over the rows ``low`` to ``high``. Whole pieces are fitted to each part, each about
    ``length`` units long (a human's). With no ``length`` the whole 256 pixels of the picture
    are as long as ``widths`` times the face is wide."""

    low: float
    high: float
    along: float
    length: float = 0.0
    widths: float = 0.0
    start: float = 0.0
    head: Tuple[float, float] = ()      # the rows a head is laid from, where it has its own

    def of_head(self) -> "_Strip":
        """The strip a head is laid from."""
        return replace(self, low=self.head[0], high=self.head[1]) if self.head else self

    def uv(self, run, total, across, wide, scale):
        """The picture's point ``run`` along a part ``total`` long and ``across`` a face ``wide``
        wide, on a passage ``scale`` times a human's."""
        length = self.length * scale or self.widths * wide * self.along / 256
        pieces = max(1, round(total / length))
        return ((self.start + run / total * pieces * self.along) / 256,
                (self.low + (self.high - self.low) * across / wide) / 256)


def _strip_of(material: str) -> _Strip:
    """How a frame of ``material`` wears its picture. The numbers are the texture sheet's."""
    from ...shapes.passage_frames import TIMBER
    from ...textures.recipes import resolve
    from ...textures.sheet import load_sheet
    numbers = load_sheet()["passage_frame"]
    if material == TIMBER:
        # One plank of the picture the rails wear too. Its recipe is only a stand-in's and says
        # dressed stone, so timber is told by its name.
        plank = load_sheet()["rail"]
        first, last = plank["plank_along"]
        low, high = plank["plank_across"]
        return _Strip(low, high, last - first, numbers["plank_length"], start=first)
    recipe = resolve(material)
    frame = None if recipe is None else recipe.params.get("frame")
    if frame:
        low, high = frame["strips"]["jamb"]
        return _Strip(low, high, frame["along"], numbers["stone_length"],
                      head=tuple(frame["strips"]["head"]))
    if recipe is not None and recipe.family == "trim":
        # A moulded band, as iron's riveted one, keeps the shape it has on a door.
        low, high = numbers["band_across"]
        return _Strip(low, high, numbers["band_along"], widths=recipe.params["length"])
    low, high = numbers["block_across"]
    return _Strip(low, high, numbers["block_along"], numbers["block_length"])


# Their shapes
# ---------------------------------------------------------------------------

class _FrameFaces:
    """The faces of one frame as they are made: ``out`` holds each as (corners, uvs) in the
    world, its corners going counter-clockwise as a player sees it."""

    def __init__(self, frame: PassageFrame, strip: _Strip):
        self.frame, self.strip, self.out = frame, strip, []

    def add(self, points, toward, along, across, triangles=None, spans=None):
        """The flat face over ``points``, seen from ``toward``. Its picture runs along the
        direction ``along`` and covers the face in the direction ``across``; with ``spans`` the
        face shows its part of a picture laid from the first of them to the second.
        ``triangles`` cuts a face that isn't convex, as lists of its points."""
        runs, sides = ([sum(p[i] * way[i] for i in range(3)) for p in points]
                       for way in (along, across))
        first_run, total = min(runs), max(runs) - min(runs)
        first_side, wide = min(sides), max(sides) - min(sides)
        if spans:
            first_side, wide = spans[0], spans[1] - spans[0]
        uvs = [self.strip.uv(run - first_run, total, side - first_side, wide, self.frame.scale)
               for run, side in zip(runs, sides)]
        world = [self._world(point) for point in points]
        seen = toward if self.frame.along_x else (-toward[1], toward[0], toward[2])
        for part in triangles or (tuple(range(len(points))),):
            if _faces_away([world[i] for i in part[:3]], seen):
                part = part[::-1]
            self.out.append(([world[i] for i in part], [uvs[i] for i in part]))

    def _world(self, point):
        """The world's point for (along, aside, up) of the frame."""
        along, aside, up = point
        f = self.frame
        if f.along_x:
            return (f.x + along, f.y + aside, f.z + up)
        return (f.x - aside, f.y + along, f.z + up)


def _faces_away(triangle, seen) -> bool:
    """Whether the triangle's corners go round the wrong way for a player looking from
    ``seen``."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = triangle
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    return ((uy * vz - uz * vy) * seen[0] + (uz * vx - ux * vz) * seen[1]
            + (ux * vy - uy * vx) * seen[2]) < 0


def _frame_faces(frame: PassageFrame, strip: _Strip) -> list:
    """The faces of one frame: a pair of timber props, or two stone jambs on foot blocks under a
    head."""
    faces = _FrameFaces(frame, strip)
    if frame.timber:
        _add_props(faces)
        return faces.out
    k = frame.scale
    block, jamb_reach = 1.6 * k, 1.3 * k
    shoulder = block + 0.5 * k
    for side in (-1, 1):
        _add_foot_block(faces, side, block, shoulder, jamb_reach)
        _add_jamb(faces, side, jamb_reach, 1.4 * k, shoulder, _clear_height(frame))
    _add_head(faces, jamb_reach)
    return faces.out


def _clear_height(frame: PassageFrame) -> float:
    """The headroom under ``frame``."""
    from ...shapes.passage_frames import HEADROOM_H
    return HEADROOM_H * 6.0 * frame.scale


def _add_jamb(faces: _FrameFaces, side, reach, jamb, low, high) -> None:
    """What stands against the wall on ``side`` (-1 or 1) from ``low`` to ``high``, ``jamb`` out
    from it and ``reach`` either side of the frame's middle: its two sides and its front."""
    wall = side * faces.frame.half
    edge = side * (faces.frame.half - jamb)
    upright = high - low > jamb
    for a in (-reach, reach):
        faces.add([(a, edge, low), (a, wall, low), (a, wall, high), (a, edge, high)],
                  (a, 0.0, 0.0), UP if upright else ASIDE, ASIDE if upright else UP)
    tall = high - low > 2 * reach
    faces.add([(-reach, edge, low), (reach, edge, low), (reach, edge, high), (-reach, edge, high)],
              (0.0, -side, 0.0), UP if tall else AHEAD, AHEAD if tall else UP)


def _add_foot_block(faces: _FrameFaces, side, high, shoulder, jamb_reach) -> None:
    """The block a stone jamb stands on, ``high`` tall, and its top sloped up to ``shoulder``
    where the jamb starts. A flat top would be a ledge: low enough for the walk gate to step
    onto, and a line on the player's map."""
    k = faces.frame.scale
    half = faces.frame.half
    reach, jamb = 1.6 * k, 1.5 * k
    _add_jamb(faces, side, reach, jamb, 0.0, high)
    outer, inner = side * (half - jamb), side * (half - 1.4 * k)
    for a, b in ((-reach, -jamb_reach), (reach, jamb_reach)):
        faces.add([(a, outer, high), (a, side * half, high), (b, side * half, shoulder),
                   (b, inner, shoulder)], (a, 0.0, 1.0), ASIDE, UP, spans=(0.0, shoulder))
    faces.add([(-reach, outer, high), (reach, outer, high), (jamb_reach, inner, shoulder),
               (-jamb_reach, inner, shoulder)], (0.0, -side, 1.0), AHEAD, UP, spans=(0.0, shoulder))


def _add_head(faces: _FrameFaces, reach) -> None:
    """A stone frame's head: a low arch of three straight runs from jamb to jamb, filled up to
    the roof, ``reach`` either side of the frame's middle."""
    frame = faces.frame
    k, w, clear = frame.scale, frame.half, _clear_height(frame)
    faces.strip = faces.strip.of_head()
    crown = frame.height - 1.7 * k
    outline = [(-w, clear), (-w + 1.4 * k, clear), (-w + 3.8 * k, crown), (w - 3.8 * k, crown),
               (w - 1.4 * k, clear), (w, clear), (w, frame.height), (-w, frame.height)]
    # its two faces, which are not convex
    for end in (-reach, reach):
        faces.add([(end, aside, up) for aside, up in outline], (end, 0.0, 0.0), ASIDE, UP,
                  [(0, 1, 7), (1, 2, 7), (2, 3, 7), (3, 6, 7), (3, 4, 6), (4, 5, 6)])
    # its underside, the arch
    for (s0, u0), (s1, u1) in zip(outline[1:5], outline[2:5]):
        size = math.hypot(s1 - s0, u1 - u0)
        along = (0.0, (s1 - s0) / size, (u1 - u0) / size)
        below = (0.0, along[2], -along[1])
        long = size > 2 * reach
        faces.add([(-reach, s0, u0), (reach, s0, u0), (reach, s1, u1), (-reach, s1, u1)], below,
                  along if long else AHEAD, AHEAD if long else along)


def _add_props(faces: _FrameFaces) -> None:
    """A pair of wooden pit props under a beam that spans the passage."""
    frame = faces.frame
    k, w, clear = frame.scale, frame.half, _clear_height(frame)
    for side in (-1, 1):
        _add_jamb(faces, side, 0.75 * k, 1.45 * k, 0.0, clear)
    reach, top = 0.9 * k, clear + 1.8 * k
    for end in (-reach, reach):
        faces.add([(end, -w, clear), (end, w, clear), (end, w, top), (end, -w, top)],
                  (end, 0.0, 0.0), ASIDE, UP)
    for up, toward in ((clear, DOWN), (top, UP)):
        faces.add([(-reach, -w, up), (reach, -w, up), (reach, w, up), (-reach, w, up)],
                  toward, ASIDE, AHEAD)
