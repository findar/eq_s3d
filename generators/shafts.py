"""Water columns: a waterfall swum up or down between two Levels (step 38 task 5,
S-38-Req-3; a waterfall since step 117, S-117-Req-2).

A water column takes a planned stair's place in the volume the layout already keeps for that
stair: the carry leg's two squares and its Switchback stairwell (``geometry.stair_layout``).
A DRY shaft in the stairwell (``shaft_rect``, the two lanes along the leg and ``SHAFT_LANES``
deep) runs from the lower floor to a corridor height over the upper one,
and a narrow pillar of falling water (``column_rect``) stands in it, from the shaft's floor
to its ceiling, in front of the upper square's opening, a shallow pool round its foot. Only
the pillar is swum: its water region runs from under the shaft's floor to ``LIP`` under the
upper floor. The leg's square at the lower floor opens onto the shaft's floor (walked across
to the pillar and into it); the square at the upper floor opens onto the pillar's water at
its top, a lip the player climbs out over (the walk gate's swim rule,
``analyzer.traverse.find_swims``: an open edge within the step-up of the water line). The
dividing wall across the leg stays, so the only way between the two floors is the swim.

Nothing about the stair changes but its build: the corridor keeps ``steps = AUTO_STAIRS``, its
route, its stairwell box (every clash check reads that box), and gets ``CorridorSpec.shaft`` and
one water ``RegionSpec`` (``shaft_region``) over the pillar. The topology rules choose which
stairs: a stair edge's ``chance = { swim = ... }`` tags it ``swim`` as the graph grows (step
454; stock floods 37 of its 606 stairs, step 38 task 1, ``styles/dungeon.json`` ``vertical``,
and the chances keep each theme's share where the old draw at that share left it). The layout builds a tagged
stair as a column where it fits (``layout.LayoutGenerator._choose_shafts``; an engine with
no rule graph draws its stairs at ``SHAFT_SHARE`` as before step 454); the mesh builds
them here
(``geometry.MeshBuilder._add_planned_stair``); the gate judges one by its swim
(``analyzer.traverse.corridor_continuity``), not by the stair walk.

**Feeds** (step 125, S-125-Req-1/2). The water arrives at the column's top level the way a
builder brings it (``feed_of``): where the leg runs on level past the upper square (the
stairwell at the leg's lower end), a stream comes down that level run in a channel cut along
the stairwell side, a player's walk kept beside it, and spills sideways over the lip into the
pillar (the stream is waded: its floor a step under the walk); its water surface is the pillar's water line, its region (``feed_region``) the gate
reads as any water, and the pillar then falls from that line, not from the ceiling. The
channel rises at a spring a little short of the leg's end, so the threshold stays dry floor.
Where the stairwell stands at the upper end (no level run past the square), or the corridor
is too narrow to keep the walk, the column is fed by a seep: its water comes out of a slot
under the shaft's ceiling over a lip in the far wall and rounds over its edge onto the pillar
(step 139, ``seep_source``); a stream's spring is the same lip, small (``spring_source``). The
Sidecar says which (``builder.connector_record``).

**The fall's shape** (step 335, S-335-Req-1). The swim region is the pillar's box (EQ regions
are boxes), but the water drawn in it is a fall, not a glass block (``_waterfall``): a rounded
section that wanders and ripples down, its texture streaking down it, and flares into a foam
skirt on the pool at its foot. **Its top** (step 344, S-344-Req-1): round all the way up; what
feeds it pours into its round top (``_pour``: a stream curls over its lip, a seep's sheet bends
out), and the pool round its foot is round too. **The join** (step 354, S-354-Req-1): the pour
is one sheet with the fall, from its lip's line to the column's whole top ring, so its far edge
is the column's far side; no cap under it. **The arc** (step 368, S-368-Req-1): a seep's water
leaves its lip's crest level and arcs out and down into the column, the pour taking the place
of the source's round; no swim surface is drawn in the water (the swim is the region), and the
column and pour keep EQ's low face counts (S-368-Req-2). Nothing square is drawn over it: the
page never draws a water region's box (``web/src/scene.ts`` ``overlayRegions``).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Tuple

from .zone_spec import RegionSpec

#: The share of planned stairs an engine with no rule graph builds as a water column (step 454
#: task 4: such an engine keeps its pre-rules draw, ``_choose_shafts``): stock's 37 flooded
#: shafts that join floors over its 606 stairs (step 38 task 1, ``styles/dungeon.json``
#: ``vertical``). The classic engine plans no stair today, so it draws none.
SHAFT_SHARE = 37 / 606
#: The water line stands this far under the upper floor (under the walk agent's 3 u
#: step-up, so the upper square's edge is a lip the player climbs out over).
LIP = 1.0
#: The water region reaches this far under the shaft's floor (the gate's swim rule reads a
#: floor as in a pool by the open water over it: the box must start under the floor; task 4).
FOOT = 2.0
#: The waterfall's pillar is this share of the corridor's width on a side (step 117): a
#: narrow column of water before the upper doorway, not the stairwell flooded wall to wall.
PILLAR_SHARE = 0.6
#: Never under this on a side: three of the swim gate's 4 u voxels, so with the shaft's walls
#: shutting the voxels along two of its sides a body still swims up it (a dragon's short leg,
#: 7.7 u lanes, left one voxel row and none open).
PILLAR_MIN = 12.0
#: The pool round the pillar's foot: this deep over the shaft's floor (a splash pool waded
#: through, drawn only: the swim is the pillar), reaching this share of the pillar's side
#: past it.
POOL_DEPTH = 0.5
POOL_REACH = 0.5
#: The dry shaft's depth in lanes: defined in ``generators.shapes.measures`` (S-468), read
#: here under its old name.
from .shapes.measures import SHAFT_LANES  # noqa: E402
#: The pillar's falling-water face toward the leg stands this far off the leg's edge, so it
#: never lies in the plane of the leg's own wall.
SHEET_GAP = 0.25

# The column's drawn shape (step 335, S-335-Req-1; the user on step 323: "the column in the
# room itself doesn't seem natural as it's perfectly flat"). The swim region stays the box
# (`shaft_region`); the water drawn inside it is a rounded fall.
#: The column's section has this many sides (a multiple of 4: its points on the box's axes, so
#: a half of it faces each side squarely). Step 368 (S-368-Req-2; the user on step 354: "eq has
#: lower poly counts so don't make things too smooth"): 8, not 12, and a row every 12 u, not 6.
#: Stock's 164 falls (S-139's survey) draw 0.09 / 0.42 / 2.8 faces a unit of height (p10 / 50 /
#: 90); seed 13's corr_6 column, drawn both ways round, was 8.8 and is now 3.3 (1.6 a side).
COLUMN_SIDES = 8
#: A row of the column this often down its height (u).
COLUMN_ROW = 12.0
#: The section is the ellipse in the box all the way up (step 344, S-344-Req-1; the user on
#: step 335: "the top of the water column being a sharp square"); its wander and ripple ease
#: in over this share of the box's side down from the top, so the top ring is the ellipse.
COLUMN_BLEND = 1.0
#: The pour (step 344): what feeds the column (a stream over its lip, a seep's sheet) turns
#: into its round top over this share of the box's side in height, in this many rows: a
#: stream's water curls over the lip from level to straight down, a seep's sheet bends out.
#: Since step 354 the pour reaches the column's far side (the box's whole depth from its lip):
#: a stream's curl throws its water that far, a seep's upright sheet needs the longer drop.
#: Since step 368 a seep's pour leaves its lip's crest level too and arcs out and down into the
#: column (the user's drawn curve), ``COLUMN_POUR_SEEP`` under the round's foot as before; three
#: rows (stock's curved tops are 1 or 2 pieces; S-139 kept 3 so the edge reads round).
COLUMN_POUR = 0.5
COLUMN_POUR_SEEP = 1.0
COLUMN_POUR_ROWS = 3
#: The pool round the foot is an ellipse (``POOL_REACH`` past the column's), cut by the
#: shaft's walls; its edge is drawn in this many pieces per side of the column.
POOL_ROUND = 4
#: The radius wanders this share either way down the fall (two slow waves, `COLUMN_BOW_WAVE`
#: u long), and each point ripples this share more; the widest stays inside the box.
COLUMN_BOW = 0.08
COLUMN_BOW_WAVE = (18.0, 40.0)
COLUMN_RIPPLE = 0.04
#: The texture's down-the-fall repeat is this share of its across (long streaks).
COLUMN_STREAK = 0.35
#: The foam skirt: from this high over the pool it flares to this many times the column's
#: radius at the pool (kept this far inside the pool's edge), in this many pieces.
COLUMN_SKIRT_H = 3.0
COLUMN_SKIRT = 1.6
COLUMN_SKIRT_GAP = 0.25
COLUMN_SKIRT_ROWS = 3

# The stream (step 125). Stock's water that runs level into a drop (S-125 task 1's survey of 45
# Classic-PoP zones, in its commit: ten streams in akanon, guktop, gukbottom, runnyeye,
# blackburrow and unrest) is broad and deep: 23/44/58 u across (p10/50/90), the water 6/13/38 u
# deep, falling 10-130 u. Wider than a whole corridor (3 H, 18 u for a human), so the
# channel takes what the corridor leaves past the walk, up to stock's median width.
#: The walk kept beside the channel: this many player heights (9 u for any race).
FEED_WALK_H = 1.5
#: The channel is at least this many H across (else the column keeps its seep) and at most
#: stock's median, 44 u for a human's 6 u H.
FEED_MIN_H = 1.0
FEED_MAX_H = 44 / 6
#: The channel's floor lies this far under the walk, so its water is ``FEED_FLOOR - LIP``
#: (1.5 u) deep: waded, not swum. Stock's feeds are deeper (its shallowest stream 3.5 u), but
#: a floor under the walk agent's 3 u step-up keeps the channel part of the walk (no pit) and
#: its edge at the pillar a lip within the step-up of the water line, as the gate's swim rule
#: reads one: the gate reads each water region as its own pool, so a swum channel beside the
#: walk would leave the pillar's top with no lip a player reaches.
FEED_FLOOR = 2.5
#: The spring at the stream's head stands this many channel widths short of the leg's end
#: (the threshold stays dry), and the stream runs at least this many widths past the
#: pillar, or the column is left to its seep.
FEED_HEAD = 0.5
FEED_MIN_RUN = 1.0
#: A player's height (``analyzer.traverse.AgentModel.player_height``).
PLAYER_H = 6.0

# The sources (step 139, S-139-Req-1; the user on step 125's seep: "it's hard to see what the
# seep is. if it's coming out of a wall or ledge i would expect some rounding of the water").
# Stock (S-139 task 1's survey of 164 falls in 32 Classic-PoP zones, in its commit): most falls
# start straight at a ledge or a slot, 13 u of lip to the wall behind (median); 18 leave a slot
# under a ceiling (1.5 u over the top in kaladima, erudnint, paineel, citymist); 21 curve over
# their top in 1 or 2 straight pieces, 20 u out and 14 u down (median). A seep here leaves a
# slot under the shaft's ceiling on the ledge of a stone lip jutting from the shaft's far wall
# (away from the leg) to just past the pillar, runs over the lip's top and rounds over its edge
# in a quarter circle down onto the pillar's far face, the pillar then falling from there; a
# stream's spring is the same lip, small, out of the corridor's wall at the channel's head,
# its water running over it downstream and rounding over its downstream end, so its fall
# curls into the line the stream runs (step 323, S-323-Req-1; the user on step 139's spring:
# "curve the top of the waterfall coming down to match the stream").
#: The lip's top stands this far under the ceiling: the slot the water comes out of.
SOURCE_SLOT = 1.5
#: The water rounds over the lip's edge in a quarter circle this share of the pillar's depth
#: in radius (``SOURCE_ROUND_MAX`` at most), in this many straight pieces: more than stock's
#: one or two, so the edge reads round (the user's "rounding").
SOURCE_ROUND = 0.5
SOURCE_ROUND_MAX = 6.0
SOURCE_SEGMENTS = 3
#: The lip juts at least this far from its wall past the round (else no lip: the seep falls
#: from the ceiling as before step 139), and a round under ``SOURCE_ROUND_MIN`` is none.
SOURCE_LIP_MIN = 2.0
SOURCE_ROUND_MIN = 1.0
#: The spring's lip juts this share of the channel's width out of the corridor's wall, and
#: runs this share of it along the channel from the head; its water rounds over its downstream
#: end in a quarter circle of ``SPRING_ROUND`` of that run in radius (``SOURCE_ROUND_MAX`` at
#: most). Its fall is as wide as step 139's (half the channel), its curl now along the stream.
SPRING_JUT = 0.5
SPRING_SPAN = 0.5
SPRING_ROUND = 0.5


@dataclass(frozen=True)
class Source:
    """A water source (step 139): a stone lip under a ceiling, in a (u, v) frame whose u runs
    along x when ``along_x`` (a seep's is its leg's frame, ``_frame``; a spring's is turned a
    quarter, u across the leg and v along it, step 323). The lip spans ``u0``..``u1`` and juts
    from ``wall`` to its edge at ``crest`` (v coordinates); the water runs over its top at
    ``z`` and rounds over the edge in a quarter circle of radius ``r`` toward ``toward`` (+1
    or -1 in v), leaving the round upright at ``crest + toward * r``, ``z - r``, and falling
    on to ``fall_to``. With ``back``, nothing stands behind the lip at ``wall`` and its stone
    face there is drawn too."""
    along_x: bool
    u0: float
    u1: float
    wall: float
    crest: float
    z: float
    r: float
    toward: float
    fall_to: float
    back: bool = False

    def asdict(self) -> dict:
        return {"lip": abs(self.crest - self.wall), "round": self.r, "span": self.u1 - self.u0,
                "z": self.z, "drop": self.z - self.fall_to}


@dataclass(frozen=True)
class Feed:
    """How a water column is fed (``feed_of``): ``kind`` ``"stream"`` (a channel down the
    level run at its top; ``rect`` its plan (x0, y0, x1, y1), ``floor`` its floor height,
    ``width``/``depth``/``run`` its size: across, water depth, and length past the pillar)
    or ``"seep"`` (no level run to carry one: the water runs down from the ceiling)."""
    kind: str
    rect: Optional[Tuple[float, float, float, float]] = None
    floor: float = 0.0
    width: float = 0.0
    depth: float = 0.0
    run: float = 0.0
    # In the leg's frame: the channel's u-span (mouth end at the pillar, head end) and its
    # inner edge v (the walk's side).
    u_mouth: float = 0.0
    u_head: float = 0.0
    v_in: float = 0.0


#: Can a stair be a water column: defined in ``generators.shapes.passages`` (S-468), read
#: here under its old name.
from .shapes.passages import shaft_fits  # noqa: E402, F401


def water_line(lay) -> float:
    """The water column's water line: ``LIP`` under its upper floor."""
    return max(lay.from_z, lay.to_z) - LIP


def _frame(lay):
    """(along_x, c, d, lane, side, a1, a2, a3, ve) of a water column's leg: as the
    Switchback's (``geometry.MeshBuilder._add_planned_stair``)."""
    along_x = lay.along_x
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    d = 1.0 if ue > us else -1.0
    lane, side = lay.lane, lay.side
    a1 = us if lay.placement == "start" else ue - 2 * d * lane
    x0, y0, x1, y1 = lay.stairwell                  # its leg-side edge is the leg's edge
    v0, v1 = (y0, y1) if along_x else (x0, x1)
    ve = v0 if side > 0 else v1
    return along_x, c, d, lane, side, a1, a1 + d * lane, a1 + 2 * d * lane, ve


def column_rect(lay):
    """The waterfall's pillar, (x0, y0, x1, y1): a square ``PILLAR_SHARE`` of the lane on a
    side (``PILLAR_MIN`` at least, never past the shaft), centred on the upper square's
    opening onto the shaft (moved along the leg to stay in the shaft) and flush with the
    leg's edge."""
    from .geometry import _uv_rect
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    x0, y0, x1, y1 = shaft_rect(lay)
    deep = abs(y1 - y0) if along_x else abs(x1 - x0)
    s = max(PILLAR_MIN, PILLAR_SHARE * lane)
    su, sv = min(s, 2 * lane), min(s, deep)
    ua, ub = (a2, a3) if lay.to_z > lay.from_z else (a1, a2)
    lo_u, hi_u = min(a1, a3), max(a1, a3)
    u0 = min(max((ua + ub) / 2 - su / 2, lo_u), hi_u - su)
    return _uv_rect(along_x, u0, u0 + su, ve, ve + side * sv)


def shaft_rect(lay):
    """The dry shaft's plan, (x0, y0, x1, y1): the stairwell's two lanes along the leg,
    ``SHAFT_LANES`` lanes deep from the leg's edge (the stairwell's depth at most). The rest of
    the stairwell the layout keeps is left solid."""
    from .geometry import _uv_rect
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    x0, y0, x1, y1 = lay.stairwell
    deep = abs(y1 - y0) if along_x else abs(x1 - x0)
    return _uv_rect(along_x, a1, a3, ve, ve + side * min(deep, SHAFT_LANES * lane))


def shaft_region(rid: str, lay) -> RegionSpec:
    """The water region filling stair layout ``lay``'s waterfall pillar (``column_rect``)
    from ``FOOT`` under its lower floor to the water line."""
    x0, y0, x1, y1 = column_rect(lay)
    lo, top = min(lay.from_z, lay.to_z) - FOOT, water_line(lay)
    return RegionSpec(id=rid, kind="water", center_x=(x0 + x1) / 2, center_y=(y0 + y1) / 2,
                      center_z=(lo + top) / 2, extent_x=(x1 - x0) / 2, extent_y=(y1 - y0) / 2,
                      extent_z=(top - lo) / 2)


def feed_of(lay, hw: float, height: float) -> Feed:
    """How stair layout ``lay``'s water column (a corridor ``2 hw`` wide) is fed: a
    ``"stream"`` down the level run past its upper square, or a ``"seep"`` (the module note).

    The stream's channel lies along the stairwell side of the leg (a corridor ``2 hw`` wide
    and ``height`` tall, its H ``geometry.corridor_body_h``), as wide as the corridor leaves
    past ``FEED_WALK_H`` player heights of walk (``FEED_MAX_H`` H at most), its floor
    ``FEED_FLOOR`` under the walk, from the pillar's far edge from the leg's upper end (its mouth:
    the whole pillar side opens to it) to its head, ``FEED_HEAD`` widths short of that end.
    A seep where the channel would be under ``FEED_MIN_H`` H across or run under
    ``FEED_MIN_RUN`` widths past the pillar."""
    from .geometry import _uv_rect, corridor_body_h
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    up = lay.to_z > lay.from_z
    u_end = ue if up else us                 # the leg's upper end
    out = d if up else -d                    # walking from the pillar toward it
    h = corridor_body_h(height)
    w = min(2 * hw - FEED_WALK_H * PLAYER_H, FEED_MAX_H * h)
    if w < FEED_MIN_H * h - 1e-9:
        return Feed("seep")
    x0, y0, x1, y1 = column_rect(lay)
    p0, p1 = (x0, x1) if along_x else (y0, y1)
    mouth, past = (p0, p1) if out > 0 else (p1, p0)
    head = u_end - out * FEED_HEAD * w
    run = (head - past) * out
    if run < FEED_MIN_RUN * w - 1e-9:
        return Feed("seep")
    v_in = ve - side * w
    floor = max(lay.from_z, lay.to_z) - FEED_FLOOR
    return Feed("stream", _uv_rect(along_x, mouth, head, v_in, ve), floor, w,
                water_line(lay) - floor, run, mouth, head, v_in)


def feed_region(rid: str, lay, hw: float, height: float) -> Optional[RegionSpec]:
    """The water region filling a stream feed's channel (``feed_of``) from ``FOOT`` under
    its floor to the water line, or None for a seep."""
    f = feed_of(lay, hw, height)
    if f.kind != "stream":
        return None
    x0, y0, x1, y1 = f.rect
    lo, top = f.floor - FOOT, water_line(lay)
    return RegionSpec(id=rid, kind="water", center_x=(x0 + x1) / 2, center_y=(y0 + y1) / 2,
                      center_z=(lo + top) / 2, extent_x=(x1 - x0) / 2, extent_y=(y1 - y0) / 2,
                      extent_z=(top - lo) / 2)


def seep_source(lay, height: float) -> Optional[Source]:
    """A seep's source (step 139): a lip across the pillar's span along the leg, jutting from
    the shaft's far wall (away from the leg) to ``r`` past the pillar's far face, its top
    ``SOURCE_SLOT`` under the shaft's ceiling (a corridor ``height`` over the upper floor),
    the water rounding off it onto that face (``SOURCE_ROUND`` of the pillar's depth, at most
    ``SOURCE_ROUND_MAX``). None where the shaft leaves too little room past the pillar."""
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    x0, y0, x1, y1 = shaft_rect(lay)
    vend = ve + side * (abs(y1 - y0) if along_x else abs(x1 - x0))
    cx0, cy0, cx1, cy1 = column_rect(lay)
    pu0, pu1 = (cx0, cx1) if along_x else (cy0, cy1)
    pv0, pv1 = (cy0, cy1) if along_x else (cx0, cx1)
    face = pv1 if side > 0 else pv0                  # the pillar's face away from the leg
    r = min(SOURCE_ROUND * abs(face - ve), SOURCE_ROUND_MAX,
            abs(vend - face) - SOURCE_LIP_MIN)
    if r < SOURCE_ROUND_MIN - 1e-9:
        return None
    z = max(lay.from_z, lay.to_z) + height - SOURCE_SLOT
    return Source(along_x, pu0, pu1, vend, face + side * r, z, r, -side, z - r)


def spring_source(lay, hw: float, height: float) -> Optional[Source]:
    """A stream's spring (step 139): a small lip out of the corridor's wall over the
    channel's head (``feed_of``), ``SPRING_JUT`` of the channel's width out and
    ``SPRING_SPAN`` of it along from the head, its top ``SOURCE_SLOT`` under the corridor's
    ceiling. Its water runs over it downstream (toward the mouth) and rounds over its
    downstream end (radius ``SPRING_ROUND`` of its run, step 323), so the fall's top curls
    the way the stream runs, and falls into the channel at the water line. The source's
    frame is turned a quarter (u across the leg, v along it; ``Source``), its back toward the
    head drawn (``back``). None for a seep, or where its underside would leave the channel's
    floor under a player's height (or the corridor's body height, if more) of headroom."""
    from .geometry import corridor_body_h
    f = feed_of(lay, hw, height)
    if f.kind != "stream":
        return None
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    out = 1.0 if f.u_head > f.u_mouth else -1.0
    jut, run = SPRING_JUT * f.width, SPRING_SPAN * f.width
    r = min(SPRING_ROUND * run, SOURCE_ROUND_MAX)
    z = max(lay.from_z, lay.to_z) + height - SOURCE_SLOT
    if z - r - f.floor < max(PLAYER_H, corridor_body_h(height)) - 1e-9:
        return None
    va, vb = sorted((ve - side * jut, ve))
    return Source(not along_x, va, vb, f.u_head, f.u_head - out * (run - r), z, r, -out,
                  water_line(lay), back=True)


def _source(mb, s: Source, wall_mat: int, water_mat: int, passable: int,
            round_: bool = True) -> None:
    """Source ``s`` into MeshBuilder ``mb``: the lip (its edge face from ``z - r`` up to the
    water, its underside, its two ends and, with ``back``, its back; no top, so no floor) and its water (non-collidable):
    a sheet over the lip's top from the wall to the edge, the quarter circle over the edge in
    ``SOURCE_SEGMENTS`` pieces, seen from either side, and the straight fall below it on to
    ``fall_to`` (none where the pillar takes over). Without ``round_`` only the sheet over the
    top: the column's pour arcs off the edge instead (a seep's, step 368)."""
    from .geometry import _uv_to_xy
    ax = s.along_x

    def xy(u, v):
        return _uv_to_xy(ax, u, v)

    def quad(pts, n, mat, flags=0, both=False):
        """The quad through ``pts`` ((u, v, z) corners in order round it), facing ``n`` (a
        (u, v, z) direction); with ``both``, seen from either side."""
        corners = [(*xy(u, v), z) for u, v, z in pts]
        nw = (*xy(n[0], n[1]), n[2])
        e1 = [corners[1][i] - corners[0][i] for i in range(3)]
        e2 = [corners[2][i] - corners[0][i] for i in range(3)]
        cr = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2],
              e1[0] * e2[1] - e1[1] * e2[0])
        if sum(cr[i] * nw[i] for i in range(3)) < 0:       # CCW seen from the normal's side
            corners = corners[::-1]
        mb.add_quad(*corners, normal=nw, material=mat, flags=flags)
        if both:
            mb.add_quad(*corners[::-1], normal=tuple(-k for k in nw), material=mat, flags=flags)

    u0, u1, t, c, w = s.u0, s.u1, s.toward, s.crest, s.wall
    zb = s.z - s.r
    # The lip: its edge, its underside, its two ends.
    quad([(u0, c, zb), (u1, c, zb), (u1, c, s.z), (u0, c, s.z)], (0, t, 0), wall_mat)
    quad([(u0, c, zb), (u1, c, zb), (u1, w, zb), (u0, w, zb)], (0, 0, -1), wall_mat)
    for u, nu in ((u0, -1.0), (u1, 1.0)):
        quad([(u, c, zb), (u, w, zb), (u, w, s.z), (u, c, s.z)], (nu, 0, 0), wall_mat)
    if s.back:
        quad([(u0, w, zb), (u1, w, zb), (u1, w, s.z), (u0, w, s.z)], (0, -t, 0), wall_mat)
    # The water: over the lip's top, round its edge, then down.
    quad([(u0, w, s.z), (u1, w, s.z), (u1, c, s.z), (u0, c, s.z)], (0, 0, 1), water_mat,
         passable)
    if not round_:
        return
    step = math.pi / 2 / SOURCE_SEGMENTS
    arc = [(c + t * s.r * math.sin(i * step), zb + s.r * math.cos(i * step))
           for i in range(SOURCE_SEGMENTS + 1)]
    for i, ((va, za), (vb, zc)) in enumerate(zip(arc, arc[1:])):
        mid = (i + 0.5) * step                       # outward from the round's centre
        quad([(u0, va, za), (u1, va, za), (u1, vb, zc), (u0, vb, zc)],
             (0, t * math.sin(mid), math.cos(mid)), water_mat, passable, both=True)
    v = arc[-1][0]
    if s.fall_to < zb - 1e-9:
        quad([(u0, v, s.fall_to), (u1, v, s.fall_to), (u1, v, zb), (u0, v, zb)], (0, t, 0),
             water_mat, passable, both=True)


def _cells(outer, inner):
    """``outer`` (x0, y0, x1, y1) cut by ``inner``'s lines into up to nine rectangles, in
    order; ``inner``'s own cell is the one equal to it (clipped to ``outer``)."""
    xs = sorted({outer[0], outer[2]} | {v for v in (inner[0], inner[2]) if outer[0] < v < outer[2]})
    ys = sorted({outer[1], outer[3]} | {v for v in (inner[1], inner[3]) if outer[1] < v < outer[3]})
    return [(xa, ya, xb, yb) for xa, xb in zip(xs, xs[1:]) for ya, yb in zip(ys, ys[1:])
            if xb - xa > 1e-6 and yb - ya > 1e-6]


def _inside(cell, rect) -> bool:
    return (cell[0] >= rect[0] - 1e-6 and cell[2] <= rect[2] + 1e-6
            and cell[1] >= rect[1] - 1e-6 and cell[3] <= rect[3] + 1e-6)


def build_shaft(mb, lay, hw: float, height: float, floor_mat: int, wall_mat: int,
                ceiling_mat: int, water_mat: Optional[int]) -> None:
    """Build stair layout ``lay`` as a water column into MeshBuilder ``mb``: the leg as a
    Switchback's (level approaches, its two squares, the dividing wall across it), the dry
    shaft in the stairwell (``shaft_rect``; floor at the lower floor, its pillar's cell apart
    so the swim gate finds floor in the pillar; ceiling a corridor height over the upper floor; walled
    round, open to each square from that square's floor up a corridor height) and, when
    ``water_mat`` is given, the waterfall: the pillar's rounded fall from the floor to its
    source, seen from either side, its foam skirt, its surface at the water line and the pool
    round its foot (all non-collidable; ``_waterfall``)."""
    from core.ter import FLAG_PASSABLE
    from .geometry import _uv_to_xy

    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    z0, z1 = lay.from_z, lay.to_z
    lo, hi = min(z0, z1), max(z0, z1)
    mats = (floor_mat, wall_mat, ceiling_mat)
    vfar = c - side * hw
    mid_u = "u1" if d > 0 else "u0"
    far_v = "v0" if vfar < ve else "v1"

    def level(z):
        return lambda u, v: z + height

    feed = feed_of(lay, hw, height) if water_mat is not None else Feed("seep")
    stream = feed.kind == "stream"
    up = z1 > z0

    # The leg, as a Switchback's; with a stream, its upper square and level run carry the
    # channel (``_feed_run``).
    if not (stream and not up):
        mb._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0), ("v0", "v1"), *mats)
        mb._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0), (far_v, mid_u), *mats)
    if not (stream and up):
        mb._stair_piece(along_x, a2, a3, c - hw, c + hw, z1, level(z1),
                        (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
        mb._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1), ("v0", "v1"), *mats)
    if stream:
        _feed_run(mb, lay, feed, hw, height, mats)

    # The shaft: floor (the pillar's cell apart), ceiling, walls.
    well = shaft_rect(lay)
    x0, y0, x1, y1 = well
    col = column_rect(lay)
    top = hi + height
    for (fx0, fy0, fx1, fy1) in _cells(well, col):
        mb.add_quad((fx0, fy0, lo), (fx1, fy0, lo), (fx1, fy1, lo), (fx0, fy1, lo),
                    normal=(0, 0, 1), material=floor_mat)
    mb.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top), normal=(0, 0, -1),
                material=ceiling_mat)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def wall(p, q, zlo, zhi):
        nx, ny = q[1] - p[1], p[0] - q[0]
        k = (nx * nx + ny * ny) ** 0.5
        nx, ny = nx / k, ny / k
        if (cx - (p[0] + q[0]) / 2) * nx + (cy - (p[1] + q[1]) / 2) * ny < 0:
            nx, ny = -nx, -ny
        mb._vwall(p, q, zlo, zhi, (nx, ny), wall_mat)

    vend = ve + side * (abs(y1 - y0) if along_x else abs(x1 - x0))
    corners = [_uv_to_xy(along_x, a1, ve), _uv_to_xy(along_x, a1, vend),
               _uv_to_xy(along_x, a3, vend), _uv_to_xy(along_x, a3, ve)]
    for p, q in zip(corners, corners[1:]):          # the three sides off the leg
        wall(p, q, lo, top)
    # The leg's side: each square opens on the shaft from its floor up a corridor height.
    # With a stream the upper square's side drops to the channel's floor over the pillar
    # (the stream's mouth) and holds the channel's water elsewhere along it.
    p0, p1 = sorted((col[0], col[2]) if along_x else (col[1], col[3]))
    to_leg = _uv_to_xy(along_x, 0.0, -side)
    for ua, ub, z in ((a1, a2, z0), (a2, a3, z1)):
        p, q = _uv_to_xy(along_x, ua, ve), _uv_to_xy(along_x, ub, ve)
        wall(p, q, z + height, top)
        if not (stream and z == hi):
            wall(p, q, lo, z)
            continue
        wet = sorted((feed.u_mouth, feed.u_head))
        cuts = sorted({ua, ub} | {u for u in (p0, p1, *wet) if min(ua, ub) < u < max(ua, ub)})
        for sa, sb in zip(cuts, cuts[1:]):
            m = (sa + sb) / 2
            p, q = _uv_to_xy(along_x, sa, ve), _uv_to_xy(along_x, sb, ve)
            mouth = p0 < m < p1
            wall(p, q, lo, feed.floor if mouth else z)
            if not mouth and wet[0] < m < wet[1]:
                mb._vwall(p, q, feed.floor, z, to_leg, wall_mat)
    if water_mat is None:
        return
    # A seep falls from its lip's round (step 139), or the ceiling where the shaft has no room
    # for one; a stream's pillar from the water line.
    seep = None if stream else seep_source(lay, height)
    fall = water_line(lay) if stream else (top if seep is None else seep.fall_to)
    # What feeds it pours into its round top (step 344): a stream over its lip at the leg's
    # edge, a seep's off its lip's crest past the pillar's far face, both from level.
    # Since step 368 a seep's pour leaves the lip's crest itself (``r`` out past the pillar's
    # face and up from the round's foot), level, and arcs into the column in the round's place.
    pour = None
    if stream:
        pour = (_uv_to_xy(along_x, 0.0, -side), False, 0.0)
    elif seep is not None:
        pour = (_uv_to_xy(along_x, 0.0, side), True, seep.r)
    # Step 420: the pillar and its pour are the liquid's falling form, where it has one.
    fall_mat = mb.ctx.fall_of.get(water_mat, water_mat)
    _, ztop = _waterfall(mb, lay, col, lo, fall, side, along_x, water_mat, FLAG_PASSABLE, pour,
                         fall_mat=fall_mat)
    if seep is not None:
        _source(mb, seep, wall_mat, water_mat, FLAG_PASSABLE, round_=ztop >= fall - 1e-9)
    spring = spring_source(lay, hw, height) if stream else None
    if spring is not None:
        _source(mb, spring, wall_mat, water_mat, FLAG_PASSABLE)
    if stream:
        x0, y0, x1, y1 = feed.rect
        w = water_line(lay)
        mb.add_quad((x0, y0, w), (x1, y0, w), (x1, y1, w), (x0, y1, w), normal=(0, 0, 1),
                    material=water_mat, flags=FLAG_PASSABLE)


def _feed_run(mb, lay, f: Feed, hw: float, height: float, mats) -> None:
    """The level run at a water column's top with its stream (``feed_of``): the walk strip
    from the dividing wall to the leg's upper end at the upper floor, and beside it, along the
    stairwell side, the channel down to its floor from its mouth at the pillar to its
    head, dry floor either side of it; the channel's banks (the walk's step down, the spring's
    head and the mouth's far end) walled from its floor to the walk. The upper square's side
    stays open to the shaft; past it the corridor's wall runs down to the channel's floor."""
    from .geometry import _uv_to_xy
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    up = lay.to_z > lay.from_z
    hz = max(lay.from_z, lay.to_z)
    u_end, outer = (ue, a3) if up else (us, a1)
    out = 1.0 if f.u_head > f.u_mouth else -1.0
    vfar = c - side * hw
    near_v = "v1" if ve > c else "v0"
    far_v = "v0" if near_v == "v1" else "v1"

    def level(u, v):
        return hz + height

    def at_a2(u0, u1):
        """The edge name at the dividing wall of a piece over u0..u1, or None."""
        if abs(u0 - a2) > 1e-6 and abs(u1 - a2) > 1e-6:
            return None
        return "u1" if abs(max(u0, u1) - a2) <= 1e-6 else "u0"

    mb._stair_piece(along_x, a2, outer, vfar, f.v_in, hz, level, (far_v, at_a2(a2, outer)), *mats)
    mb._stair_piece(along_x, outer, u_end, vfar, f.v_in, hz, level, (far_v,), *mats)
    wet = sorted((f.u_mouth, f.u_head))
    lo_u, hi_u = sorted((a2, u_end))
    cuts = sorted({lo_u, hi_u} | {u for u in (f.u_mouth, f.u_head, outer) if lo_u < u < hi_u})
    sq = sorted((a2, outer))
    for sa, sb in zip(cuts, cuts[1:]):
        m = (sa + sb) / 2
        edges = tuple(e for e in (None if sq[0] < m < sq[1] else near_v, at_a2(sa, sb)) if e)
        fz = f.floor if wet[0] < m < wet[1] else hz
        mb._stair_piece(along_x, sa, sb, f.v_in, ve, fz, level, edges, mats[0], mats[1], mats[2])
    # The banks: the walk's edge along the channel, the head, the mouth's far end.
    into = _uv_to_xy(along_x, 0.0, side)
    mb._vwall(_uv_to_xy(along_x, f.u_mouth, f.v_in), _uv_to_xy(along_x, f.u_head, f.v_in),
              f.floor, hz, into, mats[1])
    mb._vwall(_uv_to_xy(along_x, f.u_head, f.v_in), _uv_to_xy(along_x, f.u_head, ve),
              f.floor, hz, _uv_to_xy(along_x, -out, 0.0), mats[1])
    if abs(f.u_mouth - a2) > 1e-6:
        mb._vwall(_uv_to_xy(along_x, f.u_mouth, f.v_in), _uv_to_xy(along_x, f.u_mouth, ve),
                  f.floor, hz, _uv_to_xy(along_x, out, 0.0), mats[1])


class _Column:
    """The drawn shape of a waterfall's pillar (step 335, ``_waterfall``): a ring of
    ``COLUMN_SIDES`` points round the pillar's centre at each height, inside the pillar's box
    (``column_rect``, its leg side ``SHEET_GAP`` in), on the box's axes and every
    ``360 / COLUMN_SIDES`` degrees between. The ring is the ellipse in the box all the way up
    (step 344: no square top); down from the top its radius wanders (``COLUMN_BOW``) and
    ripples (``COLUMN_RIPPLE``), easing in over ``COLUMN_BLEND`` of the box's side, never past
    the box."""

    def __init__(self, box, top: float, seed: str):
        import random
        x0, y0, x1, y1 = box
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.ax, self.ay = (x1 - x0) / 2, (y1 - y0) / 2
        self.top = top
        self.blend = COLUMN_BLEND * 2 * min(self.ax, self.ay)
        rng = random.Random(seed)
        self.phase = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
        self.lam = [rng.uniform(*COLUMN_BOW_WAVE) for _ in range(2)]
        self.rng = rng
        self.angles = [2 * math.pi * k / COLUMN_SIDES for k in range(COLUMN_SIDES)]

    def bow(self, z: float, th: float) -> float:
        """The radius's slow wander at height ``z`` toward angle ``th``: within ``COLUMN_BOW``."""
        p, lam = self.phase, self.lam
        return COLUMN_BOW * (0.6 * math.sin(2 * math.pi * z / lam[0] + p[0])
                             + 0.4 * math.sin(2 * math.pi * z / lam[1] + p[1] + 2 * th + p[2]))

    def ring(self, z: float, ripple=None):
        """The ring's points (x, y) at height ``z``; ``ripple`` one jitter in [-1, 1] a point."""
        t = min(1.0, max(0.0, (self.top - z) / self.blend)) if self.blend > 0 else 1.0
        t = t * t * (3 - 2 * t)                      # eased: the plain ellipse at the top
        out = []
        for k, th in enumerate(self.angles):
            wob = self.bow(z, th) + (COLUMN_RIPPLE * ripple[k] if ripple else 0.0)
            f = 1.0 + t * ((1.0 + wob) / (1.0 + COLUMN_BOW + COLUMN_RIPPLE) - 1.0)
            out.append((self.cx + self.ax * math.cos(th) * f, self.cy + self.ay * math.sin(th) * f))
        return out


def _ray_out(cx, cy, dx, dy, rect) -> float:
    """How far a ray from (cx, cy) along unit (dx, dy) runs to leave ``rect`` (inside it)."""
    x0, y0, x1, y1 = rect
    best = math.inf
    if dx > 1e-12:
        best = min(best, (x1 - cx) / dx)
    elif dx < -1e-12:
        best = min(best, (x0 - cx) / dx)
    if dy > 1e-12:
        best = min(best, (y1 - cy) / dy)
    elif dy < -1e-12:
        best = min(best, (y0 - cy) / dy)
    return max(0.0, best)


def _sheet(mb, rows, mat, passable, uv, both=True, normals=None) -> None:
    """A tube of quads through ``rows`` (each a closed ring of (x, y, z), top row first), its
    UVs running round (``u``, by arc length) and down (``v``, stretched ``COLUMN_STREAK``, so
    the texture streams down the fall), facing out (and, with ``both``, in too). ``normals``
    gives each row's points' outward normals, else they are radial."""
    from core.ter import Polygon, Vertex
    n = len(rows[0])
    for sgn in ((1, -1) if both else (1,)):
        base = len(mb.vertices)
        for r, row in enumerate(rows):
            cx = sum(p[0] for p in row) / n
            cy = sum(p[1] for p in row) / n
            arc = 0.0
            for k in range(n + 1):
                x, y, z = row[k % n]
                if k:
                    px, py, _ = row[k - 1]
                    arc += math.hypot(x - px, y - py)
                if normals is not None:
                    nx, ny, nz = normals[r][k % n]
                else:
                    nx, ny, nz = x - cx, y - cy, 0.0
                ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                mb.vertices.append(Vertex(x=x, y=y, z=z, nx=sgn * nx / ln, ny=sgn * ny / ln,
                                          nz=sgn * nz / ln, u=arc * uv * sgn,
                                          v=-z * uv * COLUMN_STREAK))
        for r in range(len(rows) - 1):
            for k in range(n):
                hi_a, hi_b = base + r * (n + 1) + k, base + r * (n + 1) + k + 1
                lo_a, lo_b = hi_a + n + 1, hi_b + n + 1
                # CCW seen from outside: low k, low k+1, high k+1, high k (ring CCW from above).
                quad = (lo_a, lo_b, hi_b, hi_a) if sgn > 0 else (lo_b, lo_a, hi_a, hi_b)
                mb.polygons.append(Polygon(quad[0], quad[1], quad[2], mat, passable))
                mb.polygons.append(Polygon(quad[0], quad[2], quad[3], mat, passable))


def _disc(mb, pts, z, mat, passable, up=True, down=False) -> None:
    """A flat fan over the closed ring ``pts`` (CCW from above) at height ``z``."""
    from core.ter import Polygon, Vertex
    uv = mb._uv_scale.get(mat, 0.01)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for nz in ((1.0,) if up else ()) + ((-1.0,) if down else ()):
        base = len(mb.vertices)
        for x, y in [(cx, cy)] + list(pts):
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=nz, u=x * uv,
                                      v=(-y if nz > 0 else y) * uv))
        n = len(pts)
        for k in range(n):
            a, b = base + 1 + k, base + 1 + (k + 1) % n
            tri = (base, a, b) if nz > 0 else (base, b, a)
            mb.polygons.append(Polygon(*tri, mat, passable))


def _pour(mb, shape, ring, col, d, drop: float, mat, passable, uv, ext: float = 0.0):
    """The pour (step 344, S-344-Req-1; joined in step 354, S-354-Req-1): what feeds a column
    becoming its round top ``ring`` (``shape``'s top ring, at ``shape.top``), one sheet with the
    fall. Its lip is a line ``ext`` past the pillar's box edge (``col``) toward axis direction
    ``d``, ``drop`` over the top, as wide as the box. Every point of the WHOLE ring takes the
    lip's point beside it and the water runs from there to it, so the pour is a tube from the
    lip's line to the ring: its far edge is the column's far side (the fall starts from the
    pour, no cap under it), its near side arcs out furthest, and its sides close where the two
    meet. The water leaves the lip level and curls over to straight down in a quarter ellipse,
    in ``COLUMN_POUR_ROWS`` pieces, meeting the column upright: a stream's off its channel's
    edge, a seep's off its lip's crest (step 368, S-368-Req-1: the user's drawn arc)."""
    dx, dy = d
    lx, ly = -dy, dx
    cx, cy = shape.cx, shape.cy
    reach = _ray_out(cx, cy, dx, dy, col) + ext
    lips = []
    for x, y in ring:
        lat = (x - cx) * lx + (y - cy) * ly
        lips.append((cx + dx * reach + lx * lat, cy + dy * reach + ly * lat))
    z0 = shape.top + drop
    rows = []
    for j in range(COLUMN_POUR_ROWS + 1):
        s = j / COLUMN_POUR_ROWS
        a, b = math.sin(s * math.pi / 2), 1 - math.cos(s * math.pi / 2)
        rows.append([(px + (qx - px) * a, py + (qy - py) * a, z0 - drop * b)
                     for (px, py), (qx, qy) in zip(lips, ring)])
    # Outward normals across the closed rows (CCW from above) and down them; the lip's row is
    # a line, so where its neighbours meet there it takes the next row's.
    n = len(ring)
    norms = []
    for r, row in enumerate(rows):
        nrm = []
        for k in range(n):
            a_, b_ = row[(k - 1) % n], row[(k + 1) % n]
            p, q = rows[max(r - 1, 0)][k], rows[min(r + 1, len(rows) - 1)][k]
            ac = (b_[0] - a_[0], b_[1] - a_[1], b_[2] - a_[2])
            dn = (q[0] - p[0], q[1] - p[1], q[2] - p[2])
            nrm.append((dn[1] * ac[2] - dn[2] * ac[1], dn[2] * ac[0] - dn[0] * ac[2],
                        dn[0] * ac[1] - dn[1] * ac[0]))
        norms.append(nrm)
    for r in range(len(rows) - 2, -1, -1):
        norms[r] = [m if sum(c * c for c in m) > 1e-12 else norms[r + 1][k]
                    for k, m in enumerate(norms[r])]
    _sheet(mb, rows, mat, passable, uv, normals=norms)


def _waterfall(mb, lay, col, lo, top, side, along_x, water_mat, passable, pour=None,
               fall_mat=None):
    """The pillar's water (step 335, S-335-Req-1): falling water, not a box. A rounded column
    (``_Column``) from the shaft's floor to its top, seen from either side: the ellipse in the
    pillar's box, whose radius wanders and ripples down the fall, inside the box (the leg side
    ``SHEET_GAP`` off the leg's edge); the fall's texture streams down it. ``pour``, (axis
    direction, seep, ext) or None: what feeds it comes in at ``top`` over the box's edge that
    way and pours into the column's round top ``COLUMN_POUR`` of the box's side lower (a seep's
    ``COLUMN_POUR_SEEP``), one sheet with the fall from its lip to the column's far side
    (``_pour``; steps 344 and 354); a seep's lip is ``ext`` further out and up (its crest over
    the source's round, step 368). At its foot a foam skirt flares out over ``COLUMN_SKIRT_H`` onto
    the pool (``COLUMN_SKIRT`` wider, kept in the pool), and the pool rings it: an ellipse
    ``POOL_REACH`` past the column's, cut by the shaft's walls. No swim surface is drawn in the
    water (step 368: it read as a flat disc through the pour); the swim region stays the box
    (``shaft_region``). Returns the top ring and its height."""
    x0, y0, x1, y1 = col
    # The leg-side face stands SHEET_GAP into the shaft, off the leg wall's plane.
    if along_x:
        if side > 0:
            y0 += SHEET_GAP
        else:
            y1 -= SHEET_GAP
    elif side > 0:
        x0 += SHEET_GAP
    else:
        x1 -= SHEET_GAP
    box = (x0, y0, x1, y1)
    zp = lo + POOL_DEPTH
    drop = 0.0
    if pour is not None:
        share = COLUMN_POUR_SEEP if pour[1] else COLUMN_POUR
        drop = min(share * min(x1 - x0, y1 - y0), max(0.0, (top - zp - COLUMN_SKIRT_H) / 2))
    ztop = top - drop
    shape = _Column(box, ztop, f"{x0:.3f},{y0:.3f},{x1:.3f},{y1:.3f},{lo:.3f},{top:.3f}")
    zs = min(ztop, zp + COLUMN_SKIRT_H)
    # The rows: COLUMN_ROW apart from the top down, plus the skirt's top.
    span = ztop - lo
    count = max(1, math.ceil(span / COLUMN_ROW - 1e-9))
    zs_rows = {round(ztop - span * k / count, 6) for k in range(count + 1)}
    zs_rows |= {round(zs, 6)} if lo < zs < ztop else set()
    heights = sorted(zs_rows, reverse=True)
    rng = shape.rng
    rows = []
    for z in heights:
        jitter = None if z in (heights[0], heights[-1]) else [
            rng.uniform(-1, 1) for _ in range(COLUMN_SIDES)]
        rows.append([(x, y, z) for x, y in shape.ring(z, jitter)])
    fall_mat = water_mat if fall_mat is None else fall_mat
    uv = mb._uv_scale.get(fall_mat, 0.01)
    _sheet(mb, rows, fall_mat, passable, uv)
    top_ring = [(x, y) for x, y, _ in rows[0]]
    if pour is not None and drop > 1e-9:
        _pour(mb, shape, top_ring, col, pour[0], drop + pour[2], fall_mat, passable, uv,
              ext=pour[2])
    elif pour is not None:
        # No room to pour (a column under the skirt's height): its top is its round section.
        _disc(mb, top_ring, ztop, water_mat, passable, up=True, down=True)
    # The pool: round the foot, as far as before (inside the stairwell), its edge an ellipse.
    cx0, cy0, cx1, cy1 = col
    reach = POOL_REACH * min(cx1 - cx0, cy1 - cy0)
    wx0, wy0, wx1, wy1 = shaft_rect(lay)
    pool = (max(wx0, cx0 - reach), max(wy0, cy0 - reach), min(wx1, cx1 + reach),
            min(wy1, cy1 + reach))
    scx, scy = shape.cx, shape.cy
    oval = (shape.ax + reach, shape.ay + reach)

    def pool_r(ux, uy):
        """How far the pool's edge lies from the column's centre along unit (ux, uy)."""
        e = 1.0 / math.sqrt((ux / oval[0]) ** 2 + (uy / oval[1]) ** 2)
        return min(e, _ray_out(scx, scy, ux, uy, pool))

    # The skirt never reaches the leg's edge (the pool's own edge there is the pillar's).
    keep = list(pool)
    if along_x:
        keep[1 if side > 0 else 3] = y0 if side > 0 else y1
    else:
        keep[0 if side > 0 else 2] = x0 if side > 0 else x1
    # The skirt: from the column's ring at zs out to its foot on the pool, a bell in
    # COLUMN_SKIRT_ROWS pieces.
    head = next(r for r, z in zip(rows, heights) if abs(z - round(zs, 6)) < 1e-6) \
        if zs < ztop else rows[0]
    foot = []
    for x, y, _ in head:
        dx, dy = x - scx, y - scy
        r0 = math.hypot(dx, dy) or 1e-9
        ux, uy = dx / r0, dy / r0
        reach_r = min(pool_r(ux, uy), _ray_out(scx, scy, ux, uy, keep)) - COLUMN_SKIRT_GAP
        r1 = max(r0, min(r0 * COLUMN_SKIRT * (1 + 0.15 * rng.uniform(-1, 1)), reach_r))
        foot.append((r0, r1, ux, uy))
    sk_rows, sk_norms = [], []
    pieces = COLUMN_SKIRT_ROWS
    for j in range(pieces + 1):
        s = j / pieces
        z = zs - (zs - zp) * s
        row, nrm = [], []
        for r0, r1, ux, uy in foot:
            r = r0 + (r1 - r0) * s * s               # flaring faster near the pool
            dr = 2 * (r1 - r0) * s or (r1 - r0) * 0.5 / pieces
            row.append((scx + ux * r, scy + uy * r, z))
            nrm.append((ux * (zs - zp), uy * (zs - zp), dr))
        sk_rows.append(row)
        sk_norms.append(nrm)
    # The foot and the ring round it are the pool's water, at its picture's size, not the
    # fall's (step 503).
    pool_uv = mb._uv_scale.get(water_mat, 0.01)
    if zs > zp + 1e-9:
        _sheet(mb, sk_rows, water_mat, passable, pool_uv, normals=sk_norms)
    # The pool's ring: from the skirt's foot out to the pool's round edge.
    inner = [(x, y) for x, y, _ in sk_rows[-1]]
    _pool_ring(mb, inner, (scx, scy), pool, oval, zp, water_mat, passable, pool_uv)
    return top_ring, ztop


def _pool_ring(mb, inner, centre, pool, oval, z, mat, passable, uv) -> None:
    """The flat ring at height ``z`` between the closed ring ``inner`` (CCW from above, round
    ``centre``) and the pool's edge round it: the ellipse of half-axes ``oval`` on ``centre``,
    cut by the rectangle ``pool`` (the shaft's walls and the leg's edge), facing up. Each of
    the ring's wedges takes ``POOL_ROUND`` pieces of the edge, and a corner of ``pool`` inside
    the ellipse (where two walls meet) is a point of its own. ``uv`` is the pool's texture
    repeats per unit, the same the column's foot is laid with."""
    from core.ter import Polygon, Vertex
    cx, cy = centre
    n = len(inner)
    corners = [(pool[0], pool[1]), (pool[2], pool[1]), (pool[2], pool[3]), (pool[0], pool[3])]
    corners = [c for c in corners
               if ((c[0] - cx) / oval[0]) ** 2 + ((c[1] - cy) / oval[1]) ** 2 <= 1.0 + 1e-9]

    def ang(p):
        return math.atan2(p[1] - cy, p[0] - cx)

    def edge(th):
        ux, uy = math.cos(th), math.sin(th)
        e = 1.0 / math.sqrt((ux / oval[0]) ** 2 + (uy / oval[1]) ** 2)
        d = min(e, _ray_out(cx, cy, ux, uy, pool))
        return (cx + ux * d, cy + uy * d)

    def tri(a, b, c):
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if area < 1e-6:
            return
        base = len(mb.vertices)
        for x, y in (a, b, c):
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
        mb.polygons.append(Polygon(base, base + 1, base + 2, mat, passable))

    for k in range(n):
        a, b = inner[k], inner[(k + 1) % n]
        lo_a, wedge = ang(a), (ang(b) - ang(a)) % (2 * math.pi)
        offs = {wedge * i / POOL_ROUND for i in range(POOL_ROUND + 1)}
        offs |= {(ang(c) - lo_a) % (2 * math.pi) for c in corners
                 if 1e-9 < (ang(c) - lo_a) % (2 * math.pi) < wedge - 1e-9}
        chain = [c for o in sorted(offs) for c in [edge(lo_a + o)]]
        # Fan the outer chain from a, then close with b.
        for p, q in zip(chain, chain[1:]):
            tri(a, p, q)
        tri(a, chain[-1], b)
