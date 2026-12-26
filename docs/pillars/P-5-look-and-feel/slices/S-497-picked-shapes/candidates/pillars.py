"""
Five pillars to pick from (S-497 task 16). No generator code uses this.

A pillar is built from its outline on the floor (square, eight-sided or uneven) and the height to
its roof. It is a few closed solids: in a laid hall of the wall's brick and the cut stone of the
door frames; in raw rock and ice an uneven column of the wall's rock.

    python pillars.py --check --base <built zones>
    python pillars.py --base <built zones> --out pillars_sheet.png

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it: 16 graph rooms,
medium, no decor, the painted_all pack, at the seeds of the task's card.

  a  foot and cap   brick between a stone foot block and a moulded stone cap
  b  stone corners  dressed stone posts up the corners, sunk brick between (not in rock)
  c  big blocks     all large cut blocks, every other course standing out (not in rock)
  d  column         an eight-sided shaft between a square base and a spreading capital
  e  banded         brick tied by thick stone bands, one above another

In rock, a is a column flaring at foot and head, d a shaft hewn between two rough blocks and e a
column left in ledges, as its layers were.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass, replace

import numpy as np

import stage
from stage import Face, still
from blocks import counter_clockwise, offset, todays, triangles

from generators.textures.recipes import frame_params, resolve   # noqa: E402

STYLES = (("a", "foot and cap"), ("b", "stone corners"), ("c", "big blocks"),
          ("d", "column"), ("e", "banded"))
#: The styles with a form for raw rock and ice.
ROCK_STYLES = ("a", "d", "e")
#: Repeats of a picture to a unit on a wall.
PER_UNIT = 0.0415
#: The most triangles a pillar may have besides its rows and its two hidden ends.
MOST_FACES = 70
#: How far a pillar may stand out of its outline up to ``LOW`` over the floor, and above it, and
#: how far inside its outline its body may stand.
LOW, OUT_LOW, OUT_HIGH, INSIDE = 9.0, 0.5, 1.5, 1.5
#: One brick of each theme's wall picture (with its joint), in tiles across and down.
BRICKS = {"fortress": (1 / 4, 1 / 8), "temple": (1 / 5, 1 / 10), "wizard_lair": (1 / 5, 1 / 16)}


# Skins: how a face wears its picture
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Brick:
    """The wall's brick: every face holds whole bricks across and whole courses up."""

    picture: str
    across: float                       # one brick's length, in tiles
    course: float                       # one course's height, in tiles

    def side(self, width, z0, z1, _turn):
        """(u of the left, u of the right, v of the top, v of the foot) of a face."""
        bricks = max(1, round(width * PER_UNIT / self.across))
        courses = max(1, round((z1 - z0) * PER_UNIT / self.course))
        return 0.0, bricks * self.across, 0.0, courses * self.course

    def level(self, corners):
        return tuple((x * PER_UNIT, -y * PER_UNIT) for x, y, _z in corners)


@dataclass(frozen=True)
class Cut:
    """Cut stone: one strip of a door frame's picture, a row of whole stones. ``upright`` lays the
    row up a face, so a tall thin face is a stack of stones."""

    picture: str
    band: float                         # the strip's height, in tiles
    along: float                        # one stone's length, in tiles
    length: float = 4.5                 # how long a stone is laid, in units, about
    upright: bool = False
    shift: float = 0.0                  # how far along the strip a face starts, in stones

    @classmethod
    def of(cls, picture):
        recipe = resolve(picture)
        frame = recipe.params.get("frame") or frame_params(recipe.family, recipe.params)
        return cls(picture, frame["band"] / 256, frame["along"] / 256)

    def stones(self, run):
        return max(1, round(run / self.length))

    def side(self, width, z0, z1, turn):
        start = (turn + self.shift) * self.along
        if self.upright:                # u goes up the face and v across it
            return start, start + self.stones(z1 - z0) * self.along, 0.0, self.band
        return start, start + self.stones(width) * self.along, 0.0, self.band

    def level(self, corners):
        """A level face (a ledge, a top) shows the plain middle of one stone."""
        xs, ys = [p[0] for p in corners], [p[1] for p in corners]
        wide, deep = max(max(xs) - min(xs), 1e-6), max(max(ys) - min(ys), 1e-6)
        return tuple(((0.2 + 0.6 * (x - min(xs)) / wide) * self.along,
                      (0.2 + 0.6 * (y - min(ys)) / deep) * self.band) for x, y, _z in corners)


@dataclass(frozen=True)
class Rough:
    """The wall's rock, running round a column and up it."""

    picture: str

    def level(self, corners):
        return tuple((x * PER_UNIT, -y * PER_UNIT) for x, y, _z in corners)


# Solids
# ---------------------------------------------------------------------------

def quad_uv(skin, ring_low, ring_high, j, run):
    """The uv of the four corners of side ``j`` between two rings, in the order low left, low
    right, high right, high left. ``run`` is how far round the lower ring the side starts."""
    a, b = ring_low[j], ring_low[(j + 1) % len(ring_low)]
    c, d = ring_high[(j + 1) % len(ring_high)], ring_high[j]
    width = max(math.dist(a[:2], b[:2]), math.dist(d[:2], c[:2]))
    if isinstance(skin, Rough):
        wide = math.dist(a[:2], b[:2])
        return tuple((u * PER_UNIT, -p[2] * PER_UNIT) for u, p in
                     ((run, a), (run + wide, b), (run + wide, c), (run, d)))
    z0, z1 = min(a[2], b[2]), max(c[2], d[2])
    left, right, top, foot = skin.side(width, z0, z1, j)
    if getattr(skin, "upright", False):
        return (left, foot), (left, top), (right, top), (right, foot)
    return (left, foot), (right, foot), (right, top), (left, top)


def face_of(corners, uv, skin):
    """One triangle, or nothing where its corners fall together (a square's doubled corner)."""
    a, b, c = (np.array(p, float) for p in corners)
    if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
        return []
    return [Face(tuple(corners), tuple(uv), skin.picture)]


def splayed(corners):
    """Whether a side leans out or in, so it is wider at one edge than at the other."""
    a, b, c, d = corners
    return abs(math.dist(a[:2], b[:2]) - math.dist(d[:2], c[:2])) > 0.05


def one_stone(skin, corners):
    """The uv of a splayed side of cut stone: one stone laid flat over it, its wider edge the
    stone's whole length, so no joint runs aslant and no stone is cut thin."""
    a, b, c, d = (np.array(p, float) for p in corners)
    low, high = (a + b) / 2, (c + d) / 2
    across = (b - a) if np.linalg.norm(b - a) > np.linalg.norm(c - d) else (c - d)
    wide = np.linalg.norm(across)
    across /= wide
    return tuple((float((p - low) @ across / wide + 0.5) * skin.along,
                  skin.band * (1.0 if abs(p[2] - low[2]) < abs(p[2] - high[2]) else 0.0))
                 for p in (a, b, c, d))


def solid(rings, skins):
    """A closed solid through ``rings`` (bottom to top, the same number of points each, going
    counter-clockwise), ``skins[k]`` on the sides between ring k and the next. Its two ends are
    closed in the skin next to them; a ledge is two rings at one height."""
    faces = []
    for low, high, skin in zip(rings, rings[1:], skins):
        run = 0.0
        for j in range(len(low)):
            a, b = low[j], low[(j + 1) % len(low)]
            c, d = high[(j + 1) % len(high)], high[j]
            level = max(abs(p[2] - a[2]) for p in (b, c, d)) < 1e-6
            if level:
                uv = skin.level((a, b, c, d))
            elif isinstance(skin, Cut) and splayed((a, b, c, d)):
                uv = one_stone(skin, (a, b, c, d))
            else:
                uv = quad_uv(skin, low, high, j, run)
            faces += face_of((a, b, c), uv[:3], skin)
            faces += face_of((a, c, d), (uv[0], uv[2], uv[3]), skin)
            run += math.dist(a[:2], b[:2])
    return faces + end(rings[0], skins[0], True) + end(rings[-1], skins[-1], False)


def end(ring, skin, turned):
    """The level face closing a solid's foot (``turned``) or head."""
    points = [p for i, p in enumerate(ring) if math.dist(p, ring[i - 1]) > 1e-6]
    faces = []
    for corners in triangles(points):
        corners = corners[::-1] if turned else corners
        faces += face_of(corners, skin.level(corners), skin)
    return faces


def lifted(points, out, z):
    """The outline moved ``out`` and lifted to ``z``."""
    return [(x, y, z) for x, y in offset(points, out)]


def straight(points, z0, z1, out, skin):
    """A block over the outline moved ``out``, from z0 to z1."""
    return solid([lifted(points, out, z0), lifted(points, out, z1)], [skin])


# The outline
# ---------------------------------------------------------------------------

def width_of(points):
    """The shorter side of the box round the outline."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(max(xs) - min(xs), max(ys) - min(ys))


def inset_of(points, share, most):
    """How far a body stands inside its outline: ``share`` of the width, ``most`` at most."""
    return -min(share * width_of(points), most)


def doubled(points, z):
    """A four-cornered outline with every corner given twice, to run into a chamfered ring."""
    return [(x, y, z) for x, y in points for _twice in (0, 1)]


def chamfered(points, cut, z):
    """A four-cornered outline with its corners cut off ``cut`` along each side: eight sides."""
    ring = []
    for i, corner in enumerate(points):
        for other in (points[i - 1], points[(i + 1) % len(points)]):
            share = cut / math.dist(corner, other)
            ring.append((corner[0] + (other[0] - corner[0]) * share,
                         corner[1] + (other[1] - corner[1]) * share, z))
    return ring


# The five, in a laid hall
# ---------------------------------------------------------------------------

def foot_and_cap(points, h, skins):
    """a: a stone foot block, a brick shaft standing in from it, and a moulded stone cap. An
    outline of more than four corners has its foot splayed, with no block under the splay."""
    brick, stone = skins["brick"], skins["stone"]
    body = inset_of(points, 0.11, 1.1)
    foot = min(max(0.12 * h, 2.0), 3.6)
    cap, slab = min(max(0.11 * h, 2.2), 3.6), min(max(0.06 * h, 1.2), 2.2)
    under = h - slab - cap
    levels = [(0.0, 0.45, stone), (foot, 0.45, stone), (foot + 1.1, body, brick),
              (under, body, stone), (under + cap, 1.45, stone), (h, 1.45, stone)]
    if len(points) > 4:
        del levels[1]
    rings = [lifted(points, out, z) for z, out, _skin in levels]
    return [solid(rings, [skin for _z, _out, skin in levels[:-1]])]


def stone_corners(points, h, skins):
    """b: a square post of upright stones at every corner, brick sunk between them, on a low
    plinth and under a course of the same stone. Square outlines only."""
    brick, stone = skins["brick"], skins["stone"]
    post = min(max(0.25 * width_of(points), 1.5), 2.6)
    low, high = 2.2, h - 2.2
    solids = [straight(points, 0.0, low, 0.45, stone),
              straight(points, high, h, 0.45, stone),
              straight(points, low, high, -min(0.11 * width_of(points), 0.9), brick)]
    upright = replace(stone, upright=True, length=5.0)
    for i, corner in enumerate(points):
        before, after = points[i - 1], points[(i + 1) % 4]
        back = [(before[0] - corner[0]) / math.dist(before, corner),
                (before[1] - corner[1]) / math.dist(before, corner)]
        on = [(after[0] - corner[0]) / math.dist(after, corner),
              (after[1] - corner[1]) / math.dist(after, corner)]
        square = [corner,
                  (corner[0] + on[0] * post, corner[1] + on[1] * post),
                  (corner[0] + (on[0] + back[0]) * post, corner[1] + (on[1] + back[1]) * post),
                  (corner[0] + back[0] * post, corner[1] + back[1] * post)]
        solids.append(solid([[(x, y, low) for x, y in square], [(x, y, high) for x, y in square]],
                            [upright]))
    return solids


def big_blocks(points, h, skins):
    """c: courses of large blocks, every other one standing out, the joints of one course half a
    stone along from the next."""
    stone = replace(skins["stone"], length=8.0)
    courses = max(3, round(h / 7.0))
    courses += 1 - courses % 2                  # odd, so the foot and the head stand out
    solids = []
    for k in range(courses):
        stands = k % 2 == 0
        solids.append(straight(points, h * k / courses, h * (k + 1) / courses,
                               0.4 if stands else -0.45,
                               replace(stone, shift=0.0 if stands else 0.5)))
    return solids


def column(points, h, skins):
    """d: a block for a base, an eight-sided shaft of stone drums and a capital spreading to a
    slab. A square outline's shaft has its corners cut off; an outline of more corners keeps
    its own sides, standing in."""
    stone = skins["stone"]
    base = min(max(0.14 * h, 2.6), 4.5)
    slab = min(max(0.07 * h, 1.4), 2.4)
    splay = min(max(0.10 * h, 2.0), 3.6)
    neck, head = h - slab - splay, h - slab
    drum = replace(stone, upright=True, length=4.0)
    if len(points) == 4:
        cut = min(0.29 * width_of(points), 2.8)
        low, high = chamfered(points, cut, base), chamfered(points, cut, neck)
        square = doubled(offset(points, 1.45), head)
    else:
        inner = inset_of(points, 0.13, 1.3)
        low, high = lifted(points, inner, base), lifted(points, inner, neck)
        square = lifted(points, 1.45, head)
    return [
        straight(points, 0.0, base, 0.45, stone),
        solid([low, high], [drum]),
        solid([high, square], [stone]),
        straight(points, head, h, 1.45, stone),
    ]


def banded(points, h, skins):
    """e: a brick shaft tied by stone bands that stand well out from it. Square outlines only:
    on eight sides the bands cost more triangles than a pillar may have."""
    brick, stone = skins["brick"], skins["stone"]
    body = inset_of(points, 0.12, 1.2)
    foot, head, tie = 3.0, 2.6, 2.4
    between = max(1, min(3, round((h - foot - head) / 11.0)))
    gap = (h - foot - head - between * tie) / (between + 1)
    solids = [straight(points, foot, h - head, body, brick),
              straight(points, 0.0, foot, 0.45, stone)]
    for k in range(between):
        z = foot + (k + 1) * gap + k * tie
        solids.append(straight(points, z, z + tie, 0.45 if z < LOW else 0.6, stone))
    return solids + [straight(points, h - head, h, 1.3, stone)]


BUILT = {"a": foot_and_cap, "b": stone_corners, "c": big_blocks, "d": column, "e": banded}


# The three, in rock and ice
# ---------------------------------------------------------------------------

def reach(points, centre, angle):
    """How far it is from ``centre`` to the outline going at ``angle``."""
    way = (math.cos(angle), math.sin(angle))
    best = math.inf
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        edge = (b[0] - a[0], b[1] - a[1])
        cross = way[0] * edge[1] - way[1] * edge[0]
        if abs(cross) < 1e-9:
            continue
        away = (a[0] - centre[0], a[1] - centre[1])
        far = (away[0] * edge[1] - away[1] * edge[0]) / cross
        along = (away[0] * way[1] - away[1] * way[0]) / cross
        if far > 0 and -1e-6 <= along <= 1 + 1e-6:
            best = min(best, far)
    return best


def depth_in(points, x, y):
    """How far (x, y) stands inside the outline; below zero, how far outside it."""
    depths = []
    for a, b in zip(points, points[1:] + points[:1]):
        depths.append(((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / math.dist(a, b))
    return min(depths)


class Column:
    """The ways round an uneven column over an outline, and rings built on them."""

    def __init__(self, points, rng, ways=8):
        self.points = points
        self.centre = (sum(p[0] for p in points) / len(points),
                       sum(p[1] for p in points) / len(points))
        # the first way goes at a side, so a ring reaches every side of an even outline
        start = math.atan2((points[0][1] + points[1][1]) / 2 - self.centre[1],
                           (points[0][0] + points[1][0]) / 2 - self.centre[0])
        self.angles = [start + (k + rng.uniform(-0.07, 0.07)) * math.tau / ways
                       for k in range(ways)]
        self.rng = rng

    def ring(self, z, out, wobble=0.0):
        """A ring at ``z``, each point ``out`` from the outline (below zero: inside it), give or
        take ``wobble``, and never further out or in than a pillar may stand there."""
        most = OUT_LOW if z <= LOW + 1e-6 else OUT_HIGH
        ring = []
        for angle in self.angles:
            way = (math.cos(angle), math.sin(angle))
            aim = min(max(out + self.rng.uniform(-wobble, wobble), 0.2 - INSIDE), most)
            step = reach(self.points, self.centre, angle) + aim
            # measured square to the sides, so a corner's point stays inside its limits too
            for _try in range(8):
                x, y = self.centre[0] + way[0] * step, self.centre[1] + way[1] * step
                step += depth_in(self.points, x, y) + aim
            ring.append((self.centre[0] + way[0] * step, self.centre[1] + way[1] * step, z))
        return ring


def flared_rock(points, h, skin, rng):
    """a: a column wide at its foot, drawn in, and spreading wide into the roof."""
    column_ = Column(points, rng)
    levels = [(0.0, 0.45, 0.05), (min(5.0, 0.22 * h), -1.3, 0.15), (0.5 * h, -1.2, 0.3),
              (h - min(9.0, 0.3 * h), -1.3, 0.15), (h, 1.48, 0.02)]
    rings = [column_.ring(z, out, wobble) for z, out, wobble in levels]
    return [solid(rings, [skin] * (len(rings) - 1))]


def hewn_rock(points, h, skin, rng):
    """d: an eight-sided shaft cut with flat faces, standing on a squared block under another."""
    base, head = min(max(0.18 * h, 3.0), 6.5), min(max(0.16 * h, 3.0), 6.0)
    blocks_ = []
    for z0, z1, out, worn in ((0.0, base, 0.45, -0.35), (h - head, h, 1.15, 0.3)):
        low = [(x, y, z0) for x, y in offset(points, out if z0 == 0 else out - 0.6)]
        high = [(x, y, z1) for x, y in offset(points, out + worn)]
        blocks_.append(solid([low, high], [skin]))
    column_ = Column(points, rng)
    column_.angles = [column_.angles[0] + k * math.tau / 8 for k in range(8)]
    shaft = [column_.ring(base - 0.3, -1.4), column_.ring(h - head + 0.3, -1.4)]
    return [blocks_[0], solid(shaft, [skin]), blocks_[1]]


def ledged_rock(points, h, skin, rng):
    """e: a column left in layers, as the rock lies: beds that stand out and beds worn back."""
    beds = 3
    cuts = [0.0] + [h * (k + rng.uniform(-0.15, 0.15)) / beds for k in range(1, beds)] + [h]
    column_ = Column(points, rng)
    solids = []
    for k, (z0, z1) in enumerate(zip(cuts, cuts[1:])):
        stands = k % 2 == 0 or k == beds - 1
        out = (1.4 if k == beds - 1 else 0.45) if stands else -1.2
        solids.append(solid([column_.ring(z0, out, 0.2), column_.ring(z1, out - 0.25, 0.15)], [skin]))
    return solids


ROCKY = {"a": flared_rock, "d": hewn_rock, "e": ledged_rock}


def pillar(style, outline, h, skins, seed, over=0.0):
    """The solids of one pillar of one style, its foot at z 0 and its head's widest at ``h``, run
    on ``over`` above that into a sloping roof; None where the style has no form for it."""
    points = counter_clockwise(outline)
    rock = "rock" in skins
    if rock and style not in ROCK_STYLES:
        return None
    if not rock and style in ("b", "e") and len(points) != 4:
        return None
    if rock:
        solids = ROCKY[style](points, h, skins["rock"], random.Random(f"{style}-{seed}"))
    else:
        solids = BUILT[style](points, h, skins)
    if over > 0.05:
        shaft = skins["rock"] if rock else skins["brick"]
        solids.append(straight(points, h, h + over, -0.6, shaft))
    return solids


# In a room
# ---------------------------------------------------------------------------

def is_rock(spec, room):
    """Whether the room's walls are raw rock or ice."""
    name = spec.materials[room.wall_material].name
    return name.startswith(("lava", "ice", "cave", "mine"))


def skins_for(theme, spec, room):
    """What the pillars of a room wear."""
    wall = spec.materials[room.wall_material].name
    if is_rock(spec, room):
        return {"rock": Rough(wall)}
    frame = getattr(room, "door_surround", "") or f"{theme}_doorframe_wall"
    return {"brick": Brick(wall, *BRICKS[theme]), "stone": Cut.of(frame)}


def pillars_of(room):
    return [f for f in room.features if f.kind == "pillar"]


def roof_over(bare, outline, room):
    """(lowest, highest) height of the roof over a pillar's outline, over the room's floor."""
    points = counter_clockwise(outline)
    centre = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
    spots = [centre] + offset(points, 0.6) + offset(points, -1.5)
    heights = []
    for x, y in spots:
        front, _back = still.cast(bare, np.array([x, y, room.floor_z + 2.0]),
                                  np.array([0.0, 0.0, 1.0]))
        heights.append(front + 2.0 if math.isfinite(front) else room.height)
    return min(heights), max(heights)


def reshaped(zone, spec, theme, room, style):
    """The zone with the room's pillars in one style; None where the style has none for it."""
    skins = skins_for(theme, spec, room)
    gone = np.zeros(len(zone.corners), bool)
    for feature in pillars_of(room):
        gone |= todays(zone, room, replace(feature, height=room.height + 6.0))
    bare = zone.keep(~gone)
    faces = []
    for number, feature in enumerate(pillars_of(room)):
        low, high = roof_over(bare, feature.plan, room)
        over = high - low + 0.5 if high - low > 0.05 else 0.0
        solids = pillar(style, feature.plan, low, skins, f"{room.id}-{number}", over)
        if solids is None:
            return None
        for one in solids:
            faces += [replace(f, corners=tuple((x, y, z + room.floor_z) for x, y, z in f.corners))
                      for f in one]
    return stage.swapped(zone, gone, faces)


# The check
# ---------------------------------------------------------------------------

def inside_out(one):
    """Whether a solid's fronts point inward."""
    middle = np.mean([p for f in one for p in f.corners], axis=0)
    return sum(float(np.dot(np.subtract(f.corners[0], middle),
                            np.cross(np.subtract(f.corners[1], middle),
                                     np.subtract(f.corners[2], middle)))) for f in one) <= 0


def cut_pictures(face, skins):
    """Whether an upright face of brick or stone starts or ends part way through a half brick or
    half stone, which would leave a sliver."""
    for skin in skins.values():
        if skin.picture != face.picture or isinstance(skin, Rough):
            continue
        normal = np.cross(np.subtract(face.corners[1], face.corners[0]),
                          np.subtract(face.corners[2], face.corners[0]))
        if abs(normal[2]) > 1e-3 * np.linalg.norm(normal):
            return False                        # a ledge or a splay shows part of one stone
        steps = ((skin.across, skin.course) if isinstance(skin, Brick)
                 else (skin.along, skin.band))
        return any(abs(value / (step / 2) - round(value / (step / 2))) > 1e-6
                   for uv in face.uv for value, step in zip(uv, steps))
    return False


def size_faults(solids, points, h):
    """Where a pillar stands further out of its outline than it may, or where no part of it
    comes near enough to one of the outline's sides (a round or cut corner is no fault)."""
    out, levels = [], {}
    for one in solids:
        for face in one:
            for x, y, z in face.corners:
                if z > h + 1e-6:
                    continue                                # the run into the roof, hidden
                beyond = -depth_in(points, x, y)
                if beyond > (OUT_LOW if z <= LOW + 1e-6 else OUT_HIGH) + 1e-3:
                    out.append(f"stands out {beyond:.2f} at {z:.1f} up")
                levels.setdefault(round(z, 3), []).append((x, y))
    for z, ring in levels.items():
        for a, b in zip(points, points[1:] + points[:1]):
            near = min(((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / math.dist(a, b)
                       for x, y in ring)
            if near > INSIDE + 0.05:
                out.append(f"stands {near:.2f} inside a side at {z:.1f} up")
    return out


def faults(solids, outline, h, skins):
    """What is wrong with a pillar; empty where nothing is."""
    points, out = counter_clockwise(outline), []
    for one in solids:
        out += stage.area_faults(one)
        twice, loose = stage.open_edges(one)
        out += ["faces turned against each other"] if twice else []
        out += ["an open edge"] if loose else []
        out += ["the fronts point inward"] if inside_out(one) else []
        out += ["a brick or stone cut to a sliver" for f in one if cut_pictures(f, skins)]
    out += size_faults(solids, points, h)
    return sorted(set(out))


def inside_another(face, solids):
    """Whether a face is covered: just off its front is inside another solid of the pillar."""
    a, b, c = (np.array(p, float) for p in face.corners)
    normal = np.cross(b - a, c - a)
    normal /= np.linalg.norm(normal)
    point = (a + b + c) / 3 + normal * 1e-3
    for other in solids:
        if any(f is face for f in other):
            continue
        corners = np.array([f.corners for f in other], float)
        zone = still.Zone(corners, corners, corners, np.zeros(len(other), int), (), ())
        front, back = still.cast(zone, point, np.array([0.577, 0.211, 0.789]))
        if back < front:
            return True
    return False


def counted(solids, h, rows_are_courses):
    """(all, besides rows): a pillar's triangles that can be seen, so not its two hidden ends nor
    one covered by another of its solids; and the same with its courses counted as one row."""
    seen = []
    for one in solids:
        for face in one:
            zs = [p[2] for p in face.corners]
            at_end = max(zs) < 1e-6 or min(zs) >= h - 1e-6
            level = max(zs) - min(zs) < 1e-6
            if not (level and (at_end or inside_another(face, solids))):
                seen.append((face, level, min(zs) >= h - 1e-6))
    total = sum(1 for _face, _level, above in seen if not above)
    if not rows_are_courses:
        return total, total
    upright = [face for face, level, above in seen if not level and not above]
    bottom = [f for f in upright if min(p[2] for p in f.corners) < 1e-6]
    return total, total - len(upright) + len(bottom)


def run_check(base):
    """Build every pillar of the zones in every style and report counts and faults."""
    found = [(theme, spec, room, feature) for theme, spec in stage.every_spec(base)
             for room in spec.rooms for feature in pillars_of(room)]
    rock = sum(is_rock(spec, room) for _t, spec, room, _f in found)
    heights = [room.height for _t, _s, room, _f in found]
    print(f"{len(found)} pillars, {len(found) - rock} built and {rock} of rock or ice, "
          f"{min(heights):.1f} to {max(heights):.1f} u high")
    good = True
    for style, name in STYLES:
        for kind in ("built", "rock"):
            totals, besides, bad, left = [], [], [], 0
            for number, (theme, spec, room, feature) in enumerate(found):
                if is_rock(spec, room) != (kind == "rock"):
                    continue
                skins = skins_for(theme, spec, room)
                solids = pillar(style, feature.plan, room.height, skins, number)
                if solids is None:
                    left += 1
                    continue
                total, fewer = counted(solids, room.height, style == "c")
                totals.append(total)
                besides.append(fewer)
                wrong = faults(solids, feature.plan, room.height, skins)
                if wrong:
                    bad.append((theme, room.id, len(feature.plan), wrong[:3]))
            if not totals:
                if left:
                    print(f"  {style} {name:13s} {kind:5s}: no form, {left} left out")
                continue
            rows = (f" ({max(besides)} at most with its courses counted as one row)"
                    if style == "c" else "")
            print(f"  {style} {name:13s} {kind:5s}: {len(totals)} pillars, {min(totals)} to "
                  f"{max(totals)} triangles{rows}, {len(bad)} faulty"
                  + (f", {left} left out" if left else ""))
            for line in bad[:3]:
                print("      ", line)
            good = good and not bad and max(besides) <= MOST_FACES
    return good


# The sheet
# ---------------------------------------------------------------------------

#: The places: heading, theme, room, which pillar, the way from it to the player (degrees), how
#: far the player stands from its middle, and the share of the room's height looked at.
PLACES = (
    ("fortress hall", "fortress", "room_12", 1, 308.0, 34.0, 0.40),
    ("wizard's lair", "wizard_lair", "room_11", 0, 199.0, 32.0, 0.42),
    ("temple", "temple", "room_15", 3, 70.0, 46.0, 0.40),
    ("ice cave", "ice_keep", "room_1", 0, 89.0, 42.0, 0.40),
    ("lava cave", "lava_forge", "room_13", 2, 303.0, 40.0, 0.46))
SIZE = (440, 600)
SEES = 66.0


def view_of(base, place):
    """(zone, spec, theme, room, eye, toward) of one place."""
    heading, theme, room_id, number, bearing, far, share = place
    zone, spec = stage.zone_of(base, theme)
    room = next(r for r in spec.rooms if r.id == room_id)
    plan = pillars_of(room)[number].plan
    x, y = sum(p[0] for p in plan) / len(plan), sum(p[1] for p in plan) / len(plan)
    turn = math.radians(bearing)
    eye = still.stand(zone, x + far * math.cos(turn), y + far * math.sin(turn), room.floor_z)
    if eye is None:
        raise ValueError(f"no player stands there: {heading}")
    return zone, spec, theme, room, eye, (x, y, room.floor_z + share * room.height)


def draw_sheet(base, path, size=SIZE, places=PLACES):
    """The sheet: a row for each pillar and one for today's, a column for each place."""
    views = [view_of(base, place) for place in places]
    rows = []
    for style, _name in STYLES + (("today", ""),):
        row = []
        for zone, spec, theme, room, eye, toward in views:
            changed = zone if style == "today" else reshaped(zone, spec, theme, room, style)
            row.append("not used in rock" if changed is None
                       else still.draw(changed, eye, toward, size, SEES).image)
        rows.append((style, row))
    stage.sheet(rows, [place[0] for place in places], path, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True, help="the folder of built zones")
    parser.add_argument("--out", help="the sheet to write (png)")
    parser.add_argument("--check", action="store_true", help="check the five pillars")
    args = parser.parse_args()
    if args.check and not run_check(args.base):
        sys.exit(1)
    if args.out:
        draw_sheet(args.base, args.out)


if __name__ == "__main__":
    main()
