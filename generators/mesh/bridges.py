"""Rails: the rails over a stairwell's well and along a bridge's deck (step 497, S-497-Req-6).

A rail takes one of two shapes. Where the floor is laid it is a low wall of dressed stone under a
wider coping; where it slopes, beside a stair or along a bridge, its courses lie level and the slope
cuts them. On natural ground it is timber, squared posts under a beam with a middle rail. Every part is a closed solid with its picture
laid on it, sized for a human and grown with the race (``RAIL_*`` in ``geometry``). Over each flat
top lies a clear ridge, so no one stands on a rail.

The module imports at load only the standard library; it reads ``generators.geometry``'s names
inside its functions, when they run.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Callable, Tuple

#: A rail stretch shorter than this along its line gets nothing (u).
SHORTEST_RAIL = 0.05
#: How far beside a well's rail line its floors are looked for (u).
RAIL_PROBE = 0.2
#: How far a stair wall's body stands proud of its usual faces, so that where it runs down past
#: the treads it does not lie in one plane with the stair's side under it (u).
STAIR_WALL_PROUD = 0.05


# Where a rail runs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RailLine:
    """One rail to build. It runs along the world's y where ``turned``, else along x, at
    ``across`` on the other axis. ``stations`` and ``tops`` are the line of its top; ``floors``
    is (from, to, height at from, height at to) of what it stands on; ``ceiling`` answers, for
    a stretch and a side of the line (-1 or 1), the height over each of the stretch's ends. ``outward`` is 0 on a well, which has a lane each side, else the
    side of a deck's edge the rail stands off."""

    turned: bool
    across: float
    stations: tuple
    tops: tuple
    floors: tuple
    ceiling: Callable[[float, float, int], Tuple[float, float]]
    outward: int = 0

    def point(self, along: float, aside: float, z: float):
        """A world point ``along`` the rail, ``aside`` of its line."""
        across = self.across + aside
        return (across, along, z) if self.turned else (along, across, z)

    def aside(self, width: float) -> float:
        """How far a part ``width`` wide stands from the line, so that beside a deck its inner
        face is on the deck's edge and it takes no room from the deck."""
        return self.outward * width / 2

    def top(self, along: float) -> float:
        """The height of the rail's top at ``along``."""
        i = 0
        while i < len(self.stations) - 2 and along > self.stations[i + 1]:
            i += 1
        a, b = self.stations[i], self.stations[i + 1]
        share = (along - a) / (b - a) if b - a > 1e-12 else 0.0
        return self.tops[i] + (self.tops[i + 1] - self.tops[i]) * share

    def is_sloped(self) -> bool:
        """Whether the rail's top or what it stands on is not level from end to end."""
        floors = [z for _a, _b, za, zb in self.floors for z in (za, zb)]
        return any(max(heights) - min(heights) > 1e-6 for heights in (floors, self.tops))

    def foot(self, along: float) -> float:
        """The foot of a sloped wall at a station ``along``: the lowest floor meeting there. On a
        bridge that is its deck's underside. Beside a stair the foot then runs from station to
        station through the treads' inner corners, a riser under the line of their noses, and
        lies flat on a landing."""
        return min(za + (zb - za) * (along - a) / (b - a) for a, b, za, zb in self.floors
                   if a - 1e-6 <= along <= b + 1e-6)

    def floor(self, first: float, last: float) -> float:
        """The lowest floor under the stretch from ``first`` to ``last``."""
        under = []
        for a, b, za, zb in self.floors:
            if a < last - 1e-6 and b > first + 1e-6:
                under += [za + (zb - za) * (v - a) / (b - a)
                          for v in (max(a, first), min(b, last))]
        return min(under)

    def marks(self, places) -> list:
        """The rail's two ends and every one of ``places`` between them, in order."""
        out = [self.start]
        for place in sorted(places):
            if out[-1] + 1e-5 < place < self.end - 1e-5:
                out.append(place)
        return out + [self.end]

    @property
    def start(self) -> float:
        return self.stations[0]

    @property
    def end(self) -> float:
        return self.stations[-1]


# Pictures laid along a part
# ---------------------------------------------------------------------------
# Each answers the uv of a point ``run`` along a part ``total`` long, ``across`` a face
# (0 to 1 over the face, ``width`` wide); ``upright`` for a post.

@dataclass(frozen=True)
class _Plank:
    """Timber: one plank across a face, its grain running along the part."""

    numbers: dict

    def uv(self, run, _total, across, _width, _upright):
        u0, u1 = self.numbers["plank_along"]
        v0, v1 = self.numbers["plank_across"]
        return ((u0 + (u1 - u0) * run / self.numbers["plank_units"]) / 256,
                (v0 + (v1 - v0) * across) / 256)


@dataclass(frozen=True)
class _Dressed:
    """Dressed stone, a strip of a door frame's picture: a course of whole stones ``band``
    pixels high and ``along`` pixels long. A post shows one stone from its foot to its head."""

    band: float
    along: float
    stone_length: float

    def uv(self, run, total, across, _width, upright):
        if upright:
            return (across * self.along / 256, (1 - run / total) * self.band / 256)
        stones = max(1, round(total / self.stone_length))
        return (run / total * stones * self.along / 256, across * self.band / 256)


@dataclass(frozen=True)
class _Plain:
    """A wall's own picture at its own size, for a saved zone that names no rail material."""

    per_unit: float

    def uv(self, run, _total, across, width, upright):
        u, v = run * self.per_unit, across * width * self.per_unit
        return (v, -u) if upright else (u, v)


def _skin(mb, material: int):
    """How a rail in ``material`` wears its picture."""
    from ..stonework import TIMBER
    from ..textures.recipes import resolve
    from ..textures.sheet import load_sheet
    name = mb.materials[material].name
    numbers = load_sheet()["rail"]
    if name == TIMBER:
        return _Plank(numbers)
    recipe = resolve(name)
    frame = None if recipe is None else recipe.params.get("frame")
    if frame:
        return _Dressed(frame["band"], frame["along"], numbers["stone_length"])
    return _Plain(mb._uv_scale[material])


# Solids
# ---------------------------------------------------------------------------
# A solid is a list of faces, each (corners, uvs), its corners going round one way.

def _loft(rings, skin, upright: bool = False) -> list:
    """A closed solid through ``rings`` of four points each, going round one way, its picture
    running from the first ring to the last."""
    middles = [[sum(p[i] for p in ring) / 4 for i in range(3)] for ring in rings]
    runs = [0.0]
    for a, b in zip(middles, middles[1:]):
        runs.append(runs[-1] + math.dist(a, b))
    total = runs[-1]
    faces = []
    for k in range(len(rings) - 1):
        for j in range(4):
            a, b = rings[k][j], rings[k][(j + 1) % 4]
            c, d = rings[k + 1][(j + 1) % 4], rings[k + 1][j]
            width = math.dist(a, b)
            faces.append(((a, b, c, d),
                          (skin.uv(runs[k], total, 0.0, width, upright),
                           skin.uv(runs[k], total, 1.0, width, upright),
                           skin.uv(runs[k + 1], total, 1.0, width, upright),
                           skin.uv(runs[k + 1], total, 0.0, width, upright))))
    for ring, turned in ((rings[0], True), (rings[-1], False)):
        width = math.dist(ring[0], ring[1])
        # The end of a part shows a short square of its picture.
        square = [skin.uv((0.3 + along) * width, total, across, width, False)
                  for across, along in ((0, 0), (1, 0), (1, 1), (0, 1))]
        corners = list(ring)
        if turned:
            corners, square = corners[::-1], square[::-1]
        faces.append((tuple(corners), tuple(square)))
    if _volume(faces) < 0:
        faces = [(corners[::-1], uvs[::-1]) for corners, uvs in faces]
    return faces


def _volume(faces) -> float:
    """Six times the volume the faces enclose: under 0 where they face inward."""
    origin = faces[0][0][0]
    total = 0.0
    for corners, _uvs in faces:
        a, *rest = [[p[i] - origin[i] for i in range(3)] for p in corners]
        for b, c in zip(rest, rest[1:]):
            total += sum(a[i] * (b[i - 2] * c[i - 1] - b[i - 1] * c[i - 2]) for i in range(3))
    return total


def _ring(line: RailLine, along: float, aside: float, width: float, low: float, high: float):
    """The four corners of a part's cross section at ``along``."""
    left, right = aside - width / 2, aside + width / 2
    return [line.point(along, left, low), line.point(along, right, low),
            line.point(along, right, high), line.point(along, left, high)]


def _bar(line: RailLine, aside: float, width: float, under: float, deep: float, skin) -> list:
    """A bar ``width`` wide and ``deep`` from end to end of the rail, its top ``under`` below
    the rail's line."""
    rings = [_ring(line, s, aside, width, line.top(s) - under - deep, line.top(s) - under)
             for s in line.marks(line.stations)]
    return _loft(rings, skin)


def _post_places(line: RailLine, size: float, spacing: float) -> list:
    """Where posts ``size`` thick stand: one at each end, no more than ``spacing`` apart."""
    first, last = line.start + size / 2, line.end - size / 2
    if last <= first:
        return [(line.start + line.end) / 2]
    count = max(1, math.ceil((last - first) / spacing - 1e-9))
    return [first + (last - first) * i / count for i in range(count + 1)]


def _posts(line: RailLine, size: float, spacing: float, under: float, skin) -> list:
    """Square posts, each from the floor it stands on (the lower, where it straddles a riser)
    to ``under`` below the rail's line."""
    aside = line.aside(size)
    solids = []
    for at in _post_places(line, size, spacing):
        first, last = max(at - size / 2, line.start), min(at + size / 2, line.end)
        foot = line.floor(first, last)
        head = min(line.top(first), line.top(last)) - under
        if head - foot < 0.2:
            continue
        rings = [[line.point(first, aside - size / 2, z), line.point(last, aside - size / 2, z),
                  line.point(last, aside + size / 2, z), line.point(first, aside + size / 2, z)]
                 for z in (foot, head)]
        solids.append(_loft(rings, skin, upright=True))
    return solids


# The two shapes
# ---------------------------------------------------------------------------

def _low_wall(line: RailLine, k: float, skin) -> Tuple[list, float]:
    """A solid wall under a wider coping, a body for each stretch of floor. ``k`` is the
    body's size over a human's. Returns the solids and the width of the flat top."""
    from ..geometry import RAIL_BITE, RAIL_COPING_D, RAIL_COPING_W, RAIL_WALL_W

    deep, width, thick = RAIL_COPING_D * k, RAIL_COPING_W * k, RAIL_WALL_W * k
    if isinstance(skin, _Dressed):
        solids = [_sliced_coping(line, width, deep, skin)]
        if line.is_sloped():
            return solids + [_coursed_body(line, k, skin)], width
    else:
        solids = [_bar(line, line.aside(width), width, 0.0, deep, skin)]
    places = set(line.stations)
    for a, b, _za, _zb in line.floors:
        places.update((a, b))
    marks = line.marks(places)
    for first, last in zip(marks, marks[1:]):
        foot = line.floor(first, last)
        rings = [_ring(line, s, line.aside(thick), thick, foot,
                       max(line.top(s) - deep + RAIL_BITE, foot + 0.2))
                 for s in (first, last)]
        body = _loft(rings, skin)
        solids.append(_square_ends(body, line, skin) if isinstance(skin, _Dressed) else body)
    return solids, width


def _square_ends(faces: list, line: RailLine, skin: _Dressed) -> list:
    """A level body with the picture on its two ends in the stone's own shape, one course from
    foot to head, where the loft would squeeze it across the wall's thickness."""
    def places(corners):
        across = [p[0] if line.turned else p[1] for p in corners]
        heights = [p[2] for p in corners]
        pixels = skin.band / (max(heights) - min(heights))      # to a unit
        return tuple(((a - min(across)) * pixels / 256, (max(heights) - z) * pixels / 256)
                     for a, z in zip(across, heights))

    def is_end(corners):
        along = [p[1] if line.turned else p[0] for p in corners]
        return max(along) - min(along) < 1e-6

    return [(corners, places(corners) if is_end(corners) else uvs) for corners, uvs in faces]


# A sloped stone wall
# ---------------------------------------------------------------------------
# Its stones don't lean with the slope: the body is laid in level courses that the slope cuts at
# top and foot, and the coping is a strip of its own along the slope.

def _sliced_coping(line: RailLine, width: float, deep: float, skin: _Dressed) -> list:
    """A stone rail's coping, level or sloped. Its top and underside show whole stones; its sides
    and ends a plain slice of one at the stones' own scale, square to the slope, where a whole
    course would be squeezed into them and lean."""
    from ..textures.sheet import load_sheet

    margin = load_sheet()["blocks"]["plain_margin"]
    stations = line.marks(line.stations)
    lengths = [math.hypot(b - a, line.top(b) - line.top(a))
               for a, b in zip(stations, stations[1:])]
    total = sum(lengths)
    pixels = max(1, round(total / skin.stone_length)) * skin.along / total      # to a unit

    def side(along: float, z: float, segment: int):
        """A point of a side face, measured along the slope and square below the top line."""
        first, last = stations[segment], stations[segment + 1]
        rise = line.top(last) - line.top(first)
        run, up = along - first, z - line.top(first)
        along_slope = (run * (last - first) + up * rise) / lengths[segment]
        below = (run * rise - up * (last - first)) / lengths[segment]
        return ((sum(lengths[:segment]) + along_slope) * pixels / 256,
                (margin + below * pixels) / 256)

    def upright_uv(corners):
        """The places of a side face's or an end's corners."""
        along = [p[1] if line.turned else p[0] for p in corners]
        across = [p[0] if line.turned else p[1] for p in corners]
        if max(across) - min(across) < 1e-6:            # a side face, one segment long
            segment = max(i for i in range(len(stations) - 1) if stations[i] <= min(along) + 1e-6)
            return tuple(side(a, p[2], segment) for a, p in zip(along, corners))
        top = line.top(along[0])
        return tuple(((c - min(across)) * pixels / 256, (margin + (top - p[2]) * pixels) / 256)
                     for c, p in zip(across, corners))

    faces = _bar(line, line.aside(width), width, 0.0, deep, skin)
    return [(corners, uvs if abs(_normal(corners)[2]) > 0.5 else upright_uv(corners))
            for corners, uvs in faces]


def _coursed_body(line: RailLine, k: float, skin: _Dressed) -> list:
    """The body of a sloped wall, for a body ``k`` times a human's: one closed solid from its
    foot (``RailLine.foot``) to the coping, in level courses that the slope cuts at top and foot.
    A course is as high as a level rail's body, its stones keep their picture's shape, and each
    course's joints are half a stone from the next's."""
    from ..geometry import (DEFAULT_RACE_HEIGHT, RAIL_BITE, RAIL_COPING_D, RAIL_H, RAIL_WALL_W)

    thick = RAIL_WALL_W * k
    # A bridge's wall keeps its inner face on the deck's edge; a stair's stands proud.
    width = thick if line.outward else thick + 2 * STAIR_WALL_PROUD
    middle = line.aside(thick)
    under = (RAIL_COPING_D - RAIL_BITE) * k
    course = (RAIL_H * DEFAULT_RACE_HEIGHT - RAIL_COPING_D + RAIL_BITE) * k
    stations = line.marks(line.stations)
    foot = [line.foot(s) for s in stations]
    head = [max(line.top(s) - under, f + 0.2) for s, f in zip(stations, foot)]
    base = min(foot)
    cuts = _course_cuts(stations, foot, head, base, course)
    stone = course * skin.along / skin.band         # as long as keeps the picture's shape

    def side(along, z, n):
        u = ((along - line.start) / stone + n % 2 / 2) * skin.along
        return u / 256, (base + (n + 1) * course - z) / course * skin.band / 256

    def lid(along, aside, _n=0):
        u = (along - line.start) / stone * skin.along
        return u / 256, (aside - left) / course * skin.band / 256

    def face(points, place):
        """A face through ``points``, each (along, aside, z), placed by ``place``; a corner
        given twice is one corner."""
        kept = [p for i, p in enumerate(points) if math.dist(p, points[i - 1]) > 1e-6]
        if len(kept) > 2:
            faces.append((tuple(line.point(*p) for p in kept), tuple(place(p) for p in kept)))

    faces: list = []
    left, right = middle - width / 2, middle + width / 2
    for (s0, f0, h0), (s1, f1, h1) in zip(cuts, cuts[1:]):
        for z0, z1, turned in ((f0, f1, True), (h0, h1, False)):        # underside and top
            lid_points = [(s0, left, z0), (s1, left, z1), (s1, right, z1), (s0, right, z0)]
            face(lid_points[::-1] if turned else lid_points, lambda p: lid(p[0], p[1]))
        for n, (low0, high0), (low1, high1) in _bands(base, course, (f0, h0), (f1, h1)):
            place = lambda p, n=n: side(p[0], p[2], n)
            face([(s1, right, low1), (s0, right, low0), (s0, right, high0), (s1, right, high1)],
                 place)
            face([(s0, left, low0), (s1, left, low1), (s1, left, high1), (s0, left, high0)],
                 place)
    for (s, f, h), first, second in ((cuts[0], right, left), (cuts[-1], left, right)):
        for n, (low, high), _same in _bands(base, course, (f, h), (f, h)):
            face([(s, first, low), (s, second, low), (s, second, high), (s, first, high)],
                 lambda p, n=n: side(line.start + p[1] - left, p[2], n))
    if _volume(faces) < 0:
        faces = [(corners[::-1], uvs[::-1]) for corners, uvs in faces]
    return faces


def _course_cuts(stations, foot, head, base: float, course: float) -> list:
    """(along, foot, head) at every station and wherever the foot or the head crosses a course's
    joint, so that between two of them neither does."""
    cuts = []
    for i in range(len(stations) - 1):
        first, last = stations[i], stations[i + 1]
        shares = {0.0}
        for a, b in ((foot[i], foot[i + 1]), (head[i], head[i + 1])):
            joint = base + course * (math.floor((min(a, b) - base) / course) + 1)
            while joint < max(a, b) - 1e-6:
                shares.add((joint - a) / (b - a))
                joint += course
        for share in sorted(shares):
            if share < 1 - 1e-6 and (not cuts or first + (last - first) * share - cuts[-1][0] > 1e-6):
                cuts.append((first + (last - first) * share,
                             foot[i] + (foot[i + 1] - foot[i]) * share,
                             head[i] + (head[i + 1] - head[i]) * share))
    cuts.append((stations[-1], foot[-1], head[-1]))
    return cuts


def _bands(base: float, course: float, first: tuple, last: tuple) -> list:
    """The courses a slab of wall shows, whose (foot, head) are ``first`` at one end and
    ``last`` at the other: each (course number, (low, high) at the first end, the same at the
    last)."""
    out = []
    n = int(math.floor((min(first[0], last[0]) - base) / course + 1e-6))
    while base + n * course < max(first[1], last[1]) - 1e-6:
        low, high = base + n * course, base + (n + 1) * course
        ends = [(min(max(low, f), h), min(max(high, f), h)) for f, h in (first, last)]
        if any(top - bottom > 1e-6 for bottom, top in ends):
            out.append((n, ends[0], ends[1]))
        n += 1
    return out


def _timber(line: RailLine, k: float, skin) -> Tuple[list, float]:
    """Squared posts, a beam on their heads and a middle rail through them. ``k`` is the body's
    size over a human's. The middle rail stays ``RAIL_LID`` under the beam, so the beam keeps
    anyone off it. Returns the solids and the width of the flat top."""
    from ..geometry import (RAIL_BEAM_D, RAIL_BEAM_W, RAIL_BITE, RAIL_MIDDLE_D,
                            RAIL_LID, RAIL_MIDDLE_DOWN, RAIL_MIDDLE_W, RAIL_POST_SPACING,
                            RAIL_POST_W)

    deep, width, post = RAIL_BEAM_D * k, RAIL_BEAM_W * k, RAIL_POST_W * k
    high = line.top(line.start) - line.floor(line.start, line.start + 0.5)
    down = max(RAIL_MIDDLE_DOWN * high, deep + RAIL_LID)
    solids = [_bar(line, line.aside(width), width, 0.0, deep, skin),
              _bar(line, line.aside(post), RAIL_MIDDLE_W * k, down, RAIL_MIDDLE_D * k, skin)]
    solids += _posts(line, post, RAIL_POST_SPACING * k, deep - RAIL_BITE, skin)
    return solids, width


# The clear faces
# ---------------------------------------------------------------------------

def _add_clear(mb, corners) -> None:
    """A flat face of the material that is collided with and never drawn, from both sides."""
    from ..geometry import RAIL_CLEAR, RAIL_CLEAR_TEXTURE, MaterialSpec
    from ..semantics import SHADER_ALPHA
    clear = mb.material_id(MaterialSpec(RAIL_CLEAR, RAIL_CLEAR_TEXTURE, shader=SHADER_ALPHA))
    uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))[:len(corners)]
    for turned in (list(corners), list(corners)[::-1]):
        mb._add_face(turned, uvs, _normal(turned), clear)


def _ridge(line: RailLine, width: float) -> list:
    """The clear ridge over a flat top ``width`` wide: two steep slopes, their foot just over a
    lid's height above the top, so the walk gate takes the top under it for no floor. Each
    slope is cut off under the ceiling of its side, which covers the rest of the top."""
    from ..geometry import RAIL_LID, RAIL_RIDGE

    aside, half = line.aside(width), width / 2
    marks = line.marks(line.stations)
    faces = []
    for first, last in zip(marks, marks[1:]):
        for side in (-1, 1):
            foot, head = [], []
            for s, over in zip((first, last), line.ceiling(first, last, side)):
                low = line.top(s) + RAIL_LID
                rise = min(RAIL_RIDGE * half, max(0.0, over - 0.02 - low))
                foot.append(line.point(s, aside + side * half, low))
                head.append(line.point(s, aside + side * (half - rise / RAIL_RIDGE), low + rise))
            corners = [foot[0], foot[1]]
            corners += [h for h, f in ((head[1], foot[1]), (head[0], foot[0])) if h != f]
            if len(corners) > 2:
                faces.append(corners)
    return faces


def _normal(corners):
    """The way a flat face looks: out of the side its corners run counter-clockwise on."""
    nx = ny = nz = 0.0
    for (x1, y1, z1), (x2, y2, z2) in zip(corners, list(corners[1:]) + list(corners[:1])):
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / length, ny / length, nz / length)


def _add_rail(mb, line: RailLine, h: float, look) -> None:
    """Build one rail along ``line`` for a body ``h`` tall. ``look`` is (material, timber)."""
    from ..geometry import DEFAULT_RACE_HEIGHT

    if line.end - line.start < SHORTEST_RAIL:
        return
    material, timber = look
    shape = _timber if timber else _low_wall
    solids, width = shape(line, h / DEFAULT_RACE_HEIGHT, _skin(mb, material))
    for solid in solids:
        for corners, uvs in solid:
            mb._add_face(corners, uvs, _normal(corners), material)
    for corners in _ridge(line, width):
        _add_clear(mb, corners)


# A stairwell's rail and a bridge's
# ---------------------------------------------------------------------------

def _rail_look(mb, cor, spec, rooms):
    """(material, timber) of corridor ``cor``'s rails, or None where it has none. A saved zone
    that names no material for them has them in its wall's, in the light (S-502)."""
    from ..stonework import dressed_of, has_rail, rail_material
    from ..textures.recipes import plain_rock
    if not has_rail(cor, rooms):
        return None
    name = rail_material(cor.floor_material, cor.wall_material)
    named = name if name in spec.materials else plain_rock(cor.wall_material)
    timber = not dressed_of(cor.floor_material, cor.wall_material)
    return mb.material_id(spec.materials[named]), timber


def _floor_side(mb, line: RailLine, ch) -> int:
    """The side of ``line`` (-1 or 1) a well's higher floor lies on: where more of its
    stretches ``ch`` have a floor built just beside them at their top's height. 0 where
    neither side has more."""
    probes = [((w0 + w1) / 2, top) for w0, w1, top, *_ in ch]
    found = {-1: set(), 1: set()}
    for poly in mb.polygons:
        a, b, c = (mb.vertices[i] for i in (poly.v1, poly.v2, poly.v3))
        if not mb._faces_up(poly):
            continue
        for k, (along, top) in enumerate(probes):
            if max(abs(a.z - top), abs(b.z - top), abs(c.z - top)) > 0.01:
                continue
            for side in (-1, 1):
                x, y, _z = line.point(along, side * RAIL_PROBE, top)
                turns = [(q.x - p.x) * (y - p.y) - (q.y - p.y) * (x - p.x)
                         for p, q in ((a, b), (b, c), (c, a))]
                if min(turns) >= -1e-9 or max(turns) <= 1e-9:
                    found[side].add(k)
    return (len(found[1]) > len(found[-1])) - (len(found[1]) < len(found[-1]))


def _well_rail(mb, um, along_x, ch, vs, zs, h, look) -> None:
    """The rail a player sees on a well's clear panel (step 322, S-322-Req-1): one of
    ``_rail_chains``' rails, its stretches ``ch`` along the plane ``u = um``, the line of its
    top through ``vs``, ``zs``, at the race's H ``h``. Each stretch carries, after its own,
    the ceiling of the lane on either side (at its two ends). Where a ceiling is close over
    the line the top stays ``RAIL_LID`` under it, so that ceiling keeps anyone off it.
    It stands half a post in from the plane, on the higher floor, so that no post hangs over
    the drop (S-494-Req-8)."""
    from ..geometry import DEFAULT_RACE_HEIGHT, RAIL_LID, RAIL_POST_W, _uv_to_xy

    def lowest(v):
        """The lowest ceiling over ``v``: of both stretches where two meet there."""
        over = [c0 + (c1 - c0) * (v - w0) / (w1 - w0) if w1 - w0 > 1e-9 else min(c0, c1)
                for w0, w1, _top, c0, c1, _lanes in ch if w0 - 1e-6 <= v <= w1 + 1e-6]
        return min(over)

    def ceiling(first, last, side):
        """The ceiling of the lane on ``side``, over ``first`` and over ``last``."""
        w0, w1, lanes = next((r[0], r[1], r[5]) for r in ch if (first + last) / 2 <= r[1] + 1e-9)
        c0, c1 = lanes[0 if side < 0 else 1]
        return tuple(c0 + (c1 - c0) * (v - w0) / max(w1 - w0, 1e-9) for v in (first, last))

    zs = [min(z, lowest(v) - RAIL_LID) for v, z in zip(vs, zs)]
    floors = tuple((w0, w1, top, top) for w0, w1, top, _c0, _c1, _lanes in ch)
    turned = _uv_to_xy(along_x, 0.0, 1.0) == (0.0, 1.0)
    line = RailLine(turned, um, tuple(vs), tuple(zs), floors, ceiling)
    inset = _floor_side(mb, line, ch) * RAIL_POST_W * h / DEFAULT_RACE_HEIGHT / 2
    _add_rail(mb, replace(line, across=um + inset), h, look)
    if inset:
        # Each lane's ceiling ends at the plane, not at the rail's middle: a ridge on the
        # plane covers the part of the top between the two.
        for corners in _ridge(line, 2 * abs(inset)):
            _add_clear(mb, corners)


def _bridge_rails(mb, bl, height, wall_mat, passage) -> None:
    """A bridge's two rails, one off each edge of its deck. Each stops short of the deck's
    ends, where the walls of the rooms stand. A timber rail has a clear panel on the deck's
    edge, since its gaps would let a foot through. A passage that names no material for its
    rails has low walls in ``wall_mat``."""
    from ..geometry import DECK_THICKNESS, RAIL_END_GAP, _uv_to_xy, corridor_body_h

    look = passage.rail or (wall_mat, False)

    first, last = bl.s0 + RAIL_END_GAP, bl.s1 - RAIL_END_GAP
    turned = _uv_to_xy(bl.along_x, 1.0, 0.0) == (0.0, 1.0)
    for side in (-1, 1):
        line = RailLine(turned, bl.cross + side * bl.hw, (first, last),
                        (bl.z_at(first) + bl.rail, bl.z_at(last) + bl.rail),
                        ((first, last, bl.z_at(first) - DECK_THICKNESS,
                          bl.z_at(last) - DECK_THICKNESS),),
                        lambda a, b, _side: (bl.z_at(a) + height, bl.z_at(b) + height), side)
        _add_rail(mb, line, corridor_body_h(height), look)
        if look[1]:
            _add_clear(mb, [line.point(bl.s0, 0.0, bl.z0), line.point(bl.s1, 0.0, bl.z1),
                            line.point(bl.s1, 0.0, bl.z1 + bl.rail),
                            line.point(bl.s0, 0.0, bl.z0 + bl.rail)])
