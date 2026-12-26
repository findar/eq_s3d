"""
Five ways to break up a long passage, to pick from (S-497 task 16). No generator code uses this.

Each is a set of closed solids laid along a level run of a passage; nothing of today's is taken
out. In a built passage they are the cut stone of the door frames. A tunnel in raw rock has the
same idea in timber, where there is one.

    python passages.py --check --base <built zones>
    python passages.py --base <built zones> --out passages_sheet.png

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it: 16 graph rooms,
medium, no decor, the painted_all pack, at the seeds of the task's card.

  a  frames      a doorway's stone frame again and again    in rock: pit props
  b  piers       flat stone piers on both walls             no rock form
  c  wall course a low course of cut stone along each wall  in rock: boards on short posts
  d  floor strip a paved strip down the middle              in rock: a timber cart track
  e  vault       the two upper corners filled with stone    no rock form
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass, replace

import numpy as np

import stage
from stage import Face, still
from blocks import triangles
from pillars import Cut

from generators.routing import corridor_route          # noqa: E402

STYLES = (("a", "frames"), ("b", "piers"), ("c", "wall course"), ("d", "floor strip"),
          ("e", "vault"))
#: The styles with a form in raw rock.
ROCK_STYLES = ("a", "c", "d")
TIMBER = "doorway_wall_wood_trimsheet_wall"
#: The most triangles to each ``STRETCH`` of passage.
MOST_FACES, STRETCH = 120, 48.0
#: How far the two walls' pieces may close the way, and the lowest a thing may hang.
NARROWS, HEADROOM = 3.0, 12.0
#: What lies this low is walked over, not round.
UNDERFOOT = 0.5
#: The shortest level run that gets anything, and the shortest the check builds on.
SHORTEST, CHECKED = 30.0, 60.0


# Skins
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Timber:
    """One plank of the timber picture, its grain running along the longer way of a face."""

    picture: str = TIMBER

    def uv(self, long, short, span):
        return ((3 + 122 * long / 6.0) / 256, (2 + 28 * short / max(span, 1e-6)) / 256)


def laid(corners, skin):
    """The uv of the corners of one flat piece of a solid, fitted to the piece itself: the
    picture's length runs the longer way, in whole stones, and one strip spans the shorter."""
    points = np.array(corners, float)
    edges = [points[(i + 1) % len(points)] - points[i] for i in range(len(points))]
    first = max(edges, key=np.linalg.norm)
    first = first / np.linalg.norm(first)
    normal = sum(np.cross(points[i] - points[0], points[i + 1] - points[0])
                 for i in range(1, len(points) - 1))
    normal = normal / np.linalg.norm(normal)
    second = np.cross(normal, first)
    u, v = points @ first, points @ second
    if np.ptp(v) > np.ptp(u):
        u, v = v, u
    u, v = u - u.min(), v - v.min()
    span = max(float(v.max()), 1e-6)
    if isinstance(skin, Timber):
        return [skin.uv(float(a), float(b), span) for a, b in zip(u, v)]
    run = max(float(u.max()), 1e-6)
    stones = max(1, round(run / skin.length))
    return [(float(a) / run * stones * skin.along, float(b) / span * skin.band)
            for a, b in zip(u, v)]


# Solids
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Run:
    """A level stretch of passage. ``start`` is on its middle line at the floor, ``ahead`` the way
    it goes (a unit vector along x or y), ``half`` half its width."""

    start: tuple
    ahead: tuple
    length: float
    half: float
    height: float

    def point(self, along, aside, up):
        """A world point ``along`` the run, ``aside`` to the left of its middle, ``up`` over its
        floor."""
        return (self.start[0] + self.ahead[0] * along - self.ahead[1] * aside,
                self.start[1] + self.ahead[1] * along + self.ahead[0] * aside,
                self.start[2] + up)


def prism(profile, place, first, last, skin):
    """A closed solid: the flat outline ``profile`` drawn out from ``first`` to ``last``, each of
    its points put in the world by ``place(point, how far)``."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(profile, profile[1:] + profile[:1]))
    profile = profile if area > 0 else profile[::-1]
    low = [place(p, first) for p in profile]
    high = [place(p, last) for p in profile]
    pieces = []
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        pieces.append(([low[i], low[j], high[j], high[i]], None))
    flat = {p: i for i, p in enumerate(profile)}
    ears = [[flat[p] for p in ear] for ear in triangles(profile)]
    pieces.append((low, [ear[::-1] for ear in ears]))
    pieces.append((high, ears))
    faces = []
    for corners, parts in pieces:
        uv = laid(corners, skin)
        for part in parts or ((0, 1, 2), (0, 2, 3)):
            faces.append(Face(tuple(corners[i] for i in part), tuple(uv[i] for i in part),
                              skin.picture))
    if volume(faces) < 0:
        faces = [Face(f.corners[::-1], f.uv[::-1], f.picture) for f in faces]
    return faces


def volume(faces):
    """Six times the volume inside a closed solid; below zero where its fronts point inward."""
    middle = np.mean([p for f in faces for p in f.corners], axis=0)
    return sum(float(np.dot(np.subtract(f.corners[0], middle),
                            np.cross(np.subtract(f.corners[1], middle),
                                     np.subtract(f.corners[2], middle)))) for f in faces)


def across(run, profile, first, last, skin):
    """A solid whose outline is drawn across the passage, as (aside, up), and drawn out along it
    from ``first`` to ``last``."""
    return prism(profile, lambda p, along: run.point(along, p[0], p[1]), first, last, skin)


def box(run, along, aside, up, skin):
    """A square block: each of ``along``, ``aside`` and ``up`` is (from, to)."""
    profile = [(aside[0], up[0]), (aside[1], up[0]), (aside[1], up[1]), (aside[0], up[1])]
    return across(run, profile, along[0], along[1], skin)


def places(run, spacing):
    """Where things stand along a run: evenly, ``spacing`` apart or a little more, half a gap
    from each end."""
    count = max(1, int(run.length / spacing))
    return [(i + 0.5) * run.length / count for i in range(count)]


# The five, in cut stone
# ---------------------------------------------------------------------------

def frames(run, stone):
    """a: a stone arch across the passage on two jambs, each with a foot block."""
    w, h, thick = run.half, run.height, 2.6
    solids = []
    for at in places(run, STRETCH):
        along = (at - thick / 2, at + thick / 2)
        for side in (-1, 1):
            solids.append(box(run, along, sorted((side * (w - 1.4), side * w)), (0.0, HEADROOM),
                              replace(stone, length=3.6)))
            solids.append(box(run, (along[0] - 0.3, along[1] + 0.3),
                              sorted((side * (w - 1.5), side * w)), (0.0, 1.6), stone))
        head = [(-w, HEADROOM), (-w + 1.4, HEADROOM), (-w + 3.8, h - 1.7), (w - 3.8, h - 1.7),
                (w - 1.4, HEADROOM), (w, HEADROOM), (w, h), (-w, h)]
        solids.append(across(run, head, along[0], along[1], stone))
    return solids


def piers(run, stone):
    """b: flat piers on both walls, facing one another, each with a foot and a cap."""
    w, h, wide = run.half, run.height, 3.4
    solids = []
    for at in places(run, 24.0):
        for side in (-1, 1):
            def place(p, along, side=side):
                return run.point(along, side * (w - p[0]), p[1])
            profile = [(0.0, 0.0), (1.45, 0.0), (1.45, 1.6), (0.8, 2.4), (0.8, h - 2.4),
                       (1.45, h - 1.6), (1.45, h), (0.0, h)]
            solids.append(prism(profile, place, at - wide / 2, at + wide / 2,
                                replace(stone, length=3.2)))
    return solids


def wall_course(run, stone):
    """c: a thick course of cut stone along each wall at its foot, under a coping that stands out
    far enough to be seen from above."""
    w = run.half
    solids = []
    for side in (-1, 1):
        solids.append(box(run, (0.0, run.length), sorted((side * (w - 0.7), side * w)),
                          (0.0, 3.2), replace(stone, length=6.0)))
        solids.append(box(run, (0.0, run.length), sorted((side * (w - 1.5), side * w)),
                          (3.2, 4.4), replace(stone, length=3.5, shift=0.5)))
    return solids


def floor_strip(run, stone):
    """d: a strip of paving down the middle between two kerbs, hardly proud of the floor. It is
    laid as slabs, each two of the frame's stones side by side."""
    solids = []
    pieces = places(run, 8.0)
    half = run.length / len(pieces) / 2
    for at in pieces:
        solids.append(box(run, (at - half, at + half), (-2.8, 2.8), (0.0, 0.12),
                          replace(stone, length=4.0)))
    for side in (-1, 1):
        solids.append(box(run, (0.0, run.length), sorted((side * 2.8, side * 4.0)), (0.0, 0.35),
                          replace(stone, length=5.0)))
    return solids


def vault(run, stone):
    """e: the two upper corners filled with stone in three flats, so the roof curves."""
    w, h = run.half, run.height
    low = max(h - 3.0, HEADROOM)
    solids = []
    for side in (-1, 1):
        profile = [(side * w, low), (side * (w - 1.3), low + 0.2), (side * (w - 2.6), h - 1.3),
                   (side * (w - 5.0), h - 0.1), (side * (w - 5.0), h), (side * w, h)]
        solids.append(across(run, profile, 0.0, run.length, replace(stone, length=4.0)))
    for at in places(run, 24.0):                    # a rib where one stretch of vault meets the next
        rib = [(-w, low), (-w + 1.45, low + 0.1), (-w + 3.2, h - 1.6), (-w + 5.6, h - 0.7),
               (w - 5.6, h - 0.7), (w - 3.2, h - 1.6), (w - 1.45, low + 0.1), (w, low),
               (w, h), (-w, h)]
        solids.append(across(run, rib, at - 0.8, at + 0.8, replace(stone, shift=0.5)))
    return solids


BUILT = {"a": frames, "b": piers, "c": wall_course, "d": floor_strip, "e": vault}


# The three in timber
# ---------------------------------------------------------------------------

def pit_props(run, timber):
    """a: two posts and a cap beam, again and again."""
    w, solids = run.half, []
    for at in places(run, 24.0):
        for side in (-1, 1):
            solids.append(box(run, (at - 0.75, at + 0.75), sorted((side * (w - 1.45), side * w)),
                              (0.0, 12.0), timber))
        solids.append(box(run, (at - 0.9, at + 0.9), (-w, w), (12.0, 13.8), timber))
    return solids


def boards(run, timber):
    """c: two heavy boards along each wall, held by short posts."""
    w, solids = run.half, []
    for side in (-1, 1):
        for up in ((1.0, 2.8), (3.4, 5.2)):
            solids.append(box(run, (0.0, run.length), sorted((side * (w - 0.6), side * w)), up,
                              timber))
        for at in places(run, 24.0):
            solids.append(box(run, (at - 0.65, at + 0.65),
                              sorted((side * (w - 1.3), side * w)), (0.0, 6.2), timber))
    return solids


def track(run, timber):
    """d: a timber cart track, two rails on sleepers."""
    solids = [box(run, (at - 0.7, at + 0.7), (-3.8, 3.8), (0.0, 0.2), timber)
              for at in places(run, 6.0)]
    for side in (-1, 1):
        solids.append(box(run, (0.0, run.length), sorted((side * 2.2, side * 2.9)), (0.2, 0.5),
                          timber))
    return solids


ROCKY = {"a": pit_props, "c": boards, "d": track}


def fitted(style, run, skin):
    """The solids of one style on one run; None where the style has no form for its skin."""
    if isinstance(skin, Timber):
        return ROCKY[style](run, skin) if style in ROCK_STYLES else None
    return BUILT[style](run, skin)


# The level runs of a zone
# ---------------------------------------------------------------------------

def near(zone, low, high):
    """The faces of the zone that reach into a box."""
    inside = ((zone.corners.max(axis=1) >= low) & (zone.corners.min(axis=1) <= high)).all(axis=1)
    return zone.keep(inside)


def level_at(zone, x, y, floor, half, height):
    """Whether the passage is whole at (x, y): floor at ``floor``, roof ``height`` over it and a
    wall ``half`` to two opposite sides."""
    down, _back = still.cast(zone, np.array([x, y, floor + 3.0]), np.array([0.0, 0.0, -1.0]))
    up, _back = still.cast(zone, np.array([x, y, floor + 3.0]), np.array([0.0, 0.0, 1.0]))
    return abs(down - 3.0) < 0.05 and abs(up - (height - 3.0)) < 0.05


def walled_at(zone, x, y, floor, ahead, half):
    """Whether a wall stands ``half`` to each side, low and high."""
    for up in (2.0, 11.0):
        for way in ((-ahead[1], ahead[0], 0.0), (ahead[1], -ahead[0], 0.0)):
            front, _back = still.cast(zone, np.array([x, y, floor + up]), np.array(way, float))
            if abs(front - half) > 0.05:
                return False
    return True


def level_runs(zone, spec, corridor, shortest=SHORTEST):
    """The level, straight, walled stretches of a passage that are ``shortest`` long or more,
    found by looking about from its middle line every unit."""
    rooms = {r.id: r for r in spec.rooms}
    points = list(corridor_route(corridor, rooms).waypoints)
    half, height = corridor.width / 2, corridor.height
    out = []
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        if length < shortest:
            continue
        ahead = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
        for floor in sorted({corridor.from_z, corridor.to_z}):
            low = (min(a[0], b[0]) - half - 1, min(a[1], b[1]) - half - 1, floor - 2)
            high = (max(a[0], b[0]) + half + 1, max(a[1], b[1]) + half + 1, floor + height + 2)
            local = near(zone, low, high)
            begun = None
            for step in range(int(length) + 2):
                s = min(step + 0.5, length + 1.0)
                x, y = a[0] + ahead[0] * s, a[1] + ahead[1] * s
                whole = (s <= length and level_at(local, x, y, floor, half, height)
                         and walled_at(local, x, y, floor, ahead, half))
                if whole and begun is None:
                    begun = s
                if not whole and begun is not None:
                    if s - 1.0 - begun >= shortest:
                        start = (a[0] + ahead[0] * begun, a[1] + ahead[1] * begun, floor)
                        out.append(Run(start, ahead, s - 1.0 - begun, half, height))
                    begun = None
    return out


def is_rock(theme):
    """Whether a theme's passages are tunnels in raw rock."""
    return theme.startswith(("mine", "lava", "ice", "cave"))


def skin_of(theme):
    """What the five wear in a theme."""
    return Timber() if is_rock(theme) else Cut.of(f"{theme}_doorframe_wall")


def reshaped(zone, theme, runs, style):
    """The zone with one style along the runs; None where the style has no form there."""
    faces = []
    for run in runs:
        solids = fitted(style, run, skin_of(theme))
        if solids is None:
            return None
        faces += [f for one in solids for f in one]
    return stage.swapped(zone, np.zeros(len(zone.corners), bool), faces)


# The check
# ---------------------------------------------------------------------------

def size_faults(run, solids):
    """Where a piece leaves the passage, closes the way too far or hangs too low. Under the
    headroom and over what is walked over, nothing stands in the middle of the way."""
    out = []
    clear = run.half - NARROWS / 2
    for one in solids:
        for face in one:
            corners = np.array(face.corners, float) - run.start
            aside = corners[:, 1] * run.ahead[0] - corners[:, 0] * run.ahead[1]
            up = corners[:, 2]
            if np.abs(aside).max() > run.half + 1e-3 or not -1e-3 < up.min() <= up.max() < run.height + 1e-3:
                out.append("outside the passage")
            for i, j, k in ((0, 0, 0), (1, 1, 1), (2, 2, 2), (0, 1, 1), (1, 2, 2), (2, 0, 0),
                            (0, 1, 2)):
                a, h = (aside[[i, j, k]].mean(), up[[i, j, k]].mean())
                if UNDERFOOT < h < HEADROOM - 1e-3 and abs(a) < clear - 1e-3:
                    out.append(f"in the way {run.half - abs(a):.2f} from a wall, {h:.1f} up")
    return out


def faults(run, solids):
    """What is wrong with a run's solids; empty where nothing is."""
    out = size_faults(run, solids)
    for one in solids:
        out += stage.area_faults(one)
        twice, loose = stage.open_edges(one)
        out += ["faces turned against each other"] if twice else []
        out += ["an open edge"] if loose else []
        out += ["the fronts point inward"] if volume(one) <= 0 else []
    return sorted(set(out))


def most_in_a_stretch(run, solids):
    """The most triangles on any ``STRETCH`` of a run. A long piece (a course, a kerb) counts
    its triangles on every stretch it runs through."""
    spans = []
    for one in solids:
        for face in one:
            along = [(p[0] - run.start[0]) * run.ahead[0] + (p[1] - run.start[1]) * run.ahead[1]
                     for p in face.corners]
            spans.append((min(along), max(along)))
    starts = np.arange(0.0, max(run.length - STRETCH, 0.0) + 1.0, 1.0)
    return max(sum(1 for a, b in spans
                   if (a < s + STRETCH and b > s and b - a > 8.0)
                   or (b - a <= 8.0 and s <= (a + b) / 2 < s + STRETCH)) for s in starts)


def run_check(base):
    """Build every style on every long level run of the zones and report counts and faults."""
    found = []
    for theme, _spec in stage.every_spec(base):
        zone, spec = stage.zone_of(base, theme)
        for corridor in spec.corridors:
            found += [(theme, corridor.id, run)
                      for run in level_runs(zone, spec, corridor, CHECKED)]
    rock = sum(is_rock(theme) for theme, _c, _r in found)
    print(f"{len(found)} level runs of {CHECKED:.0f} u or more ({rock} in raw rock), "
          f"{min(r.length for *_x, r in found):.0f} to {max(r.length for *_x, r in found):.0f} u")
    good = True
    for style, name in STYLES:
        for timber in (False, True):
            counts, bad = [], []
            for theme, corridor, run in found:
                if is_rock(theme) != timber:
                    continue
                solids = fitted(style, run, skin_of(theme))
                if solids is None:
                    break
                counts.append(most_in_a_stretch(run, solids))
                wrong = faults(run, solids)
                if wrong:
                    bad.append((theme, corridor, wrong[:3]))
            if not counts:
                continue
            print(f"  {style} {name:11s} {'timber' if timber else 'stone '}: {len(counts)} runs, "
                  f"{min(counts)} to {max(counts)} triangles to {STRETCH:.0f} u, {len(bad)} faulty")
            for line in bad[:3]:
                print("      ", line)
            good = good and not bad and max(counts) <= MOST_FACES
    return good


# The sheet
# ---------------------------------------------------------------------------

#: The places: heading, theme, passage, the player's (x, y), the level floor's height and what
#: they look at (x, y).
PLACES = (
    ("fortress", "fortress", "corr_5", (545.5, -354.5), 85.3, (545.5, -334.5)),
    ("wizard's lair", "wizard_lair", "corr_9", None, -192.0, None),
    ("temple", "temple", "corr_9", None, 105.5, None),
    ("mine tunnel, raw rock", "mine_delve", "corr_6", (412.1, 66.6), -84.76, (392.1, 66.6)))
SIZE = (560, 420)
SEES = 80.0


def view_of(base, place):
    """(zone, theme, runs, eye, toward, heading) of one place. With no player's place given, the
    player stands near the start of the passage's longest level run at that height."""
    heading, theme, corridor_id, at, floor, toward = place
    zone, spec = stage.zone_of(base, theme)
    corridor = next(c for c in spec.corridors if c.id == corridor_id)
    runs = level_runs(zone, spec, corridor)
    level = [r for r in runs if abs(r.start[2] - floor) < 0.1]
    if at is None:
        run = max(level, key=lambda r: r.length)
        at = run.point(3.0, 1.5, 0.0)[:2]
        toward = run.point(27.0, 0.0, 0.0)[:2]
    eye = still.stand(zone, at[0], at[1], floor)
    if eye is None:
        raise ValueError(f"no player stands there: {heading}")
    return zone, theme, runs, eye, (toward[0], toward[1], eye[2] - 1.0), heading


def draw_sheet(base, path, size=SIZE):
    """The sheet: a row for each style and one for today's, a column for each place."""
    views = [view_of(base, place) for place in PLACES]
    for _zone, _theme, runs, _eye, _toward, heading in views:
        print(heading, "level runs:", ", ".join(f"{r.length:.0f} u" for r in runs))
    rows = []
    for style, _name in STYLES + (("today", ""),):
        row = []
        for zone, theme, runs, eye, toward, _heading in views:
            changed = zone if style == "today" else reshaped(zone, theme, runs, style)
            row.append("not used in raw rock" if changed is None
                       else still.draw(changed, eye, toward, size, SEES).image)
        rows.append((style, row))
    stage.sheet(rows, [view[5] for view in views], path, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True, help="the folder of built zones")
    parser.add_argument("--out", help="the sheet to write (png)")
    parser.add_argument("--check", action="store_true", help="check the five")
    args = parser.parse_args()
    if args.check and not run_check(args.base):
        sys.exit(1)
    if args.out:
        draw_sheet(args.base, args.out)


if __name__ == "__main__":
    main()
