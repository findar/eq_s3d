"""
Five rails to pick from (S-497 task 8). No generator code uses this.

Each rail runs along a :class:`Line`: a stairwell's, on the plane between two flights, or one edge
of a bridge's deck. The height a player cannot step over stays the build's, and so does the clear
panel that stops a body at the gaps (it is not drawn). Every part is a closed solid with its
picture laid along it.

    python rails.py --check --base <built zones>
    python rails.py --base <built zones> --out rails_sheet.png

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it. The places
below are in zones of 16 graph rooms with the painted_all pack, each theme's seed
``random.Random("eval 2026-12-24 <theme>").randint(1, 2**31 - 1)``.

  a  dressed    thick square posts, one stone to a face, under a stone coping
  b  timber     squared posts, a beam and a middle rail
  c  low wall   a solid low wall under a wider coping
  d  iron       thin square bars under a flat top bar, with a flat bar near the floor
  e  rough      uneven posts and a crooked bar of the cave's rock
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass

import numpy as np

import stage
from stage import Face, still

import generators.geometry as geometry                          # noqa: E402
from blocks import Stone                                        # noqa: E402

STYLES = (("a", "dressed"), ("b", "timber"), ("c", "low wall"), ("d", "iron"), ("e", "rough"))
TIMBER = "doorway_wall_wood_trimsheet_wall"
IRON = "craft_door_iron_wall"
ROCK = "dungeon_rock_floor"
#: One plank of the timber picture, in its 256 pixels: along it, and across it.
PLANK_ALONG, PLANK_ACROSS = (3, 125), (2, 30)
#: A rail's bars run into one another and its posts into its bars by this.
BITE = 0.1
#: Where each corner of a part's end sits on its square of picture (across, along).
CAP = ((0, 0), (1, 0), (1, 1), (0.5, 1.2), (0, 1))


# Where a rail runs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Line:
    """One rail to build. ``turn`` says whether ``along`` is the world's y (True) or x; ``across``
    is where the rail stands on the other axis. ``stations`` and ``tops`` are the line of its top;
    ``floors`` is (from, to, height at from, height at to) of what it stands on. ``outward`` is
    0 on a plane with a lane each side, else the side of a deck's edge the rail hangs off."""

    turn: bool
    across: float
    stations: tuple
    tops: tuple
    floors: tuple
    outward: int = 0

    def point(self, along, aside, z):
        """A world point ``along`` the rail, ``aside`` of its middle."""
        a = self.across + aside
        return (a, along, z) if self.turn else (along, a, z)

    def middle(self, width):
        """How far a part ``width`` wide is moved aside so it takes no room from a deck."""
        return self.outward * width / 2

    def top(self, along):
        return float(np.interp(along, self.stations, self.tops))

    def floor(self, first, last):
        """The lowest floor under the stretch from ``first`` to ``last``."""
        under = []
        for a, b, za, zb in self.floors:
            if a < last - 1e-6 and b > first + 1e-6:
                for v in (max(a, first), min(b, last)):
                    under.append(za + (zb - za) * (v - a) / (b - a))
        return min(under)

    @property
    def start(self):
        return self.stations[0]

    @property
    def end(self):
        return self.stations[-1]

    def breaks(self):
        """Every station and every place the floor changes, in order."""
        marks = set(self.stations)
        for a, b, _za, _zb in self.floors:
            marks.update((a, b))
        inside = sorted(m for m in marks if self.start - 1e-6 <= m <= self.end + 1e-6)
        return [m for i, m in enumerate(inside) if not i or m - inside[i - 1] > 1e-5]


# Pictures laid along a part
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Dressed:
    """Dressed stone: a course of whole stones round a bar, one stone to a post's face."""

    stone: Stone
    picture = property(lambda self: self.stone.picture)

    def along(self, run, total, upright):
        if upright:                                     # one stone from the foot to the head
            return run / total
        return run / total * max(1, round(total / 2.2))

    def uv(self, run, total, across, _width, upright):
        s = self.stone
        if upright:
            return (across * s.along / 256, (1 - self.along(run, total, True)) * s.band / 256)
        return (self.along(run, total, False) * s.along / 256, across * s.band / 256)


@dataclass(frozen=True)
class Plank:
    """Timber: one plank across a face, its grain running along the part."""

    picture: str = TIMBER

    def uv(self, run, _total, across, _width, _upright):
        u0, u1 = PLANK_ALONG
        v0, v1 = PLANK_ACROSS
        return ((u0 + (u1 - u0) * run / 6.0) / 256, (v0 + (v1 - v0) * across) / 256)


@dataclass(frozen=True)
class Iron:
    """Iron: the plain middle of the iron band, clear of its rivets."""

    picture: str = IRON

    def uv(self, run, _total, across, _width, _upright):
        return (0.1 + run / 24.0, 0.25 + 0.45 * across)


@dataclass(frozen=True)
class Stonework:
    """Rock, at the size it has on a floor, its picture running on round a part from face to
    face."""

    picture: str = ROCK
    per_unit: float = 1 / 8
    #: how wide each face is taken to be, so two faces meet on one line of the picture
    round_face: float = 0.8

    def uv(self, run, _total, across, _width, _upright):
        return (run * self.per_unit, across * self.round_face * self.per_unit)


# Solids
# ---------------------------------------------------------------------------

def loft(rings, skin, upright=False):
    """A closed solid through ``rings`` of points (the same number each, going round one way),
    its picture running from the first ring to the last."""
    middles = [np.mean(ring, axis=0) for ring in rings]
    runs = [0.0]
    for a, b in zip(middles, middles[1:]):
        runs.append(runs[-1] + float(np.linalg.norm(b - a)))
    total, count = runs[-1], len(rings[0])
    faces = []
    for k in range(len(rings) - 1):
        for j in range(count):
            a, b = rings[k][j], rings[k][(j + 1) % count]
            c, d = rings[k + 1][(j + 1) % count], rings[k + 1][j]
            width = math.dist(a, b)
            left = j if getattr(skin, "round_face", 0) else 0
            uv = {a: skin.uv(runs[k], total, left, width, upright),
                  b: skin.uv(runs[k], total, left + 1.0, width, upright),
                  c: skin.uv(runs[k + 1], total, left + 1.0, width, upright),
                  d: skin.uv(runs[k + 1], total, left, width, upright)}
            for corners in ((a, b, c), (a, c, d)):
                faces.append(Face(corners, tuple(uv[p] for p in corners), skin.picture))
    for ring, turned in ((rings[0], True), (rings[-1], False)):
        width = math.dist(ring[0], ring[1])
        # the end of a part shows a short square of its picture
        square = {p: skin.uv(0.3 + CAP[i][1] * width, total, CAP[i][0], width, False)
                  for i, p in enumerate(ring)}
        for j in range(1, count - 1):
            corners = (ring[0], ring[j], ring[j + 1])
            if turned:
                corners = corners[::-1]
            faces.append(Face(corners, tuple(square[p] for p in corners), skin.picture))
    volume = sum(float(np.dot(f.corners[0], np.cross(f.corners[1], f.corners[2])))
                 for f in _about(faces, middles[0]))
    if volume < 0:
        faces = [Face(f.corners[::-1], f.uv[::-1], f.picture) for f in faces]
    return faces


def _about(faces, middle):
    """The faces moved so ``middle`` is the origin, which keeps the volume's sum exact."""
    return [Face(tuple(tuple(np.subtract(p, middle)) for p in f.corners), f.uv, f.picture)
            for f in faces]


def bar(line, width, under, deep, skin, first=None, last=None):
    """A square bar ``width`` wide and ``deep``, its top ``under`` below the rail's line."""
    first = line.start if first is None else first
    last = line.end if last is None else last
    marks = [first] + [s for s in line.stations if first + 1e-5 < s < last - 1e-5] + [last]
    aside = line.middle(width)
    rings = []
    for s in marks:
        top = line.top(s) - under
        rings.append([line.point(s, aside - width / 2, top - deep),
                      line.point(s, aside + width / 2, top - deep),
                      line.point(s, aside + width / 2, top),
                      line.point(s, aside - width / 2, top)])
    return loft(rings, skin)


def spaced(line, size, spacing):
    """Where posts of ``size`` stand, end to end, no more than ``spacing`` apart."""
    first, last = line.start + size / 2, line.end - size / 2
    if last <= first:
        return [(line.start + line.end) / 2]
    count = max(1, math.ceil((last - first) / spacing - 1e-9))
    return [first + (last - first) * i / count for i in range(count + 1)]


def post(line, at, size, under, width, skin):
    """A square post ``size`` thick at ``at``, from the floor to ``under`` below the line,
    standing in the middle of a rail ``width`` wide."""
    first, last = max(at - size / 2, line.start), min(at + size / 2, line.end)
    foot = line.floor(first, last)
    head = min(line.top(first), line.top(last)) - under
    if head - foot < 0.2:
        return []
    aside = line.middle(width)
    rings = [[line.point(first, aside - size / 2, z), line.point(last, aside - size / 2, z),
              line.point(last, aside + size / 2, z), line.point(first, aside + size / 2, z)]
             for z in (foot, head)]
    return loft(rings, skin, upright=True)


# The five
# ---------------------------------------------------------------------------

def dressed(line, skins, _rng):
    """Thick posts of dressed stone, one stone to a face, under a coping."""
    skin, deep, width = skins["stone"], 0.6, 1.2
    solids = [bar(line, width, 0.0, deep, skin)]
    solids += [post(line, at, 0.95, deep - BITE, width, skin) for at in spaced(line, 0.95, 2.7)]
    return solids


def timber(line, skins, _rng):
    """Squared posts, a beam on their heads and a middle rail."""
    skin = skins["timber"]
    high = line.top(line.start) - line.floor(line.start, line.start + 0.5)
    solids = [bar(line, 1.0, 0.0, 0.8, skin), bar(line, 0.4, 0.45 * high, 0.6, skin)]
    solids += [post(line, at, 0.8, 0.8 - BITE, 1.0, skin) for at in spaced(line, 0.8, 5.0)]
    return solids


def low_wall(line, skins, _rng):
    """A solid wall of courses under a wider coping: a body per stretch of floor."""
    skin, cope, width, thick = skins["stone"], 0.55, 1.2, 0.8
    marks = line.breaks()
    solids = [bar(line, width, 0.0, cope, skin)]
    aside = line.middle(width)
    for first, last in zip(marks, marks[1:]):
        foot = line.floor(first, last)
        rings = []
        for s in (first, last):
            head = max(line.top(s) - cope + BITE, foot + 0.2)
            left, right = aside - thick / 2, aside + thick / 2
            rings.append([line.point(s, left, foot), line.point(s, right, foot),
                          line.point(s, right, head), line.point(s, left, head)])
        solids.append(loft(rings, skin))
    return solids


def iron(line, skins, _rng):
    """Thin square bars under a flat top bar, with a flat bar near the floor."""
    skin, width = skins["iron"], 0.8
    solids = [bar(line, width, 0.0, 0.3, skin)]
    marks = line.breaks()
    for first, last in zip(marks, marks[1:]):
        foot = line.floor(first, last)
        head = min(line.top(first), line.top(last))
        if head - foot > 1.6:                           # a low bar, level over each stretch
            aside = line.middle(width)
            low, up = foot + 0.55, foot + 0.85
            rings = [[line.point(s, aside - 0.2, low), line.point(s, aside + 0.2, low),
                      line.point(s, aside + 0.2, up), line.point(s, aside - 0.2, up)]
                     for s in (first, last)]
            solids.append(loft(rings, skin))
    solids += [post(line, at, 0.34, 0.3 - BITE, width, skin) for at in spaced(line, 0.34, 1.6)]
    return solids


def _rough_ring(line, along, aside, z, radius, turn, rng, flat):
    """Five points round a rough part: flat (round a post) or upright (round a bar)."""
    ring = []
    for k in range(5):
        angle = turn + k * math.tau / 5
        reach = radius * rng.uniform(0.8, 1.2)
        one, two = reach * math.cos(angle), reach * math.sin(angle)
        if flat:
            ring.append(line.point(along + one, aside + two, z))
        else:
            ring.append(line.point(along, aside + one, z + two))
    return ring


def rough(line, skins, rng):
    """Uneven posts of rock and a crooked bar over them."""
    skin, width = skins["rock"], 1.2
    aside = line.middle(width)
    count = max(1, math.ceil((line.end - line.start) / 3.2))
    marks = sorted({line.start + (line.end - line.start) * i / count for i in range(count + 1)}
                   | set(line.stations[1:-1]))
    rings = [_rough_ring(line, s, aside, line.top(s) - 0.55, 0.52, 0.3, rng, False) for s in marks]
    solids = [loft(rings, skin)]
    for at in spaced(line, 1.2, 3.2):
        first, last = max(at - 0.6, line.start), min(at + 0.6, line.end)
        foot, head = line.floor(first, last), line.top(at) - 0.6
        if head - foot < 0.2:
            continue
        turn = rng.uniform(0, math.tau)
        lean = rng.uniform(-0.12, 0.12)
        waist = (at + lean, aside + lean, (foot + head) / 2, 0.42)
        rings = [_rough_ring(line, *ring, turn, rng, True)
                 for ring in ((at, aside, foot, 0.68), waist, (at, aside, head, 0.52))]
        solids.append(loft(rings, skin, upright=True))
    return solids


BUILDERS = {"a": dressed, "b": timber, "c": low_wall, "d": iron, "e": rough}


def rail(style, line, skins, seed):
    """The solids of one rail of one style."""
    rng = random.Random(f"{style}-{seed}")
    return [solid for solid in BUILDERS[style](line, skins, rng) if solid]


# The build's rails
# ---------------------------------------------------------------------------

def rails_of(spec):
    """Where the build stands its rails: a list of (line, today's faces as corner triples or
    None, the bridge or None), from building the zone's mesh and watching the two that draw
    rails."""
    calls = []
    watched = {name: getattr(geometry.MeshBuilder, name)
               for name in ("_well_rail", "_add_bridge_span")}

    def watch(name, original):
        def seen(builder, *args, **keywords):
            before = len(builder.polygons)
            original(builder, *args, **keywords)
            calls.append((name, args, builder, before, len(builder.polygons)))
        return seen

    for name, original in watched.items():
        setattr(geometry.MeshBuilder, name, watch(name, original))
    try:
        geometry.build_mesh(spec)
    finally:
        for name, original in watched.items():
            setattr(geometry.MeshBuilder, name, original)
    out = []
    for name, args, builder, before, after in calls:
        if name == "_well_rail":
            out.append(_well_line(builder, args, before, after))
        else:
            out += _bridge_lines(args[0])
    return out


def _well_line(builder, args, before, after):
    """A stairwell's rail, with the faces the build made for it."""
    across, along_x, stretches, stations, tops, _height, _material = args
    floors = tuple((r[0], r[1], r[2], r[2]) for r in stretches)
    turn = geometry._uv_to_xy(along_x, 0.0, 1.0) == (0.0, 1.0)
    faces = []
    for polygon in builder.polygons[before:after]:
        points = [builder.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3)]
        faces.append(tuple((p.x, p.y, p.z) for p in points))
    return Line(turn, across, tuple(stations), tuple(tops), floors), faces, None


def _bridge_lines(bridge):
    """A bridge's two rails, one off each edge of its deck."""
    turn = geometry._uv_to_xy(bridge.along_x, 1.0, 0.0) == (0.0, 1.0)
    marks = sorted({bridge.s0, bridge.s1, *(c for c in (bridge.slope[0], bridge.slope[2])
                                            if bridge.s0 + 1e-6 < c < bridge.s1 - 1e-6)})
    tops = tuple(bridge.z_at(s) + bridge.rail for s in marks)
    deck = geometry.DECK_THICKNESS
    floors = tuple((a, b, bridge.z_at(a) - deck, bridge.z_at(b) - deck)
                   for a, b in zip(marks, marks[1:]))
    return [(Line(turn, bridge.cross + side * bridge.hw, tuple(marks), tops, floors, side),
             None, bridge) for side in (-1, 1)]


def todays(zone, found):
    """Which of the zone's faces are today's rails."""
    gone = np.zeros(len(zone.corners), bool)
    made = {tuple(sorted(tuple(np.round(p, 1)) for p in face))
            for _line, faces, _b in found if faces for face in faces}
    for i, corners in enumerate(zone.corners):
        gone[i] = tuple(sorted(tuple(np.round(p, 1)) for p in corners)) in made
    for line, _faces, bridge in found:
        if bridge is None:
            continue
        along = 1 if line.turn else 0
        on_edge = (np.abs(zone.corners[..., 1 - along] - line.across) < 0.05).all(axis=1)
        s = zone.corners[..., along]
        deck = np.vectorize(bridge.z_at)(np.clip(s, bridge.s0, bridge.s1))
        z = zone.corners[..., 2]
        gone |= (on_edge & ((s > bridge.s0 - 0.05) & (s < bridge.s1 + 0.05)).all(axis=1)
                 & ((z > deck - 0.05) & (z < deck + bridge.rail + 0.05)).all(axis=1))
    return gone


def skins_for(spec, zone):
    """What the five wear in a zone: its own frame stone where it has one."""
    frames = [name for name in zone.names if name.endswith("_doorframe_wall")]
    return {"stone": Dressed(Stone.of(frames[0] if frames else "fortress_doorframe_wall")),
            "timber": Plank(), "iron": Iron(), "rock": Stonework()}


def reshaped(zone, spec, found, style):
    """The zone with every rail in one style."""
    skins = skins_for(spec, zone)
    faces = []
    for number, (line, _faces, _bridge) in enumerate(found):
        for solid in rail(style, line, skins, number):
            faces += solid
    return stage.swapped(zone, todays(zone, found), faces)


# The check
# ---------------------------------------------------------------------------

def faults(solid):
    """What is wrong with one solid; empty where nothing is."""
    out = stage.area_faults(solid)
    doubled, loose = stage.open_edges(solid)
    if doubled:
        out.append("faces turned against each other")
    if loose:
        out.append("an open edge")
    middle = np.mean([p for f in solid for p in f.corners], axis=0)
    volume = sum(float(np.dot(np.subtract(f.corners[0], middle),
                              np.cross(np.subtract(f.corners[1], middle),
                                       np.subtract(f.corners[2], middle)))) for f in solid)
    if volume <= 0:
        out.append("the fronts point inward")
    return sorted(set(out))


def run_check(base):
    """Build every rail of every zone in every style and report counts and faults."""
    lines, slopes, wells, bridges = [], [], 0, 0
    stone = Dressed(Stone.of("fortress_doorframe_wall"))
    skins = {"stone": stone, "timber": Plank(), "iron": Iron(), "rock": Stonework()}
    zones = 0
    for theme, spec in stage.every_spec(base):
        zones += 1
        for line, _faces, bridge in rails_of(spec):
            lines.append((theme, line))
            wells += bridge is None
            bridges += bridge is not None
            slopes += [abs(b - a) / (s1 - s0) for a, b, s0, s1 in
                       zip(line.tops, line.tops[1:], line.stations, line.stations[1:])]
    print(f"{zones} zones: {wells} stairwell rails, {bridges} bridge rails, slopes "
          f"{min(slopes):.2f} to {max(slopes):.2f}")
    good = True
    for style, name in STYLES:
        counts, bad = [], []
        for number, (theme, line) in enumerate(lines):
            solids = rail(style, line, skins, number)
            counts.append(sum(len(s) for s in solids) / (line.end - line.start))
            for solid in solids:
                found = faults(solid)
                if found:
                    bad.append((theme, number, found))
        print(f"  {style} {name:8s}: {np.mean(counts):.1f} triangles a unit of rail, "
              f"{len(bad)} faulty solids")
        for line in bad[:4]:
            print("      ", line)
        good = good and not bad
    return good


# The sheet
# ---------------------------------------------------------------------------

#: The places: heading, theme, the player's eye and what they look at (both in the world), and how
#: wide the eye sees.
PLACES = (
    ("a stair rail", "tomb", (148.2, -125.3, -18.4), (157.2, -123.8, -20.2), 80.0),
    ("a stair rail, at a turn", "tomb", (151.2, -116.3, -78.1), (157.2, -122.3, -82.8), 80.0),
    ("a bridge rail", "tomb", (87.8, 50.7, 9.4), (81.8, 54.9, 6.0), 80.0),
    ("on bare rock, head on", "warren", (90.1, 57.55, 5.4), (71.3, 57.55, 4.4), 80.0),
    ("on bare rock, aslant", "warren", (92.0, 61.0, 4.94), (79.0, 48.5, 2.0), 80.0))
SIZE = (560, 360)


def draw_sheet(base, path, size=SIZE):
    """The sheet: a row for each rail and one for today's, a column for each place."""
    zones, views = {}, []
    for heading, theme, eye, toward, sees in PLACES:
        if theme not in zones:
            zone, spec = stage.zone_of(base, theme)
            zones[theme] = (zone, spec, rails_of(spec))
        views.append((theme, eye, toward, sees, heading))
    rows = []
    for style, _name in STYLES + (("today", ""),):
        changed = {theme: zone if style == "today" else reshaped(zone, spec, found, style)
                   for theme, (zone, spec, found) in zones.items()}
        rows.append((style, [still.draw(changed[theme], eye, toward, size, sees).image
                             for theme, eye, toward, sees, _h in views]))
    stage.sheet(rows, [view[4] for view in views], path, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True, help="the folder of built zones")
    parser.add_argument("--out", help="the sheet to write (png)")
    parser.add_argument("--check", action="store_true", help="check the five rails")
    args = parser.parse_args()
    if args.check and not run_check(args.base):
        sys.exit(1)
    if args.out:
        draw_sheet(args.base, args.out)


if __name__ == "__main__":
    main()
