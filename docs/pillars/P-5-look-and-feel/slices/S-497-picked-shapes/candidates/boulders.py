"""
Five boulders to pick from (S-497 task 1). No generator code uses this.

Each of the five is ``(outline, height, rng) -> triangles``: ``outline`` is the boulder's (x, y)
points on the floor, z runs from 0 at the floor, each triangle is three (x, y, z) corners
counter-clockwise from outside. The foot is the outline, no face leans out, and there are at
most 30 faces.

    python boulders.py --check --base <built zones>
    python boulders.py --base <built zones> --out boulders_sheet.png

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it.
"""

from __future__ import annotations

import argparse
import glob
import math
import random
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6]))

from analyzer import still                                      # noqa: E402
from generators.zone_spec import ZoneSpec                       # noqa: E402

TAU = 2 * math.pi


# Building blocks
# ---------------------------------------------------------------------------

class _Plan:
    """An outline with its middle and its reach in every direction from it."""

    def __init__(self, outline):
        pts = [(float(x), float(y)) for x, y in outline]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        self.points = pts if area > 0 else pts[::-1]
        self.middle = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

    def angle(self, p, about=None):
        cx, cy = about or self.middle
        return math.atan2(p[1] - cy, p[0] - cx) % TAU

    def edge_hit(self, turn):
        """Where the ray from the middle at ``turn`` leaves the outline."""
        cx, cy = self.middle
        dx, dy = math.cos(turn), math.sin(turn)
        best = None
        for (ax, ay), (bx, by) in zip(self.points, self.points[1:] + self.points[:1]):
            ex, ey = bx - ax, by - ay
            det = ex * dy - ey * dx
            if abs(det) < 1e-12:
                continue
            t = (ex * (ay - cy) - ey * (ax - cx)) / det
            s = (dx * (ay - cy) - dy * (ax - cx)) / det
            if t > 0 and -1e-9 <= s <= 1 + 1e-9 and (best is None or t < best):
                best = t
        return (cx + dx * best, cy + dy * best)

    def inside(self, turn, share, z):
        """The point ``share`` of the way from the middle to the outline at ``turn``."""
        cx, cy = self.middle
        x, y = self.edge_hit(turn % TAU)
        return (cx + (x - cx) * share, cy + (y - cy) * share, z)

    def foot(self):
        return [(x, y, 0.0) for x, y in self.points]


def _turns_left(a, b, c):
    """Whether a face is counter-clockwise seen from above, so it does not lean out."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 1e-6


def _zip(outer, inner):
    """The band of faces between two rings, both counter-clockwise: of all the ways to lace
    them in which no face leans out, the one with the shortest lacing."""
    outer, inner = list(outer), list(inner)
    n, m = len(outer), len(inner)
    best = None
    for first in range(m):
        ring = inner[first:] + inner[:first]
        reach = {(0, 0): (0.0, None, None)}
        for i in range(n + 1):
            for j in range(m + 1):
                if (i, j) not in reach:
                    continue
                cost = reach[i, j][0]
                here_o, here_i = outer[i % n], ring[j % m]
                for step, face in (((i + 1, j), (here_o, outer[(i + 1) % n], here_i)),
                                   ((i, j + 1), (here_i, here_o, ring[(j + 1) % m]))):
                    if step[0] > n or step[1] > m or not _turns_left(*face):
                        continue
                    total = cost + math.dist(outer[step[0] % n], ring[step[1] % m]) ** 2
                    if step not in reach or total < reach[step][0]:
                        reach[step] = (total, (i, j), face)
        if (n, m) in reach and (best is None or reach[n, m][0] < best[0]):
            faces, at = [], (n, m)
            while reach[at][1] is not None:
                faces.append(reach[at][2])
                at = reach[at][1]
            best = (reach[n, m][0], faces[::-1])
    if best is None:
        raise ValueError("two rings that cannot be laced")
    return best[1]


def _fan(ring, apex):
    return [(a, b, apex) for a, b in zip(ring, ring[1:] + ring[:1])]


def _cap(ring):
    """A ring closed without a point of its own, cut along its shorter diagonals."""
    ring, out = list(ring), []
    while len(ring) > 3:
        def length(i):
            a, c = ring[i - 1], ring[(i + 1) % len(ring)]
            return math.dist(a, c)

        def convex(i):
            a, b, c = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0

        i = min((i for i in range(len(ring)) if convex(i)), key=length)
        out.append((ring[i - 1], ring[i], ring[(i + 1) % len(ring)]))
        del ring[i]
    out.append(tuple(ring))
    return out


def _domed(ring, inside):
    """A ring closed over points standing inside it, its edges turned to the shortest."""
    faces = _cap(ring)
    for x, y, z in inside:
        # a point on a diagonal is moved a hair off it, so that no face has no area
        for nudge in (0.0, 0.01, -0.013, 0.029, -0.031):
            p = (x + nudge, y + nudge * 0.6, z)
            holds = [k for k, (a, b, c) in enumerate(faces)
                     if _turns_left(a, b, p) and _turns_left(b, c, p) and _turns_left(c, a, p)]
            if holds:
                a, b, c = faces[holds[0]]
                faces[holds[0]:holds[0] + 1] = [(a, b, p), (b, c, p), (c, a, p)]
                _flip(faces)
                break
        else:
            raise ValueError("a point outside the ring")
    return faces


def _flip(faces):
    """Turn each shared edge to the shorter diagonal of its two faces."""
    for _ in range(40):
        for i, f in enumerate(faces):
            done = False
            for k in range(3):
                a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]
                for j, g in enumerate(faces):
                    if j != i and a in g and b in g:
                        d = next(p for p in g if p not in (a, b))
                        if (math.dist(c, d) < math.dist(a, b) - 1e-6
                                and _turns_left(a, d, c) and _turns_left(d, b, c)):
                            faces[i], faces[j] = (a, d, c), (d, b, c)
                            done = True
                        break
                if done:
                    break
            if done:
                break
        else:
            return


def _over(plan, rng, share, wobble, z):
    """A ring with a point over each of the outline's, ``share`` of the way out; ``z(p)`` is
    its height over the floor point ``p``."""
    out = []
    for p in plan.points:
        part = share + rng.uniform(-wobble, wobble)
        x = plan.middle[0] + (p[0] - plan.middle[0]) * part
        y = plan.middle[1] + (p[1] - plan.middle[1]) * part
        out.append((x, y, z(x, y)))
    return out


def _band(low, high):
    """The faces between two rings with a point each, a pair to a side."""
    out, n = [], len(low)
    for i in range(n):
        a, b, c, d = low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]
        two = [(a, b, c), (a, c, d)]
        other = [(a, b, d), (b, c, d)]
        fits = [t for t in (two, other) if all(_turns_left(*f) for f in t)]
        out += min(fits, key=lambda t: math.dist(*((a, c) if t is two else (b, d))))
    return out


def _halves(plan, turn, off, floor_of_cleft):
    """The outline cut in two along a line at ``turn`` passing ``off`` (a share of the reach) to
    its left. Each half is its ring counter-clockwise, both holding the same three points of the
    cut: its two ends on the outline, at the floor, and one between them ``floor_of_cleft`` up."""
    cx, cy = plan.middle
    reach = min(math.dist(plan.middle, plan.edge_hit(turn + k * math.pi / 8)) for k in range(16))
    nx, ny = -math.sin(turn), math.cos(turn)
    through = (cx + nx * off * reach, cy + ny * off * reach)

    def side(p):
        return (p[0] - through[0]) * nx + (p[1] - through[1]) * ny

    ring, cuts = [], []
    pts = plan.points
    for a, b in zip(pts, pts[1:] + pts[:1]):
        ring.append(a)
        sa, sb = side(a), side(b)
        if (sa > 0) != (sb > 0):
            t = sa / (sa - sb)
            c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            cuts.append(len(ring))
            ring.append(c)
    first, second = cuts[0], cuts[-1]
    one = ring[first:second + 1]
    two = ring[second:] + ring[:first + 1]
    ends = ring[first], ring[second]
    between = ((ends[0][0] + ends[1][0]) / 2, (ends[0][1] + ends[1][1]) / 2, floor_of_cleft)
    halves = []
    for half in (one, two):
        full = [(x, y, 0.0) for x, y in half] + [between]
        mx = sum(p[0] for p in half) / len(half)
        my = sum(p[1] for p in half) / len(half)
        halves.append((full, (mx, my)))
    return halves


def _toward(about, p, share, z):
    return (about[0] + (p[0] - about[0]) * share, about[1] + (p[1] - about[1]) * share, z)


# The five
# ---------------------------------------------------------------------------

def hump(outline, height, rng):
    """A low weathered hump: a round shoulder and a blunt off-centre crown, no edge left sharp."""
    plan = _Plan(outline)
    h = height * 0.82
    high = rng.uniform(0, TAU)

    def z(x, y):
        lean = math.cos(plan.angle((x, y)) - high)
        return h * (0.56 + 0.10 * lean + rng.uniform(-0.05, 0.05))

    shoulder = _over(plan, rng, 0.84, 0.04, z)
    crown = [plan.inside(high, 0.36, h), plan.inside(high + math.pi * 0.95, 0.30, h * 0.90)]
    return _band(plan.foot(), shoulder) + _domed(shoulder, crown)


def split(outline, height, rng):
    """A block split three ways: clefts down to the floor, three chunks of unlike height."""
    plan = _Plan(outline)
    h = height
    heart = (plan.middle[0], plan.middle[1], 0.08 * h)
    base = rng.uniform(0, TAU)
    levels = [1.0, rng.uniform(0.80, 0.88), rng.uniform(0.60, 0.70)]
    rng.shuffle(levels)
    turns = [(base + k * TAU / 3) % TAU for k in range(3)]
    ends = []
    for turn in turns:
        # a cleft that would end a hair from a corner of the outline ends on the corner
        x, y = plan.edge_hit(turn)
        near = min(plan.points, key=lambda p: math.dist(p, (x, y)))
        if math.dist(near, (x, y)) < 0.8:
            x, y = near
        ends.append((x, y, 0.0))
    faces = []
    for k in range(3):
        here, there = ends[k], ends[(k + 1) % 3]
        span = (plan.angle(there) - plan.angle(here)) % TAU
        corners = sorted((p for p in plan.points
                          if 1e-6 < (plan.angle(p) - plan.angle(here)) % TAU < span - 1e-6),
                         key=lambda p: (plan.angle(p) - plan.angle(here)) % TAU)
        ring = [here] + [(x, y, 0.0) for x, y in corners] + [there, heart]
        middle = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
        top = [_toward(middle, _toward(heart, end, 0.90, 0.0), rng.uniform(0.68, 0.74),
                       h * levels[k] * rng.uniform(0.86, 1.0)) for end in (here, there)]
        top.append(_toward(middle, heart, rng.uniform(0.50, 0.58), h * levels[k]))
        faces += _zip(ring, top) + [tuple(top)]
    return faces


def slab(outline, height, rng):
    """A leaning slab: one broad flat face tipped from knee height up to a thick broken edge."""
    plan = _Plan(outline)
    h = height
    high = rng.uniform(0, TAU)
    reach = [math.cos(plan.angle(p) - high) * math.dist(plan.middle, p) for p in plan.points]
    low_at, high_at = min(reach), max(reach)

    def z(x, y):
        along = (x - plan.middle[0]) * math.cos(high) + (y - plan.middle[1]) * math.sin(high)
        share = min(1.0, max(0.0, (along / 0.9 - low_at) / (high_at - low_at)))
        return h * (0.10 + 0.90 * share)

    top = []
    for p in plan.points:
        lift = (math.dist(plan.middle, p) * math.cos(plan.angle(p) - high) - low_at) / (high_at - low_at)
        part = 0.95 - 0.27 * lift + rng.uniform(-0.03, 0.03)     # the high end slopes back
        x = plan.middle[0] + (p[0] - plan.middle[0]) * part
        y = plan.middle[1] + (p[1] - plan.middle[1]) * part
        top.append((x, y, z(x, y)))
    return _band(plan.foot(), top) + _cap(top)


def grown(outline, height, rng):
    """Two rocks grown together: a big peaked one and a small one, with a saddle between."""
    plan = _Plan(outline)
    h = height
    halves = _halves(plan, rng.uniform(0, TAU),
                     rng.choice((-1, 1)) * rng.uniform(0.22, 0.30), 0.24 * h)
    faces = []
    big = max(range(2), key=lambda i: _area(halves[i][0][:-1]))
    for number, (ring, middle) in enumerate(halves):
        is_big = number == big
        count = 4 if is_big else 3
        top_h = h * (1.0 if is_big else 0.62)
        start = rng.uniform(0, TAU)
        crown = []
        for k in range(count):
            turn = start + k * TAU / count + rng.uniform(-0.25, 0.25)
            reach_to = _ray(ring[:-1], middle, turn)
            share = rng.uniform(0.54, 0.66)
            crown.append(_toward(middle, reach_to, share, top_h * rng.uniform(0.66, 0.84)))
        over = crown[rng.randrange(count)]
        peak = _toward(middle, over, rng.uniform(0.0, 0.3), top_h)
        faces += _zip(ring, crown) + _fan(crown, peak)
    return faces


def stump(outline, height, rng):
    """A broken stump: steep sides snapped off jaggedly, one tooth left standing."""
    plan = _Plan(outline)
    h = height
    tooth = rng.randrange(len(plan.points))
    levels = [rng.uniform(0.40, 0.48) for _p in plan.points]
    for k, level in enumerate((1.0, 0.86)):
        levels[(tooth + k) % len(levels)] = level
    across = (tooth + len(levels) // 2) % len(levels)
    levels[across] = 0.60
    given = iter(levels)
    top = _over(plan, rng, 0.86, 0.04, lambda x, y: h * next(given))
    hollow = plan.inside(plan.angle(plan.points[across]), 0.10, h * 0.34)
    return _band(plan.foot(), top) + _domed(top, [hollow])


def _area(ring):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))


def _ray(ring, middle, turn):
    """Where the ray from ``middle`` at ``turn`` leaves the ring."""
    plan = _Plan([(p[0], p[1]) for p in ring])
    plan.middle = middle
    return plan.edge_hit(turn % TAU)


SHAPES = (("a", hump), ("b", split), ("c", slab), ("d", grown), ("e", stump))


# The check
# ---------------------------------------------------------------------------

def faults(faces, outline, height):
    """What is wrong with a boulder's faces; empty where nothing is."""
    out = []
    plan = _Plan(outline)
    if len(faces) > 30:
        out.append(f"{len(faces)} faces")
    key = lambda p: (round(p[0], 5), round(p[1], 5), round(p[2], 5))       # noqa: E731
    edges, volume = Counter(), 0.0
    for f in faces:
        a, b, c = (np.array(p) for p in f)
        normal = np.cross(b - a, c - a)
        size = np.linalg.norm(normal)
        if size < 1e-6:
            out.append("a face with no area")
        elif normal[2] / size < -1e-6:
            out.append(f"a face leans out ({normal[2] / size:.3f})")
        volume += float(np.dot(a, np.cross(b, c))) / 6
        for p, q in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            edges[(key(p), key(q))] += 1
        if not all(-1e-6 <= p[2] <= height + 1e-6 for p in f):
            out.append("a corner under the floor or over the height")
    if any(n > 1 for n in edges.values()):
        out.append("faces turned against each other")
    open_edges = [(p, q) for (p, q) in edges if (q, p) not in edges]
    if any(p[2] != 0 or q[2] != 0 for p, q in open_edges):
        out.append("an open edge above the floor")
    if volume <= 0:
        out.append("the fronts point inward")
    # the foot: the open edges run once round the outline, through all its points
    loop = _area([(p[0], p[1]) for p, _q in _chain(open_edges)]) if open_edges else 0.0
    if abs(loop - _area(plan.points)) > 1e-3:
        out.append("the foot is not the outline")
    feet = {(p[0], p[1]) for p, _q in open_edges}
    if any((round(x, 5), round(y, 5)) not in feet for x, y in plan.points):
        out.append("an outline point is no corner of the foot")
    for p, q in open_edges:
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if not any(_on(mid, a, b) for a, b in zip(plan.points, plan.points[1:] + plan.points[:1])):
            out.append("the foot leaves the outline")
    return sorted(set(out))


def _chain(edges):
    after = {p: q for p, q in edges}
    start = p = next(iter(after))
    out = []
    while True:
        out.append((p, after[p]))
        p = after[p]
        if p == start or len(out) > len(after):
            break
    return out if len(out) == len(edges) else []


def _on(p, a, b):
    cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    return abs(cross) / math.dist(a, b) < 1e-3


# The sheet
# ---------------------------------------------------------------------------

#: The three places: theme, room, where the player stands (x, y), and what they look at
#: (x, y, height over the floor).
PLACES = (("cave", "room_7", (398.1, 238.7), (389.0, 256.5, 3.0)),
          ("warren", "room_1", (156.4, 79.3), (137.8, 71.8, 3.0)),
          ("mine_delve", "room_2", (51.9, -365.1), (39.8, -381.0, 3.0)))
SIZE = (560, 350)


def zone_of(base, theme):
    eqg = glob.glob(f"{base}/{theme}/*/v1/ev_{theme}.eqg")[0]
    return still.load(eqg), ZoneSpec.load(eqg[:-4] + ".spec.json")


def boulders_of(zone, room):
    """Each boulder of the room with the mesh faces that are its block today."""
    middle = zone.corners.mean(axis=1)
    wall = np.array([not name.endswith("_floor") for name in zone.names])[zone.material]
    out = []
    for feature in room.features:
        if feature.kind != "boulder":
            continue
        plan = np.array(feature.plan, float)
        low, high = plan.min(0) - 0.1, plan.max(0) + 0.1
        mine = ((middle[:, 0] > low[0]) & (middle[:, 0] < high[0])
                & (middle[:, 1] > low[1]) & (middle[:, 1] < high[1])
                & (middle[:, 2] > room.floor_z + 0.05)
                & (middle[:, 2] < room.floor_z + feature.height + 0.1) & wall)
        out.append((feature, np.nonzero(mine)[0]))
    return out


def density(zone, faces):
    """Picture repeats to a unit on today's boulder sides."""
    facing = zone.facing
    values = []
    for i in faces:
        if abs(facing[i, 2]) > 0.3:
            continue
        c, uv = zone.corners[i], zone.uv[i]
        edges = np.array([c[1] - c[0], c[2] - c[0]])
        steps = np.array([uv[1] - uv[0], uv[2] - uv[0]])
        values.append(np.linalg.svd(np.linalg.pinv(edges) @ steps)[1][:2].mean())
    return float(np.median(values))


def mapped(faces, per_unit):
    """(corners, normals, uv) of faceted faces, the picture laid in each face's own plane."""
    corners = np.array(faces, float)
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    across = np.cross((0.0, 0.0, 1.0), normal)
    flat = np.linalg.norm(across, axis=1) < 0.25
    across[flat] = np.cross((0.0, 1.0, 0.0), normal[flat])
    across /= np.linalg.norm(across, axis=1)[:, None]
    up = np.cross(normal, across)
    from_middle = corners - corners.reshape(-1, 3).mean(axis=0)
    uv = np.stack([np.einsum("fkj,fj->fk", from_middle, across),
                   -np.einsum("fkj,fj->fk", from_middle, up)], axis=2) * per_unit
    return corners, np.repeat(normal[:, None], 3, axis=1), uv


def reshaped(zone, room, shape, letter):
    """The zone with the room's boulders turned into ``shape``."""
    found = boulders_of(zone, room)
    gone = np.concatenate([faces for _f, faces in found])
    keep = np.ones(len(zone.corners), bool)
    keep[gone] = False
    corners, normals, uv, material = ([zone.corners[keep]], [zone.normals[keep]],
                                      [zone.uv[keep]], [zone.material[keep]])
    for number, (feature, faces) in enumerate(found):
        rng = random.Random(f"{letter}-{room.id}-{number}-{round(feature.plan[0][0], 1)}")
        built = shape(feature.plan, feature.height, rng)
        bad = faults(built, feature.plan, feature.height)
        if bad:
            raise ValueError(f"{letter} {room.id} {number}: {bad}")
        c, n, t = mapped(built, density(zone, faces))
        c = c + (0.0, 0.0, room.floor_z)
        paint = np.bincount(zone.material[faces]).argmax()
        corners.append(c)
        normals.append(n)
        uv.append(t)
        material.append(np.full(len(c), paint, dtype=zone.material.dtype))
    return replace(zone, corners=np.concatenate(corners), normals=np.concatenate(normals),
                   uv=np.concatenate(uv), material=np.concatenate(material))


def run_check(base):
    shapes_checked, bad = {letter: [] for letter, _s in SHAPES}, []
    outlines = []
    for eqg in sorted(glob.glob(f"{base}/*/*/v1/ev_*.eqg")):
        spec = ZoneSpec.load(eqg[:-4] + ".spec.json")
        outlines += [(f.plan, f.height) for r in spec.rooms for f in r.features if f.kind == "boulder"]
    for letter, shape in SHAPES:
        for number, (plan, height) in enumerate(outlines):
            for seed in range(100):
                faces = shape(plan, height, random.Random(f"{letter}-{number}-{seed}"))
                shapes_checked[letter].append(len(faces))
                found = faults(faces, plan, height)
                if found:
                    bad.append((letter, number, seed, found))
    print(f"{len(outlines)} built outlines, 100 seeds each")
    for letter, counts in shapes_checked.items():
        print(f"  {letter}: {min(counts)} to {max(counts)} triangles, "
              f"{sum(1 for b in bad if b[0] == letter)} faulty")
    for b in bad[:12]:
        print("  ", b)
    return not bad


def sheet(rows, path):
    """Six labelled rows of three pictures; ``rows`` is (label, [images])."""
    from PIL import Image, ImageDraw, ImageFont
    margin, gap = 90, 6
    width, height = SIZE
    out = Image.new("RGB", (margin + 3 * (width + gap), len(rows) * (height + gap)), (235, 235, 235))
    pen = ImageDraw.Draw(out)
    big = ImageFont.truetype("arialbd.ttf", 56)
    small = ImageFont.truetype("arialbd.ttf", 24)
    for r, (label, images) in enumerate(rows):
        y = r * (height + gap)
        pen.text((margin / 2, y + height / 2), label, fill=(0, 0, 0), anchor="mm",
                 font=big if len(label) == 1 else small)
        for c, image in enumerate(images):
            out.paste(Image.fromarray(image), (margin + c * (width + gap), y))
    out.save(path)


def views_of(base):
    out = []
    for theme, room_id, eye_at, look_at in PLACES:
        zone, spec = zone_of(base, theme)
        room = next(r for r in spec.rooms if r.id == room_id)
        eye = still.stand(zone, *eye_at, room.floor_z)
        if eye is None:
            raise ValueError(f"no player stands at {eye_at} in {theme} {room_id}")
        out.append((zone, room, eye, (look_at[0], look_at[1], room.floor_z + look_at[2])))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True, help="the folder of built zones")
    parser.add_argument("--out", help="the sheet to write (png)")
    parser.add_argument("--check", action="store_true", help="check the five shapes")
    args = parser.parse_args()
    if args.check and not run_check(args.base):
        sys.exit(1)
    if args.out:
        views = views_of(args.base)
        rows = [(letter, [still.draw(reshaped(z, room, shape, letter), eye, toward, SIZE).image
                          for z, room, eye, toward in views]) for letter, shape in SHAPES]
        rows.append(("today", [still.draw(z, eye, toward, SIZE).image
                               for z, _r, eye, toward in views]))
        sheet(rows, args.out)


if __name__ == "__main__":
    main()
