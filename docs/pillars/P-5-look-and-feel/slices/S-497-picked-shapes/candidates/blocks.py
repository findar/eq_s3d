"""
Five styles of block and platform to pick from (S-497 task 8). No generator code uses this.

A block stands on a plinth's outline, a platform on a dais's with its steps. z runs from 0 at
the floor. In a paved room both wear the dressed stone a door frame wears, one course of it to a
face; where the floor is rock they are hewn and wear the floor's rock.

    python blocks.py --check --base <built zones>
    python blocks.py --base <built zones> --out <folder for the two sheets>

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it. The places
below are in zones of 16 graph rooms with the painted_all pack, each theme's seed
``random.Random("eval 2026-12-24 <theme>").randint(1, 2**31 - 1)``.

  a  slab      a thick slab overhangs a plain body; on a square block, on a foot course
  b  tiers     two tiers, the upper set back
  c  battered  the sides lean in under a moulded cap
  d  framed    dressed corner stones round a sunk panel, under a slab (not hewn: rock has no
               laid stones)
  e  waisted   drawn in to a waist and out again, like an altar
"""

from __future__ import annotations

import argparse
import math
import os
import random
import sys
from dataclasses import dataclass, replace

import numpy as np

import stage
from stage import Face, still

from generators.geometry import TREAD_DEPTH, dais_steps, spans_walls, step_plans  # noqa: E402
from generators.textures.recipes import frame_params, resolve   # noqa: E402

STYLES = (("a", "slab"), ("b", "tiers"), ("c", "battered"), ("d", "framed"), ("e", "waisted"))
#: The most triangles a block may have.
MOST_FACES = 44
#: How far a paved platform's border runs in from its edge, and a step's from its front.
BORDER, NOSING = 1.3, 0.7
#: The frame picture a rock-walled, paved zone wears: it has no door frame of its own.
NO_FRAME_STONE = "fortress_doorframe_wall"


# Skins: how a face wears its picture
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Stone:
    """Dressed stone: a door frame's picture, a course of upright stones ``band`` pixels high and
    ``along`` pixels wide in a 256 pixel tile. A face shows whole stones, up and across."""

    picture: str
    band: float
    along: float
    course: float = 2.6                 # the height a course is laid at, about
    hewn = False

    def courses(self, height):
        """How many whole courses a face ``height`` high shows."""
        return max(1, round(height / self.course))

    def length(self, height):
        """How long a stone of a face ``height`` high is: longer than painted, as a
        coping's and a plinth's stones are."""
        return max(1.3 * height / self.courses(height), 1.8)

    @classmethod
    def of(cls, picture):
        recipe = resolve(picture)
        frame = recipe.params.get("frame") or frame_params(recipe.family, recipe.params)
        return cls(picture, frame["band"], frame["along"])

    def side(self, run, high, height, stone):
        """The uv of a point ``run`` units along a face ``height`` high that is ``high`` of the
        way down it: whole courses of stones ``stone`` long."""
        return (run / stone * self.along / 256, high * self.courses(height) * self.band / 256)


@dataclass(frozen=True)
class Rock:
    """Hewn rock: the floor's picture, laid flat on each face."""

    picture: str
    per_unit: float
    hewn = True


# Rings and the faces between them
# ---------------------------------------------------------------------------

def counter_clockwise(outline):
    """The outline's corners, going counter-clockwise: a point given twice, or in the middle of
    a straight side, is no corner and is left out, which leaves the outline itself as it was."""
    points = [(float(x), float(y)) for x, y in outline]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    points = points if area > 0 else points[::-1]
    points = [p for i, p in enumerate(points) if math.dist(p, points[i - 1]) > 0.05]
    return [p for i, p in enumerate(points)
            if abs(turn(points[i - 1], p, points[(i + 1) % len(points)])) > 1e-4]


def turn(a, b, p):
    """Above zero where ``p`` lies left of the line from ``a`` to ``b``, below zero right of it."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def mitred(points, out):
    """The outline with every side moved ``out`` units outward (inward when negative)."""
    moved, count = [], len(points)
    for i in range(count):
        a, b, c = points[i - 1], points[i], points[(i + 1) % count]
        normals = []
        for p, q in ((a, b), (b, c)):
            size = math.dist(p, q)
            normals.append(((q[1] - p[1]) / size, -(q[0] - p[0]) / size))
        (ax, ay), (bx, by) = normals
        scale = out / max(1 + ax * bx + ay * by, 0.2)
        moved.append((b[0] + (ax + bx) * scale, b[1] + (ay + by) * scale))
    return moved


def sound(ring, points):
    """Whether a moved outline is still an outline: every side runs the way it did, and no two
    sides cross."""
    count = len(ring)
    for i in range(count):
        a, b = ring[i], ring[(i + 1) % count]
        p, q = points[i], points[(i + 1) % count]
        if (b[0] - a[0]) * (q[0] - p[0]) + (b[1] - a[1]) * (q[1] - p[1]) <= 0.05:
            return False
        for j in range(i + 2, count if i else count - 1):
            c, d = ring[j], ring[(j + 1) % count]
            if turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0:
                return False
    return True


def offset(points, out):
    """The outline moved ``out``, or as much of ``out`` as it can take where it has sides too
    short for all of it."""
    for share in (1.0, 0.7, 0.45, 0.25, 0.1):
        ring = mitred(points, out * share)
        if not out or sound(ring, points):
            return ring
    return list(points)


def narrowest(points):
    """The shortest way across the outline, side to opposite corner."""
    widths = []
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        size = math.dist(a, b)
        widths.append(max(abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / size
                          for p in points))
    return min(widths)


def at_height(ring, z):
    """A ring of floor points lifted to height ``z``."""
    return [(x, y, z) for x, y in ring]


def triangles(ring):
    """A ring of points going counter-clockwise, cut into triangles by its ears. A point in the
    middle of a straight side stays a corner of a triangle, so no edge is left unmatched."""
    ring, out = list(ring), []

    def is_ear(i):
        a, b, c = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
        return turn(a, b, c) > 1e-6 and not any(
            turn(a, b, p) > -1e-6 and turn(b, c, p) > -1e-6 and turn(c, a, p) > -1e-6
            for p in ring if p not in (a, b, c))

    while len(ring) > 3:
        ears = [i for i in range(len(ring)) if is_ear(i)]
        if not ears:
            raise ValueError("a ring that crosses itself")
        i = min(ears, key=lambda i: math.dist(ring[i - 1], ring[(i + 1) % len(ring)]))
        out.append((ring[i - 1], ring[i], ring[(i + 1) % len(ring)]))
        del ring[i]
    out.append(tuple(ring))
    return out


def side_face(corners, run_of, high_of, height, skin, long_stone=0.0):
    """One triangle of a side: ``run_of`` and ``high_of`` say where each corner lies on it."""
    if skin.hewn:                                       # rock runs on, up and along
        uv = tuple((run_of[i] * skin.per_unit, -corners[i][2] * skin.per_unit) for i in range(3))
        return Face(corners, uv, skin.picture)
    uv = tuple(skin.side(run_of[i], high_of[i], height, long_stone) for i in range(3))
    return Face(corners, uv, skin.picture)


def band(low, high, skin, long_stone=0.0):
    """The faces between two rings of 3D points with a point each, two to a side: a wall, a
    slope or a ledge. The picture's top is at ``high``, and each side starts a stone."""
    out, count = [], len(low)
    for i in range(count):
        a, b = low[i], low[(i + 1) % count]
        c, d = high[(i + 1) % count], high[i]
        size = math.dist(a[:2], b[:2]) or 1.0
        along = ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
        height = max(math.dist(a, d), math.dist(b, c))
        stone = 0.0
        if not skin.hewn:                                       # whole stones to the side
            stone = size / max(1, round(size / (long_stone or skin.length(height))))
        begun = sum(math.dist(low[j][:2], low[j + 1][:2]) for j in range(i)) if skin.hewn else 0.0
        run = {a: begun, b: begun + size}
        for point in (c, d):
            run[point] = begun + (point[0] - a[0]) * along[0] + (point[1] - a[1]) * along[1]
        down = {a: 1.0, b: 1.0, c: 0.0, d: 0.0}
        for corners in ((a, b, c), (a, c, d)):
            out.append(side_face(corners, [run[p] for p in corners], [down[p] for p in corners],
                                 height, skin, stone))
    return out


def flat(ring, z, up, skin):
    """A level face over a ring, seen from above (``up``) or below, wearing one course."""
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    wide, deep = max(xs) - min(xs), max(ys) - min(ys)
    out = []
    for triangle in triangles([(x, y, z) for x, y in ring]):
        corners = triangle if up else triangle[::-1]
        if skin.hewn:
            uv = stage.in_the_plane(corners, skin.per_unit)
        else:
            across = max(1, round(wide / 3.0)) * skin.along / 256
            back = max(1, round(deep / 5.0)) * skin.band / 256
            uv = tuple(((p[0] - min(xs)) / wide * across, (p[1] - min(ys)) / deep * back)
                       for p in corners)
        out.append(Face(corners, uv, skin.picture))
    return out


def laced(low, high, skin):
    """The faces from a ring up to a ring with fewer points, each step taking the shorter way."""
    start = min(range(len(high)), key=lambda j: math.dist(low[0], high[j]))
    high = high[start:] + high[:start]
    n, m = len(low), len(high)
    best = {(0, 0): (0.0, [])}
    for i in range(n + 1):
        for j in range(m + 1):
            if (i, j) not in best:
                continue
            cost, faces = best[i, j]
            a, b = low[i % n], high[j % m]
            for step, corners, far in (((i + 1, j), (a, low[(i + 1) % n], b), low[(i + 1) % n]),
                                       ((i, j + 1), (a, high[(j + 1) % m], b), high[(j + 1) % m])):
                if step[0] > n or step[1] > m:
                    continue
                total = cost + math.dist(far, b if step[0] > i else a)
                if step not in best or total < best[step][0]:
                    best[step] = (total, faces + [corners])
    return [Face(c, stage.in_the_plane(c, skin.per_unit), skin.picture) for c in best[n, m][1]]


# A block: levels up the outline
# ---------------------------------------------------------------------------

def stacked(points, levels, skin, ledges_as_rings):
    """A solid from ``levels`` (height, how far out), bottom to top, each joined to the next.
    A ledge (two levels at one height) is a ring of faces, or, where ``ledges_as_rings`` is
    false, one level face as wide as the wider level, with the narrower one laid on it."""
    faces = []
    for (z0, out0), (z1, out1) in zip(levels, levels[1:]):
        low, high = offset(points, out0), offset(points, out1)
        if z0 == z1 and not ledges_as_rings:
            wider_below = out0 > out1
            faces += flat(low if wider_below else high, z0, wider_below, skin)
            continue
        faces += band(at_height(low, z0), at_height(high, z1), skin)
    top_z, top_out = levels[-1]
    return faces + flat(offset(points, top_out), top_z, True, skin)


def block_levels(style, height, width, corners):
    """The levels of a paved block of one style, for an outline with ``corners`` corners. A
    square has room in its 44 triangles for a foot course; more corners do without."""
    h = height
    cap = min(max(0.26 * h, 0.8), 1.8)
    foot = min(max(0.18 * h, 0.6), 1.4)
    square = corners == 4
    if corners > 8 and style in ("a", "b"):             # no room for a ledge in 44 triangles
        back = -min(max(0.17 * width, 0.8), 2.0)
        if style == "a":
            return [(0, 0), (h - cap, -0.6), (h, 0.45)]
        return [(0, 0), (0.52 * h, 0), (h, back)]
    if style == "a":
        if square:
            return [(0, 0), (foot, 0), (foot, -0.6), (h - cap, -0.6), (h - cap, 0.45), (h, 0.45)]
        return [(0, 0), (h - cap, 0), (h - cap, 0.5), (h, 0.5)]
    if style == "b":
        back = -min(max(0.17 * width, 0.8), 2.0)
        low = round(0.52 * h, 2)
        levels = [(0, 0), (low, 0), (low, back), (h, back)]
        if square:
            lip = min(cap, 0.45 * (h - low))
            levels[-1:] = [(h - lip, back), (h - lip, back + 0.45), (h, back + 0.45)]
        return levels
    if style == "c":
        lean = -min(max(0.12 * width, 0.7), 1.5)
        if corners >= 7:
            return [(0, 0), (h - cap, lean), (h, 0.35)]
        levels = [(0, 0), (h - cap, lean), (h - 0.55 * cap, 0.45), (h, 0.45)]
        if square:
            levels[:1] = [(0, 0), (foot, 0), (foot, -0.25)]
        return levels
    waist = -min(max(0.17 * width, 0.8), 1.7)
    if corners >= 7:
        return [(0, 0), (0.48 * h, waist), (h, 0.4)]
    levels = [(0, 0), (0.48 * h, waist), (h - cap, 0.4), (h, 0.4)]
    if square:
        levels[:1] = [(0, 0), (foot, 0)]
    return levels


def corner_stones(points, skin, z0, z1, share=0.24, sunk=0.6):
    """The body of a framed square block: at each corner a dressed stone on the outline, and
    between two corners a panel sunk to a groove down its middle."""
    faces, count = [], len(points)
    for i in range(count):
        a, b = points[i], points[(i + 1) % count]
        size = math.dist(a, b)
        t = ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
        inward = (-t[1], t[0])
        wide = min(max(share * size, 1.2), 2.6)
        first = (a[0] + t[0] * wide, a[1] + t[1] * wide)
        last = (b[0] - t[0] * wide, b[1] - t[1] * wide)
        middle = ((a[0] + b[0]) / 2 + inward[0] * sunk, (a[1] + b[1]) / 2 + inward[1] * sunk)
        for p, q, courses in ((a, first, 3), (first, middle, 1), (middle, last, 1), (last, b, 3)):
            faces += upright(p, q, z0, z1, skin, courses)
    return faces


def upright(p, q, z0, z1, skin, courses):
    """A wall from ``p`` to ``q``, ``courses`` high and one stone wide."""
    a, b, c, d = (*p, z0), (*q, z0), (*q, z1), (*p, z1)
    u = skin.along / 256
    v = courses * skin.band / 256
    uv = {a: (0.0, v), b: (u, v), c: (u, 0.0), d: (0.0, 0.0)}
    return [Face(k, tuple(uv[point] for point in k), skin.picture) for k in ((a, b, c), (a, c, d))]


def framed_block(points, height, skin):
    """Style d. A square has sunk panels between its corner stones; an outline with more corners
    has its short sides dressed as the corner stones and its long sides as single slabs."""
    h = height
    cap = min(max(0.24 * h, 0.8), 1.6)
    if len(points) == 4:
        body = corner_stones(points, skin, 0.0, h - cap)
    else:
        sizes = [math.dist(a, b) for a, b in zip(points, points[1:] + points[:1])]
        short = min(sizes) * 1.3
        body = []
        for (a, b), size in zip(zip(points, points[1:] + points[:1]), sizes):
            body += upright(a, b, 0.0, h - cap, skin, 3 if size <= short else 1)
    outer = 0.4 if len(points) <= 8 else 0.0            # flush, it needs no underside
    lid = flat(offset(points, outer), h - cap, False, skin) if outer else []
    edge = offset(points, outer)
    lid += band(at_height(edge, h - cap), at_height(edge, h), skin)
    return body + lid + flat(edge, h, True, skin)


def paved_block(style, outline, height, skin):
    """A block of one style in dressed stone."""
    points = counter_clockwise(outline)
    if style == "d":
        return framed_block(points, height, skin)
    levels = block_levels(style, height, narrowest(points), len(points))
    faces = stacked(points, levels, skin, True)
    if len(faces) > MOST_FACES:
        faces = stacked(points, levels, skin, False)
    return faces


def rough_ring(points, out, z, rng, wobble=0.2):
    """A ring at height ``z`` with each corner pushed in or out unevenly."""
    ring = []
    for i, (x, y) in enumerate(offset(points, out)):
        ox, oy = points[i]
        pull = rng.uniform(-wobble, 0.08)
        size = math.dist((ox, oy), (x, y))
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        reach = math.dist((x, y), (cx, cy)) or 1.0
        pull = min(pull, 0.45 - size) if out > 0 else pull
        ring.append((x + (x - cx) / reach * pull, y + (y - cy) / reach * pull, z))
    return ring


def upper_four(points, out):
    """A four-cornered ring inside the outline, its corners toward four of the outline's."""
    ring = offset(points, out)
    return [ring[round(k * len(ring) / 4) % len(ring)] for k in range(4)]


def hewn_block(style, outline, height, skin, rng):
    """A block of one style cut from the rock: the same outline and levels, unevenly, with no
    courses; the foot stays on the outline."""
    points = counter_clockwise(outline)
    h, width, count = height, narrowest(points), len(points)
    cap = min(max(0.28 * h, 0.9), 2.4)
    deep = -min(max(0.18 * width, 0.8), 1.5)
    ledges = {"a": [(0, 0), (h - cap, deep), (h - cap, 0.4), (h, 0.3)],
              "b": [(0, 0), (0.5 * h, -0.15), (0.5 * h, deep), (h, deep - 0.2)],
              "c": [(0, 0), (h - cap * 0.6, 0.55 * deep), (h, deep - 0.3)],
              "e": [(0, 0), (0.48 * h, deep), (h, 0.35)]}[style]
    if style == "a" and count >= 7:
        ledges = [(0, 0), (h - cap, deep), (h, 0.4)]
    rings = [at_height(points, 0.0)]
    for z, out in ledges[1:]:
        rings.append(rough_ring(points, out, z, rng, 0.0 if z == h else 0.2))
    if style == "b" and count >= 7:
        low = rings[1]
        four = upper_four(points, deep * 0.4)
        step, top = at_height(four, ledges[2][0]), at_height(four, h)
        faces = band(rings[0], low, skin) + laced(low, step, skin) + band(step, top, skin)
        return faces + flat(four, h, True, skin)
    faces = []
    for low, high in zip(rings, rings[1:]):
        faces += band(low, high, skin)
    return faces + flat([(x, y) for x, y, _z in rings[-1]], h, True, skin)


def block(style, outline, height, skin, rng):
    """A block of one style over ``outline``, ``height`` high; None where the style has no
    hewn form."""
    if skin.hewn:
        return None if style == "d" else hewn_block(style, outline, height, skin, rng)
    return paved_block(style, outline, height, skin)


# A platform and its steps
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Paving:
    """The floor's picture, laid by the world as the room's floor is."""

    picture: str
    per_unit: float

    def face(self, corners):
        return Face(corners, tuple((p[0] * self.per_unit, -p[1] * self.per_unit) for p in corners),
                    self.picture)


def platform_levels(style, height, riser):
    """The levels of a paved platform of one style: a cap one riser thick over courses a riser
    high, so the courses meet the steps."""
    h, r = height, riser
    if style == "a":
        return [(0, 0), (h - r, 0), (h - r, 0.5), (h, 0.5)]
    if style == "b":
        return [(0, 0.5), (r, 0.5), (r, 0), (h, 0)]
    if style == "c":
        return [(0, 0), (h - r, -0.9), (h, 0)]
    if style == "e":
        return [(0, 0), (h / 2, -0.9), (h, 0)]
    return [(0, 0), (h - r, 0), (h, 0)]


def platform_body(style, points, height, riser, skin, rng):
    """The sides of a platform, and the ring its top stands on."""
    if skin.hewn:
        levels = platform_levels(style, height, riser)
        rings = [at_height(offset(points, levels[0][1]), 0.0)]
        for z, out in levels[1:]:
            rings.append(rough_ring(points, out, z, rng, 0.0 if z == height else 0.3))
        faces = []
        for low, high in zip(rings, rings[1:]):
            faces += band(low, high, skin)
        return faces, [(x, y) for x, y, _z in rings[-1]]
    if style == "d":
        under = height - riser
        faces = []
        for a, b in zip(points, points[1:] + points[:1]):
            size = math.dist(a, b)
            wide = min(2.4, size / 3)
            t = ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
            first = (a[0] + t[0] * wide, a[1] + t[1] * wide)
            last = (b[0] - t[0] * wide, b[1] - t[1] * wide)
            courses = max(2, round(under / riser))
            faces += upright(a, first, 0.0, under, skin, courses)
            faces += band(at_height([first, last], 0.0)[:2], at_height([first, last], under)[:2],
                          skin, long_stone=under * 2.0)[:2]
            faces += upright(last, b, 0.0, under, skin, courses)
        faces += band(at_height(points, under), at_height(points, height), skin, long_stone=3.0)
        return faces, points
    levels = platform_levels(style, height, riser)
    faces = []
    for (z0, out0), (z1, out1) in zip(levels, levels[1:]):
        low, high = offset(points, out0), offset(points, out1)
        if z0 == z1:
            wider_below = out0 > out1
            faces += flat(low if wider_below else high, z0, wider_below, skin)
            continue
        faces += band(at_height(low, z0), at_height(high, z1), skin)
    return faces, offset(points, levels[-1][1])


def platform_top(edge, height, skin, paving):
    """The top: paving, with a course of dressed stone round its edge. Hewn, rock to the edge."""
    if skin.hewn:
        return flat(edge, height, True, skin)
    inner = offset(edge, -BORDER)
    faces = band(at_height(edge, height), at_height(inner, height), skin, long_stone=2.6)
    return faces + [paving.face(t) for t in triangles(at_height(inner, height))]


#: A step's front, bottom to top, as (how far out of its line, share of a riser).
RISERS = {"a": [(-0.45, 0.0), (-0.45, 0.58), (0.0, 0.58), (0.0, 1.0)],
          "b": [(0.0, 0.0), (0.0, 1.0)],
          "c": [(0.0, 0.0), (-0.45, 0.66), (0.0, 1.0)],
          "d": [(0.0, 0.0), (0.0, 1.0)],
          "e": [(0.0, 0.0), (-0.4, 0.5), (0.0, 1.0)]}


@dataclass(frozen=True)
class Flight:
    """Where a dais's steps stand: ``start`` on the platform's side, ``out`` away from it and
    ``across`` along it, ``width`` wide, ``count`` steps of ``riser``."""

    start: tuple
    out: tuple
    across: tuple
    width: float
    count: int
    riser: float

    def point(self, s, w, z):
        return (self.start[0] + self.out[0] * s + self.across[0] * w,
                self.start[1] + self.out[1] * s + self.across[1] * w, z)


def flight_of(feature, room):
    """The steps the build puts before a dais, or None."""
    count = dais_steps(feature.height)
    if not count or not feature.steps_side:
        return None
    plans = step_plans(feature, count, across=spans_walls(feature, room))
    xs = [p[0] for plan in plans for p in plan]
    ys = [p[1] for plan in plans for p in plan]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    start, out, across, width = {
        "N": ((x1, y0), (0, 1), (-1, 0), x1 - x0),
        "S": ((x0, y1), (0, -1), (1, 0), x1 - x0),
        "E": ((x0, y0), (1, 0), (0, 1), y1 - y0),
        "W": ((x1, y1), (-1, 0), (0, -1), y1 - y0)}[feature.steps_side]
    return Flight(start, out, across, width, count, feature.height / (count + 1))


def reach_back(style, skin):
    """How far the steps run into their platform, so they meet a side that leans in."""
    if skin.hewn:
        return 1.3
    return 0.9 if style in ("c", "e") else 0.0


def steps(style, flight, skin, paving):
    """The flight as one solid: each step's front in the style, a course of stone along each
    tread's front, and its two ends. Its back stands open inside the platform."""
    r, n, wide = flight.riser, flight.count, flight.width
    profile = RISERS[style]
    deepest = -reach_back(style, skin)
    faces = []
    for k in range(n):                                  # 0 is the lowest, furthest out
        line = (n - k) * TREAD_DEPTH
        front = [(line + ds, (k + share) * r) for ds, share in profile]
        back = (n - k - 1) * TREAD_DEPTH + (profile[0][0] if k < n - 1 else 0.0)
        back = back if k < n - 1 else deepest
        top = (k + 1) * r
        border = line - NOSING
        for (s0, z0), (s1, z1) in zip(front, front[1:]):
            corners = [flight.point(s0, 0, z0), flight.point(s0, wide, z0),
                       flight.point(s1, wide, z1), flight.point(s1, 0, z1)]
            faces += quad_of(corners, wide, math.dist((s0, z0), (s1, z1)), skin, 2.6)
        tread = [line, border, back] if not skin.hewn else [line, back]
        for number, (s0, s1) in enumerate(zip(tread, tread[1:])):
            corners = [flight.point(s0, 0, top), flight.point(s0, wide, top),
                       flight.point(s1, wide, top), flight.point(s1, 0, top)]
            if number == 1:
                faces += [paving.face(t) for t in ((corners[0], corners[1], corners[2]),
                                                   (corners[0], corners[2], corners[3]))]
            else:
                faces += quad_of(corners, wide, s0 - s1, skin, 2.6)
        ring = [(deepest, k * r)] + front + [(s, top) for s in tread[1:]]
        if back > deepest + 1e-6:                       # the top step's tread ends at the back
            ring.append((deepest, top))
        for triangle in [(ring[0], a, b) for a, b in zip(ring[1:], ring[2:])]:
            for w, turned in ((0.0, False), (wide, True)):
                corners = tuple(flight.point(s, w, z) for s, z in triangle)
                corners = corners if not turned else corners[::-1]
                if skin.hewn:
                    uv = stage.in_the_plane(corners, skin.per_unit)
                else:
                    uv = tuple((s / 2.2 * skin.along / 256, (top - z) / r * skin.band / 256)
                               for s, z in (triangle if not turned else triangle[::-1]))
                faces.append(Face(corners, uv, skin.picture))
    return faces


def quad_of(corners, wide, deep, skin, stone):
    """A four-cornered face ``wide`` across and ``deep``, one course of whole stones."""
    a, b, c, d = corners
    if skin.hewn:
        uv = None
    else:
        u = max(1, round(wide / stone)) * skin.along / 256
        v = skin.band / 256
        uv = {a: (0.0, v), b: (u, v), c: (u, 0.0), d: (0.0, 0.0)}
    return [Face(k, stage.in_the_plane(k, skin.per_unit) if skin.hewn else tuple(uv[p] for p in k),
                 skin.picture) for k in ((a, b, c), (a, c, d))]


def platform(style, outline, height, flight, skin, paving, rng):
    """A platform of one style with its steps; None where the style has no hewn form."""
    if skin.hewn and style == "d":
        return None
    points = counter_clockwise(outline)
    riser = flight.riser if flight else height / 3
    if not skin.hewn:
        skin = replace(skin, course=riser)              # the courses meet the steps
    faces, edge = platform_body(style, points, height, riser, skin, rng)
    faces += platform_top(edge, height, skin, paving)
    if flight:
        faces += steps(style, flight, skin, paving)
    return faces


# In a room
# ---------------------------------------------------------------------------

def floor_is_rock(room):
    """Whether the room's floor is rock, so what stands on it is hewn."""
    return "rock" in room.floor_material or room.floor_material.startswith("cave")


def skin_of(zone, spec, room):
    """The skin a room's blocks and platforms wear."""
    floor = spec.materials[room.floor_material].name
    mine = np.array([zone.names[m] == floor for m in zone.material]) & (zone.facing[:, 2] > 0.9)
    paving = Paving(floor, stage.density(zone, mine))
    if floor_is_rock(room):
        return Rock(floor, paving.per_unit), paving
    frame = getattr(room, "door_surround", "") or ""
    return Stone.of(frame if frame.endswith("_doorframe_wall") else NO_FRAME_STONE), paving


def shaped(feature, room, style, skin, paving, number):
    """The faces of one feature in one style, at the room's floor."""
    rng = random.Random(f"{style}-{room.id}-{number}")
    if feature.kind == "plinth":
        faces = block(style, feature.plan, feature.height, skin, rng)
    else:
        faces = platform(style, feature.plan, feature.height, flight_of(feature, room), skin,
                         paving, rng)
    if faces is None:
        return None
    lift = room.floor_z
    return [Face(tuple((x, y, z + lift) for x, y, z in f.corners), f.uv, f.picture) for f in faces]


def todays(zone, room, feature):
    """Which of the zone's faces are today's solid for a plinth or a dais and its steps."""
    plans = [offset(counter_clockwise(feature.plan), 0.1)]
    flight = flight_of(feature, room) if feature.kind == "dais" else None
    if flight:
        plans.append([flight.point(s, w, 0)[:2] for s, w in
                      ((-0.1, -0.1), (flight.count * TREAD_DEPTH + 0.1, -0.1),
                       (flight.count * TREAD_DEPTH + 0.1, flight.width + 0.1),
                       (-0.1, flight.width + 0.1))])
    corners = zone.corners
    within = np.zeros(len(corners), bool)
    for plan in plans:
        ring = counter_clockwise(plan)
        inside = np.ones(corners.shape[:2], bool)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            inside &= ((b[0] - a[0]) * (corners[..., 1] - a[1])
                       - (b[1] - a[1]) * (corners[..., 0] - a[0])) >= -1e-6
        within |= inside.all(axis=1)
    z = corners[..., 2]
    top = room.floor_z + feature.height + 0.1
    within &= (z >= room.floor_z - 0.6).all(axis=1) & (z <= top).all(axis=1)
    floor = (np.abs(z - room.floor_z) < 0.05).all(axis=1) & (zone.facing[:, 2] > 0.9)
    return within & ~floor


def reshaped(zone, spec, room, style):
    """The zone with the room's plinths and daises in one style; None where the style has no
    form for this room."""
    skin, paving = skin_of(zone, spec, room)
    gone, faces = np.zeros(len(zone.corners), bool), []
    for number, feature in enumerate(room.features):
        if feature.kind not in ("plinth", "dais"):
            continue
        built = shaped(feature, room, style, skin, paving, number)
        if built is None:
            return None
        faces += built
        gone |= todays(zone, room, feature)
    return stage.swapped(zone, gone, faces)


# The check
# ---------------------------------------------------------------------------

def faults(faces, outline, height, flight=None, flight_back=0.0, step_faces=0):
    """What is wrong with a shape built from the floor at z 0; empty where nothing is."""
    out = stage.area_faults(faces)
    if out:
        return out
    points = counter_clockwise(outline)
    doubled, loose = stage.open_edges(faces)
    if step_faces:          # a stage's steps share its whole front edge: two solids, each sound
        doubled = any(stage.open_edges(part)[0]
                      for part in (faces[:-step_faces], faces[-step_faces:]))
    if doubled:
        out.append("faces turned against each other")
    if flight:                                          # the steps' backs, inside the platform
        def inside(p):
            return ((p[0] - flight.start[0]) * flight.out[0]
                    + (p[1] - flight.start[1]) * flight.out[1]) <= 1e-3
        loose = [(p, q) for p, q in loose if not (inside(p) and inside(q))]
    if any((p[2] > 1e-3 or q[2] > 1e-3) and not stage.buried((p, q), faces) for p, q in loose):
        out.append("an open edge")
    # the open sides (the floor, the steps' backs) lie in planes through this point
    origin = flight.point(flight_back, 0.0, 0.0) if flight else (0.0, 0.0, 0.0)
    volume = sum(float(np.dot(np.subtract(f.corners[0], origin),
                              np.cross(np.subtract(f.corners[1], origin),
                                       np.subtract(f.corners[2], origin)))) for f in faces)
    if volume <= 0:
        out.append("the fronts point inward")
    heights = [p[2] for f in faces for p in f.corners]
    if min(heights) < -1e-6 or max(heights) > height + 1e-6:
        out.append("a corner under the floor or over the height")
    if flight is None:
        for f in faces:
            for x, y, _z in f.corners:
                beyond = max(-turn(a, b, (x, y)) / math.dist(a, b)
                             for a, b in zip(points, points[1:] + points[:1]))
                if beyond > 0.5 + 1e-3:
                    out.append(f"stands out {beyond:.2f}")
    return sorted(set(out))


def features_of(base, kind):
    """(theme, spec, room, feature) of every feature of one kind under ``base``."""
    for theme, spec in stage.every_spec(base):
        for room in spec.rooms:
            for feature in room.features:
                if feature.kind == kind:
                    yield theme, spec, room, feature


def run_check(base):
    """Build every plinth and dais of the zones in every style and report counts and faults."""
    good = True
    stone = Stone.of("fortress_doorframe_wall")
    rock, paving = Rock("rock", 1 / 16), Paving("floor", 1 / 16)
    for kind in ("plinth", "dais"):
        found = list(features_of(base, kind))
        sides = sorted({len(f.plan) for *_x, f in found})
        print(f"{len(found)} {kind} outlines, {sides} corners, heights "
              f"{min(f.height for *_x, f in found):.1f} to {max(f.height for *_x, f in found):.1f}")
        for style, name in STYLES:
            for skin in (stone, rock):
                counts, gains, step_gains, bad, slabbed = [], [], [], [], 0
                for number, (theme, _spec, room, feature) in enumerate(found):
                    rng = random.Random(f"{style}-{number}")
                    flight = flight_of(feature, room) if kind == "dais" else None
                    if kind == "plinth":
                        faces = block(style, feature.plan, feature.height, skin, rng)
                    else:
                        faces = platform(style, feature.plan, feature.height, flight, skin,
                                         paving, rng)
                    if faces is None:
                        break
                    counts.append(len(faces))
                    slabbed += bool(stage.open_edges(faces)[1]) and any(
                        p[2] > 1e-3 for p, _q in stage.open_edges(faces)[1])
                    run = len(steps(style, flight, skin, paving)) if flight else 0
                    found_faults = faults(faces, feature.plan, feature.height, flight,
                                          -reach_back(style, skin), run)
                    if kind == "plinth" and len(faces) > MOST_FACES:
                        found_faults.append(f"{len(faces)} faces")
                    if kind == "dais":
                        corners = len(counter_clockwise(feature.plan))
                        gains.append((len(faces) - run - 3 * corners) / corners)
                        if flight:
                            step_gains.append(run / flight.count - 12)
                    if found_faults:
                        bad.append((theme, room.id, len(feature.plan), found_faults))
                if not counts:
                    continue
                extra = (f"; gains on a plain solid {max(gains):.1f} a corner and "
                         f"{max(step_gains):.0f} a step at most" if gains else "")
                if kind == "plinth":
                    extra = f", {slabbed} with an edge buried under a slab"
                print(f"  {style} {name:8s} {'hewn ' if skin.hewn else 'paved'}: "
                      f"{min(counts)} to {max(counts)} triangles, {len(bad)} faulty{extra}")
                for line in bad[:3]:
                    print("      ", line)
                good = good and not bad
    return good


# The sheet
# ---------------------------------------------------------------------------

#: The places: heading, theme, room, the player's (x, y) and the height of the floor they stand
#: on over the room's, and what they look at (x, y, height over the room's floor). The platforms'
#: and the blocks' make two halves of the sheet, with the same rows.
PLATFORMS = (
    ("a platform, from below", "fortress", "room_15",
     (-182.9, -465.5, 0.0), (-172.9, -477.5, 2.5)),
    ("a platform, on top", "fortress", "room_15",
     (-169.9, -485.5, 5.1), (-174.9, -477.5, 4.1)),
    ("a platform's steps", "lava_forge", "room_3", (90.0, 62.0, 0.0), (106.0, 39.0, 2.6)),
    ("on top, in a forge", "lava_forge", "room_3",
     (129.6, 31.8, 5.1), (134.6, 39.8, 4.1)),
    ("on bare rock, from below", "warren", "room_15",
     (220.0, -116.8, 0.0), (230.0, -104.8, 2.5)),
    ("on bare rock, on top", "warren", "room_15",
     (233.0, -96.8, 6.1), (228.0, -104.8, 5.1)))
BLOCKS = (
    ("a block, square", "fortress", "room_0", (-21.4, -20.9, 0.0), (-34.3, -27.2, 3.3)),
    ("a block, eight sides", "fortress", "room_11",
     (236.5, -482.8, 0.0), (242.8, -495.8, 3.3)),
    ("a block, wide", "lava_forge", "room_4", (111.0, -105.5, 0.0), (95.9, -124.5, 3.3)),
    ("eight sides, in a forge", "lava_forge", "room_5", (338.1, 8.9, 0.0), (336.7, -7.3, 3.3)),
    ("a block on bare rock", "warren", "room_11", (167.0, 24.2, 0.0), (180.1, 31.7, 5.5)),
    ("a block, low", "tomb", "room_15", (274.1, -10.3, 0.0), (265.8, 7.0, 2.3)))
SIZE = (520, 340)


def views_of(base, places):
    """(zone, spec, room, eye, toward, heading) of each place."""
    out, zones = [], {}
    for heading, theme, room_id, eye_at, look_at in places:
        if theme not in zones:
            zones[theme] = stage.zone_of(base, theme)
        zone, spec = zones[theme]
        room = next(r for r in spec.rooms if r.id == room_id)
        eye = still.stand(zone, eye_at[0], eye_at[1], room.floor_z + eye_at[2])
        if eye is None:
            raise ValueError(f"no player stands at {eye_at} in {theme} {room_id}")
        toward = (look_at[0], look_at[1], room.floor_z + look_at[2])
        out.append((zone, spec, room, eye, toward, heading))
    return out


def draw_places(base, places, size, sees):
    """A row for each style and one for today's, a column for each place."""
    views = views_of(base, places)
    rows = []
    for style, _name in STYLES:
        row = []
        for zone, spec, room, eye, toward, _heading in views:
            changed = reshaped(zone, spec, room, style)
            row.append("not used on rock" if changed is None
                       else still.draw(changed, eye, toward, size, sees).image)
        rows.append((style, row))
    rows.append(("today", [still.draw(zone, eye, toward, size, sees).image
                           for zone, _s, _r, eye, toward, _h in views]))
    return rows, [view[5] for view in views]


def draw_sheets(base, folder, size=SIZE):
    """The two sheets, one pick each: the platforms and the blocks."""
    for name, places, sees in (("platforms", PLATFORMS, 62.0), ("blocks", BLOCKS, 80.0)):
        rows, headings = draw_places(base, places, size, sees)
        stage.sheet(rows, headings, os.path.join(folder, f"{name}_sheet.png"), size)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True, help="the folder of built zones")
    parser.add_argument("--out", help="the folder to write the two sheets in")
    parser.add_argument("--check", action="store_true", help="check the five styles")
    args = parser.parse_args()
    if args.check and not run_check(args.base):
        sys.exit(1)
    if args.out:
        draw_sheets(args.base, args.out)


if __name__ == "__main__":
    main()
