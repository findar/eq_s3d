"""
Five corner trims to pick from (S-497 task 4). No generator code uses this.

Each of the five is ``(corner, a, b, z0, z1, width) -> triangles``:

- ``corner``: (x, y) where the two walls meet.
- ``a``, ``b``: unit (x, y) from the corner along each wall, ordered so that the room lies
  counter-clockwise from ``a`` to ``b``. Under 180 degrees between them is an inner corner,
  over it an outer one; any angle works.
- ``z0``, ``z1``: the heights it stands from and to. ``block`` takes the band's own.
- ``width``: how far it may reach along each wall, one number or (along a, along b). 0 on a side
  that has no room (a door at the corner): it then only stands proud of the other wall.

Each triangle is three (x, y, z) corners counter-clockwise from the room.

    python trims.py --check
    python trims.py --base <built zones> --tomb <tomb.eqg> --out trims_sheet.png \
        --door trims_door.png

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it; ``<tomb.eqg>``
is the build of: graph, medium, 12 rooms, tomb, seed 3, pack painted_all.
"""

from __future__ import annotations

import argparse
import glob
import math
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6]))

from analyzer import still                                      # noqa: E402
from generators.textures.recipes import resolve                 # noqa: E402
from generators.zone_spec import ZoneSpec                       # noqa: E402

TAU = 2 * math.pi
#: How far a stone laid flush in a wall is drawn off it, so that it shows over the wall's face.
FLUSH = 0.04


# Building blocks
# ---------------------------------------------------------------------------

class _Corner:
    def __init__(self, corner, a, b, width):
        self.c = np.array(corner, float)
        self.a = np.array(a, float) / np.linalg.norm(a)
        self.b = np.array(b, float) / np.linalg.norm(b)
        self.na = np.array([-self.a[1], self.a[0]])              # out of wall a, into the room
        self.nb = np.array([self.b[1], -self.b[0]])
        self.angle = (math.atan2(self.b[1], self.b[0]) - math.atan2(self.a[1], self.a[0])) % TAU
        self.widths = tuple(width) if hasattr(width, "__len__") else (width, width)

    def miter(self, d):
        """The point ``d`` proud of both walls."""
        return self.c + (self.na + self.nb) * d / (1.0 + float(self.na @ self.nb))

    def wrap(self, along, d):
        """A profile from wall a to wall b: ``d`` proud of both, reaching ``along`` each (never
        less than it must to close: a side with no room gets just that)."""
        least = max(0.0, float((self.miter(d) - self.c) @ self.a))
        wa, wb = (max(min(w, along), least) for w in self.widths)
        points = [self.c + self.a * wa, self.c + self.a * wa + self.na * d, self.miter(d),
                  self.c + self.b * wb + self.nb * d, self.c + self.b * wb]
        out = [points[0]]
        for p in points[1:]:
            if np.linalg.norm(p - out[-1]) > 1e-6:
                out.append(p)
        return out


def _at(p, z):
    return (float(p[0]), float(p[1]), float(z))


def _sides(profile, z0, z1):
    out = []
    for p, q in zip(profile, profile[1:]):
        out += [(_at(p, z0), _at(q, z0), _at(q, z1)), (_at(p, z0), _at(q, z1), _at(p, z1))]
    return out


def _ears(points):
    """A counter-clockwise plan polygon cut into triangles."""
    ring = list(points)

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    out = []
    while len(ring) >= 3:
        for i in range(len(ring)):
            a, b, c = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
            if cross(a, b, c) > 1e-9 and not any(
                    min(cross(a, b, p), cross(b, c, p), cross(c, a, p)) > -1e-9 for p in ring
                    if p is not a and p is not b and p is not c):
                out.append((a, b, c))
                del ring[i]
                break
        else:
            raise ValueError("no ear")
    return out


def _ring(k, profile):
    """The trim's outline on the floor, the corner first."""
    out = [k.c]
    for p in profile:
        if min(np.linalg.norm(p - q) for q in out) > 1e-6:
            out.append(p)
    return out


def _lid(k, profile, z, up):
    faces = [tuple(_at(p, z) for p in t) for t in _ears(_ring(k, profile))]
    return faces if up else [f[::-1] for f in faces]


def _post(k, profile, z0, z1, top=True, bottom=False):
    faces = _sides(profile, z0, z1)
    if top:
        faces += _lid(k, profile, z1, True)
    if bottom:
        faces += _lid(k, profile, z0, False)
    return faces


# The five
# ---------------------------------------------------------------------------

def quoins(corner, a, b, z0, z1, width):
    """Long-and-short quoins: a slim proud arris, and course on course a long dressed stone in
    one wall and a short one in the other, turn about, laid flush as a door frame's are."""
    k = _Corner(corner, a, b, width)
    profile = k.wrap(1.1, 0.45)
    faces = _post(k, profile, z0, z1)
    courses = _courses(z0, z1, len(faces))
    step = (z1 - z0) / courses
    for n in range(courses):
        for side, (along, normal, room_for) in enumerate(((k.a, k.na, k.widths[0]),
                                                         (k.b, k.nb, k.widths[1]))):
            start = float((profile[0 if side == 0 else -1] - k.c) @ along)
            end = min(room_for, 4.0 if side == n % 2 else 2.4)
            if end - start < 0.4:
                continue
            p = k.c + along * start + normal * FLUSH
            q = k.c + along * end + normal * FLUSH
            if side == 0:                                        # counter-clockwise from the room
                p, q = q, p
            low, high = z0 + n * step, z0 + (n + 1) * step
            faces += [(_at(p, low), _at(q, low), _at(q, high)),
                      (_at(p, low), _at(q, high), _at(p, high))]
    return faces


def _courses(z0, z1, used):
    """How many courses of quoins stand from ``z0`` to ``z1``: about six units high each, and
    no more than the 40 faces hold."""
    return max(1, min((40 - used) // 4, round((z1 - z0) / 6.0)))


def pier(corner, a, b, z0, z1, width):
    """A plain square pier standing in (or wrapped round) the corner, floor to head."""
    k = _Corner(corner, a, b, width)
    d = 1.6 if k.angle < math.pi else 1.1
    return _post(k, k.wrap(d, d), z0, z1)


def chamfered(corner, a, b, z0, z1, width):
    """A deep pier with its edge cut off, on a square foot."""
    k = _Corner(corner, a, b, width)
    inner = k.angle < math.pi
    along, d = (2.2, 2.2) if inner else (1.5, 1.5)
    profile = k.wrap(along, d)
    point = k.miter(d)
    at = next(i for i, p in enumerate(profile) if np.linalg.norm(p - point) < 1e-6)
    share = 0.6 if inner else 0.7
    cut = profile[:at]
    if at > 0:
        cut.append(point + (profile[at - 1] - point) * share)
    if at + 1 < len(profile):
        cut.append(point + (profile[at + 1] - point) * share)
    cut += profile[at + 1:]
    foot = min(z0 + 2.4, z1)
    faces = _sides(profile, z0, foot) + _post(k, cut, foot, z1)
    if 0 < at < len(profile) - 1:                                # the foot's ledge
        ledge = (cut[at], point, cut[at + 1])
        faces.append(tuple(_at(p, foot) for p in ledge))
    return faces


def half_round(corner, a, b, z0, z1, width):
    """A round shaft engaged in the corner."""
    k = _Corner(corner, a, b, width)
    r = min(1.7, max(0.9, min(k.widths)))
    off = 0.55 * r if k.angle < math.pi - 0.1 else 0.0
    middle = k.miter(off)
    reach = math.sqrt(r * r - off * off)
    start = k.c + k.a * (float((middle - k.c) @ k.a) + reach)
    end = k.c + k.b * (float((middle - k.c) @ k.b) + reach)
    first = math.atan2(*(start - middle)[::-1])
    sweep = (math.atan2(*(end - middle)[::-1]) - first) % TAU
    steps = max(3, min(7, math.ceil(sweep / math.radians(36))))
    profile = [middle + r * np.array([math.cos(first + sweep * i / steps),
                                      math.sin(first + sweep * i / steps)])
               for i in range(steps + 1)]
    profile[0], profile[-1] = start, end
    return _post(k, profile, z0, z1)


def block(corner, a, b, z0, z1, width):
    """One dressed stone over the corner, only as high as the band it is given."""
    k = _Corner(corner, a, b, width)
    return _post(k, k.wrap(2.8, 0.7), z0, z1, top=True, bottom=True)


TRIMS = (("a", quoins), ("b", pier), ("c", chamfered), ("d", half_round), ("e", block))


# The check
# ---------------------------------------------------------------------------

def faults(faces, corner, a, b, z0, z1, width):
    """What is wrong with a trim's faces; empty where nothing is."""
    k = _Corner(corner, a, b, width)
    out = []
    if len(faces) > 40:
        out.append(f"{len(faces)} faces")
    lines = ((k.na, k.a), (k.nb, k.b))

    def on_wall(p):
        rel = np.array(p[:2]) - k.c
        return any(abs(rel @ n) <= FLUSH + 1e-4 and rel @ t >= -1e-4 for n, t in lines)

    edges = Counter()
    key = lambda p: tuple(round(v, 5) for v in p)                     # noqa: E731
    for face in faces:
        p, q, r = (np.array(v) for v in face)
        normal = np.cross(q - p, r - p)
        size = np.linalg.norm(normal)
        if size < 1e-6:
            out.append("a face with no area")
            continue
        normal /= size
        # a step off the face's front is in the room, a step off its back is in the stone
        centre = (p + q + r) / 3
        if _in_stone(k, faces, centre + normal * 1e-3) or not _in_stone(k, faces, centre - normal * 1e-3):
            if not on_wall(centre):
                out.append("a front does not point outward")
        for x, y in ((face[0], face[1]), (face[1], face[2]), (face[2], face[0])):
            edges[(key(x), key(y))] += 1
    for x, y in edges:
        if (y, x) in edges or (on_wall(x) and on_wall(y)):
            continue
        if abs(x[2] - z0) < 1e-6 and abs(y[2] - z0) < 1e-6:
            continue
        # an upper part's edge may rest on the face of the part under it
        middle = (np.array(x) + np.array(y)) / 2
        if not any(_rests(middle, f) for f in faces
                   if not {x, y} <= {key(v) for v in f}):
            out.append("an open edge off the wall")
    return sorted(set(out))


def _in_stone(k, faces, point):
    """Whether a point is inside the trim, by the faces a ray from it straight away from the
    walls and up a little meets: the walls close the trim, so a way out through them counts."""
    away = k.miter(1.0) - k.c
    away /= np.linalg.norm(away)
    ray = np.array([away[0] * 0.913 + 0.0137, away[1] * 0.913 - 0.0071, 0.0113])
    hits = 0
    for face in faces:
        a, b, c = (np.array(v) for v in face)
        m = np.column_stack([b - a, c - a, -ray])
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        u, v, t = np.linalg.solve(m, point - a)
        hits += u >= 0 and v >= 0 and u + v <= 1 and t > 0
    return hits % 2 == 1


def _rests(point, face):
    a, b, c = (np.array(v) for v in face)
    normal = np.cross(b - a, c - a)
    normal /= np.linalg.norm(normal)
    if abs((point - a) @ normal) > 1e-5:
        return False
    return all(np.cross(q - p, point - p) @ normal >= -1e-5 for p, q in ((a, b), (b, c), (c, a)))


def _angle_case(degrees):
    turn = math.radians(degrees)
    return (12.0, -7.0), (1.0, 0.0), (math.cos(turn), math.sin(turn))


def run_check():
    good = True
    for letter, trim in TRIMS:
        counts, bad = [], []
        for degrees in (90, 112.5, 135, 157.5, 225, 270):
            corner, a, b = _angle_case(degrees)
            for width in (4.0, 1.5, (4.0, 0.0), (0.0, 4.0)):
                for z0, z1 in ((0.0, 15.0), (0.0, 46.8), (28.0, 34.0)):
                    faces = trim(corner, a, b, z0, z1, width)
                    counts.append(len(faces))
                    found = faults(faces, corner, a, b, z0, z1, width)
                    if found:
                        bad.append((degrees, width, z0, z1, found))
        good &= not bad
        print(f"{letter} {trim.__name__}: {min(counts)} to {max(counts)} triangles, "
              f"{len(bad)} faulty of {len(counts)}")
        for line in bad[:4]:
            print("    ", line)
    return good


# Drawing
# ---------------------------------------------------------------------------

#: The places: zone, room, the corner as shares of the room's box (or a point), its walls, how
#: far off the player stands and how far round from the middle of the corner, the height the
#: whole view reaches and the height the close one looks at.
PLACES = (
    dict(zone="tomb", room="room_2", at=("low", "low"), a=(1, 0), b=(0, 1), off=23.0, turn=20,
         reach=45.0, near=13.0, top=42.82, band=(10.05, 42.82), width=4.0),
    dict(zone="temple", room="room_7", at=("low", "low"), a=(1, 0), b=(0, 1), off=28.0, turn=20,
         reach=45.0, near=29.0, top=46.8, band=(28.67, 33.49), width=4.0),
    dict(zone="fortress", room="room_15", at=(-188.9, -394.2), a=None, b=None, off=26.0, turn=12,
         reach=45.0, near=33.0, top=None, band=None, width=4.0),
)
#: The tomb's corner with a door hard against it on one wall.
DOOR = dict(zone="tomb", room="room_2", at=("low", "high"), a=(0, -1), b=(1, 0), off=21.0,
            turn=-14, reach=45.0, near=13.0, top=42.82, band=(10.05, 42.82), width=(4.0, 0.0))
SIZE = (560, 350)
#: A cell of a sheet is two looks from one spot, side by side: the whole trim, and close on it.
HALF = (278, 350)
CLOSE = 30.0


def look(zone, eye, corner, floor, reach, near):
    """The two looks from ``eye``: floor to ``reach``, and close on the height ``near``."""
    flat = math.dist(eye[:2], corner)

    def one(low, high, size):
        middle = (low + high) / 2
        across = 2 * math.atan(math.tan((high - low) / 2) * size[0] / size[1])
        toward = (corner[0], corner[1], eye[2] + flat * math.tan(middle))
        return still.draw(zone, eye, toward, size, math.degrees(across)).image

    whole = one(math.atan2(floor - 4.0 - eye[2], flat), math.atan2(floor + reach - eye[2], flat), HALF)
    at = math.atan2(floor + near - eye[2], flat)
    close = one(at - math.radians(CLOSE) / 2, at + math.radians(CLOSE) / 2, HALF)
    gap = np.full((SIZE[1], SIZE[0] - 2 * HALF[0], 3), 235, np.uint8)
    return np.concatenate([whole, gap, close], axis=1)


def zone_of(path):
    return still.load(path), ZoneSpec.load(str(path)[:-4] + ".spec.json")


def outer_walls(zone, room, corner):
    """The two walls of the band's faces at an outer corner: (a, b), and the band's and the
    wall's heights over the floor."""
    corner = np.array(corner)
    near = (np.abs(zone.corners[:, :, :2] - corner).max(axis=2) < 0.15).any(axis=1)
    facing = zone.facing
    upright = np.abs(facing[:, 2]) < 0.3
    band = np.array([n.endswith("_frieze_wall") for n in zone.names])[zone.material]
    walls = {}
    for i in np.nonzero(near & upright & band)[0]:
        n = facing[i, :2]
        t = np.array([-n[1], n[0]])
        if (zone.corners[i].mean(axis=0)[:2] - corner) @ t < 0:
            t = -t
        walls[tuple(np.round(n, 2))] = (n, t)
    (n1, t1), (_n2, t2) = list(walls.values())[:2]
    a, b = (t1, t2) if np.array([-t1[1], t1[0]]) @ n1 > 0 else (t2, t1)
    z = zone.corners[near & upright & band][:, :, 2] - room.floor_z
    wall = zone.corners[near & upright][:, :, 2] - room.floor_z
    return tuple(a), tuple(b), (float(z.min()), float(z.max())), float(wall.max())


def placed(zones, place):
    """(zone, floor, corner, a, b, top, band, eye) of a place."""
    zone, spec = zones[place["zone"]]
    room = next(r for r in spec.rooms if r.id == place["room"])
    low, high = room.bounds
    if isinstance(place["at"][0], str):
        corner = tuple((low if s == "low" else high)[i] for i, s in enumerate(place["at"]))
        a, b, top, band = place["a"], place["b"], place["top"], place["band"]
    else:
        corner = place["at"]
        a, b, band, top = outer_walls(zone, room, corner)
    k = _Corner(corner, a, b, 1.0)
    out = math.atan2(k.a[1], k.a[0]) + k.angle / 2 + math.radians(place["turn"])
    at = k.c + place["off"] * np.array([math.cos(out), math.sin(out)])
    eye = still.stand(zone, at[0], at[1], room.floor_z)
    if eye is None:
        raise ValueError(f"no player stands at {at} in {place['zone']} {place['room']}")
    return zone, room.floor_z, corner, a, b, top, band, eye


def frame_of(zone):
    """The doorway frame's picture in the zone: its number, its name, and repeats to a unit."""
    number = next(i for i, n in enumerate(zone.names) if n.endswith("_doorframe_wall"))
    mine = np.nonzero((zone.material == number) & (np.abs(zone.facing[:, 2]) < 0.3))[0]
    rates = []
    for i in mine[:200]:
        c, uv = zone.corners[i], zone.uv[i]
        edges = np.array([c[1] - c[0], c[2] - c[0]])
        steps = np.array([uv[1] - uv[0], uv[2] - uv[0]])
        rates.append(np.linalg.svd(np.linalg.pinv(edges) @ steps)[1][:2])
    # the smaller way is the true size: a frame eases the other to whole stones
    return number, zone.names[number], float(np.median(rates))


def mapped(faces, name, per_unit, at, course=None):
    """(corners, normals, uv): the frame's jamb strip, stones stacked up the trim at their own
    size; faces less than 40 degrees apart share their light."""
    jamb = resolve(name).params["frame"]["strips"]["jamb"]
    corners = np.array(faces, float)
    flat = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    normals = np.repeat(flat[:, None], 3, axis=1)
    for i in range(len(corners)):
        for k in range(3):
            shared = (np.abs(corners - corners[i, k]).max(axis=2) < 1e-5).any(axis=1)
            alike = shared & (flat @ flat[i] > math.cos(math.radians(40)))
            total = flat[alike].sum(axis=0)
            normals[i, k] = total / np.linalg.norm(total)
    uv = np.zeros((len(corners), 3, 2))
    # the faces drawn a hair off a wall are the toothed stones
    at = np.array([at[0], at[1], 0.0])
    teeth = [i for i, (face, n) in enumerate(zip(corners, flat))
             if abs(n[2]) < 0.1 and abs(abs((face[0] - at) @ n) - FLUSH) < 1e-4]
    for i, (face, n) in enumerate(zip(corners, flat)):
        if abs(n[2]) > 0.7:
            uv[i] = face[:, :2] * per_unit + (0.0, jamb[0] / 256.0)
            continue
        across = np.cross((0.0, 0.0, 1.0), n)
        across /= np.linalg.norm(across)
        s = face @ across
        uv[i, :, 0] = face[:, 2] * per_unit
        if course:                                      # quoins: a stone to a course
            foot, high = course
            uv[i, :, 0] = (face[:, 2] - foot) / high / resolve(name).params["frame"]["cols"]
        if i in teeth:
            # a toothed stone shows its own joints: under it, and at its outer end
            mate = next(j for j in teeth if j != i and np.abs(flat[j] - n).max() < 1e-6
                        and len({tuple(v) for v in np.round(np.r_[face, corners[j]], 4)}) == 4)
            both = np.r_[face, corners[mate]]
            ends = both @ across
            outer = ends.max() if ends.max() - at @ across > at @ across - ends.min() else ends.min()
            uv[i, :, 1] = jamb[0] / 256.0 + np.abs(outer - s) * per_unit
        else:
            # the face takes the middle of a stone, so no joint runs down its edge
            middle = (jamb[0] + jamb[1]) / 512.0
            uv[i, :, 1] = middle + (s - (s.min() + s.max()) / 2) * per_unit
    return corners, normals, uv


def trimmed(where, trim, letter, width):
    """The zone with the trim standing at the place's corner."""
    zone, floor, corner, a, b, top, band, _eye = where
    if trim is block:
        z0, z1 = max(0.0, band[0] - 0.6), min(top, band[1] + 0.6)
    else:
        z0, z1 = 0.0, top
    faces = trim(corner, a, b, z0, z1, width)
    bad = faults(faces, corner, a, b, z0, z1, width)
    if bad:
        raise ValueError(f"{letter} at {corner}: {bad}")
    number, name, rate = frame_of(zone)
    course = None
    if trim is quoins:
        profile = _Corner(corner, a, b, width).wrap(1.1, 0.45)
        used = len(_post(_Corner(corner, a, b, width), profile, z0, z1))
        course = (z0, (z1 - z0) / _courses(z0, z1, used))
    corners, normals, uv = mapped(faces, name, rate, corner, course)
    corners = corners + (0.0, 0.0, floor)
    return replace(zone, corners=np.concatenate([zone.corners, corners]),
                   normals=np.concatenate([zone.normals, normals]),
                   uv=np.concatenate([zone.uv, uv]),
                   material=np.concatenate([zone.material,
                                            np.full(len(corners), number, zone.material.dtype)]))


def rows_for(wheres, places):
    def shot(zone, w, p):
        _zone, floor, corner, _a, _b, _top, _band, eye = w
        return look(zone, eye, corner, floor, p["reach"], p["near"])

    rows = [(letter, [shot(trimmed(w, trim, letter, p["width"]), w, p)
                      for w, p in zip(wheres, places)]) for letter, trim in TRIMS]
    rows.append(("today", [shot(w[0], w, p) for w, p in zip(wheres, places)]))
    return rows


# ---------------------------------------------------------------------------
# What a tomb would cost
# ---------------------------------------------------------------------------

def band_corners(zone, spec):
    """Each corner of a room where a band's picture turns: (room, angle in degrees, the band's
    foot and head over the floor)."""
    facing = zone.facing
    picture = np.array([n.endswith("_frieze_wall") or n == "craft_skull_wall_wall"
                        for n in zone.names])[zone.material]
    faces = np.nonzero(picture & (np.abs(facing[:, 2]) < 0.3))[0]
    middles = zone.corners.mean(axis=1)
    out = []
    for room in spec.rooms:
        low, high = np.array(room.bounds[0]), np.array(room.bounds[1])
        mine = [i for i in faces if (middles[i] > low - 0.3).all() and (middles[i] < high + 0.3).all()]
        edges = {}
        for i in mine:
            for p in zone.corners[i]:
                edges.setdefault((round(float(p[0]), 1), round(float(p[1]), 1)), set()).add(i)
        for point, at in edges.items():
            at = list(at)
            turns = facing[at, :2]
            turns = turns / np.linalg.norm(turns, axis=1)[:, None]
            widest = math.degrees(math.acos(max(-1.0, min(1.0, float((turns @ turns.T).min())))))
            z = zone.corners[at][:, :, 2] - room.floor_z
            # a platform or pit side in the same picture stands low: no band turns there
            if 20 < widest < 160 and z.max() - z.min() > 1.0 and z.max() > 9.0:
                out.append((room.id, widest, (float(z.min()), float(z.max()))))
    return out


def costs(tomb):
    zone, spec = tomb
    found = band_corners(zone, spec)
    square = sum(1 for _r, turn, _z in found if abs(turn - 90) < 3)
    print(f"the tomb: {len(found)} corners a band turns, {square} of them square, "
          f"{len(zone.corners)} triangles in the zone")
    for letter, trim in TRIMS:
        total = 0
        for _room, turn, (z0, z1) in found:
            corner, a, b = _angle_case(180 - turn)
            if trim is not block:
                z0, z1 = 0.0, max(z1, 15.0)
            total += len(trim(corner, a, b, z0, z1, 4.0))
        print(f"  {letter} {trim.__name__}: {total} triangles")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="check the five trims")
    parser.add_argument("--base", help="the folder of built zones")
    parser.add_argument("--tomb", help="the tomb's .eqg")
    parser.add_argument("--out", help="the sheet to write (png)")
    parser.add_argument("--door", help="the sheet of the corner beside a door (png)")
    args = parser.parse_args()
    if args.check and not run_check():
        sys.exit(1)
    if not (args.base and args.tomb):
        return
    from boulders import sheet
    zones = {"tomb": zone_of(args.tomb)}
    for theme in ("temple", "fortress"):
        zones[theme] = zone_of(glob.glob(f"{args.base}/{theme}/*/v1/ev_{theme}.eqg")[0])
    costs(zones["tomb"])
    if args.out:
        wheres = [placed(zones, p) for p in PLACES]
        sheet(rows_for(wheres, PLACES), args.out)
    if args.door:
        # one corner, so three looks at it: from the room, along the door's wall and close to
        looks = [DOOR, dict(DOOR, turn=18, off=19.0), dict(DOOR, turn=-30, off=16.0, near=9.0)]
        sheet(rows_for([placed(zones, p) for p in looks], looks), args.door)


if __name__ == "__main__":
    main()
