"""
tests/test_door_frame_sides.py
------------------------------
S-483 task 11: a stone doorway's frame steps in and out up its two sides (long and short
stones by turns), and the two sides step in the same courses by the same amount, or neither
steps.

One zone of each theme that lays a stone frame, 12 rooms at seed 1: fortress and temple as
their themes build them (the fortress is look 483.2's own zone), the others with built walls,
where alone each has more than one stone-framed doorway. The mesh is enough (no picture, no
Prop, no gate), and no shared build holds one: each is laid once, for its one case.

A stone's picture is one strip of the frame's tile, and no row of its pixels is repeated across
the stone: a stone wider than its strip draws the strip a little wider.

The frame is measured on the mesh, not asked of the builder: at each height up a doorway, how
far the frame's faces on the wall's plane run out from the hole on each side.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from ai import themes as T
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import assign_texel_densities
from generators.geometry import SURROUND_SNAP, build_mesh
from generators.textures.recipes import resolve

ZONES = {"fortress": {}, "temple": {}, "tomb": {"walls": "built"},
         "sunken_ruin": {"walls": "built"},
         # Framed since every laid wall is (S-494-Req-1). The war city's iron plates and the
         # warren's clay take no stone frame (S-496), and a mine's only stone frames were in the wet
         # stone of its flooded rooms (S-500-Req-14).
         "corrupted_sanctum": {"walls": "built"}}
SAME = 0.05         # how alike the two sides' steps are, in u
RISE = 0.25         # how far apart the heights measured are, in u


def _spec(theme, extra):
    return plan_to_spec(ZonePlan.from_controls(
        {"zone_type": "dungeon", "dungeon_theme": theme, "room_count": 12, **extra}), seed=1)


def _stone_framed(spec):
    """The rooms whose doorways take a frame of long and short stones."""
    return [r for r in spec.rooms if r.door_surround
            and "quoin" in (resolve(r.door_surround).params.get("frame") or {}).get("strips", ())]


def _runs(faces, z):
    """The stretches ``[a, b]`` along the wall that *faces* (corners along and up) cover at
    height *z*, in order."""
    cuts = []
    for f in faces:
        xs = [a + (b - a) * (z - za) / (zb - za)
              for (a, za), (b, zb) in zip(f, f[1:] + f[:1]) if (za - z) * (zb - z) < 0]
        if len(xs) == 2:
            cuts.append((min(xs), max(xs)))
    out = []
    for a, b in sorted(cuts):
        if out and a <= out[-1][1] + 1e-3:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _beside(runs, c0, c1):
    """How far the stretches that touch the hole ``c0..c1`` run out from it, left and right."""
    left = [c0 - a for a, b in runs if a < c0 - 1e-3 and b > c0 - 0.02]
    right = [b - c1 for a, b in runs if b > c1 + 1e-3 and a < c1 + 0.02]
    return max(left, default=0.0), max(right, default=0.0)


def _spread(face, v, scale):
    """How fast the picture runs across a jamb face, as a share of the frame's own texels a
    unit: 1 at the frame's scale, 0 where one row of pixels is repeated along the wall. None
    for a face too thin to measure."""
    m = np.array([[a, z, 1.0] for a, z in face])
    long_side = max(math.dist(p, q) for p, q in zip(face, face[1:] + face[:1]))
    if abs(np.linalg.det(m)) < 0.05 * long_side:
        return []
    return [abs(float(np.linalg.solve(m, np.array(v))[0])) / scale]


def _doorways(spec, mb):
    """Each stone-framed doorway: its name, how much wider or narrower than the frame's own
    scale each jamb face draws its picture across the stone (``_spread``) and, height by height, how far short of its own
    widest its frame stops on the left and on the right. A height where the wall itself
    doesn't reach that far (a floor sloping up across the jamb) or where no frame shows (a
    cornice runs over it) is left out."""
    rooms = {r.id: r for r in _stone_framed(spec)}
    ends = {(c.id, end): rooms.get(c.from_room if end == "from" else c.to_room)
            for c in spec.corridors for end in ("from", "to")}
    for key, hole in mb.ctx.reveals.items():
        room = ends.get(key)
        if room is None:
            continue
        ax, up = hole["axis"], 1 - hole["axis"]
        lo, hi = room.bounds
        frame, wall, spread = [], [], []
        for p in mb.polygons:
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            at = [(v.x, v.y, v.z) for v in vs]
            if all(abs(c[ax] - hole["at"]) <= 0.05 and lo[up] - 0.05 <= c[up] <= hi[up] + 0.05
                   and lo[2] - 0.05 <= c[2] <= hi[2] + 0.05 for c in at):
                (frame if p.material == hole["mat"] else wall).append([(c[up], c[2]) for c in at])
                if p.material == hole["mat"] and max(c[2] for c in at) <= hole["top"] + 1e-3:
                    spread += _spread(frame[-1], [v.v for v in vs], mb._uv_scale[p.material])
        c0, c1, top = hole["c0"], hole["c1"], hole["top"]
        foot = min(z for f in frame for _a, z in f)
        rows = []
        for k in range(math.ceil((top - foot) / RISE)):
            z = foot + 0.13 + k * RISE
            if z < top - 0.05:
                rows.append((_beside(_runs(frame, z), c0, c1), _beside(_runs(frame + wall, z), c0, c1)))
        most = [max(own[i] for own, _all in rows) for i in (0, 1)]
        yield f"{room.id} {key[0]}", spread, [
            (most[0] - own[0], most[1] - own[1]) for own, both in rows
            if any(own) and all(both[i] >= most[i] - 0.02 for i in (0, 1))]


@pytest.mark.slow       # twelve plans
def test_the_zones_are_every_theme_with_a_stone_frame():
    built = {t.name for t in T.themes() if _stone_framed(_spec(t.name, {"walls": "built"}))}
    assert built == set(ZONES)


@pytest.mark.parametrize("theme", sorted(ZONES))
def test_a_doorways_two_sides_step_alike_in_whole_stones(theme):
    spec = _spec(theme, ZONES[theme])
    assign_texel_densities(spec)
    seen = stepped = 0
    bad, smeared = [], []
    for name, spread, rows in _doorways(spec, build_mesh(spec)):
        # The strip is a whole number of pixels, so a hair under or over the frame's own scale.
        if not 0.98 / (1 + SURROUND_SNAP) <= min(spread) <= max(spread) <= 1.02:
            smeared.append(f"{name}: {min(spread):.2f} to {max(spread):.2f}")
        assert rows, f"{name}: no height shows both sides"
        seen += 1
        stepped += max(left for left, _right in rows) > SAME
        off = max(rows, key=lambda r: abs(r[0] - r[1]))
        if abs(off[0] - off[1]) > SAME:
            bad.append(f"{name}: left steps {off[0]:.2f} u in, right {off[1]:.2f} u")
    assert not bad and not smeared, (f"{len(bad)} of {seen} doorways don't step alike: {'; '.join(bad)}\n"
                                     f"{len(smeared)} draw a stone off its scale: {'; '.join(smeared)}")
    # Straight on both sides is only for a doorway with no room to step.
    assert seen and stepped > seen / 2, f"{stepped} of {seen} doorways step"
