"""Decor placement in rooms (roadmap step 11, Reqs 5, 6, 8, 13.4; design "Placement").

``place(context, ...)`` decorates one :class:`~generators.room_context.RoomContext` and reads
nothing else from the room stage (Req 13.1, P13): no ZoneSpec, mesh or zone. Its inputs are
the context, the decor rules (``generators/decor/rules.py``) and the catalogue
(``generators/decor/catalogue.py``); its output is a :class:`Decorated`: the Props, with every
line that couldn't be met recorded as a :class:`Drop` and a reason. Placement never fails.

**Order** (design "Placement"), each room on its own random stream salted with ``decor``, the
seed and the room's id, so geometry never depends on Props (Req 6.4): **Dressing** at each POI
(Req 8), then the recipe's **Groups**, then single **Props**, then **debris** (the lines Clutter
moves). A room drawn ``bare`` (rules ``bare``) takes only its Dressing.

**Models.** A line asks for a kind, or alternatives best first, at a Mount; the placer takes a
``use = "yes"`` static model of the first kind that has one, from the room's Sets best first
(race, theme, zone type, then neutral: ``SetRules.sets_for``). The first culture a room takes
binds it: after that, only Sets that may share a room with every Set already in it
(``SetRules.may_share``) are eligible (Req 5). One model is chosen per line (a row of benches
matches), and per Group member.

**Spots** come from the context's grid and wall faces:

- **floor** Props stand on reached floor, inside the room, off the Spine, every Throat and door
  clear zone, and off Features, except a recipe's ``on_dais`` line and a POI's Dressing when the
  POI stands on a dais (Req 6.1); its whole plan keeps ``FEATURE_GAP`` off every other Feature,
  read exactly, not by cell middles (S-349-Req-2). A footprint is the model's plan (``measured``
  w along its own X, d along Y), turned by its yaw. Its floor may rise at most ``FLAT`` across it; it stands at
  the lowest floor under its body. It must fit under the ceiling. In a room, what the Prop
  covers and stands over is its **mesh outline** (catalogue ``outline``, task 23): the plan hull
  of its collidable triangles, the plan the gate reads it by, so a round model neither sinks
  into floor beyond its rectangle's corner nor counts the floor between its body and a wall as
  its own (the gate cuts that off). The rectangle still keeps Props apart; Sites keep it too;
- **along the wall** (``along_wall``, ``corners``, ``by_door``, ``rows``): backed to a wall face,
  its back half a plan-depth off it, turned so its front faces the room; elsewhere a
  ``BACKED_KINDS`` model (chest, crate, shelf...) whose back is within ``BACK_REACH`` of a wall
  turns its back to it (step 349);
- **wall** Props hang on a wall face at the height stock uses for the model (observed ``over``,
  its p50), the side of the model stock puts to a wall turned to it (catalogue ``wall_side``,
  measured on stock's placements) and its back flush with the face (its own reach to that side
  off it), never within ``FRAME`` of a door's clear zone and never on a lintel (a wall face
  whose foot is above the floor in front of it). Wall faces are the context's samples of the
  BUILT wall mesh, with each sample's own bottom and top; the build then sets each wall Prop on
  the wall mesh at its own height (``generators/builder.py``), so a torch on a rough wall sits
  where that wall stands (design Risks). Wall
  lights keep ``LIGHT_SPACING`` (finding 1: 38 u dungeon, 26 u city; a room keeps
  ``ROOM_LIGHT_GAP`` of it), and a room's wall lights hang at one height: the first one's
  stock height, over one floor level (``LIGHT_LEVEL``; task 22);
- **lights as a set** (task 22): a light line ``on_wall`` or at ``corners`` places its lights
  as one symmetric set in the room's own axes (``Room.frame``), whole or not at all: pairs
  straight across the room or evenly along one wall; two opposite corners or all four. A set
  with no room drops to a smaller symmetric one, never to a lopsided one (``light_set``);
- **once a room** (task 22): a kind the rules' ``once`` names stands at most once in a room;
  a line asking for it again takes its next kind;
- **ceiling** Props hang where the ceiling is at least the model's length plus ``HEAD_HEIGHT``
  over the floor, so they never block (Req 6.2), flush with the ceiling over their spot. A model
  drawn standing that stock turns upside down to hang (catalogue ``hang``: POECRYST503's crystals
  on their base, PERSTAL3) hangs turned over (``roll`` half a turn), its base to the ceiling and
  its points down; one drawn hanging (SLCSTALAG400) hangs as drawn, its top to the ceiling (step
  348). Its plan keeps ``HANG_WALL_GAP`` off every wall (S-357-Req-1), and it is at most
  ``HANG_SHARE`` of the room's height there long: a stalactite takes a smaller scale where it
  must, never under stock's smallest (S-366-Req-1);
- **nothing stands floor to ceiling** (S-366-Req-1, retiring steps 348, 357 and 359's columns): a
  column (catalogue ``column``: a floor model stock stands floor to ceiling) with a blunt top
  (``column.points``: WARRENSTALAG200's pinched dripstone, KDSTALAG200) stands in no room with a
  ceiling, and no room draws one; one whose top runs to a point (SLCSTALAG404's spindle) stands
  free as a stalagmite does. A stalagmite (kind ``stalactite`` on the floor) stands sunk as stock
  sinks it. Every floor Prop (a stalagmite, a rock, the rest: S-382-Req-1) shows at most
  ``HANG_SHARE`` of the room's height over it, at a smaller scale where it must, never under
  stock's smallest; a Dressing model too tall even so gives way to a lower one of its kind
  (``_Chooser.lower``: a boss's smaller stalagmite, S-382-Req-2);
- **rocks and rubble** (``ROCK_KINDS``) in a room number at most ``STOCK_ROCKS`` for its floor
  area at Sparse and Normal decor (S-366-Req-2): a line drawing more places only what is left;
- **Groups** are placed whole or dropped whole (Req 6.3): the anchor at its arrangement, its
  members round it, in a row with it, beside it or stacked on it (raised).

**Yaw** is step 10's decision 10: radians counter-clockwise from +X, and a model's front faces
+X at yaw 0, unless the catalogue's ``front`` says it is drawn facing another side (step 349:
SLTHRONE101 faces -Y); a spot says the way the Prop should face and its yaw is that less the
model's front (``Size.front``). An along-wall floor Prop faces its wall's into-room normal, so
its back is to the wall. A seat ``behind`` a POI (a boss's throne) faces the way in, and so
does a ``BACKED_KINDS`` model in a POI's Dressing. In a throne room the throne is what the room
is about (S-426 task 6): it is sized to its sitter and stands on the room's plinth, or behind the
boss on its dais's top or at its aisle's head (``_Placer._enthrone``). A wall Prop turns its measured side to the wall instead: stock differs by model
(TORCHPOINT has the wall at its -X, WALLTORCH200 at +X, GKTORCH701 at +Y), and a model stock
never hangs keeps -X.

**Floor and raised** Props stand on their bottom (``measured.below`` under the origin, which
some models draw far from: GENMETCRATE700's mesh lies wholly under its origin), ``LIFT`` over
the lowest floor under their footprint or the top of what they stack on. A floor Prop stock
sinks into the floor (catalogue ``observed.foot``, at least ``FOOT_MIN``: a stalagmite's foot)
stands sunk as deep in a room (``_foot_sink``, S-359-Req-1; not at a Site, nor a model you walk
into), its visible part what's fitted under the ceiling and read in the gate's band.

**The room check** (Req 13.4): decor checks its own result against the context, by the gate's
rules (``analyzer/footprints.py``, mirrored here, not imported): a Prop blocks where it is
collidable between ``STEP_UP`` and ``HEAD_HEIGHT`` over the floor, grown by the player's
half-width; reached floor must stay joined to the doors (nothing cut off), each door must stay
reached, and each POI keeps reached floor within ``POI_REACH``. Every placement is checked
before it's kept (``check`` runs the same test on a finished result).

**Corridors** (design "Placement") get wall lights by spacing: a context with
``source = "corridor"`` takes a light every ``LIGHT_SPACING`` along its walls, of a model that
hangs at its stock height under the corridor's wall tops (S-377: a torch stock hangs at 16.8 u
never lit a 14.8 u entry tunnel). Then its zone type's corridor recipe (rules
``corridors``, S-377), drawn once for each ``CORRIDOR_AREA`` of its floor: stock's corridors
hold most of a dungeon's Props (step 355's survey). Its floor Props stand in a strip
``CORRIDOR_SIDE`` deep along each side; the middle (``_corridor_lane``) is kept clear as a room's
Spine is.

**Spill** (district races Req 9, task 8): a host room a breach enters (``Spill``: the intruder
District's rules, race and theme) draws ``SPILL_SHARE`` of its recipe lines from the intruder:
every third of its non-light lines (groups, Props, debris in placing order), from an offset
drawn on its own salted stream (``spill_offset``), so the room's stream makes the draws it
always made for the rest. A spilled line takes its models from the intruder's Sets (goblin
models at their own size: the intruder's race picks them) and its count from the intruder's
weights, at the host room's Scales; the room's condition and its once-a-room kinds hold across
both. The host keeps its walls, Scales, lights, POI Dressing and bare draw.

**Defining set** (S-381-Req-1): a typed room's own recipe's first line, when it is a Group the
room always takes (a forge's forge and anvil, a barracks' bunks, a laboratory's desk), says what
the room is. It is placed right after the Dressing, before any filler, and in a room the bare
draw leaves with its Dressing only (``defining_set``): at least one, its count read without the
room kind's Weights (step 355's chamber table trim aims at plain chambers' tables, not a
barracks' bunks), its anchor tried only where its whole plan lies on free floor
(``_set_spots``), smaller anchors after the drawn one, and a member with a count range standing
with as few as its low count. Never spilled. A ``far_end`` set none of whose models stands at its
far end tries the rest of the free floor (``REST_TRIES`` more spots, S-384-Req-3), and the
rules' expected counts hold it as placement draws it (``DecorRules.expected``, S-384-Req-2).

**One-of sets** (S-384-Req-2): a Group whose anchor's kinds a room holds once (``once``: a forge
set's forge) is drawn at most once a room (``DecorRules.one_of``). A seat or light the room
tools move (``move_spots``, ``group_moves``) keeps ``SEAT_LIGHT_GAP`` off the lights or seats
that stay standing (S-384-Req-1), as placing it does.
"""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass, field, replace
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from generators.decor.catalogue import UNKNOWN, WALL_SIDES, Catalogue, Model
from generators.decor.looks import model_looks as _model_looks, room_facts as _room_facts, room_looks as _room_looks
from generators.decor.rules import (BARE, DEFAULT_CONTROL, MOUNTS_FILLING, NEUTRAL, DecorRules, Group, Line,
                                    draw_count)
from generators.room_context import STEP_UP, WALL_STEP, RoomContext, WallFace

#: The share of a breached host room's non-light recipe lines drawn from the intruder (task 8).
SPILL_SHARE = 3                     # one line in every 3


@dataclass(frozen=True)
class Spill:
    """What a host room a breach enters takes from its intruder (district races Req 9): the
    intruder District's decor rules, its race and its theme (its Purpose's)."""
    rules: DecorRules
    race: str
    theme: str


def spill_offset(ctx: RoomContext, decor_seed: Optional[int] = None) -> int:
    """Which of every ``SPILL_SHARE`` lines a host room spills: drawn on its own stream, salted
    ``spill``, so the room's decor stream is untouched by it."""
    seed = ctx.seed if decor_seed is None else decor_seed
    return random.Random(f"spill/{int(seed)}/{ctx.id}").randrange(SPILL_SHARE)


#: The gate's figures (archive decision 9 of step 10, ``analyzer/footprints.py``), mirrored.
PLAYER_HALF_WIDTH = 1.5
HEAD_HEIGHT = 8.0
POI_REACH = PLAYER_HALF_WIDTH + 2.0
#: The gate's clear width: a body this wide still goes from each door to the room's Core
#: (``throat_narrow``), read on a 1 u grid, so its middle keeps this far from anything.
CLEAR_WIDTH = 8.0
WIDE_RADIUS = CLEAR_WIDTH / 2 - 1.0 / math.sqrt(2.0)
#: The gate's core sample is the nearest within this of the room's floor (``FLOOR_LEVEL_TOL``):
#: never a dais top over the middle while floor at the room's level is free.
FLOOR_LEVEL_TOL = 4.0
#: The gate's band starts AT a step over the floor (a triangle touching it counts), and a
#: model's measured height is rounded: a floor Prop this near a step tall is in the way.
BAND_SLACK = 0.1
#: The gate's walled-off pocket (``analyzer.traverse.WALLED_OFF``): free floor this big (u^2)
#: cut off and not inside one model's plan fails ``footprint_cut``.
WALLED_OFF = 64.0
#: How far a corridor's end runs into its room past the wall (u): ``LayoutGenerator._wall_point``'s
#: inset, mirrored. Its side walls stand in the room that far at each door's edges (``_door_stubs``).
DOOR_STUB = 2.0
#: Layers of a blocked mask (``Room.footprint``).
LAYERS = 6
#: ``Room._joined`` (task 15): how far round the newly blocked cells (cells) the floor beside
#: them must join up for the joined floor to be the old less them, and how many blocked masks
#: it keeps the answer for, per graph.
JOIN_NEAR = 8
MEMO_STATES = 8
#: ``Room._walls_near``: rooms with this many wall faces or fewer test them all; the slack (u,
#: and on a normal's dot) past which no rounding tells a face in from out.
WALLS_NEAR_MIN = 64
NEAR_SLACK = 1e-6
#: The gate's sample step (``analyzer.footprints.GATE_STEP``): its samples lie on odd world
#: coordinates (``floor_samples`` anchors its grid at a multiple of the step).
GATE_STEP = 2.0
#: A wall is kept clear this far each side of a door's clear zone (u): the opening's frame.
FRAME = 3.0
#: Wall lights' spacing (finding 1: a wall light's nearest wall light, p50 over zones).
LIGHT_SPACING: Dict[str, float] = {"city": 26.0}
DEFAULT_LIGHT_SPACING = 38.0
#: In a room, wall lights stand at least this share of the spacing apart.
ROOM_LIGHT_GAP = 0.8
#: The most a floor Prop's ground may rise across its footprint (u).
FLAT = 2.0
#: A floor or raised Prop's bottom stands this far over what it stands on (u).
LIFT = 0.05
#: Spots tried per item before it drops; anchor spots tried per Group.
TRIES = 24
GROUP_TRIES = 8
#: A defining set at its far end that finds none of its first ``TRIES`` spots tries this many more
#: of the free floor, farthest from the way in first (S-384-Req-3).
REST_TRIES = 48
#: Smaller models tried when an item's model finds no spot, before it drops.
FALLBACKS = 2
#: Gap between a Prop's back and its wall (u), and between neighbours in a row or Group.
WALL_GAP = 0.5
#: Gap between a floor Prop's plan and a Feature it doesn't stand on (u, S-349-Req-2).
FEATURE_GAP = 0.5
#: Kinds that stand back to a wall, front to the room (S-349-Req-1): off a wall spot, one whose
#: back is within ``BACK_REACH`` (u) of a wall turns its back to it (``_Placer._backed``).
BACKED_KINDS = frozenset({"chest", "crate", "box", "shelf", "bookcase", "rack", "dresser"})
BACK_REACH = 3.0
#: Seats (S-365-Req-1): a seat's plan keeps ``SEAT_LIGHT_GAP`` (u) off the plan of every light
#: that stands on the floor, hangs on a wall or hangs from the ceiling, and such a light's off
#: every seat's (fortress seed 2: room_0's guard stool stood under the guard's torch, the
#: torch hung on the wall nearest the guard, right over the stool). A light on a table
#: (``raised``: a candle) is the table's.
SEAT_KINDS = frozenset({"stool", "chair", "bench", "throne", "couch"})
SEAT_LIGHT_GAP = 1.5
LIT_MOUNTS = ("floor", "wall", "ceiling")
#: A seat ``behind`` a POI (a boss's throne) stands no further round from straight behind the
#: POI than this (°) while any such spot, of it or a smaller seat, is free (S-365-Req-2: with the
#: boss at the back wall, the throne stood between the boss and the door).
BEHIND_SPREAD = 100.0
#: A throne room's throne is what the room is about (S-426 task 6). It stands this much (u) taller
#: than its sitter (the race's body height H): a sarnak's or an ogre's 15 u, a goblin's 12 and a
#: giant's 28, as the classic zones' rulers' thrones stand 11 to 16 u and their giants' 22 to 31.
THRONE_OVER_SITTER = 6.0
#: How far (u) behind its room's POI a throne is looked for, and in steps of what.
THRONE_REACH = 60.0
THRONE_STEP = 1.0
#: The Categories whose line mixes its kind's models in a warren (``_Chooser.another``): stores
#: and what lies about. Seats, beds and lights of one line match.
MIXED = ("container", "debris")
#: What leads the eye to a throne (S-426 task 7), its court: two fires on stands, one each side of
#: it, two banners on the wall behind it, and a runner from the door's end to its foot. A fire is
#: the first of these kinds a pack has, this share of the throne's top over the floor tall.
COURT_FIRE_KINDS = ("brazier", "candelabra", "torch")
COURT_FIRE_SHARE = 0.6
#: A fire stands this far (u) to the side of the throne or further, in steps of ``COURT_STEP`` up
#: to ``COURT_FIRE_REACH``, level with the throne or as near that as ``COURT_FIRE_ALONG`` allows
#: (u toward the door). The two stand on floor no further apart in height than ``COURT_LEVEL``.
COURT_FIRE_GAP = 2.0
COURT_STEP = 2.0
COURT_FIRE_REACH = 40.0
COURT_FIRE_ALONG = (0.0, 3.0, -3.0, 6.0, -6.0, 10.0, -10.0, 14.0, 18.0)
COURT_LEVEL = 0.5
#: A banner is this share of its wall's height tall (never under its pack's size, never over
#: ``COURT_BANNER_MOST`` u) and its foot this share up the wall; where a side of it won't fit
#: there, the smaller sizes of ``COURT_BANNER_SIZES`` are tried. It hangs ``COURT_BANNER_OUT`` u
#: or more further to the side than its fire, looked for outward and then inward.
COURT_BANNER_SHARE = 0.4
COURT_BANNER_FOOT = 0.4
COURT_BANNER_MOST = 36.0
COURT_BANNER_SIZES = (1.0, 0.75, 0.55, 0.4)
COURT_BANNER_OUT = 4.0
COURT_BANNER_SPREAD = (0.0, 2.0, 4.0, 6.0, 9.0, 12.0, 16.0, -2.0, -4.0, -6.0, -8.0, 20.0, 26.0, 32.0,
                       -10.0, -13.0, -16.0, -20.0)
#: The two banners' walls stand no further apart than this (u) seen from the door: a wall of raw
#: rock steps in and out.
COURT_BANNER_DEPTHS = 24.0
#: A runner is a rug whose model's name holds ``RUNNER``: laid end to end, never as a room's rug.
#: In a room of raw rock one whose name holds ``HIDE`` is taken first. It is this many times as
#: wide as the throne, narrower where that won't lie (``COURT_RUNNER_WIDTHS``, shares of it), and
#: flat: the floor under one length of it rises no more than ``COURT_RUNNER_FLAT`` u.
RUNNER = "runner"
HIDE = "hide"
RAW_ROCK_STYLES = ("rough", "hewn")
COURT_RUNNER_SHARE = 1.4
COURT_RUNNER_WIDTHS = (1.0, 0.75, 0.55)
COURT_RUNNER_FLAT = 0.2
#: A recipe's floor light line in a room whose boss's flanking lights stand drops, for this
#: reason (S-365-Req-3: the flanks are the room's floor lights).
FLANKED = "flanked"
#: The floor spots that stand a Prop back to a wall already.
WALL_AT = ("along_wall", "corners", "by_door", "rows")
GAP = 1.0
#: The gap the gate surely leaves open between two blocking Props' plans: any gap from 5.83 u
#: (``analyzer.footprints``: 2 x the half-width plus a raster step's diagonal). A nearer gap
#: can be shut or open on the gate's raster, so the floor behind it (by a wall) can be a pocket
#: the gate cuts off that decor's grid reads as blocked (task 21: two rocks 2.5 u apart by a
#: wall, 64 u^2): ``Room.spaced``. The gap after a blocking Prop in a row.
BLOCKING_GAP = 6.0
ROW_GAP_BLOCKING = BLOCKING_GAP
#: Cells (2 u each) round a lane of floor the strict reading doesn't join that a blocking Prop
#: keeps off: 6 u, about the gate's clear width less a cell.
LANE_NEAR = 3
#: A wall Prop's back stands this far off its wall (u).
WALL_FLUSH = 0.05
#: The gate's walkable slope (``AgentModel.walkable_slope_deg``, 40°) as a grade.
WALK_GRADE = math.tan(math.radians(40.0))
#: How near (u) a wall sample turned from a wall Prop's own face must be to its plan's corner
#: to stop it there: about the samples' spacing.
WALL_TURN_NEAR = 3.0
#: How deep (u, along a wall Prop's own normal) its plan may reach behind a wall bent less than
#: 60° from its face before ``into_a_wall`` stops it: the build sets the Prop on the wall mesh
#: and drops it when that moves it more than ``builder.WALL_MOVE`` (1 u), so this is that less
#: ``WALL_FLUSH`` (S-399: a 5.84 u torch 1.5 u from a 37° bend, 1.05 u into the wall beyond it).
BEND_DEPTH = 1.0 - WALL_FLUSH
#: How far apart ``into_a_wall`` reads a wall Prop's edges (u): under WALL_TURN_NEAR, so no
#: stretch of an edge passes a turned wall's face unread.
EDGE_STEP = 1.0
#: A wall model whose own reach to its wall side is more than this past stock's standoff (model
#: units) has a part stock sinks into the wall (DNTORCH101: reach 5.14, stock's origin 2.89 off);
#: hung flush it stands that much further out than stock ever shows it, so a wall line takes
#: such a model only when its kind has nothing stock hangs flush (task 14).
WALL_EMBED = 1.5
#: A ceiling model stock turns upside down in at least this share of its hanging placements
#: (catalogue ``hang``) hangs turned over: its ``roll`` is half a turn (step 348).
FLIP_SHARE = 0.5
#: A floor model whose upright stock placements reach the ceiling in at least this share
#: (catalogue ``column``) is a column (step 348). Nothing stands floor to ceiling (S-366-Req-1:
#: the user, 2026-12-08, "we had stalactites go from floor to ceiling, they just don't look
#: right"): a column whose top is blunt (its ``column.points`` top under ``POINT_MIN``: KDSTALAG200,
#: CDSTALAG101, WARRENSTALAG200's pinched dripstone) is drawn to meet a ceiling and stands in no
#: room that has one; one whose top runs to a point (SLCSTALAG404, CDSTALAG102) stands free as a
#: stalagmite does.
COLUMN_SHARE = 0.5
POINT_MIN = 1.0
#: A ceiling Prop keeps its whole plan this far (u) off every wall face (S-357-Req-1: cave seed
#: 17's grotto stood SLCSTALAG404 0.3 u into the back wall, a dark spindle flat on it).
HANG_WALL_GAP = 1.0
#: Every floor Prop and every ceiling Prop shows at most this share of its room's height at its
#: spot (S-366-Req-1: the user, "a height that never exceeds 75% of a room's ... like normal
#: stalactites starting on the roof"; floor Props past stalagmites since S-382-Req-1). A floor
#: model or a stalactite too long for it takes a smaller scale, never under stock's own smallest
#: (its ``observed.scale`` p10); any other ceiling model hangs only where it fits as it is.
HANG_SHARE = 0.75
STALACTITE = "stalactite"
#: Rocks and rubble (catalogue kinds) a room holds at most at Sparse and Normal decor, by
#: its reached floor (u^2): stock's count for a room of that floor area, the p90 of the rooms of
#: finding 1's 15 dungeons by area (decor_survey's room split; S-366-Req-2: the user, "too many
#: for the size of the room unless this is dense decor"). Pooled, stock holds 0.14 of them per
#: 1000 u^2 of room floor (caves 0.17); 70% of its rooms hold none. A room's Dressing counts but
#: is placed whole; corridors and Sites take their own recipes.
ROCK_KINDS = frozenset({"rock", "mound", "debris", "brick"})
STOCK_ROCKS: Tuple[Tuple[float, int], ...] = ((4000.0, 2), (8000.0, 3), (16000.0, 4), (32000.0, 8),
                                              (math.inf, 15))
ROCK_CAP = "stock's count"
#: A floor Prop stock sinks at least this deep (u, its ``observed.foot`` p50 at its scale) stands
#: sunk as deep (S-359-Req-1); shallower is the floor's own unevenness under stock's origin (a
#: crate's or a rug's tenths), and it stands on its bottom. Never deeper than ``FOOT_SHARE`` of
#: its height, so most of it shows whatever the measure.
FOOT_MIN = 1.0
FOOT_SHARE = 0.5
#: Defaults for a model the survey never saw placed: height of a wall Prop over the floor.
WALL_HEIGHT = {"light": 5.5, "hanging": 8.0}
DEFAULT_WALL_HEIGHT = 6.0
#: A room's wall lights hang at one height (task 22): the first one's stock height over the
#: floor, over one floor level. A wall whose floor lies within this of a level the room's
#: lights already use takes that level (a low dais, an uneven cave floor); further off it is
#: another floor of the room, with its own level.
LIGHT_LEVEL = 4.0
#: A light set's spot (task 22) takes a wall face this near it along its wall (u), on a wall
#: facing straight along one of the room's axes (its normal within about 25°: not a chamfer).
SET_TOL = 3.0
SIDE_ALIGN = 0.9
#: A wall face follows the room's frame when its normal is within this of one of its axes (°).
#: The frame keeps the mean of the walls' normals (modulo a quarter turn) unless a wall's own
#: direction has more than twice as many faces following it: an octagon's main walls and
#: chamfers pull the mean half-way between them, where neither follows it (S-145: a temple
#: hall's torches stood as a set mirrored about neither).
FRAME_ALIGN = 8.0
#: A corner light's partner stands this near the mirror image of it (u).
CORNER_TOL = 8.0
#: A light set's shifts along its walls, tried after the centred set (u).
SET_SHIFTS = (0.0, 4.0, -4.0, 8.0, -8.0, 12.0, -12.0, 16.0, -16.0)
#: Most corners a corner set fills; spots tried for its first light.
CORNERS = 4
CORNER_TRIES = 12
#: Light lines placed as a set (task 22), by arrangement.
SET_AT = ("on_wall", "corners")
#: A POI's dressing whose ring spots all fall on the walkway takes free floor off it up to this
#: past the rings' farthest reach (u).
DRESS_FAR = 12.0
#: Steps, in the order a room takes them.
STEPS: Tuple[str, ...] = ("dressing", "group", "prop", "debris")
CORRIDOR = "corridor"
#: A corridor's recipe is written per this much of its floor (u^2), and drawn once for each
#: (the remainder by chance), S-377.
CORRIDOR_AREA = 1000.0
#: A corridor's floor Props stand within this (u) of its floor's edge; the rest of it, its
#: middle, is kept clear (S-377: an 18 u corridor keeps a 10 u lane, over the gate's 8 u).
CORRIDOR_SIDE = 4.0


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Prop:
    """One placed model. ``x, y, z`` is its origin (world units), ``yaw`` radians CCW from +X
    (front faces +X at 0). ``w, d, h, below`` are its measured plan and height, scaled.
    ``blocks``: it stands in the player's way (collidable between step and head height)."""
    key: str
    kind: str
    category: str
    mount: str              # floor, wall, ceiling or raised
    set: str
    x: float
    y: float
    z: float
    yaw: float
    scale: float
    w: float
    d: float
    h: float
    below: float
    blocks: bool
    step: str               # dressing, group, prop, debris (a corridor's lights: prop)
    line: str               # the recipe line it fills: "rooms.toml types.barracks props[0]"
    at: str                 # the line's arrangement
    poi: Optional[int] = None
    group: Optional[int] = None
    #: A floor or raised Prop's plan as the gate reads it (the catalogue's ``outline``, scaled,
    #: about the middle of its plan), for ``check``; None: its measured rectangle. Not written out.
    outline: Optional[Tuple[Tuple[float, float], ...]] = field(default=None, compare=False, repr=False)
    #: Its turn about its own X axis (radians), after which it's turned by its yaw: half a turn
    #: hangs a ceiling model drawn standing upside down (catalogue ``hang``, step 348). ``h`` and
    #: ``below`` stay the model's own, so turned over its top is ``below`` over its origin.
    roll: float = 0.0

    @property
    def light(self) -> bool:
        return self.category == "light"

    @property
    def top(self) -> float:
        """Its top's height over its origin (scaled), turned as it stands."""
        return self.below if self.roll else self.h

    def to_dict(self) -> dict:
        out = asdict(self)
        out.pop("outline", None)
        for k in ("x", "y", "z", "yaw", "scale", "w", "d", "h", "below", "roll"):
            out[k] = round(float(out[k]), 3)
        if not out["roll"]:
            out.pop("roll")
        return out


@dataclass(frozen=True)
class Drop:
    """A line (or one item of it) that couldn't be placed, and why: ``no model`` (no usable
    model of its kinds at its Mount in the room's Sets), ``no spot``, ``no wall``,
    ``no ceiling``."""
    step: str
    line: str
    what: str               # its kinds ("torch|lantern") or "group:<name>"
    reason: str
    poi: Optional[int] = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Decorated:
    room: str
    props: List[Prop] = field(default_factory=list)
    drops: List[Drop] = field(default_factory=list)
    bare: bool = False
    sets: Tuple[str, ...] = ()          # the Sets the room drew from, best first
    #: A breached host room's spilled lines (task 8), by label, and the intruder's Sets.
    spill: Tuple[str, ...] = ()
    spill_sets: Tuple[str, ...] = ()

    def cultures(self) -> Tuple[str, ...]:
        return tuple(sorted({p.set for p in self.props if p.set != NEUTRAL}))

    def to_dict(self) -> dict:
        return {"room": self.room, "bare": self.bare, "props": [p.to_dict() for p in self.props],
                "drops": [d.to_dict() for d in self.drops],
                **({"spill": list(self.spill)} if self.spill else {})}


# ---------------------------------------------------------------------------
# A model's size
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Size:
    w: float                # along the model's X (its front), scaled
    d: float                # along its Y
    h: float                # its top over its origin, scaled (below it when negative)
    below: float            # its bottom under its origin, scaled (over it when negative)
    scale: float
    over: Optional[float]   # stock's height over the floor (p50), scaled with the room: as stock
    wall: Optional[float]   # stock's distance off the wall (p50)
    #: A wall model's side to its wall (catalogue ``wall_side``; ``-x`` when unmeasured): the
    #: model-frame unit vector pointing at the wall, and the model's reach from its origin to
    #: that side, scaled (None when unmeasured).
    side: Tuple[float, float] = (-1.0, 0.0)
    back: Optional[float] = None
    #: Its plan as the gate reads it, scaled (catalogue ``outline``, task 23); None: unmeasured.
    outline: Optional[Tuple[Tuple[float, float], ...]] = None
    #: The way its front faces in its own frame (radians CCW from +X; catalogue ``front``, step
    #: 349): 0 for most, half a turn for a model drawn facing -X. A spot's facing less this is
    #: its yaw.
    front: float = 0.0
    #: How deep stock sinks its foot under the floor (catalogue ``observed.foot``, p10/p50/p90 in
    #: model units; step 359).
    foot: Optional[Tuple[float, float, float]] = None
    #: How far each end of a column tapers to a point (catalogue ``column.points``, [foot, top]
    #: in model units; step 359).
    points: Optional[Tuple[float, float]] = None

    @property
    def deep(self) -> float:
        """Its plan's depth front to back (u)."""
        return self.w if abs(math.sin(self.front)) < 0.5 else self.d

    @property
    def wide(self) -> float:
        """Its plan's width side to side (u)."""
        return self.d if abs(math.sin(self.front)) < 0.5 else self.w


#: A model's front side as an angle in its own frame (radians CCW from +X).
FRONT_ANGLES = {"+x": 0.0, "+y": math.pi / 2, "-x": math.pi, "-y": -math.pi / 2}


def _middle_of(plan) -> Tuple[float, float]:
    """The middle of the outline ``plan``'s area."""
    x, y = np.asarray(plan, dtype=np.float64).T
    xn, yn = np.roll(x, -1), np.roll(y, -1)
    cross = x * yn - xn * y
    return float(((x + xn) * cross).sum() / (3 * cross.sum())), float(((y + yn) * cross).sum() / (3 * cross.sum()))


def size_of(model: Model) -> Size:
    """A model's measured size at the scale stock gives it. ``h`` and ``below`` are the mesh's
    own top and bottom about its origin, so a model drawn under its origin (GENMETCRATE700:
    -22.8 to -4.6) keeps that and stands on its bottom, not its origin.

    The scale is stock's median (``observed.scale`` p50) as it is, the scale the auto-tagger
    judges a model's size at (``prop_catalogue.HUGE``); a limit of 0.5-2 here once drew
    GENMETCRATE700 (stock 0.25) at twice its stock size (step 106)."""
    m = model.measured or {}
    obs = model.observed or {}
    sc = obs.get("scale") or [1.0, 1.0, 1.0]
    s = float(sc[1] if len(sc) > 1 else 1.0)
    over = obs.get("over")
    wall = obs.get("wall")
    top = float(m.get("h", 2.0))
    bottom = float(m.get("below", 0.0))
    if top + bottom < 0.1:                  # flat (a rug): a sliver of height, over its bottom
        top = 0.1 - bottom
    ws = model.wall_side or {}
    side = WALL_SIDES.get(ws.get("side", "-x"), (-1.0, 0.0))
    back = float(ws["back"]) * s if "back" in ws else None
    return Size(w=max(0.2, float(m.get("w", 2.0))) * s, d=max(0.2, float(m.get("d", 2.0))) * s,
                h=top * s, below=bottom * s,
                scale=s, over=float(over[1]) if over and len(over) > 1 else None,
                wall=float(wall[1]) if wall and len(wall) > 1 else None, side=side, back=back,
                outline=tuple((px * s, py * s) for px, py in model.outline)
                if getattr(model, "outline", None) else None,
                front=FRONT_ANGLES[(getattr(model, "front", None) or {}).get("side", "+x")],
                foot=_ends(obs.get("foot")), points=_points(model))


def _ends(v) -> Optional[Tuple[float, float, float]]:
    """A measured p10/p50/p90 as a tuple, or None."""
    return tuple(float(x) for x in v) if v and len(v) == 3 else None


def _points(model: Model) -> Optional[Tuple[float, float]]:
    """A column's measured ``column.points`` ([foot, top], model units), or None."""
    v = (model.column or {}).get("points")
    return (float(v[0]), float(v[1])) if v and len(v) == 2 else None


def _sunk(model: Model) -> bool:
    """Whether stock hangs this wall model with part of it inside the wall (``WALL_EMBED``)."""
    ws = model.wall_side or {}
    return ws.get("standoff") is not None and float(ws["back"]) - float(ws["standoff"]) > WALL_EMBED


def _blocking(model: Model) -> bool:
    return model.tags.collision != "passable"


def _flipped(model: Model) -> bool:
    """Whether stock hangs this ceiling model upside down (catalogue ``hang``, step 348)."""
    h = model.hang or {}
    return int(h.get("n", 0)) > 0 and float(h.get("share", 0.0)) >= FLIP_SHARE


def _column(model: Model) -> bool:
    """Whether stock stands this floor model floor to ceiling (catalogue ``column``, step 348)."""
    c = model.column or {}
    return int(c.get("n", 0)) > 0 and float(c.get("share", 0.0)) >= COLUMN_SHARE


def _blunt_column(model: Model) -> bool:
    """A column whose top is blunt (``column.points`` top under ``POINT_MIN``, or unmeasured):
    drawn to meet a ceiling, it stands in no room that has one (S-366-Req-1)."""
    if not _column(model):
        return False
    pts = (model.column or {}).get("points")
    return not (pts and len(pts) == 2 and float(pts[1]) >= POINT_MIN)


def _least_scale(model: Model, sz: Size) -> float:
    """The smallest scale stock gives a model (its ``observed.scale`` p10), at most ``sz``'s."""
    sc = (model.observed or {}).get("scale")
    lo = float(sc[0]) if sc and len(sc) == 3 else sz.scale
    return min(lo, sz.scale)


def _plan_area(model: Model) -> float:
    """A model's plan (w x d, u^2) at stock's median scale."""
    sz = size_of(model)
    return sz.w * sz.d


def _least_rise(model: Model) -> float:
    """How high (u) a floor model stands over the floor at stock's smallest scale, its foot sunk
    as stock sinks it: the lowest it can show in a room (S-382-Req-2)."""
    sz = size_of(model)
    sz = rescaled(sz, _least_scale(model, sz))
    return sz.h + sz.below - _foot_sink(sz)


def _foot_sink(sz: Size) -> float:
    """How deep (u, at ``sz``'s scale) a floor Prop stands sunk into the floor: as deep as stock
    sinks its foot (its measured ``foot`` p50, S-359-Req-1: CDSTALAG101 4.5-7 u, KDSTALAG200
    9-10 u), where that is at least ``FOOT_MIN``, and never past ``FOOT_SHARE`` of its height;
    0 where stock stands it on its bottom."""
    if sz.foot is None:
        return 0.0
    deep = sz.foot[1] * sz.scale
    if deep < FOOT_MIN:
        return 0.0
    return min(deep, FOOT_SHARE * (sz.h + sz.below))


def rescaled(sz: Size, scale: float) -> Size:
    """``sz`` at ``scale`` instead of its own: every length scaled by the ratio."""
    f = scale / sz.scale
    return replace(sz, w=sz.w * f, d=sz.d * f, h=sz.h * f, below=sz.below * f, scale=scale,
                   back=None if sz.back is None else sz.back * f,
                   outline=None if sz.outline is None else tuple((px * f, py * f) for px, py in sz.outline))


# ---------------------------------------------------------------------------
# The room as decor sees it
# ---------------------------------------------------------------------------

@dataclass
class _Face:
    face: WallFace
    floor: float            # the reached floor in front of it
    door: bool              # within FRAME of a door's clear zone
    corner: bool
    by_door: bool           # near a door but clear of its frame


def _in_rect(gx, gy, r, grow=0.0):
    x0, y0, x1, y1 = r
    return (gx >= x0 - grow) & (gx <= x1 + grow) & (gy >= y0 - grow) & (gy <= y1 + grow)


def _rect_dist(x, y, r) -> float:
    x0, y0, x1, y1 = r
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    return math.hypot(dx, dy)


def _in_polygon(gx, gy, plan) -> np.ndarray:
    inside = np.zeros(gx.shape, bool)
    n = len(plan)
    for k in range(n):
        (ax, ay), (bx, by) = plan[k], plan[(k + 1) % n]
        cross = (ay > gy) != (by > gy)
        with np.errstate(divide="ignore", invalid="ignore"):
            at = (bx - ax) * (gy - ay) / (by - ay) + ax
        inside ^= cross & (gx < at)
    return inside


def _polygon_edge_distance(gx, gy, plan) -> np.ndarray:
    """Each point's plan distance to a polygon's edges."""
    d = np.full(gx.shape, np.inf)
    n = len(plan)
    for k in range(n):
        (ax, ay), (bx, by) = plan[k], plan[(k + 1) % n]
        dx, dy = bx - ax, by - ay
        ln = dx * dx + dy * dy
        t = np.zeros(gx.shape) if ln == 0 else np.clip(((gx - ax) * dx + (gy - ay) * dy) / ln, 0.0, 1.0)
        d = np.minimum(d, np.hypot(gx - ax - t * dx, gy - ay - t * dy))
    return d


def _polygon_distance(gx, gy, plan) -> np.ndarray:
    """Each point's plan distance to a polygon (0 inside it)."""
    return np.where(_in_polygon(gx, gy, plan), 0.0, _polygon_edge_distance(gx, gy, plan))


def _polygon_depth(gx, gy, plan) -> np.ndarray:
    """Each point's plan distance in from a polygon's edge (0 outside it)."""
    return np.where(_in_polygon(gx, gy, plan), _polygon_edge_distance(gx, gy, plan), 0.0)


def _plans_meet(a: np.ndarray, b: np.ndarray, gap: float = 0.0) -> bool:
    """Whether two plan polygons overlap or come within ``gap`` of each other (S-349-Req-2: a
    Prop's plan against a Feature's, exactly, where the grid reads only cell middles)."""
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    if (a.min(axis=0) > b.max(axis=0) + gap).any() or (b.min(axis=0) > a.max(axis=0) + gap).any():
        return False
    if _in_polygon(a[:, 0], a[:, 1], b).any() or _in_polygon(b[:, 0], b[:, 1], a).any():
        return True
    if gap > 0 and (_polygon_edge_distance(a[:, 0], a[:, 1], b).min() < gap or
                    _polygon_edge_distance(b[:, 0], b[:, 1], a).min() < gap):
        return True
    # Edges crossing with no corner inside the other (two bars in a plus).
    p, r = a, np.roll(a, -1, axis=0) - a
    q, s = b, np.roll(b, -1, axis=0) - b
    rxs = r[:, None, 0] * s[None, :, 1] - r[:, None, 1] * s[None, :, 0]
    qp = q[None, :, :] - p[:, None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (qp[..., 0] * s[None, :, 1] - qp[..., 1] * s[None, :, 0]) / rxs
        u = (qp[..., 0] * r[:, None, 1] - qp[..., 1] * r[:, None, 0]) / rxs
    return bool(((rxs != 0) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)).any())


def _frame_angle(phi: np.ndarray, mean: float) -> float:
    """The room frame's angle from its walls' normals ``phi`` (radians): ``mean``, theirs modulo
    a quarter turn, unless a wall's own direction has more than twice as many faces within
    ``FRAME_ALIGN`` of it (modulo a quarter turn); then the mean of the faces following that one."""
    cut = math.cos(4 * math.radians(FRAME_ALIGN))
    follow = np.cos(4 * (phi[:, None] - phi[None, :])) >= cut         # [i, j]: j follows face i
    counts = follow.sum(axis=1)
    best = int(np.argmax(counts))
    if counts[best] <= 2 * int((np.cos(4 * (phi - mean)) >= cut).sum()):
        return mean
    own = phi[follow[best]]
    return 0.25 * math.atan2(float(np.sin(4 * own).sum()), float(np.cos(4 * own).sum()))


def _hull(points: np.ndarray) -> np.ndarray:
    """The convex hull of plan points, counter-clockwise (Andrew's monotone chain)."""
    pts = sorted(set(map(tuple, np.round(np.asarray(points, dtype=np.float64), 6))))
    if len(pts) < 3:
        return np.array(pts, dtype=np.float64)

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list = []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list = []
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return np.array(lower[:-1] + upper[:-1], dtype=np.float64)


def _near_rise(ctx: RoomContext, ok: np.ndarray) -> np.ndarray:
    """Cells within the player's half-width of something he can't walk into, as the
    gate's walls cover floor (``analyzer.footprints.cover_samples``): a wall (no floor; a
    Site's ground has no walls, so not there), a solid Feature (floor not reached), or
    floor more than ``STEP_UP`` above the cell. With cells ``CELL`` (2 u) across, any of
    those in the 8 cells round a cell lies within 1.5 u of its middle, or near it."""
    floor = ctx.floor
    nx, ny = floor.shape
    reach = max(1, int(math.ceil((PLAYER_HALF_WIDTH - ctx.cell / 2) / ctx.cell + 0.5)))
    wall = np.isnan(floor) if ctx.source != "site" else np.zeros(floor.shape, bool)
    solid = ~np.isnan(floor) & ~ok
    pad = reach
    edge = np.pad(wall | solid, pad, constant_values=ctx.source != "site")
    hi = np.pad(np.where(np.isnan(floor), -np.inf, floor), pad, constant_values=-np.inf)
    out = np.zeros(floor.shape, bool)
    base = np.where(np.isnan(floor), np.inf, floor)
    for di in range(-reach, reach + 1):
        for dj in range(-reach, reach + 1):
            if di == 0 and dj == 0:
                continue
            e = edge[pad + di:pad + di + nx, pad + dj:pad + dj + ny]
            h = hi[pad + di:pad + di + nx, pad + dj:pad + dj + ny]
            out |= e | (h > base + STEP_UP)
    return out


def _near_drop(ctx: RoomContext) -> np.ndarray:
    """Cells within the player's half-width of their floor's own drop edge: floor more than
    ``STEP_UP`` below the cell within the 8 cells round it (a dais's top, a ledge). The gate
    stands on such a top up to its edge, but its 2 u samples needn't fall in a strip by the
    edge narrower than a step, so a lane there that's open on this grid can be shut on its
    (step 25 task 5: a strip on a dais top between a crystal and the edge was decor's only
    way from the dais steps to the boss)."""
    floor = ctx.floor
    nx, ny = floor.shape
    reach = max(1, int(math.ceil((PLAYER_HALF_WIDTH - ctx.cell / 2) / ctx.cell + 0.5)))
    lo = np.pad(np.where(np.isnan(floor), np.inf, floor), reach, constant_values=np.inf)
    base = np.where(np.isnan(floor), -np.inf, floor)
    out = np.zeros(floor.shape, bool)
    for di in range(-reach, reach + 1):
        for dj in range(-reach, reach + 1):
            if di or dj:
                out |= lo[reach + di:reach + di + nx, reach + dj:reach + dj + ny] < base - STEP_UP
    return out


def _edge_distance(ctx: RoomContext, ok: np.ndarray, reach: float = 0.0) -> np.ndarray:
    """Each cell's distance (u, middle to middle) to the nearest cell a body can't stand
    in: a wall (no floor; not round a Site), a solid Feature, or the foot of a rise more
    than ``STEP_UP``. Within ``reach`` it is also the distance to any floor more than
    ``STEP_UP`` over the cell's own, as the gate reads it (``cover_samples``: anything a step
    to a head over a sample, within the radius): a stair or ramp rises past a step a few cells
    off, with no one rise of a cell more than a step (task 21: the foot of a dais's stair)."""
    floor = ctx.floor
    site = ctx.source == "site"
    edge = (np.isnan(floor) & (not site)) | (~np.isnan(floor) & ~ok)
    f = np.where(np.isnan(floor), -np.inf, floor)
    with np.errstate(invalid="ignore"):
        edge[:-1, :] |= f[1:, :] > f[:-1, :] + STEP_UP
        edge[1:, :] |= f[:-1, :] > f[1:, :] + STEP_UP
        edge[:, :-1] |= f[:, 1:] > f[:, :-1] + STEP_UP
        edge[:, 1:] |= f[:, :-1] > f[:, 1:] + STEP_UP
    padded = np.pad(edge, 1, constant_values=not site)
    out = distance_transform_edt(~padded)[1:-1, 1:-1] * ctx.cell
    n = int(math.floor(reach / ctx.cell))
    if n < 1:
        return out
    nx, ny = floor.shape
    hi = np.pad(f, n, constant_values=-np.inf)
    base = np.where(np.isnan(floor), np.inf, floor)
    for di in range(-n, n + 1):
        for dj in range(-n, n + 1):
            d = math.hypot(di, dj) * ctx.cell
            if (di == 0 and dj == 0) or d > reach:
                continue
            h = hi[n + di:n + di + nx, n + dj:n + dj + ny]
            with np.errstate(invalid="ignore"):
                out = np.where(h > base + STEP_UP, np.minimum(out, d), out)
    return out


def _door_stubs(ctx: RoomContext) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """The corridor walls standing in a room at each door's two edges: a corridor's end runs
    ``DOOR_STUB`` into the room past its wall (``LayoutGenerator._wall_point``'s inset), so
    its side walls do too, and the gate's walls cover floor by them. A room's own walls and
    rises are in the grid; these aren't. A door's edge can meet a dais's corner a slot's
    width off the wall (most often a door off its wall's middle, as a jittered placement's
    straight doors stand), and the stub shuts the slot's end there (seen on a jittered
    fortress, seed 1830267899 room_5: a crate in the slot's other end cut 88 u^2 off). A
    door's wall is its clear zone's outer edge."""
    if ctx.source != "room":
        return []
    out = []
    for d in ctx.doors:
        if d.clear is None:
            continue
        x0, y0, x1, y1 = d.clear
        wall, inward = {"E": (x1, -1.0), "W": (x0, 1.0), "N": (y1, -1.0), "S": (y0, 1.0)}[d.side]
        for c in (d.c0, d.c1):
            if d.side in "EW":
                out.append(((wall, c), (wall + inward * DOOR_STUB, c)))
            else:
                out.append(((c, wall), (c, wall + inward * DOOR_STUB)))
    return out


def _fine_labels(free: np.ndarray, right: np.ndarray, up: np.ndarray) -> Tuple[np.ndarray, int]:
    """The pieces of ``free`` joined by the steps ``right`` (cell (i, j) to (i + 1, j)) and
    ``up`` ((i, j) to (i, j + 1)) with both ends free: (each cell's piece, 1 up in the order of
    its first cell, 0 where not free; how many). Labelled side by side on a grid twice as fine,
    each cell at an even place and each step at the odd place between its ends: a step's place
    touches its two ends alone, so those pieces are the graph's own (task 15)."""
    h, w = free.shape
    fine = np.zeros((2 * h - 1, 2 * w - 1), bool)
    fine[::2, ::2] = free
    fine[1::2, ::2] = right & free[:-1, :] & free[1:, :]
    fine[::2, 1::2] = up & free[:, :-1] & free[:, 1:]
    lab, n = label(fine)
    return lab[::2, ::2], int(n)


def _segment_distance(gx, gy, ax: float, ay: float, bx: float, by: float) -> np.ndarray:
    """Each grid point's distance (u) to the segment a..b."""
    dx, dy = bx - ax, by - ay
    t = np.clip(((gx - ax) * dx + (gy - ay) * dy) / max(dx * dx + dy * dy, 1e-12), 0.0, 1.0)
    return np.hypot(gx - (ax + t * dx), gy - (ay + t * dy))


def _in_capsule(gx, gy, x0, y0, x1, y1, r) -> np.ndarray:
    dx, dy = x1 - x0, y1 - y0
    n = dx * dx + dy * dy
    t = np.zeros(gx.shape) if n == 0 else np.clip(((gx - x0) * dx + (gy - y0) * dy) / n, 0.0, 1.0)
    return np.hypot(gx - x0 - t * dx, gy - y0 - t * dy) <= r


#: How far inside the edge of a Site's ``ground`` piece its own ground ends: the largest
#: ``ground.margin`` a Sites recipe gives (``rules/sites/sites.toml``: 8-10 u; a test keeps
#: this honest). Props stand inside it, so the margin, part of the Site_Clear, stays free.
SITE_MARGIN = 10.0
#: The least plan gap between a Site's Prop and any Structure or other Prop (u; a Group's
#: members may stand closer to one another). The gate covers ground
#: within the player's half-width of either, and keeps a free strip joined on its 2 u raster
#: only from 2.83 u wide: 2 x 1.5 + 2.83 rounded up. Decor's own grid can't see that strip
#: (it erodes floor beside a Structure away), so without the gap a Prop could close a pocket
#: against a Structure that the gate counts as ground cut off.
SITE_GAP = 6.0
#: A Group's members at a Site stand within this of one another (u), so the gate covers the
#: ground between them whole, or ``SITE_GAP`` apart: a gap between leaves a strip the gate's
#: raster can read as a pocket cut off.
SITE_TOUCH = 2.0
#: A Site's floor Prop keeps its top at least this far over or under a step above the
#: ground round it (u): the gate's ground and the Site's floor differ by a few tenths.
SITE_STEP_SLACK = 0.25


class _SiteBounds:
    """A Site's Site_Clear and Structures exactly, for a floor Prop's plan (the grid's cells
    only see cell middles): the plan stays inside the Site's own ground (the ``ground``
    piece's reach less ``SITE_MARGIN``), off the approach and every apron, and ``SITE_GAP``
    from every Structure."""

    def __init__(self, ctx: RoomContext):
        self.inner: List[Tuple[float, float, float]] = []
        self.out: List[Tuple[float, float, float, float, float]] = []
        for c in ctx.clear:
            if c.get("what") == "ground":
                self.inner.append((c["x0"], c["y0"], c["r"] - SITE_MARGIN))
            elif c.get("what") in ("approach", "apron"):
                self.out.append((c["x0"], c["y0"], c["x1"], c["y1"], c["r"]))
        self.plans = [np.asarray(f["plan"], dtype=np.float64) for f in ctx.features
                      if len(f.get("plan") or ()) >= 3]
        #: The floor Props placed so far: (plan corners, Group or None).
        self.props: List[Tuple[np.ndarray, Optional[int]]] = []

    @staticmethod
    def corners(x: float, y: float, yaw: float, w: float, d: float) -> np.ndarray:
        c, s = math.cos(yaw), math.sin(yaw)
        return np.array([(x + c * a - s * b, y + s * a + c * b)
                         for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])

    def add(self, x: float, y: float, yaw: float, w: float, d: float, group: Optional[int]) -> None:
        self.props.append((self.corners(x, y, yaw, w, d), group))

    def fits(self, x: float, y: float, yaw: float, w: float, d: float, group: Optional[int] = None) -> bool:
        """``group``: a Group's members may stand closer to one another than ``SITE_GAP``."""
        c, s = math.cos(yaw), math.sin(yaw)
        n = max(2, int(math.ceil(max(w, d) / 0.5)) + 1)
        t = np.linspace(-0.5, 0.5, n)
        a = np.concatenate([t * w, t * w, np.full(n, -w / 2), np.full(n, w / 2), [0.0]])
        b = np.concatenate([np.full(n, -d / 2), np.full(n, d / 2), t * d, t * d, [0.0]])
        px, py = x + c * a - s * b, y + s * a + c * b
        for cx, cy, r in self.inner:
            if (np.hypot(px - cx, py - cy) > r).any():
                return False
        for x0, y0, x1, y1, r in self.out:
            if _in_capsule(px, py, x0, y0, x1, y1, r).any():
                return False
            # a capsule wholly inside the plan: its ends
            lx = np.array([x0, x1]) - x
            ly = np.array([y0, y1]) - y
            if ((np.abs(c * lx + s * ly) <= w / 2) & (np.abs(-s * lx + c * ly) <= d / 2)).any():
                return False
        others = self.plans + [poly for poly, g in self.props if group is None or g != group]
        for plan in others:
            if (_polygon_distance(px, py, plan) < SITE_GAP).any():
                return False
            # a plan wholly inside this one: its corners
            lx, ly = plan[:, 0] - x, plan[:, 1] - y
            if ((np.abs(c * lx + s * ly) <= w / 2) & (np.abs(-s * lx + c * ly) <= d / 2)).any():
                return False
        for poly, g in self.props:      # a Group's own members: touching, or a way apart
            if group is not None and g == group:
                gap = float(_polygon_distance(px, py, poly).min())
                if SITE_TOUCH < gap < SITE_GAP:
                    return False
        return True


def _site_clear(ctx: RoomContext, gx: np.ndarray, gy: np.ndarray) -> np.ndarray:
    """A Site's Site_Clear on its grid (step 10, design "Sites"): its approach and each
    opening's apron, and the margin round its own ground (the ``ground`` piece's reach less
    ``SITE_MARGIN``). Grown by half a cell, so no Prop's plan reaches into it from a cell
    whose middle lies just outside. Trees stand beyond the margin, so a Prop inside it is at
    least the margin from any trunk."""
    half = float(ctx.cell) / 2
    out = np.zeros(gx.shape, bool)
    for c in ctx.clear:
        what = c.get("what")
        if what == "ground":
            out |= ~_in_capsule(gx, gy, c["x0"], c["y0"], c["x1"], c["y1"], c["r"] - SITE_MARGIN - half)
        elif what in ("approach", "apron"):
            out |= _in_capsule(gx, gy, c["x0"], c["y0"], c["x1"], c["y1"], c["r"] + half)
    return out


def _corridor_lane(ctx: RoomContext) -> np.ndarray:
    """A corridor's way through, kept clear of floor Props as a room's Spine is (S-377): its
    floor further than ``CORRIDOR_SIDE`` from the floor's edge. The strip along each side is
    where its Props stand; the gate's clear width is still checked on every Prop."""
    has = ~np.isnan(ctx.floor)
    edge = (distance_transform_edt(np.pad(has, 1, constant_values=False))[1:-1, 1:-1] - 0.5) * ctx.cell
    return ctx.spine & has & (edge > CORRIDOR_SIDE)


class Room:
    """One context's grid, masks and walls, and what's been placed on them so far."""

    def __init__(self, ctx: RoomContext):
        self.ctx = ctx
        nx, ny = ctx.floor.shape
        self.shape = (nx, ny)
        self.cell = float(ctx.cell)
        self.xs = ctx.origin[0] + np.arange(nx) * self.cell
        self.ys = ctx.origin[1] + np.arange(ny) * self.cell
        self.gx, self.gy = np.meshgrid(self.xs, self.ys, indexing="ij")
        self.floor = ctx.floor
        self.ok = ctx.reached & ~np.isnan(ctx.floor)
        #: Where a player's middle can be: reached floor at least the player's half-width
        #: from a wall, from the foot of a rise he can't step (a dais's side, a solid
        #: Feature) and from the edge of a drop (a dais's top, ``_near_drop``), as the gate
        #: reads it. Props stand on ``ok``; the room's connectivity
        #: (``problems``, ``check``) is judged on ``walk``.
        self.walk = self.ok & ~_near_rise(ctx, self.ok) & ~_near_drop(ctx)
        # The wall lines too, exact: a slit in a wall narrower than a cell leaves floor on both
        # sides of it, which the cells read as open (district-looks task 5: rocks walled floor
        # off behind such a slit). Off a straight wall this takes no cell ``_near_rise`` keeps.
        for (ax, ay), (bx, by) in list(ctx.wall_lines) + _door_stubs(ctx):
            self.walk &= _segment_distance(self.gx, self.gy, ax, ay, bx, by) >= PLAYER_HALF_WIDTH
        # A solid Feature's plan is known exactly: off it by the half-width and half the
        # gate's own 2 u sample spacing (its samples needn't fall on these cells).
        for f in ctx.features:
            if f.get("kind") != "dais" and len(f.get("plan") or ()) >= 3:
                self.walk &= _polygon_distance(self.gx, self.gy, f["plan"]) >= PLAYER_HALF_WIDTH + 1.0
        #: How far a blocking Prop's plan is grown to take the floor it shuts: the player's
        #: half-width, and half a cell more, since the gate samples floor on its own 2 u grid,
        #: not this one, and a gap open on one can be shut on the other.
        self.grow = PLAYER_HALF_WIDTH + self.cell / 2
        #: Where the middle of a body ``CLEAR_WIDTH`` wide can be (a wall stands about half a
        #: cell short of the middle of the cell beyond it), and how far a blocking Prop's plan
        #: is grown to take it (the gate's 1 u samples read within half a cell).
        self.wide = self.ok & (_edge_distance(ctx, self.ok, WIDE_RADIUS + self.cell / 2)
                               >= WIDE_RADIUS + self.cell / 2)
        self.grow_wide = WIDE_RADIUS + self.cell / 2
        self.ceiling = ctx.ceiling
        door_cells = np.zeros(self.shape, bool)
        throats = np.zeros(self.shape, bool)
        for d in ctx.doors:
            for t in d.throats:
                throats |= _in_rect(self.gx, self.gy, t)
            if d.clear:
                door_cells |= _in_rect(self.gx, self.gy, d.clear)
        #: Kept clear of every floor Prop: the Spine, the Throats and the doors' clear zones;
        #: of Dressing, the Spine and the clear zones (a POI at a Throat's end is dressed there).
        #: A Site's Props keep off its Site_Clear too, Dressing included (Req 11, P11).
        site_clear = _site_clear(ctx, self.gx, self.gy) if ctx.source == "site" else np.zeros(self.shape, bool)
        self.site = _SiteBounds(ctx) if ctx.source == "site" else None
        spine = _corridor_lane(ctx) if ctx.source == CORRIDOR else ctx.spine
        self.keep = spine | throats | door_cells | site_clear
        self.keep_dressing = spine | door_cells | site_clear
        self.feature = np.zeros(self.shape, bool)
        self.dais = np.zeros(self.shape, bool)
        self.feature_masks: List[np.ndarray] = []
        for f in ctx.features:
            m = _in_polygon(self.gx, self.gy, f["plan"]) if len(f.get("plan") or ()) >= 3 else \
                np.zeros(self.shape, bool)
            self.feature_masks.append(m)
            if f.get("kind") == "dais":
                self.dais |= m
            self.feature |= m
        #: Each Feature's plan, exact: a floor Prop's plan keeps ``FEATURE_GAP`` off every one it
        #: may not stand on (S-349-Req-2), where the cells read only their middles and let a
        #: plan reach most of a cell into a plinth (fortress seed 2: a stool, a throne).
        self.feature_plans: List[Optional[np.ndarray]] = [
            np.asarray(f["plan"], dtype=np.float64) if len(f.get("plan") or ()) >= 3 else None
            for f in ctx.features]
        #: The floor round the daises (the gate reads it under them too), and the dais cells a
        #: head or more over it (under those, it's floor a player stands on in the gate's view).
        self.under_dais: Optional[float] = None
        self.tall_dais = np.zeros(self.shape, bool)
        if self.dais.any():
            ring = binary_dilation(self.dais, np.ones((3, 3), bool), iterations=2) & self.ok & ~self.feature
            if ring.any():
                self.under_dais = float(np.nanmin(self.floor[ring]))
                with np.errstate(invalid="ignore"):
                    self.tall_dais = self.dais & (self.floor >= self.under_dais + HEAD_HEIGHT)
        # POIs' own spots: no footprint (grown by the player) covers one.
        self.poi_spot = np.zeros(self.shape, bool)
        for p in ctx.pois:
            self.poi_spot |= np.hypot(self.gx - p["x"], self.gy - p["y"]) <= self.cell * 0.75
        self.occupied = np.zeros(self.shape, bool)
        #: Blocking Props' plans grown by ``grow`` (layer 0), by ``grow_wide`` (layer 1), by
        #: the least the gate's clear width may take (layer 2), and not grown (layer 3); the gate's
        #: own 2 u samples they cover (layer 4, ``_gate``) and its clear-width samples nearer the
        #: middle than a Feature's hollow (layer 5, ``hollow_core``).
        self.blocked = np.zeros((LAYERS,) + self.shape, bool)
        #: The same, as ``check`` reads them back: a wall Prop's plan about its origin, not its
        #: middle (the Prop doesn't record its reach off the wall). Placement keeps both clear,
        #: so its own room check can't find what placement let through (task 14).
        self.as_read = np.zeros((LAYERS,) + self.shape, bool)
        self.wall_props: List[Tuple[float, float, float, bool]] = []     # x, y, half-span, light
        #: The room's one wall-light height over its floor, once a wall light is up, and the
        #: floor levels its wall lights stand over (``LIGHT_LEVEL``).
        self.light_over: Optional[float] = None
        self.light_levels: List[float] = []
        self.ceiling_props: List[Tuple[float, float]] = []
        #: Blocking floor Props' plans (corners) and Groups, for ``BLOCKING_GAP``.
        self.plans: List[Tuple[np.ndarray, Optional[int]]] = []
        #: ``_joined``'s answers, per (graph, starts): (blocked, labels, joined, starts per piece).
        self._memo: Dict[Tuple[int, int], list] = {}
        self._ea, self._eb = self._graph(self.walk)
        self.starts = self._starts(door_cells, self.walk, self._ea, self._eb)
        #: Where the way in is, for aiming Props: the doors' reached floor (else the starts).
        self.entry = door_cells & self.ok if (door_cells & self.ok).any() else self.starts
        self.before = self._joined(np.zeros(self.shape, bool))
        #: Reached floor beside the joined floor, and reached floor with no wall (or solid
        #: Feature) side by side with it: the gate's walls cover floor within the half-width of
        #: them, so a cell beside one may be covered, and one clear of them is free (``_pockets``).
        self.near_before = binary_dilation(self.before, np.ones((3, 3), bool))
        bad = np.pad(~self.ok, 1, constant_values=True)
        self.open = self.ok & ~(bad[:-2, 1:-1] | bad[2:, 1:-1] | bad[1:-1, :-2] | bad[1:-1, 2:])
        #: The same on all reached floor, uneroded: a neck ``walk`` reads shut can be open
        #: on the gate's own samples, so floor beyond it must stay joined on this one too.
        self._loose = (self.ok,) + self._graph(self.ok)
        self._loose_starts = self._starts(door_cells, *self._loose)
        self.loose_before = self._joined(np.zeros(self.shape, bool), loose=True)
        #: The strict reading joined only where a cell's rise to the next is a walkable slope
        #: (no steeper than the gate's 40° over a cell): a rise of 2-3 u over 2 u can be a step
        #: the gate takes or a bank it has no floor on. Floor joined this way before a Prop
        #: must stay joined this way (task 14: a barrel shut a terrace whose other way down was
        #: a 45° bank; a brazier shut a gutter below a rise). Floor joined only over such rises
        #: is judged on the other readings.
        self._gentle = (self.walk,) + self._graph(self.walk, self.cell * WALK_GRADE)
        self.gentle_before = self._joined(np.zeros(self.shape, bool), graph=self._gentle)
        #: ``walk`` joined corner to corner too: a lane one cell wide running diagonally (between
        #: a dais's corner and a wall) reads shut on this grid's side-by-side steps, but the gate's
        #: 2 u samples lie on a grid of their own and can walk it. Floor joined only that way was
        #: left to the loose reading, which joins it round the dais's foot, a way the gate doesn't
        #: walk (winding-control task 4: seed 2096692951, a gem shut the lane and cut 476 u^2 off
        #: the gate's entrance while every reading of decor's kept it joined). Floor joined this
        #: way before a Prop must stay joined this way; a corner step never passes a Prop's cell.
        self._diag = self._diag_steps(self.walk)
        self.diag_before = self._diag_joined(np.zeros(self.shape, bool))
        self._diag_more = bool((self.diag_before & ~self.before).any())
        #: Walkable floor the strict reading doesn't join (a gutter below a rise, a strip by a
        #: wall), and the cells within ``LANE_NEAR`` of it: whether such a lane is a way through
        #: and where it opens only the gate's own samples tell, so no blocking Prop stands on
        #: or by one (task 14: a torch over a dais's gutter, a brazier by a gutter's mouth,
        #: each cut it off).
        lane = self.walk & ~self.before
        self.by_lane = binary_dilation(lane, np.ones((3, 3), bool), iterations=LANE_NEAR)             if lane.any() else lane
        self.door_masks = [_in_rect(self.gx, self.gy, d.clear) for d in ctx.doors if d.clear]
        self.wide_islands: Optional[np.ndarray] = None
        self.wide_doors = self._wide_doors(np.zeros(self.shape, bool))
        if self.door_masks and not any(self.wide_doors):
            # No door's way reads CLEAR_WIDTH wide, so no Prop would be checked for narrowing
            # one; the half-cell slack can read shut a way the gate's 1 u samples walk
            # (winding-control task 10: seed 644918873, room_12's dais steps 4 u from a door's
            # floor, the core on them; a crystal and a stalactite shut both ways round). Read
            # the walls and rises at the gate's own radius, then, the Props still grown as before.
            loose = self.ok & (_edge_distance(ctx, self.ok, WIDE_RADIUS) >= WIDE_RADIUS)
            strict, self.wide = self.wide, loose
            self.wide_doors = self._wide_doors(np.zeros(self.shape, bool))
            if not any(self.wide_doors):
                self.wide = strict
        #: Wide floor no door reaches with nothing placed (random placement task 11: the
        #: ice-keep corpus room_3, an 8-cell island on dais steps by the room's middle). The
        #: empty room reads a door wide when ANY middle cell is joined to it; the strict
        #: reading a Prop is checked by needs ALL of them, so an island already cut off made
        #: every blocking Prop read as narrowing the way. The strict reading skips them.
        lab = self._wide_labels(self.wide.ravel()).reshape(self.shape)
        joined = set()
        for door in self.door_masks:
            joined |= set(int(v) for v in np.unique(lab[door & (lab >= 0)]))
        self.wide_islands = (lab >= 0) & ~np.isin(lab, sorted(joined))
        self.hollow_core = self._hollow_core()
        self.wall_xy = np.array([(w.x, w.y) for w in ctx.walls]).reshape(-1, 2)
        self.wall_n = np.array([(w.nx, w.ny) for w in ctx.walls]).reshape(-1, 2)
        #: The wall faces in order along the axis they spread most on, for ``_walls_near``.
        self._wall_axis = int(np.ptp(self.wall_xy, axis=0).argmax()) if len(self.wall_xy) else 0
        self._wall_order = np.argsort(self.wall_xy[:, self._wall_axis], kind="stable")
        self._wall_key = self.wall_xy[self._wall_order, self._wall_axis]
        self.faces = self._faces()
        #: Each door's clear zone's joined floor, for ``problems``.
        self._door_before = [None if d.clear is None else _in_rect(self.gx, self.gy, d.clear) & self.before
                             for d in ctx.doors]
        self._prop_array = (None, 0, None)
        #: The gate's own samples, one by each cell (within 1 u of its middle), for the POIs and
        #: the floor a Prop cuts off (``_gate_cut``):
        #: the cells grow a Prop by half a cell for the gate's samples but read a wall line at
        #: the half-width alone, so a strip between a Prop and a wall under the gate's 2 u
        #: across can read open on them and shut on the gate's (random-placement task 4,
        #: seed 1801994134: an urn by a treasure POI in a corner left a 1.7 u strip by the
        #: wall; the cells' column stood in it, no gate sample did). Free: the cell's floor
        #: reached, the half-width from the wall lines, door stubs and solid Features; a
        #: Prop covers a sample within the half-width of its plan (``footprint``'s layer 4).
        self._gate = None
        if ctx.source == "room" and abs(self.cell - GATE_STEP) < 1e-9:
            dx = (1.0 - self.xs[0]) % GATE_STEP
            dy = (1.0 - self.ys[0]) % GATE_STEP
            self.sx = self.gx + (dx - GATE_STEP if dx > 1.0 else dx)
            self.sy = self.gy + (dy - GATE_STEP if dy > 1.0 else dy)
            free = self.ok.copy()
            for (ax, ay), (bx, by) in list(ctx.wall_lines) + _door_stubs(ctx):
                free &= _segment_distance(self.sx, self.sy, ax, ay, bx, by) > PLAYER_HALF_WIDTH
            for f in ctx.features:
                if f.get("kind") != "dais" and len(f.get("plan") or ()) >= 3:
                    free &= _polygon_distance(self.sx, self.sy, f["plan"]) > PLAYER_HALF_WIDTH
            # A cell that's a rise over the sample's own floor (a dais's side) or floor not
            # reached (a solid) covers it within the half-width of the cell's square: the
            # side stands about there (seed 478076965's war_city room_4: a slot between a
            # dais and the wall, open to the cells by the dais's corner, an urn in its mouth).
            nx, ny = self.shape
            hi = np.pad(np.where(np.isnan(self.floor), -np.inf, self.floor), 2,
                        constant_values=-np.inf)
            solid = np.pad(~np.isnan(self.floor) & ~self.ok, 2, constant_values=False)
            base = np.where(np.isnan(self.floor), np.inf, self.floor)
            # The same read with each such cell's side at its middle instead (``loose``): the
            # cell's square can stand up to a cell past the side, so a strip the gate walks can
            # read shut on it, and a POI there read as never reached, so unguarded (random
            # placement task 12: warren temple 16, seed 1654615998, room_11's treasure in a 6 u
            # strip between a dais's sheer side and the wall, joined past the dais's end 1.7 u
            # from its side; a chest shut it). A POI either reading reached must stay reached.
            loose = free.copy()
            for di in range(-2, 3):
                for dj in range(-2, 3):
                    if di == 0 and dj == 0:
                        continue
                    ox = np.abs(self.sx - self.gx - di * self.cell)
                    oy = np.abs(self.sy - self.gy - dj * self.cell)
                    ex = np.maximum(ox - self.cell / 2, 0.0)
                    ey = np.maximum(oy - self.cell / 2, 0.0)
                    edge = (hi[2 + di:2 + di + nx, 2 + dj:2 + dj + ny] > base + STEP_UP) | \
                        solid[2 + di:2 + di + nx, 2 + dj:2 + dj + ny]
                    free &= ~(edge & (np.hypot(ex, ey) <= PLAYER_HALF_WIDTH))
                    loose &= ~(edge & (np.hypot(ox, oy) <= PLAYER_HALF_WIDTH))
            self._gate = (free,) + self._graph(free)
            self._gate_starts = self._starts(door_cells, *self._gate)
            self.gate_before = self._joined(np.zeros(self.shape, bool), graph=self._gate,
                                            starts=self._gate_starts)
            self._gate_loose = (loose,) + self._graph(loose)
            self._gate_loose_starts = self._starts(door_cells, *self._gate_loose)
            self.gate_loose_before = self._joined(np.zeros(self.shape, bool), graph=self._gate_loose,
                                                  starts=self._gate_loose_starts)

    # -- connectivity (the gate's "reached floor stays joined") ----------------

    def _graph(self, mask: np.ndarray, rise: float = STEP_UP) -> Tuple[np.ndarray, np.ndarray]:
        """The steps between side-by-side cells of ``mask`` a player takes (both ends),
        rising at most ``rise``."""
        nx, ny = self.shape
        idx = np.arange(nx * ny).reshape(nx, ny)
        f = np.where(mask, self.floor, np.nan)
        a, b = [], []
        with np.errstate(invalid="ignore"):
            right = mask[:-1, :] & mask[1:, :] & (np.abs(f[:-1, :] - f[1:, :]) <= rise)
            up = mask[:, :-1] & mask[:, 1:] & (np.abs(f[:, :-1] - f[:, 1:]) <= rise)
        a.append(idx[:-1, :][right]); b.append(idx[1:, :][right])
        a.append(idx[:, :-1][up]); b.append(idx[:, 1:][up])
        ea, eb = np.concatenate(a), np.concatenate(b)
        # The same steps as grids, over the box holding ``mask``, for ``_components``.
        rows, cols = np.nonzero(mask.any(axis=1))[0], np.nonzero(mask.any(axis=0))[0]
        box = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1)) if len(rows) else None
        if not hasattr(self, "_steps"):
            self._steps = {}
        self._steps[id(ea)] = (ea, right, up, box)
        return ea, eb

    def _starts(self, door_cells: np.ndarray, mask, ea, eb) -> np.ndarray:
        s = door_cells & mask
        if s.any():
            return s
        for c in self.ctx.clear:            # a Site: reached from its approach's far end
            if c.get("what") == "approach":
                pts = np.argwhere(mask)
                if len(pts):
                    d = np.hypot(self.xs[pts[:, 0]] - c["x1"], self.ys[pts[:, 1]] - c["y1"])
                    out = np.zeros(self.shape, bool)
                    out[tuple(pts[int(d.argmin())])] = True
                    return out
        if not mask.any():
            return mask.copy()
        # No door and no approach: the largest reached piece.
        n, lab = self._components(np.zeros(self.shape, bool), mask, ea, eb)
        lab = lab.reshape(self.shape)
        counts = np.bincount(lab[mask])
        return mask & (lab == int(counts.argmax()))

    def _components(self, blocked: np.ndarray, mask, ea, eb):
        """The pieces of ``mask`` not blocked, joined by the steps ``ea``-``eb`` (``_graph``)
        with both ends free: (how many, each cell's piece, flat). A piece's label is 1 up, in
        the order of its first cell (flat); a cell not free is 0.

        Labelled on a grid twice as fine (``_fine_labels``) over the box holding ``mask``: a
        sparse graph over every cell of the grid took most of a giant District's build (task
        15: a hall 3x long, its box mostly wall)."""
        nx, ny = self.shape
        _ea, right, up, box = self._steps[id(ea)]
        out = np.zeros(nx * ny, np.int32)
        if box is None:
            return 0, out
        rs, cs = box
        free = (mask & ~blocked)[rs, cs]
        lab, n = _fine_labels(free, right[rs.start:rs.stop - 1, cs], up[rs, cs.start:cs.stop - 1])
        out.reshape(nx, ny)[rs, cs] = lab
        return n, out

    def _joined(self, blocked: np.ndarray, loose: bool = False, graph=None,
                starts=None) -> np.ndarray:
        """Reached floor (``walk``; ``loose``: all of ``ok``; or ``graph``'s) not blocked and
        joined to a door (or a Site's approach; ``starts``, when given).

        Worked out from a blocked mask read before when this one only adds to it
        (``_joined_after``), else in full; each answer is kept (``_memo``) for the next. A
        candidate Prop's mask is the room's so far plus its own plan, so a long hall's checks
        stay local to the Prop (task 15)."""
        mask, ea, eb = graph or (self._loose if loose else (self.walk, self._ea, self._eb))
        if starts is None:
            starts = self._loose_starts if loose else self.starts
        memo = self._memo.setdefault((id(ea), id(starts)), [])
        best, fewest = None, None
        for ent in memo:
            if (ent[0] & ~blocked).any():
                continue
            k = int(np.count_nonzero(blocked & ~ent[0]))
            if fewest is None or k < fewest:
                best, fewest = ent, k
        got = self._joined_after(best, blocked, mask, ea, starts) if best is not None else None
        if got is None:
            n, lab = self._components(blocked, mask, ea, eb)
            lab = lab.reshape(self.shape)
            free = mask & ~blocked
            good = np.zeros(n + 1, bool)
            good[lab[starts & free]] = True
            good[0] = False
            got = (lab, free & good[lab], np.bincount(lab[starts & free], minlength=n + 1))
        lab, joined, nstart = got
        if best is None or joined is not best[2]:
            memo.append((blocked.copy(), lab, joined, nstart))
            del memo[:-MEMO_STATES]
        return joined.copy()

    def _joined_after(self, ent, blocked: np.ndarray, mask, ea, starts):
        """``_joined``'s (labels, joined, starts per piece) for ``blocked``, from ``ent``, those
        for a blocked mask ``blocked`` only adds to; None when it can't tell here.

        Every piece of reached floor the newly blocked cells ``d`` stand on loses them and
        keeps the rest whole when the floor beside ``d`` in it is still joined within a few
        cells of ``d`` (each piece left after taking ``d`` out holds a cell beside ``d``); a
        piece joined to a door then stays joined while a start of its own is free. Floor not
        beside ``d`` is as it was. So the joined floor is the old less ``d``, exactly; where
        the floor beside ``d`` doesn't join up nearby, or a piece loses its last start, the
        caller works it out in full."""
        b0, lab0, j0, nst0 = ent
        free0 = mask & ~b0
        d = blocked & free0
        if not d.any():
            return lab0, j0, nst0
        nx, ny = self.shape
        ii = np.nonzero(d.any(axis=1))[0]
        jj = np.nonzero(d.any(axis=0))[0]
        r0, r1 = max(int(ii[0]) - JOIN_NEAR, 0), min(int(ii[-1]) + JOIN_NEAR + 1, nx)
        c0, c1 = max(int(jj[0]) - JOIN_NEAR, 0), min(int(jj[-1]) + JOIN_NEAR + 1, ny)
        if (r1 - r0) * (c1 - c0) * 4 > nx * ny:
            return None                     # most of the grid: no saving
        _ea, right, up, _box = self._steps[id(ea)]
        f0, dw = free0[r0:r1, c0:c1], d[r0:r1, c0:c1]
        rw = right[r0:r1 - 1, c0:c1] & f0[:-1, :] & f0[1:, :]
        uw = up[r0:r1, c0:c1 - 1] & f0[:, :-1] & f0[:, 1:]
        free = f0 & ~dw
        beside = np.zeros(dw.shape, bool)       # free cells a step from a cell of d
        beside[:-1, :] |= rw & dw[1:, :]
        beside[1:, :] |= rw & dw[:-1, :]
        beside[:, :-1] |= uw & dw[:, 1:]
        beside[:, 1:] |= uw & dw[:, :-1]
        beside &= free
        lw0 = lab0[r0:r1, c0:c1]
        if beside.any():
            local, _n = _fine_labels(free, right[r0:r1 - 1, c0:c1], up[r0:r1, c0:c1 - 1])
            pairs = np.unique(np.stack([lw0[beside], local[beside]]), axis=1)
            if len(np.unique(pairs[0])) != pairs.shape[1]:
                return None                 # a piece the cells beside d don't join nearby
            pieces = pairs[0]
        else:
            pieces = np.zeros(0, lab0.dtype)
        lost = np.bincount(lw0[dw & starts[r0:r1, c0:c1]], minlength=len(nst0))
        nst = nst0 - lost
        if ((nst0[pieces] > 0) & (nst[pieces] == 0)).any():
            return None                     # a piece left without a start of its own
        lab = lab0.copy()
        lab[d] = 0
        return lab, j0 & ~d, nst

    def _diag_steps(self, mask: np.ndarray):
        """The corner-to-corner steps between cells of ``mask`` rising at most ``STEP_UP``:
        (one end, the other, the two cells beside both)."""
        nx, ny = self.shape
        idx = np.arange(nx * ny).reshape(nx, ny)
        f = np.where(mask, self.floor, np.nan)
        out = []
        for di in (1, -1):              # (i, j) to (i + 1, j + di)
            j0, j1 = (0, ny - 1) if di == 1 else (1, ny)
            a = (slice(0, nx - 1), slice(j0, j1))
            b = (slice(1, nx), slice(j0 + di, j1 + di))
            c1 = (slice(1, nx), slice(j0, j1))
            c2 = (slice(0, nx - 1), slice(j0 + di, j1 + di))
            with np.errstate(invalid="ignore"):
                ok = mask[a] & mask[b] & (np.abs(f[a] - f[b]) <= STEP_UP)
            out.append((idx[a][ok], idx[b][ok], idx[c1][ok], idx[c2][ok]))
        return tuple(np.concatenate(p) for p in zip(*out))

    def _diag_joined(self, blocked: np.ndarray) -> np.ndarray:
        """``walk`` not blocked and joined to a door, side by side or corner to corner past no
        blocked cell (``_diag``)."""
        nx, ny = self.shape
        flat = blocked.ravel()
        free = (self.walk & ~blocked).ravel()
        da, db, c1, c2 = self._diag
        keep = free[self._ea] & free[self._eb]
        dk = free[da] & free[db] & ~flat[c1] & ~flat[c2]
        a = np.r_[self._ea[keep], da[dk]]
        b = np.r_[self._eb[keep], db[dk]]
        m = csr_matrix((np.ones(len(a), np.int8), (a, b)), shape=(nx * ny, nx * ny))
        lab = connected_components(m, directed=False)[1].reshape(self.shape)
        free = free.reshape(self.shape)
        good = np.unique(lab[self.starts & free])
        return free & np.isin(lab, good)

    def _wide_labels(self, free: np.ndarray) -> np.ndarray:
        """Each free cell's (flat) component over the side-by-side graph, -1 where not free."""
        nx, ny = self.shape
        keep = free[self._ea] & free[self._eb]
        m = csr_matrix((np.ones(int(keep.sum()), np.int8), (self._ea[keep], self._eb[keep])),
                       shape=(nx * ny, nx * ny))
        return np.where(free, connected_components(m, directed=False)[1], -1)

    def _wide_doors(self, blocked: np.ndarray, maybe: Optional[np.ndarray] = None,
                    plans: Optional[np.ndarray] = None) -> List[bool]:
        """Which doors a body ``CLEAR_WIDTH`` wide walks from to the room's middle, read as
        the gate does: to the free wide floor nearest the middle. On the gate's own samples
        that can be any wide cell about as near that may be free (``maybe`` blocked: Props'
        plans grown the least they may be), a pocket among Props too, so then every one of
        those must be free and joined (else any free one).

        The gate reads a model only where it stands in its band, so a model's plan can hold
        free samples of its own (a rock hollow at head height). With the bare ``plans``, the
        cells inside one by ``WIDE_RADIUS`` or more may be free too: one of them nearest the
        middle is a pocket no door reaches (winding-control task 4: seed 770923935, a rock over
        room_7's middle held a 10-sample hole the gate took for the core)."""
        nx, ny = self.shape
        free = (self.wide & ~blocked).ravel()
        if self.ctx.source != "room" or not free.any():
            return [False] * len(self.door_masks)
        x0, y0, z0, x1, y1, _z1 = self.ctx.box
        mid = np.hypot(self.gx - (x0 + x1) / 2, self.gy - (y0 + y1) / 2).ravel()
        # As the gate's ``_nearest``: floor within FLOOR_LEVEL_TOL of the room's floor first
        # (winding-control task 10: seed 644918873, a dais over room_12's middle; on its top
        # no door had a wide way, so no Prop was checked, while the gate's core was its step).
        with np.errstate(invalid="ignore"):
            dz = np.abs(self.floor - z0).ravel()
        mid = mid + np.where(dz <= FLOOR_LEVEL_TOL, 0.0, 1e6 + np.nan_to_num(dz))
        may = free if maybe is None else (self.wide & ~maybe).ravel()
        if maybe is not None and plans is not None and plans.any():
            inside = distance_transform_edt(plans) * self.cell >= WIDE_RADIUS
            may = may | (self.wide & inside).ravel()
        d = np.where(may, mid, np.inf)
        targets = np.nonzero(d <= d.min() + 1.5 * self.cell)[0]
        strict = maybe is not None
        if strict and self.wide_islands is not None:
            reached = targets[~self.wide_islands.ravel()[targets]]
            targets = reached if len(reached) else targets
        lab = self._wide_labels(free)
        labels = np.unique(lab[targets[free[targets]]])
        # A target that may be free but reads blocked here goes with the free floor beside it.
        grid = lab.reshape(self.shape)
        pad = np.pad(grid, 1, constant_values=-1)
        beside = [set(int(v) for v in (pad[i, j + 1], pad[i + 2, j + 1], pad[i + 1, j], pad[i + 1, j + 2])
                      if v >= 0) for i, j in zip(*np.unravel_index(targets, self.shape))]
        out = []
        for door in self.door_masks:
            at = set(int(v) for v in np.unique(grid[door & (grid >= 0)]))
            if strict:
                out.append(all((lab[t] in at) if lab[t] >= 0 else bool(b & at)
                               for t, b in zip(targets, beside)))
            else:
                out.append(bool(at & set(int(v) for v in labels)))
        return out

    def _hollow_core(self) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
        """The gate's clear-width samples (its 1 u grid, on half-unit world coordinates) of free
        wide floor nearer the room's middle than any solid Feature's hollow, when that hollow is
        not already the nearest, as (x, y, each one's cell i, j): None when there's no such
        hollow.

        The gate samples the reached floor under a Feature too and reads only its mesh as walls,
        so an open shell (a boulder) holds free samples deep inside its plan that no door
        reaches. Its core is the free sample nearest the middle: once Props cover every sample
        nearer than the hollow, the core is in the hollow and every door's way reads shut (step
        29 task 4: cave graph dramatic 11 seed 154876844 room_9, 17 seed 500150329 room_13, a
        rock by the middle beside a boulder's 5-8 sample hollow, while the cells' wide reading,
        half a cell stricter, never held the hollow). Read as the gate does: a sample is wide
        floor ``WIDE_RADIUS`` from every wall line, door stub and Feature's plan, a hollow's
        sample that far inside a solid Feature's plan, each at the room's floor level."""
        ctx = self.ctx
        if ctx.source != "room" or not self.door_masks:
            return None
        feats = [f for f in ctx.features if len(f.get("plan") or ()) >= 3]
        plans = [np.asarray(f["plan"], dtype=np.float64) for f in feats]
        solids = [p for p, f in zip(plans, feats) if f.get("kind") != "dais"]
        if not solids:
            return None
        x0, y0, z0, x1, y1, _z1 = ctx.box
        px, py = np.meshgrid(np.arange(math.floor(x0) + 0.5, x1, 1.0),
                             np.arange(math.floor(y0) + 0.5, y1, 1.0), indexing="ij")
        nx, ny = self.shape
        ci = np.rint((px - self.xs[0]) / self.cell).astype(np.int64)
        cj = np.rint((py - self.ys[0]) / self.cell).astype(np.int64)
        on = (ci >= 0) & (ci < nx) & (cj >= 0) & (cj < ny)
        ci, cj = np.clip(ci, 0, nx - 1), np.clip(cj, 0, ny - 1)
        fl = np.where(on, self.floor[ci, cj], np.nan)
        with np.errstate(invalid="ignore"):
            level = on & (np.abs(fl - z0) <= FLOOR_LEVEL_TOL)
        mid = np.hypot(px - (x0 + x1) / 2, py - (y0 + y1) / 2)
        depth = np.zeros(px.shape)
        for p in solids:
            depth = np.maximum(depth, _polygon_depth(px, py, p))
        hollow = level & (depth >= WIDE_RADIUS)
        if not hollow.any():
            return None
        far = float(mid[hollow].min())
        wide = level & self.ok[ci, cj] & (mid < far)
        lines = list(ctx.wall_lines) or [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                                         ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
        for (ax, ay), (bx, by) in lines + _door_stubs(ctx):
            wide &= _segment_distance(px, py, ax, ay, bx, by) >= WIDE_RADIUS
        for p in plans:
            wide &= _polygon_distance(px, py, p) >= WIDE_RADIUS
        # None nearer: the hollow was the gate's core with nothing placed, and no door's way read
        # wide to it, so no Prop narrows one.
        if not wide.any():
            return None
        return px[wide], py[wide], ci[wide], cj[wide]

    def _hollow_shut(self, covered: np.ndarray) -> bool:
        """Is every one of the gate's samples nearer the middle than a Feature's hollow
        (``hollow_core``) covered? ``covered`` is ``footprint``'s layer 5: the cells holding a
        sample within ``WIDE_RADIUS`` of a blocking Prop's plan (a cell holds up to four, so
        one covered reads them all covered)."""
        if self.hollow_core is None:
            return False
        _hx, _hy, hi, hj = self.hollow_core
        return bool(covered[hi, hj].all())

    @staticmethod
    def outline_at(x: float, y: float, yaw: float, outline) -> np.ndarray:
        """A model's outline (model frame about the middle of its plan, scaled) turned by
        ``yaw`` and moved to (x, y): the world plan the gate reads it by."""
        c, s = math.cos(yaw), math.sin(yaw)
        o = np.asarray(outline, dtype=np.float64)
        return np.column_stack([x + c * o[:, 0] - s * o[:, 1], y + s * o[:, 0] + c * o[:, 1]])

    def poly_cells(self, x: float, y: float, plan: np.ndarray, grow: float = 0.0, *more: float):
        """The grid cells whose middles lie in a convex world ``plan`` grown by ``grow`` (as
        ``rect_cells`` with ``clip``: the cells on the grid, the middle cell when none; None
        when (x, y), its middle, is off the grid). With ``more`` grows, a tuple of the cells for
        each grow, the distances worked out once."""
        nx, ny = self.shape
        ci, cj = int(round((x - self.xs[0]) / self.cell)), int(round((y - self.ys[0]) / self.cell))
        if not (0 <= ci < nx and 0 <= cj < ny):
            return None
        grows = (grow,) + more
        reach = max(grows)
        lo, hi = plan.min(axis=0) - reach - self.cell, plan.max(axis=0) + reach + self.cell
        li0 = max(int(math.floor((lo[0] - self.xs[0]) / self.cell)), 0)
        li1 = min(int(math.ceil((hi[0] - self.xs[0]) / self.cell)), nx - 1)
        lj0 = max(int(math.floor((lo[1] - self.ys[0]) / self.cell)), 0)
        lj1 = min(int(math.ceil((hi[1] - self.ys[0]) / self.cell)), ny - 1)
        middle = (np.array([ci]), np.array([cj]))
        if li1 < li0 or lj1 < lj0:
            out = [middle] * len(grows)
        else:
            dist = _polygon_distance(self.gx[li0:li1 + 1, lj0:lj1 + 1],
                                     self.gy[li0:li1 + 1, lj0:lj1 + 1], plan)
            out = []
            for g in grows:
                ii, jj = np.nonzero(dist <= g)
                out.append((ii + li0, jj + lj0) if len(ii) else middle)
        return tuple(out) if more else out[0]

    def footprint(self, x, y, yaw, w, d, outline=None):
        """A blocking Prop's grown plan: (the cells grown by ``grow``, the ``LAYERS``-layer mask
        of it, of the plan grown by ``grow_wide``, of it grown the least the gate's clear width
        may take, and of the bare plan); None when its middle is off the grid. With an
        ``outline`` (task 23) the plan is the model's mesh outline, as the gate reads it: its
        collidable triangles lie inside it, so the grown outline still holds all the gate covers,
        and floor between a round body and its rectangle's corner is floor, as it is to the gate
        (its "inside one model's plan" is that hull)."""
        # The yaw as the Prop records it, so ``check`` reads the same cells: a plan edge on a
        # cell's middle flips with the last bit of cos/sin (task 14).
        yaw = float(yaw) % (2 * math.pi)
        if outline is not None:
            plan = self.outline_at(x, y, yaw, outline)
            cells = self.poly_cells(x, y, plan, self.grow, self.grow_wide,
                                    max(0.0, WIDE_RADIUS - self.cell / 2), 0.0)
            if cells is None:
                return None
            grown, wide, least, bare = cells
        else:
            grown = self.rect_cells(x, y, yaw, w, d, self.grow, clip=True)
            wide = self.rect_cells(x, y, yaw, w, d, self.grow_wide, clip=True)
            least = self.rect_cells(x, y, yaw, w, d, max(0.0, WIDE_RADIUS - self.cell / 2), clip=True)
            bare = self.rect_cells(x, y, yaw, w, d, 0.0, clip=True)
        if grown is None or wide is None or least is None or bare is None:
            return None
        m = np.zeros((LAYERS,) + self.shape, bool)
        m[0][grown] = True
        m[1][wide] = True
        m[2][least] = True
        m[3][bare] = True
        if outline is None and (self._gate is not None or self.hollow_core is not None):
            c, s = math.cos(yaw), math.sin(yaw)
            plan = np.array([(x + c * u - s * v, y + s * u + c * v)
                             for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2),
                                          (w / 2, d / 2), (-w / 2, d / 2))])
        if self._gate is not None:
            reach = float(np.max(np.hypot(plan[:, 0] - x, plan[:, 1] - y))) + PLAYER_HALF_WIDTH
            near = (np.abs(self.sx - x) <= reach) & (np.abs(self.sy - y) <= reach)
            m[4][near] = _polygon_distance(self.sx[near], self.sy[near], plan) <= PLAYER_HALF_WIDTH
        if self.hollow_core is not None:
            # The gate's samples nearer the middle than a Feature's hollow this one covers.
            hx, hy, hi, hj = self.hollow_core
            hit = _polygon_distance(hx, hy, plan) <= WIDE_RADIUS
            m[5][hi[hit], hj[hit]] = True
        return grown, m

    def _pockets(self, plans: np.ndarray) -> np.ndarray:
        """Reached floor outside every blocking Prop's plan that was beside the floor joined to
        the doors and, with the bare plans in the way, no longer is, where some of it is clear
        of the walls (no wall beside it) and it and the plans it lies against make
        ``WALLED_OFF`` or more. The gate reads a model only where it stands in its band, so
        floor under an overhang can join such a strip into a pocket no one model's plan holds,
        while the grown plans read the strip as blocked (task 21: a brazier's bowl over the
        strip between it and a notch in the wall, 64 u^2)."""
        ring = np.ones((3, 3), bool)
        pocket = self.loose_before & self.near_before & ~plans & \
            ~binary_dilation(self._joined(plans), ring)
        if not (pocket & self.open).any():
            return np.zeros(self.shape, bool)
        lab, _n = label(pocket | plans)
        out = np.zeros(self.shape, bool)
        for k in np.unique(lab[pocket & self.open]):
            piece = lab == k
            if piece.sum() * self.cell ** 2 >= WALLED_OFF:
                out |= piece & pocket
        return out

    def _gate_cut(self, gate_blocked: np.ndarray) -> np.ndarray:
        """The gate's own samples (``__init__``'s ``_gate``) joined to a door before and cut off
        with ``gate_blocked`` covered, in pieces of ``WALLED_OFF`` or more on both its readings:
        the gate's ``footprint_cut``. The cells read a neck between a Prop and a wall's corner
        by their own middles, half a cell off the gate's, so a neck shut on its samples can
        read open on them (hall length step 30, task 8: cave graph flat 25 at Hall length 3,
        seed 1425713591, room_0, a rock 2 u from a spike of the cave wall shut a 136 u^2
        alcove)."""
        out = np.zeros(self.shape, bool)
        for graph, starts, before in ((self._gate, self._gate_starts, self.gate_before),
                                      (self._gate_loose, self._gate_loose_starts,
                                       self.gate_loose_before)):
            cut = before & ~gate_blocked & ~self._joined(gate_blocked, graph=graph, starts=starts)
            if not cut.any():
                return np.zeros(self.shape, bool)
            _n, lab = self._components(~cut, *graph)
            lab = lab.reshape(self.shape)
            counts = np.bincount(lab[cut])
            big = np.nonzero(counts * self.cell ** 2 >= WALLED_OFF)[0]
            if not len(big):
                return np.zeros(self.shape, bool)
            if not out.any():
                out = cut & np.isin(lab, big)
        return out

    def problems(self, blocked: np.ndarray) -> List[str]:
        """What a blocked mask (``LAYERS`` layers, as ``self.blocked``) breaks: floor cut off, a
        door or a POI no longer reached, a door's way narrower than ``CLEAR_WIDTH``."""
        wide_blocked, maybe, plans, gate_blocked = blocked[1], blocked[2], blocked[3], blocked[4]
        hollow_covered = blocked[5]
        blocked = blocked[0]
        after = self._joined(blocked)
        out = []
        cut = self.before & ~blocked & ~after
        loose_after = self._joined(blocked, loose=True)
        if not cut.any() and self._diag_more:
            cut = self.diag_before & ~blocked & ~self._diag_joined(blocked)
        if not cut.any():
            cut = self.loose_before & self.walk & ~blocked & ~loose_after
        if not cut.any():
            cut = self.gentle_before & ~blocked & ~self._joined(blocked, graph=self._gentle)
        if not cut.any() and plans.any():
            cut = self._pockets(plans)
        if not cut.any() and self._gate is not None and gate_blocked.any():
            cut = self._gate_cut(gate_blocked)
        if cut.any():
            i, j = (int(v[0]) for v in np.nonzero(cut))
            out.append(f"cuts off {int(cut.sum())} floor cells at ({self.xs[i]:.0f}, {self.ys[j]:.0f})")
        for k, d in enumerate(self.ctx.doors):
            if d.clear is None:
                continue
            c = self._door_before[k]
            if c.any() and not (c & after).any():
                out.append(f"door {k} ({d.side}) no longer reached")
        for k, p in enumerate(self.ctx.pois):
            # Floor round it at its own level (the gate's step), on either reading: the gate's
            # samples needn't fall on these cells, so it keeps a cell surely in reach (half a
            # cell in) where it had one, else loses none that may be.
            with np.errstate(invalid="ignore"):
                level = np.abs(self.floor - float(p.get("z", 0.0))) <= STEP_UP
            dist = np.hypot(self.gx - p["x"], self.gy - p["y"])
            near = (dist <= POI_REACH + self.cell / 2) & level
            sure = (dist <= POI_REACH - self.cell / 2) & level
            if any((near & was).any() and (not (sure & now).any() if (sure & was).any()
                                           else (near & was & ~now).any())
                   for was, now in ((self.before, after), (self.loose_before, loose_after))):
                out.append(f"POI {k} ({p.get('purpose')}) no longer reached")
        if self._gate is not None and gate_blocked.any():
            # The gate's own samples (``__init__``): a POI with a sample in reach before keeps one.
            now = self._joined(gate_blocked, graph=self._gate, starts=self._gate_starts)
            loose_now = self._joined(gate_blocked, graph=self._gate_loose, starts=self._gate_loose_starts)
            for k, p in enumerate(self.ctx.pois):
                with np.errstate(invalid="ignore"):
                    level = np.abs(self.floor - float(p.get("z", 0.0))) <= STEP_UP
                near = (np.hypot(self.sx - p["x"], self.sy - p["y"]) <= POI_REACH) & level
                if any((near & was).any() and not (near & is_now).any()
                       for was, is_now in ((self.gate_before, now), (self.gate_loose_before, loose_now))):
                    msg = f"POI {k} ({p.get('purpose')}) no longer reached"
                    if msg not in out:
                        out.append(msg)
        if any(self.wide_doors) and wide_blocked.any():
            for k, (was, now) in enumerate(zip(self.wide_doors, self._wide_doors(wide_blocked, maybe, plans))):
                if was and not now:
                    out.append(f"door {k}'s way under {CLEAR_WIDTH:g} u clear")
        if self._hollow_shut(hollow_covered):
            out.append(f"the middle in a Feature's hollow: every door's way under {CLEAR_WIDTH:g} u clear")
        return out

    # -- footprints -------------------------------------------------------------

    def rect_cells(self, x: float, y: float, yaw: float, w: float, d: float, grow: float = 0.0,
                   clip: bool = False):
        """The grid cells whose middles lie in a w x d plan centred at (x, y), turned by
        ``yaw`` and grown by ``grow``; None when any of it lies off the grid (``clip``: the
        cells on it, None only when its middle is off it)."""
        a, b = w / 2 + grow, d / 2 + grow
        r = math.hypot(a, b) + self.cell
        i0 = int(math.floor((x - r - self.xs[0]) / self.cell))
        i1 = int(math.ceil((x + r - self.xs[0]) / self.cell))
        j0 = int(math.floor((y - r - self.ys[0]) / self.cell))
        j1 = int(math.ceil((y + r - self.ys[0]) / self.cell))
        nx, ny = self.shape
        c, s = math.cos(yaw), math.sin(yaw)
        ci, cj = int(round((x - self.xs[0]) / self.cell)), int(round((y - self.ys[0]) / self.cell))
        if not (0 <= ci < nx and 0 <= cj < ny):
            return None
        li0, li1, lj0, lj1 = max(i0, 0), min(i1, nx - 1), max(j0, 0), min(j1, ny - 1)
        gx = self.gx[li0:li1 + 1, lj0:lj1 + 1] - x
        gy = self.gy[li0:li1 + 1, lj0:lj1 + 1] - y
        lx, ly = c * gx + s * gy, -s * gx + c * gy
        inside = (np.abs(lx) <= a) & (np.abs(ly) <= b)
        # Would any of it fall off the grid? Then it's outside the room.
        if not clip and (i0 < 0 or j0 < 0 or i1 > nx - 1 or j1 > ny - 1):
            corners = [(sx * a, sy * b) for sx in (-1, 1) for sy in (-1, 1)]
            for px, py in corners:
                wx, wy = x + c * px - s * py, y + s * px + c * py
                if not (self.xs[0] - self.cell / 2 <= wx <= self.xs[-1] + self.cell / 2
                        and self.ys[0] - self.cell / 2 <= wy <= self.ys[-1] + self.cell / 2):
                    return None
        ii, jj = np.nonzero(inside)
        ii, jj = ii + li0, jj + lj0
        if not len(ii):
            ii, jj = np.array([ci]), np.array([cj])
        return ii, jj

    # -- walls ------------------------------------------------------------------

    def _floor_in_front(self, f: WallFace) -> Optional[float]:
        nx, ny = self.shape
        for k in (0.5, 1.0, 1.5, 2.5):
            px, py = f.x + f.nx * self.cell * k, f.y + f.ny * self.cell * k
            i = int(round((px - self.xs[0]) / self.cell))
            j = int(round((py - self.ys[0]) / self.cell))
            if 0 <= i < nx and 0 <= j < ny and self.ok[i, j]:
                return float(self.floor[i, j])
        return None

    def wall_prop_near(self, x: float, y: float, half: float, light: bool, spacing: float) -> bool:
        """Is a wall Prop up nearer (x, y) than ``spacing`` (a light by a light), else than
        their half-spans and ``GAP``? Read on the few within that each way (task 15: a giant
        District's hall holds hundreds of lights, and every wall face was read against all)."""
        props = self.wall_props
        if len(props) <= WALLS_NEAR_MIN:
            return any(math.hypot(x - px, y - py) < (spacing if light and plight else half + ph + GAP)
                       for px, py, ph, plight in props)
        if self._prop_array[0] is not props or self._prop_array[1] != len(props):
            self._prop_array = (props, len(props), np.array(props, dtype=np.float64).reshape(-1, 4))
        a = self._prop_array[2]
        reach = np.where((a[:, 3] != 0) & light, spacing, half + a[:, 2] + GAP) + NEAR_SLACK
        k = np.nonzero((np.abs(a[:, 0] - x) < reach) & (np.abs(a[:, 1] - y) < reach))[0]
        return any(math.hypot(x - px, y - py) < (spacing if light and plight else half + ph + GAP)
                   for px, py, ph, plight in (props[i] for i in k))

    def _walls_near(self, x: float, y: float, reach: float, n: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """The wall faces' (middles, normals) a test of faces within ``reach`` of (x, y) whose
        normal turns from ``n`` (``hypot <= reach``, ``normal @ n < 0.5``) reads the same on as
        on all of them, in the same order (task 15: a giant District's hall has 13,000). All of
        them when a face nearby is within a hair of either bound, so no rounding can tell."""
        if len(self.wall_xy) <= WALLS_NEAR_MIN:
            return self.wall_xy, self.wall_n
        c = (x, y)[self._wall_axis]
        lo, hi = np.searchsorted(self._wall_key, (c - reach - NEAR_SLACK, c + reach + NEAR_SLACK))
        k = np.sort(self._wall_order[lo:hi])
        other = 1 - self._wall_axis
        k = k[np.abs(self.wall_xy[k, other] - (x, y)[other]) <= reach + NEAR_SLACK]
        xy, wn = self.wall_xy[k], self.wall_n[k]
        if (np.abs(np.hypot(xy[:, 0] - x, xy[:, 1] - y) - reach) <= NEAR_SLACK).any() or \
                (np.abs(wn[:, 0] * n[0] + wn[:, 1] * n[1] - 0.5) <= NEAR_SLACK).any():
            return self.wall_xy, self.wall_n
        return xy, wn

    def into_a_wall(self, w: WallFace, across: float, half: float) -> bool:
        """A wall Prop's plan on face ``w`` (``across`` off it, ``half`` either way along it)
        crosses another wall turned from it: at an inside corner its side would stand in the
        wall beside it (task 14: a torch 0.68 u into the next wall). Its edges are read along
        their length, not only at the corners: a wide Prop at a wall's end can reach past a
        bend in an outline wall, its corner far from any face while its edge runs through the
        wall beyond the bend (random placement task 3: a 20.5 u banner on outdoor seed 2's
        room_4, 8.6 u of it behind the wall). Past a shallow bend (under 60°) it stops one
        reaching more than ``BEND_DEPTH`` behind the bent wall, which the build would drop
        (S-399)."""
        if not len(self.wall_xy):
            return False
        n = np.array([w.nx, w.ny])
        t = np.array([-w.ny, w.nx])
        o = np.array([w.x, w.y])
        along = np.linspace(-half, half, max(2, int(math.ceil(2 * half / EDGE_STEP)) + 1))
        corners = np.array([o + n * a + t * s for a in (0.0, across) for s in along])
        reach = half + across + WALL_TURN_NEAR
        xy, wn = self._walls_near(w.x, w.y, reach, n)
        near = np.hypot(*(xy - o).T) <= reach
        if not near.any():
            return False
        q, m = xy[near], wn[near]
        # each corner against each face near it (within the samples' step of it): a turned face
        # stops it at any depth, a face bent less (a shallow bend, S-399) where the build's move
        # onto the wall would drop it, read along the Prop's own normal as the build casts.
        rel = corners[:, None, :] - q[None, :, :]
        close = np.hypot(rel[..., 0], rel[..., 1]) <= WALL_TURN_NEAR
        depth = -np.einsum("cqk,qk->cq", rel, m)
        bend = m @ n
        behind = np.where(bend < 0.5, depth > WALL_FLUSH, depth > BEND_DEPTH * bend)
        return bool((close & behind).any())

    def wall_gap(self, plan: np.ndarray) -> float:
        """The least distance (u) from a plan polygon's edges to the room's wall faces, each read
        as a stretch of wall ``WALL_STEP`` long through its middle: negative where the plan is
        in a wall, inf with no wall face near (S-357-Req-1)."""
        if not len(self.wall_xy):
            return math.inf
        plan = np.asarray(plan, dtype=np.float64)
        pts = []
        for a, b in zip(plan, np.roll(plan, -1, axis=0)):
            k = max(1, int(math.ceil(float(np.hypot(*(b - a))) / EDGE_STEP)))
            pts.append(a + (b - a) * (np.arange(k)[:, None] / k))
        pts = np.vstack(pts)
        reach = WALL_STEP + HANG_WALL_GAP
        lo, hi = pts.min(axis=0) - reach, pts.max(axis=0) + reach
        k = np.nonzero(((self.wall_xy >= lo) & (self.wall_xy <= hi)).all(axis=1))[0]
        if not len(k):
            return math.inf
        xy, n = self.wall_xy[k], self.wall_n[k]
        rel = pts[:, None, :] - xy[None, :, :]
        off = np.einsum("pqk,qk->pq", rel, n)
        along = np.abs(rel[..., 0] * -n[:, 1] + rel[..., 1] * n[:, 0]) - WALL_STEP / 2
        # Beside a face's stretch, the distance to its end; behind it, past its end, nothing.
        # More than ``WALL_STEP`` behind a face is past the wall, not in it: the far side of a
        # spur of wall the room wraps round (cave seed 2's room_4, its faces 8 u behind).
        d = np.where(along <= 0, off, np.hypot(off, along))
        d = np.where(off < -WALL_STEP, np.inf, d)
        return float(d.min())

    def on_floor_plans(self, plan: np.ndarray) -> bool:
        """Whether a plan polygon lies on the context's ``floor_plans`` (their union): every
        point along its edges, ``EDGE_STEP`` apart, in one of them."""
        plan = np.asarray(plan, dtype=np.float64)
        pts = []
        for a, b in zip(plan, np.roll(plan, -1, axis=0)):
            k = max(1, int(math.ceil(float(np.hypot(*(b - a))) / EDGE_STEP)))
            pts.append(a + (b - a) * (np.arange(k)[:, None] / k))
        pts = np.vstack(pts)
        on = np.zeros(len(pts), bool)
        for fp in self.ctx.floor_plans:
            on |= _polygon_distance(pts[:, 0], pts[:, 1], fp) <= 1e-6
            if on.all():
                return True
        return bool(on.all())

    def plan_of(self, x: float, y: float, yaw: float, w: float, d: float, outline=None) -> np.ndarray:
        """A blocking floor Prop's plan polygon: its mesh outline when measured (task 23), else
        its rectangle's corners."""
        yaw = float(yaw) % (2 * math.pi)
        if outline is not None:
            return self.outline_at(x, y, yaw, outline)
        return _SiteBounds.corners(x, y, yaw, w, d)

    def spaced(self, x: float, y: float, yaw: float, w: float, d: float, group: Optional[int],
               plans: np.ndarray, outline=None) -> bool:
        """A blocking floor Prop's plan keeps ``BLOCKING_GAP`` off every other blocking floor
        Prop's plan (its own Group's members excepted), or the gaps nearer shut no pocket: with
        them closed (each pair's hull in the way, on top of ``plans``, every blocking plan with
        this one) ``_pockets`` finds none. Plans that nearly touch are no exception: a model's
        body can stand well inside its plan (task 21: two rocks' plans 1.2 u apart, their
        bodies further, by a wall). Plans never overlap (``occupied``), so a gap is the least
        distance from a corner of one to the other."""
        if not self.plans:
            return True
        mine = self.plan_of(x, y, yaw, w, d, outline)
        seams = []
        for plan, g in self.plans:
            if group is not None and g == group:
                continue
            gap = min(float(_polygon_distance(mine[:, 0], mine[:, 1], plan).min()),
                      float(_polygon_distance(plan[:, 0], plan[:, 1], mine).min()))
            if gap < BLOCKING_GAP - 0.01:
                seams.append(plan)
        if not seams:
            return True
        shut = plans.copy()
        for plan in seams:
            shut |= _in_polygon(self.gx, self.gy, _hull(np.vstack([mine, plan])))
        return not self._pockets(shut).any()

    def _faces(self) -> List[_Face]:
        walls = self.ctx.walls
        if not walls:
            return []
        out = []
        for k, w in enumerate(walls):
            floor = self._floor_in_front(w)
            if floor is None or w.bottom > floor + 1.0:      # no floor before it, or a lintel
                continue
            dist = [_rect_dist(w.x, w.y, d.clear) for d in self.ctx.doors if d.clear]
            near = min(dist, default=1e9)
            n = np.array([w.nx, w.ny])
            p, m = self._walls_near(w.x, w.y, 8.0, n)
            d2 = np.hypot(p[:, 0] - w.x, p[:, 1] - w.y)
            turn = (d2 <= 8.0) & (m @ n < 0.5)
            out.append(_Face(w, floor, near < FRAME, bool(turn.any()), FRAME <= near <= 16.0))
        return out

    def frame(self) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
        """The room's own axes, for laying lights out as a set (task 22): (centre, axes as rows,
        half-extents along them), the first axis the longer. The axes follow its walls (the
        normals' angle modulo a quarter turn), the centre and extents the wall faces' reach
        along them. None for a room with no walls."""
        if hasattr(self, "_frame"):
            return self._frame
        walls = self.ctx.walls
        self._frame = None
        if len(walls) >= 3:
            n = np.array([(w.nx, w.ny) for w in walls])
            p = np.array([(w.x, w.y) for w in walls])
            phi = np.arctan2(n[:, 1], n[:, 0])
            th = 0.25 * math.atan2(float(np.sin(4 * phi).sum()), float(np.cos(4 * phi).sum()))
            th = _frame_angle(phi, th)
            axes = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])
            loc = (p - p.mean(axis=0)) @ axes.T
            lo, hi = loc.min(axis=0), loc.max(axis=0)
            centre = p.mean(axis=0) + ((lo + hi) / 2) @ axes
            half = (hi - lo) / 2
            if half[1] > half[0]:
                axes, half = np.array([axes[1], -axes[0]]), half[::-1].copy()
            self._frame = (centre, axes, half)
        return self._frame


# ---------------------------------------------------------------------------
# Choosing a model
# ---------------------------------------------------------------------------


class _Chooser:
    """Models by (kind, Mount filled, Set), and the room's culture and condition as they bind.

    **Condition** (archive decision 25): a room's Props never mix ``ruined`` and ``pristine``.
    The first Prop placed with either binds the room to it, so the choice falls on the room's
    own stream with no draw of its own; ``unknown`` goes with either. With every model
    ``unknown`` nothing is filtered and the draws are the same as without the rule.

    **Packs** (S-509-Req-4): a model of a later pack (``Model.rank``) is taken only where no
    earlier pack's will do for the kind asked, at its Mount, in any of the room's Sets. "Will
    do" is after the room's own filters: its condition, the looks it requires or excludes, the
    looks it prefers (a later pack's preferred look beats an earlier pack's plain one) and the
    line's ``fit``. So the pack's rank stands over the Sets' order: a neutral accepted piece is
    taken before a stand-in of the room's culture. Where the earlier pack's models find no
    spot, its smaller ones are tried and then a later pack's (:meth:`smaller`,
    :meth:`lower`), so a room does not lose a line to the preference. With one pack every rank
    is the same and the rule does nothing."""

    def __init__(self, catalogue: Catalogue, rules: DecorRules, ctx: RoomContext, rng: random.Random):
        self.rules = rules
        self.rng = rng
        self.sets = rules.sets.sets_for(ctx.zone_type, ctx.race, ctx.theme)
        # The room's tags filter which models fill a need (rule design change 2): a model whose
        # look the room excludes, or that lacks a look the room requires, is left out; one with
        # a look the room prefers is drawn before the rest of its Set's.
        self.looks = _room_looks(getattr(ctx, "tags", ()))
        # A theme with a Set of its own (sets.toml ``[themes]``, S-509-Req-5) has a pack with
        # several models of a kind, looked over in pictures. Its lines mix them
        # (:meth:`another`), and its rock floor takes a runner of hides from any pack (:meth:`runner`).
        self.own_set = bool(rules.sets.themes.get(ctx.theme))
        self.used: List[str] = []
        self.condition: Optional[str] = None
        #: Kinds a room holds at most once (rules ``once``, task 22) and those it holds.
        self.once = frozenset(getattr(rules, "once", ()))
        self.taken: set = set()
        self.by: Dict[Tuple[str, str, str], List[Model]] = {}
        #: The runners (``RUNNER``), kept apart from the rugs: only a throne's court lays one.
        self.runners: List[Model] = []
        # A Site stands on open ground the wilderness gate judges: only models its screen
        # takes (the catalogue's ``open_ground``, measured once by prop_catalogue.py screen).
        site = ctx.source == "site"
        # Under a ceiling, no blunt column: it stands nowhere there (S-366-Req-1), so a line
        # draws a stalagmite that stands free.
        roofed = ctx.ceiling is not None
        for key in sorted(catalogue.models):
            m = catalogue.models[key]
            t = m.tags
            if t.use != "yes" or m.animation == "skeletal" or t.set not in self.sets:
                continue
            if site and m.open_ground is not True:
                continue
            if roofed and t.mount == "floor" and _blunt_column(m):
                continue
            if self.looks.active and not self.looks.ok(_model_looks(m)):
                continue
            if t.kind == "rug" and RUNNER in m.key:
                self.runners.append(m)
                continue
            self.by.setdefault((t.kind, t.mount, t.set), []).append(m)

    def runner(self, raw_rock: bool) -> Optional[Model]:
        """The runner of the room's own culture, else a neutral one; None where no pack has one.
        In raw rock a runner of hides is taken first (``HIDE``); in a warren, before a cloth one
        of an earlier pack, as a preferred look is."""
        pools = []
        for i, s in enumerate(self.sets):
            pool = [m for m in self.runners if m.tags.set == s and self.fits(s) and self.suits(m)]
            if pool:
                if self.own_set and raw_rock:
                    pool = [m for m in pool if HIDE in m.key] or pool
                rank = min(m.rank for m in pool)
                miss = self.own_set and raw_rock and not any(HIDE in m.key for m in pool)
                pools.append((miss, rank, i, [m for m in pool if m.rank == rank]))
        if not pools:
            return None
        pool = min(pools, key=lambda p: p[:3])[3]
        hides = [m for m in pool if (HIDE in m.key) == raw_rock]
        return self.rng.choice(hides or pool)

    def fits(self, s: str) -> bool:
        return all(self.rules.sets.may_share(s, u) for u in self.used)

    def suits(self, m: Model) -> bool:
        """The model's condition goes with the room's (``unknown`` with any)."""
        c = m.tags.condition
        return c == UNKNOWN or self.condition is None or c == self.condition

    def choose(self, kinds: Sequence[str], mount: str, fit=None) -> Optional[Model]:
        """A model of the first kind that has one, drawn by how often stock places each. ``fit``:
        only models it passes, where any of the kind's does (a corridor's wall light that hangs
        under its walls' tops)."""
        for kind in kinds:
            if kind in self.taken:              # held once, and the room has one
                continue
            pool = self._pool(kind, mount, fit)
            if pool:
                wts = [1.0 + math.log1p(m.placed_total) for m in pool]
                return self.rng.choices(pool, weights=wts)[0]
        return None

    def another(self, model: Model, mount: str) -> Model:
        """The model for a line's next item: in a warren, a fresh draw among the models of
        ``model``'s kind, so three crates in a row are not one crate three times. Elsewhere,
        and where there is only one, ``model``, with no draw."""
        if not self.own_set:
            return model
        pool = self._pool(model.tags.kind, mount)
        return self.rng.choice(pool) if len(pool) > 1 else model

    def _pool(self, kind: str, mount: str, fit=None) -> List[Model]:
        """The models of ``kind`` a draw is made from: one Set's, of one pack's rank. With one
        rank among them, the first Set that has any; else the best by (passes ``fit``, has a
        preferred look, pack rank, Set)."""
        found = []                          # (misses fit, misses the preferred look, rank, set, pool)
        for i, s in enumerate(self.sets):
            if not self.fits(s):
                continue
            pool = [m for mt in MOUNTS_FILLING[mount] for m in self.by.get((kind, mt, s), ())
                    if self.suits(m)]
            if mount == "wall":
                pool = [m for m in pool if not _sunk(m)] or pool
            if not pool:
                continue
            fitting = pool if fit is None else [m for m in pool if fit(m)]
            pool = fitting or pool
            liked = [m for m in pool if self.looks.preferred & _model_looks(m)] if self.looks.preferred else []
            pool = liked or pool
            ranks = {m.rank for m in pool}
            found.append((not fitting, bool(self.looks.preferred) and not liked, min(ranks), i,
                          [m for m in pool if m.rank == min(ranks)], ranks))
        if not found:
            return []
        if len(set().union(*(f[5] for f in found))) == 1:
            return found[0][4]
        return min(found, key=lambda f: f[:4])[4]

    def smaller(self, kinds: Sequence[str], mount: str, than: Model) -> List[Model]:
        """When ``than`` finds no spot: the smallest model of each kind asked for, best kind
        first, each smaller in plan than ``than`` (a stool where a throne won't go), of the
        first pack that has one; then, where a later pack has a model smaller than all of
        those, the smallest."""
        limit = _plan_area(than)
        out, every = [], []
        for kind in kinds:
            if kind in self.taken:
                continue
            pool = [m for s in self.sets if self.fits(s) for mt in MOUNTS_FILLING[mount]
                    for m in self.by.get((kind, mt, s), ()) if _plan_area(m) < limit - 1e-9 and self.suits(m)]
            if pool:
                out.append(min(pool, key=lambda m: (m.rank, _plan_area(m), m.key)))
                every += pool
        out = out[:FALLBACKS]
        if out:
            least = min(every, key=lambda m: (_plan_area(m), m.rank, m.key))
            if _plan_area(least) < min(map(_plan_area, out)) - 1e-9:
                out.append(least)
        return out

    def lower(self, mount: str, than: Model) -> List[Model]:
        """When ``than`` is too tall for the room where it was tried, even at stock's smallest
        scale: the models of its own kind that stand lower at theirs, tallest first (a boss's
        smaller stalagmite where SLCSTALAG404 is over ``HANG_SHARE`` of a low room,
        S-382-Req-2), an earlier pack's before a later one's. A blunt column is not among them under a ceiling (``__init__``)."""
        kind = than.tags.kind
        if kind in self.taken:
            return []
        top = _least_rise(than)
        pool = [m for s in self.sets if self.fits(s) for mt in MOUNTS_FILLING[mount]
                for m in self.by.get((kind, mt, s), ()) if m is not than and self.suits(m)]
        rise = {m.key: _least_rise(m) for m in pool}
        pool = [m for m in pool if rise[m.key] < top - 1e-6]
        return sorted(pool, key=lambda m: (m.rank, -rise[m.key], m.key))

    def bind(self, model: Model) -> None:
        s = model.tags.set
        if s != NEUTRAL and s not in self.used:
            self.used.append(s)
        if self.condition is None and model.tags.condition != UNKNOWN:
            self.condition = model.tags.condition
        if model.tags.kind in self.once:
            self.taken.add(model.tags.kind)

    def most(self, model: Model, n: int) -> int:
        """How many of ``model`` a line may place: one of a kind held once a room."""
        return min(n, 1) if model.tags.kind in self.once else n


# ---------------------------------------------------------------------------
# Placing
# ---------------------------------------------------------------------------

def rock_cap(ctx: RoomContext) -> int:
    """How many rocks and rubble a room holds at most at Sparse and Normal decor: stock's count
    for a room of its reached floor area (``STOCK_ROCKS``, S-366-Req-2)."""
    area = float(np.count_nonzero(ctx.reached)) * ctx.cell * ctx.cell
    return next(n for upto, n in STOCK_ROCKS if area < upto)


def _where(line: Line) -> str:
    f, w, fld = line.where
    return " ".join(x for x in (f, w, fld) if x)


def _what(line: Line) -> str:
    return f"group:{line.group}" if line.group else "|".join(line.kinds)


def _spacing(ctx: RoomContext) -> float:
    return LIGHT_SPACING.get(ctx.zone_type, DEFAULT_LIGHT_SPACING)


def _wall_behind(r: "Room", x: float, y: float):
    """The wall face nearest (x, y) that it stands in front of: ((wx, wy, nx, ny), its distance
    out from that face along its into-room normal), or None with no wall face."""
    if not len(r.wall_xy):
        return None
    rel = np.array([x, y]) - r.wall_xy
    out = (rel * r.wall_n).sum(axis=1)
    d = np.where(out > 0, np.hypot(rel[:, 0], rel[:, 1]), np.inf)
    k = int(np.argmin(d))
    if not np.isfinite(d[k]):
        return None
    return (float(r.wall_xy[k, 0]), float(r.wall_xy[k, 1]), float(r.wall_n[k, 0]), float(r.wall_n[k, 1])), float(out[k])


class _Placer:
    def __init__(self, ctx: RoomContext, rules: DecorRules, catalogue: Catalogue, rng: random.Random,
                 salt: str = ""):
        self.ctx = ctx
        self.rules = rules
        self.rng = rng
        #: Each line's chance and count are drawn on a stream of their own (``_roll``), salted
        #: with the room's (``salt``) and the line's place in its recipe, so what the lines
        #: before it placed can't shift its roll (S-355: a chamber's table finding a spot moved
        #: the crate stack's roll after it, and the dungeon's container share with it).
        self.salt = salt
        self.rolls: Dict[str, int] = {}
        self.room = Room(ctx)
        self.chooser = _Chooser(catalogue, rules, ctx, rng)
        self.out = Decorated(ctx.id, sets=self.chooser.sets)
        self.groups = 0
        #: Rocks and rubble the room may hold (``STOCK_ROCKS``, S-366-Req-2); None: no cap (Dense
        #: decor, a corridor, a Site). ``place`` sets it.
        self.rock_cap: Optional[int] = None
        #: Each placed Prop's ``Size.front`` (by ``id``), so a row or a Group's member faces as it does.
        self.fronts: Dict[int, float] = {}
        #: Set when ``_floor_ok`` turns a model away as too tall for the room's height at a spot
        #: even at stock's smallest scale; Dressing then tries a lower model (S-382-Req-2).
        self.too_tall = False

    # -- state, for Groups' all-or-nothing ---------------------------------------

    def _save(self):
        r = self.room
        return (r.occupied.copy(), r.blocked.copy(), list(r.wall_props), list(r.ceiling_props),
                list(self.chooser.used), len(self.out.props), self.chooser.condition,
                len(r.site.props) if r.site is not None else 0, r.as_read.copy(), len(r.plans),
                r.light_over, list(r.light_levels), set(self.chooser.taken))

    def _restore(self, s) -> None:
        r = self.room
        r.occupied, r.blocked, r.as_read = s[0].copy(), s[1].copy(), s[8].copy()
        del r.plans[s[9]:]
        r.light_over, r.light_levels, self.chooser.taken = s[10], list(s[11]), set(s[12])
        r.wall_props, r.ceiling_props, self.chooser.used, n = list(s[2]), list(s[3]), list(s[4]), s[5]
        self.chooser.condition = s[6]
        del self.out.props[n:]
        if r.site is not None:
            del r.site.props[s[7]:]

    def _outline(self, sz: Size):
        """The plan a floor or raised Prop is read by: in a room its mesh outline when measured
        (task 23); at a Site, and unmeasured, its rectangle (None)."""
        return sz.outline if self.room.site is None else None

    def _prop(self, model: Model, sz: Size, x, y, z, yaw, mount, blocks, step, line: Line, at: str,
              poi=None, group=None, roll: float = 0.0) -> Prop:
        t = model.tags
        p = Prop(model.key, t.kind, t.category, mount, t.set, float(x), float(y), float(z),
                 float(yaw) % (2 * math.pi), sz.scale, sz.w, sz.d, sz.h, sz.below, blocks, step,
                 _where(line), at, poi, group,
                 self._outline(sz) if mount in ("floor", "raised") else None, roll)
        self.fronts[id(p)] = sz.front
        self.out.props.append(p)
        self.chooser.bind(model)
        return p

    # -- floor ------------------------------------------------------------------

    def _floor_ok(self, model: Model, sz: Size, x, y, yaw, allow: Optional[np.ndarray] = None,
                  dressing: bool = False, group: Optional[int] = None, refit: bool = True):
        """(cells, z, blocked mask, blocks, size) if the model can stand here, else None. ``allow``:
        Feature cells it may stand on (a dais); ``dressing``: it may stand in a Throat. ``size`` is
        ``sz``, or its size at the smaller scale that keeps it to ``HANG_SHARE`` of the room's
        height here (S-366-Req-1, S-382-Req-1; ``refit``: whether to try that scale)."""
        r = self.room
        # A blunt column is drawn to meet a ceiling, and nothing stands floor to ceiling.
        if r.ceiling is not None and _blunt_column(model):
            return None
        # Sunk as deep as stock sinks it (S-359-Req-1), in a room: a Site's open-ground screen
        # judged its models standing on their bottom, and an enterable's floor stays its own.
        sink = _foot_sink(sz) if r.site is None and not (model.measured or {}).get("walk_in") else 0.0
        if (sink > 0.0 or r.ctx.source == CORRIDOR) and                 r.wall_gap(r.plan_of(x, y, yaw, sz.w, sz.d, self._outline(sz))) < 0.0:
            # A sunk Prop stands clear of the wall, never in it; so does a corridor's: a
            # winding corridor's walls cross the grid's cells, so a plan on floor cells can
            # still reach into them (S-377: a barrel 0.45 u into a cave tunnel's wall).
            return None
        if r.ctx.floor_plans and not r.on_floor_plans(_SiteBounds.corners(x, y, yaw, sz.w, sz.d)):
            # A winding corridor's floor is its strip, exact: by the cells alone a plan can
            # reach past it where the mesh's wall stands off it (S-439: a bench at a run-out's
            # mouth, 0.55 u off the strip, with no wall face there to stop it).
            return None
        cells = r.rect_cells(x, y, yaw, sz.w, sz.d, 0.25)
        if cells is None:
            return None
        if not r.ok[cells].all() or r.occupied[cells].any():
            return None
        keep = r.keep_dressing if dressing else r.keep
        off = keep[cells] | r.feature[cells]
        if allow is not None:
            off = keep[cells] | (r.feature[cells] & ~allow[cells])
        if off.any() or self._on_feature(x, y, yaw, sz, allow):
            return None
        if r.site is not None and not r.site.fits(x, y, yaw, sz.w, sz.d, group):
            return None
        fl = r.floor[cells]
        if float(fl.max() - fl.min()) > FLAT:
            return None
        # Its bottom on the lowest floor under its plan (just over it: a flat rug would
        # flicker in it), not under the margin round it: that would sink it. In a room the plan
        # is its mesh outline (task 23): a round model's rectangle reaches floor its body doesn't
        # stand over, and stood on that floor's lowest, the body sank into the floor under it.
        outline = self._outline(sz)
        under = r.poly_cells(x, y, r.outline_at(x, y, float(yaw) % (2 * math.pi), outline)) \
            if outline is not None else r.rect_cells(x, y, yaw, sz.w, sz.d)
        under = r.floor[under] if under is not None else fl
        under = under[~np.isnan(under)]
        base = float(under.min() if len(under) else fl.min())
        z = base + sz.below + LIFT - sink
        if r.ceiling is not None:
            ce = r.ceiling[cells]
            ce = ce[~np.isnan(ce)]
            # Every floor Prop shows at most HANG_SHARE of the room's height over it (a
            # stalagmite since S-366-Req-1, the rest since S-382-Req-1: TRTSTONE101 stood 15.6 u
            # under a 16.2 u roof), at a smaller scale than stock's where it must, never under
            # stock's smallest. Read before the roof itself, so one that would meet the roof
            # takes the smaller scale too.
            if len(ce):
                room_h = float(ce.min()) - base
                shown = z + sz.h - base
                if shown > HANG_SHARE * room_h + 1e-6:
                    if not refit or shown <= LIFT or HANG_SHARE * room_h <= LIFT:
                        self.too_tall = True
                        return None
                    scale = sz.scale * (HANG_SHARE * room_h - LIFT) / (shown - LIFT) * (1.0 - 1e-6)
                    if scale < _least_scale(model, sz) - 1e-9:
                        self.too_tall = True        # a lower model may fit (S-382-Req-2)
                        return None
                    return self._floor_ok(model, rescaled(sz, scale), x, y, yaw, allow, dressing, group, False)
            if len(ce) and float(ce.min()) < z + sz.h + 0.5:
                return None
        foot = r.footprint(x, y, yaw, sz.w, sz.d, outline)
        if foot is None:
            return None
        grown, mask = foot
        if r.poi_spot[grown].any():
            return None
        # Over a dais a head or more tall the gate reads the room's floor under it too, open
        # where a stair's lowest steps are under the band: a model sunk into the dais's edge
        # (on a stair's top step) stands in that floor's band and cuts it (task 21: a throne,
        # 192 u^2). Its bottom stays a head over the floor under the dais.
        if _blocking(model) and r.under_dais is not None and \
                r.tall_dais[grown].any() and z - sz.below < r.under_dais + HEAD_HEIGHT + BAND_SLACK:
            return None
        # It's in the way where its top stands more than a step over the floor round it
        # (the gate's band, read from the floor the player stands on, not the Prop's).
        ground = r.floor[grown]
        ground = ground[~np.isnan(ground)]
        low = float(ground.min()) if len(ground) else z
        blocks = _blocking(model) and z + sz.h >= low + STEP_UP - BAND_SLACK
        # At a Site, a top about a step over the ground round it is half in the gate's band
        # and half not: the part out of it reads as ground a player stands on, walled in by
        # the part in it (a pocket cut off, room-decor task 13). Over or under it, clearly.
        if r.site is not None and _blocking(model) and len(ground) and \
                z + sz.h - float(ground.max()) < STEP_UP + SITE_STEP_SLACK and \
                z + sz.h - low > STEP_UP - SITE_STEP_SLACK:
            return None
        blocked, as_read = r.blocked, r.as_read
        if blocks:
            if not dressing and (mask[0] & r.by_lane).any():     # a POI's own dressing may
                return None
            if not r.spaced(x, y, yaw, sz.w, sz.d, group, r.blocked[3] | mask[3], outline):
                return None
            blocked, as_read = r.blocked | mask, r.as_read | mask
            if r.problems(blocked) or r.problems(as_read):
                return None
        return cells, z, (blocked, as_read), blocks, sz

    def _on_feature(self, x, y, yaw, sz: Size, allow: Optional[np.ndarray] = None) -> bool:
        """Whether a floor Prop's plan (its whole w x d, what's seen) comes within ``FEATURE_GAP``
        of a Feature that stands up out of the floor: a plinth, a pillar, a centrepiece
        (S-349-Req-2). A dais is floor raised a step or so, which a Prop may stand on (its line
        or Dressing allowing) or at the foot of; the cells keep a Prop's middle off one it may
        not stand on, as before, and a plinth on a dais still counts."""
        r = self.room
        plan = None
        for k, fp in enumerate(r.feature_plans):
            if fp is None or self.ctx.features[k].get("kind") == "dais":
                continue
            if plan is None:
                plan = _SiteBounds.corners(x, y, float(yaw) % (2 * math.pi), sz.w, sz.d)
            if _plans_meet(plan, fp, FEATURE_GAP):
                return True
        return False

    def _backed(self, model: Model, sz: Size, spots, at: str) -> List[Tuple[float, float, float]]:
        """``spots`` with a ``BACKED_KINDS`` model turned to put its back to a wall where its
        back is within ``BACK_REACH`` of one (S-349-Req-1: a treasure chest by its POI in a
        corner faced the POI, its front to the wall): it faces the nearest wall face's
        into-room normal. Wall spots (``along_wall`` and the rest) face so already; a spot far
        from any wall keeps its facing."""
        r = self.room
        if model.tags.kind not in BACKED_KINDS or at in WALL_AT or not len(r.wall_xy):
            return list(spots)
        out = []
        reach = sz.deep / 2 + BACK_REACH
        for x, y, yaw in spots:
            d = np.hypot(r.wall_xy[:, 0] - x, r.wall_xy[:, 1] - y)
            ahead = (x - r.wall_xy[:, 0]) * r.wall_n[:, 0] + (y - r.wall_xy[:, 1]) * r.wall_n[:, 1] > 0
            d = np.where(ahead, d, np.inf)
            k = int(np.argmin(d))
            if d[k] <= reach:
                yaw = math.atan2(r.wall_n[k, 1], r.wall_n[k, 0]) - sz.front
            out.append((x, y, yaw))
        return out

    def _by_a_light(self, model: Model, mount: str, plan: np.ndarray) -> bool:
        """Whether a seat on the floor with this plan comes within ``SEAT_LIGHT_GAP`` of a
        light's, or a light (on the floor, a wall or the ceiling) with this plan of a seat's
        (S-365-Req-1). Read against the Props placed so far, each by its plan about its origin,
        as ``check`` reads it; a mover (``_Mover``) against the room's Props that stay standing
        (S-384-Req-1)."""
        out = self.out
        seat = model.tags.kind in SEAT_KINDS and mount == "floor"
        light = model.tags.category == "light" and mount in LIT_MOUNTS
        if not (seat or light):
            return False
        for p in out.props:
            if (seat and p.light and p.mount in LIT_MOUNTS) or \
                    (light and p.kind in SEAT_KINDS and p.mount == "floor"):
                if _plans_meet(plan, _SiteBounds.corners(p.x, p.y, p.yaw, p.w, p.d), SEAT_LIGHT_GAP):
                    return True
        return False

    def _put_floor(self, model, sz, spots, step, line, at, allow=None, poi=None, group=None,
                   mount="floor") -> Optional[Prop]:
        for x, y, yaw in self._backed(model, sz, spots, at):
            if self._by_a_light(model, mount, _SiteBounds.corners(x, y, yaw, sz.w, sz.d)):
                continue
            got = self._floor_ok(model, sz, x, y, yaw, allow, step == "dressing", group)
            if got is None:
                continue
            cells, z, blocked, blocks, sz = got
            self.room.occupied[cells] = True
            if self.room.site is not None:
                self.room.site.add(x, y, yaw, sz.w, sz.d, group)
            self.room.blocked, self.room.as_read = blocked
            if blocks:
                self.room.plans.append((self.room.plan_of(x, y, yaw, sz.w, sz.d, self._outline(sz)), group))
            return self._prop(model, sz, x, y, z, yaw, mount, blocks, step, line, at, poi, group)
        return None

    # -- spots ---------------------------------------------------------------------

    def _free(self, allow: Optional[np.ndarray] = None) -> np.ndarray:
        r = self.room
        m = r.ok & ~r.keep & ~r.occupied
        m &= ~r.feature if allow is None else ~(r.feature & ~allow)
        return np.argwhere(m)

    def _noisy(self, cells: np.ndarray, key: np.ndarray, noise: float) -> np.ndarray:
        if not len(cells):
            return cells
        k = key + np.array([self.rng.uniform(0, noise) for _ in range(len(cells))])
        return cells[np.argsort(k, kind="stable")]

    def _axis_yaw(self) -> float:
        return self.rng.choice((0.0, math.pi / 2, math.pi, 3 * math.pi / 2))

    def _door_xy(self, near: Optional[Tuple[float, float]] = None) -> Tuple[float, float]:
        """Where the way in is: the middle of the doors' reached floor. ``near`` (a POI): the
        middle of ONE door's, since the mean of doors on opposite walls is the room's middle and
        gives no side (S-148): the door a player enters the room by, the one whose room is
        shallowest toward the entrance (``Door.depth``, S-151), the nearest the POI among those
        (the first in the context's order on a tie). A door of unknown depth comes after every
        known one, so a context with none known takes the nearest. With no ``near`` (``far_end``):
        the middle of the shallowest doors' reached floor (S-156), every door's where no door has
        a depth."""
        r = self.room
        if near is None:
            shallow, low = None, math.inf
            for d in self.ctx.doors:
                if not d.clear or d.depth is None or d.depth > low:
                    continue
                m = _in_rect(r.gx, r.gy, d.clear) & r.ok
                if not m.any():
                    continue
                if d.depth < low:
                    shallow, low = m, d.depth
                else:
                    shallow = shallow | m
            if shallow is not None:
                return float(r.gx[shallow].mean()), float(r.gy[shallow].mean())
        else:
            best = None
            for d in self.ctx.doors:
                if not d.clear:
                    continue
                m = _in_rect(r.gx, r.gy, d.clear) & r.ok
                if not m.any():
                    continue
                cx, cy = float(r.gx[m].mean()), float(r.gy[m].mean())
                key = (math.inf if d.depth is None else d.depth, math.hypot(cx - near[0], cy - near[1]))
                if best is None or key < best[0]:
                    best = (key, cx, cy)
            if best is not None:
                return best[1], best[2]
        s = np.argwhere(r.entry)
        if not len(s):
            return float(r.gx[r.ok].mean()), float(r.gy[r.ok].mean())
        return float(r.xs[s[:, 0]].mean()), float(r.ys[s[:, 1]].mean())

    def floor_spots(self, at: str, sz: Size, allow=None) -> List[Tuple[float, float, float]]:
        r = self.room
        if at in ("along_wall", "corners", "by_door", "rows"):
            return self.wall_spots_floor(at, sz)
        if at == "on_dais":
            cells = np.argwhere(r.ok & r.dais & ~r.keep & ~r.occupied)
            if not len(cells):
                return self.wall_spots_floor("corners", sz)
            cells = cells[self.rng.sample(range(len(cells)), len(cells))][:TRIES]
            return [(r.xs[i], r.ys[j], self.rng.uniform(0, 2 * math.pi)) for i, j in cells]
        cells = self._free(allow)
        if not len(cells):
            return []
        px, py = r.xs[cells[:, 0]], r.ys[cells[:, 1]]
        if at == "centre":
            cx, cy = float(r.gx[r.ok].mean()), float(r.gy[r.ok].mean())
            cells = self._noisy(cells, np.hypot(px - cx, py - cy), 6.0)[:TRIES]
            return [(r.xs[i], r.ys[j], self._axis_yaw()) for i, j in cells]
        if at == "far_end":
            dx, dy = self._door_xy()
            cells = self._noisy(cells, -np.hypot(px - dx, py - dy), 8.0)[:TRIES]
            return [(r.xs[i], r.ys[j], math.atan2(dy - r.ys[j], dx - r.xs[i]) - sz.front) for i, j in cells]
        # scatter (and anything else on the floor)
        order = self.rng.sample(range(len(cells)), min(len(cells), TRIES * 2))
        return [(r.xs[cells[k, 0]], r.ys[cells[k, 1]], self.rng.uniform(0, 2 * math.pi)) for k in order]

    def _faces(self, at: str) -> List[_Face]:
        faces = [f for f in self.room.faces if not f.door]
        if at == "corners":
            pick = [f for f in faces if f.corner]
            faces = pick or faces
        elif at == "by_door":
            pick = [f for f in faces if f.by_door]
            faces = pick or faces
        return self.rng.sample(faces, len(faces))

    def wall_spots_floor(self, at: str, sz: Size) -> List[Tuple[float, float, float]]:
        out = []
        off = sz.deep / 2 + WALL_GAP
        for f in self._faces(at)[:TRIES * 2]:
            w = f.face
            out.append((w.x + w.nx * off, w.y + w.ny * off, math.atan2(w.ny, w.nx) - sz.front))
        return out

    def _front_of(self, p: Prop) -> float:
        """The way placed Prop ``p``'s model front faces in its own frame (``Size.front``)."""
        return getattr(self, "fronts", {}).get(id(p), 0.0)

    def row_spots(self, prev: Prop, sz: Size) -> List[Tuple[float, float, float]]:
        """Next to ``prev`` across the way it faces (a row), either side, facing as it does.
        After a blocking Prop the gap is ``ROW_GAP_BLOCKING``: two round models a step apart shut
        the floor between their curves off from the room, a pocket in neither one's plan that the
        gate fails (task 14: braziers 1 u apart in a row, 68-76 u^2 each)."""
        pf = self._front_of(prev)
        p_wide, p_deep = (prev.d, prev.w) if abs(math.sin(pf)) < 0.5 else (prev.w, prev.d)
        step = (p_wide + sz.wide) / 2 + (ROW_GAP_BLOCKING if prev.blocks else GAP)
        facing = prev.yaw + pf
        c, s = math.cos(facing), math.sin(facing)
        sides = [1, -1] if self.rng.random() < 0.5 else [-1, 1]
        # keep the back in line with prev's back
        back = (sz.deep - p_deep) / 2
        return [(prev.x - s * step * k + c * back, prev.y + c * step * k + s * back, facing - sz.front)
                for k in sides]

    # -- wall -------------------------------------------------------------------

    def _put_wall(self, model: Model, sz: Size, faces: Iterable[_Face], step, line, at, spacing: float,
                  poi=None, at_z: Optional[float] = None) -> Optional[Prop]:
        """``at_z``: the Prop's origin's height, where its place on the wall is already worked out
        (a throne's banners); else stock's height over the floor before the face."""
        r = self.room
        light = model.tags.category == "light"
        over = sz.over if sz.over is not None and 0.5 <= sz.over <= 40 else \
            WALL_HEIGHT.get(model.tags.category, DEFAULT_WALL_HEIGHT)
        if light and r.light_over is not None:      # the room's one wall-light height
            over = r.light_over
        # Its measured side to the wall, its own reach to that side off the wall (flush;
        # the build then sets it on the wall mesh itself), else stock's distance.
        across = sz.w if sz.side[1] == 0.0 else sz.d          # its depth off the wall
        if sz.back is not None:
            off = sz.back + WALL_FLUSH
        else:
            off = sz.wall if sz.wall is not None and sz.wall <= across + 1.0 else across / 2 + 0.1
        half = (sz.d if sz.side[1] == 0.0 else sz.w) / 2
        turn = math.pi - math.atan2(sz.side[1], sz.side[0])
        for f in faces:
            w = f.face
            level = f.floor
            if light:       # over the level the room's lights use where this floor is near it
                level = next((v for v in r.light_levels if abs(v - f.floor) <= LIGHT_LEVEL), f.floor)
            z = level + over if at_z is None else at_z
            if z + sz.h > w.top - 0.25 or z - sz.below < w.bottom - 0.01:
                continue
            # A tunnel in rock has its cut under the wall's top: hang it wholly below that.
            # Lights keep the height the first one took, so a later face too low is passed by.
            lowered = bool(self.ctx.cut_under) and z + sz.h > w.top - self.ctx.cut_under + 0.05
            if lowered:
                z = w.top - self.ctx.cut_under - sz.h
                if light and r.light_over is not None or z - sz.below < w.bottom - 0.01:
                    continue
            if r.into_a_wall(w, across, half):
                continue
            x, y = w.x + w.nx * off, w.y + w.ny * off
            if r.wall_prop_near(x, y, half, light, spacing):
                continue
            yaw = math.atan2(w.ny, w.nx) + turn
            if light and self._by_a_light(model, "wall", _SiteBounds.corners(x, y, yaw, sz.w, sz.d)):
                continue
            blocks = _blocking(model) and z - sz.below < f.floor + HEAD_HEIGHT and z + sz.h > f.floor + STEP_UP
            blocked, as_read = r.blocked, r.as_read
            if blocks:
                # Its plan about its middle: a model's depth off the wall from its back.
                mid = across / 2 - off
                foot = r.footprint(x + w.nx * mid, y + w.ny * mid, yaw, sz.w, sz.d)
                seen = r.footprint(x, y, yaw, sz.w, sz.d)
                if foot is None or seen is None or r.poi_spot[foot[0]].any():
                    continue
                # Not across a lane of floor the strict reading doesn't join (walk, not in
                # ``before``): whether it is a way through only the gate's own samples tell.
                # A torch over a 3 u gutter between a dais and its wall cut the gutter off
                # (task 14, dungeon seed 11).
                if (foot[1][0] & r.by_lane).any():
                    continue
                blocked, as_read = r.blocked | foot[1], r.as_read | seen[1]
                if r.problems(blocked) or r.problems(as_read):
                    continue
            r.blocked, r.as_read = blocked, as_read
            r.wall_props.append((x, y, half, light))
            if light:
                r.light_over = z - level if lowered else over
                if level not in r.light_levels:
                    r.light_levels.append(level)
            return self._prop(model, sz, x, y, z, yaw, "wall", blocks, step, line, at, poi)
        return None

    # -- ceiling ----------------------------------------------------------------

    def _put_ceiling(self, model, sz, step, line, at) -> Optional[Prop]:
        r = self.room
        if r.ceiling is None:
            return None
        length = sz.h + sz.below
        # A stalactite may hang smaller than stock's size, down to stock's smallest, to keep to
        # HANG_SHARE of the room's height (S-366-Req-1); any other model hangs as it is.
        least = length * (_least_scale(model, sz) / sz.scale if model.tags.kind == STALACTITE else 1.0)
        with np.errstate(invalid="ignore"):
            tall = r.ceiling - r.floor
            room = (tall >= least + HEAD_HEIGHT) & (least <= HANG_SHARE * tall)
        cells = np.argwhere(r.ok & room)
        if not len(cells):
            return None
        stock = sz
        for k in self.rng.sample(range(len(cells)), min(len(cells), TRIES * 2)):
            i, j = cells[k]
            x, y = float(r.xs[i]), float(r.ys[j])
            if any(math.hypot(x - px, y - py) < max(stock.w, stock.d) + 4.0 for px, py in r.ceiling_props):
                continue
            yaw = self.rng.uniform(0, 2 * math.pi)
            # The whole plan hangs over the room's reached floor with head room under it: a
            # long model (GKCHAIN700, 39 u at 0.5) turned toward a wall from a spot near it
            # otherwise runs through the wall (random placement task 1: dungeon seed 0's
            # room_4, 4.4 u through its E wall). A spot is refused after its yaw is drawn,
            # so a Prop that fits draws as it always did.
            plan = r.rect_cells(x, y, yaw, stock.w, stock.d)
            if plan is None or not (r.ok & room)[plan].all():
                continue
            # At most HANG_SHARE of the room's height under its plan long, with head room
            # under it: smaller where it must be (only a stalactite gets here too long).
            low = float(np.nanmin(tall[plan]))
            fit = min(1.0, HANG_SHARE * low / length, (low - HEAD_HEIGHT) / length)
            sz = rescaled(stock, stock.scale * fit) if fit < 1.0 else stock
            # Its whole plan clear of the walls: the grid's cells reach the wall (S-357-Req-1).
            if r.wall_gap(_SiteBounds.corners(x, y, yaw, sz.w, sz.d)) < HANG_WALL_GAP:
                continue
            if self._by_a_light(model, "ceiling", _SiteBounds.corners(x, y, yaw, sz.w, sz.d)):
                continue
            r.ceiling_props.append((x, y))
            # Flush with the ceiling over its spot: its top, or turned over (a model drawn
            # standing: catalogue ``hang``) its bottom, which is then its top (step 348).
            flip = _flipped(model)
            z = float(r.ceiling[i, j]) - (sz.below if flip else sz.h)
            return self._prop(model, sz, x, y, z, yaw, "ceiling", False, step, line, at,
                              roll=math.pi if flip else 0.0)
        return None

    # -- one item of a line ---------------------------------------------------------

    def _item(self, model: Model, line: Line, step: str, prev: Optional[Prop] = None) -> Tuple[Optional[Prop], str]:
        sz = size_of(model)
        mount = line.mount
        if mount == "wall":
            if not self.room.faces:
                return None, "no wall"
            spacing = _spacing(self.ctx) * ROOM_LIGHT_GAP
            faces = self._faces("by_door" if line.at == "by_door" else "on_wall")
            return self._put_wall(model, sz, faces, step, line, line.at, spacing), "no spot"
        if mount == "ceiling":
            if self.room.ceiling is None or np.isnan(self.room.ceiling).all():
                return None, "no ceiling"
            return self._put_ceiling(model, sz, step, line, line.at), "no spot"
        if line.at in ("along_wall", "corners", "by_door", "rows") and not self.room.faces:
            return None, "no wall"
        allow = self.room.dais if line.at == "on_dais" else None
        spots = self.floor_spots(line.at, sz, allow)
        if prev is not None and line.at == "rows":
            spots = self.row_spots(prev, sz) + spots
        return self._put_floor(model, sz, spots, step, line, line.at, allow), "no spot"

    def _rocks(self) -> int:
        """Rocks and rubble (``ROCK_KINDS``) the room holds on its floor so far."""
        return sum(1 for p in self.out.props if p.kind in ROCK_KINDS and p.mount in ("floor", "raised"))

    def _flanked(self) -> bool:
        """Whether a boss's flanking floor lights stand in the room (its Dressing): they are the
        room's floor lights, and a recipe's floor light line (a throne room's row of braziers)
        adds none (S-365-Req-3: fortress seed 2's room_4 stood a row of two braziers by its
        boss's two)."""
        pois = self.ctx.pois
        return any(p.step == "dressing" and p.light and p.mount == "floor" and p.at == "flank" and
                   p.poi is not None and 0 <= p.poi < len(pois) and pois[p.poi].get("purpose") == "boss"
                   for p in self.out.props)

    def spilled(self, line: Line, step: str, factor: float, spill: "_Spilling") -> None:
        """``line`` drawn from the intruder (task 8): its chooser and rules stand in for the
        room's while it is placed; condition and once-a-room kinds carry across both ways."""
        own, rules = self.chooser, self.rules
        spill.chooser.condition, spill.chooser.taken = own.condition, own.taken
        self.chooser, self.rules = spill.chooser, spill.rules
        try:
            self.line(line, step, factor)
        finally:
            self.chooser, self.rules = own, rules
            own.condition, own.taken = spill.chooser.condition, spill.chooser.taken

    def _roll(self, step: str, line: Line) -> random.Random:
        """The stream ``line``'s chance and count are drawn on: the room's salt, the step, the
        line's place in the rules, and how many times the room drew that line before (a
        Dressing line once per POI)."""
        key = f"{step}:{_where(line)}"
        k = self.rolls.get(key, 0)
        self.rolls[key] = k + 1
        return random.Random(f"{self.salt}/roll/{key}/{k}")

    def line(self, line: Line, step: str, factor: float) -> None:
        n = draw_count(line, factor, self._roll(step, line))
        if n <= 0:
            return
        if line.group:
            for _ in range(self._one_of(line, n)):
                self.group(line, self.rules.groups[line.group], step)
            return
        model = self.chooser.choose(line.kinds, line.mount)
        if model is None:
            self.out.drops.append(Drop(step, _where(line), _what(line), "no model"))
            return
        n = self.chooser.most(model, n)
        if self.rock_cap is not None and model.tags.kind in ROCK_KINDS and line.mount in ("floor", "raised"):
            n = min(n, self.rock_cap - self._rocks())
            if n <= 0:
                self.out.drops.append(Drop(step, _where(line), _what(line), ROCK_CAP))
                return
        if model.tags.category == "light" and line.mount == "floor" and self._flanked():
            self.out.drops.append(Drop(step, _where(line), _what(line), FLANKED))
            return
        if model.tags.category == "light" and line.at in SET_AT:
            self.light_set(model, line, step, n)
            return
        prev = None
        for k in range(n):
            if k and model.tags.category in MIXED:
                model = self.chooser.another(model, line.mount)
            got, why = self._item(model, line, step, prev)
            for other in (self.chooser.smaller(line.kinds, line.mount, model) if got is None and why == "no spot"
                          else ()):
                got, why = self._item(other, line, step, prev)
                if got is not None:
                    break
            if got is None:
                self.out.drops.append(Drop(step, _where(line), _what(line), why))
            else:
                prev = got

    def _one_of(self, line: Line, n: int) -> int:
        """How many of a Group line's ``n`` sets the room draws: one of a Group it holds once
        (``DecorRules.one_of``, S-384-Req-2: a lava forge's second forge set dropped as no
        model, its forge held once)."""
        return min(n, 1) if self.rules.one_of(line.group) else n

    def defining(self, line: Line, factor: float) -> None:
        """The room's defining set (module doc): its line's count, at least one while its
        ``factor`` is above 0, each a whole Group or a drop."""
        n = max(draw_count(line, factor, self._roll("group", line)), 1 if factor > 0 else 0)
        for _ in range(self._one_of(line, n)):
            self.group(line, self.rules.groups[line.group], "group", defining=True)

    # -- lights as a set (task 22) -------------------------------------------------------

    def light_set(self, model: Model, line: Line, step: str, n: int) -> None:
        """A light line's ``n`` lights placed as one symmetric set, whole or not at all: on the
        walls in pairs straight across the room or evenly along one wall (a lone light in a
        wall's middle; an odd one out in the middle of an end wall, on the pairs' mirror line);
        in the corners, two opposite corners or all four. A corner set is even: an odd count
        rounds up or down by chance, so the mean is kept. A set with no room drops to the next
        smaller one (smaller models first), never to a lopsided one."""
        corners = line.at == "corners"
        if corners:
            if n % 2:
                n += 1 if self.rng.random() < 0.5 else -1
            n = min(n, CORNERS)
        placed = 0
        if n > 0 and self.room.faces and self.room.frame() is not None:
            models = [model] + self.chooser.smaller(line.kinds, line.mount, model)
            k = n
            while k > 0 and not placed:
                for m in models:
                    if (self._corner_set if corners else self._wall_set)(m, line, step, k):
                        placed = k
                        break
                k -= 2 if corners else 1
        why = "no wall" if not self.room.faces else "no spot"
        for _ in range(n - placed):
            self.out.drops.append(Drop(step, _where(line), _what(line), why))

    def _sides(self) -> Dict[Tuple[int, int], Tuple[np.ndarray, List[_Face]]]:
        """The room's wall faces clear of doors by side: (axis, +1 or -1) is the wall at that
        end of the room's axis, each face with its place along that wall."""
        centre, axes, _half = self.room.frame()
        out: Dict[Tuple[int, int], list] = {}
        for f in self.room.faces:
            if f.door:
                continue
            d = axes @ np.array([f.face.nx, f.face.ny])
            loc = axes @ np.array([f.face.x - centre[0], f.face.y - centre[1]])
            for a in (0, 1):
                side = -1 if d[a] > 0 else 1
                # its into-room normal points back along the axis, from that end's half of the
                # room: a shaped room's inner jog facing the same way is not that end's wall
                # (S-355: warren_kobold_rough room_0's row of three torches took one 98 u off it)
                if abs(d[a]) >= SIDE_ALIGN and loc[a] * side > 0:
                    out.setdefault((a, side), []).append((float(loc[1 - a]), f))
        return {k: (np.array([t for t, _ in v]), [f for _, f in v]) for k, v in out.items()}

    def _wall_patterns(self, k: int, half: np.ndarray):
        """Sets of ``k`` wall spots, each spot (side, place along it, shifts with the set): the
        families in the room's random order, each centred, then shifted along its walls."""
        def even(m: int, a: int) -> List[float]:     # m spots evenly along a wall at an end of axis a
            run = float(half[1 - a])
            return [(i - (m - 1) / 2) * 2 * run / m for i in range(m)]

        fams = []
        if k == 1:
            fams += [[((a, s), 0.0, True)] for a in (0, 1) for s in (1, -1)]
        else:
            m, odd = divmod(k, 2)
            for a in (1, 0):            # pairs straight across the room: its width, its length
                pairs = [((a, s), t, True) for t in even(m, a) for s in (1, -1)]
                if odd:
                    fams += [pairs + [((1 - a, s), 0.0, False)] for s in (1, -1)]
                else:
                    fams.append(pairs)
                    if m >= 2:          # a pair fewer, and the other two walls' middles
                        fams.append([((a, s), t, True) for t in even(m - 1, a) for s in (1, -1)]
                                    + [((1 - a, s), 0.0, False) for s in (1, -1)])
            fams += [[((a, s), t, True) for t in even(k, a)] for a in (0, 1) for s in (1, -1)]
        self.rng.shuffle(fams)
        for shift in SET_SHIFTS:
            for fam in fams:
                if shift and not any(sh for _, _, sh in fam):
                    continue
                yield [(side, t + (shift if sh else 0.0)) for side, t, sh in fam]

    def _wall_set(self, model: Model, line: Line, step: str, k: int) -> bool:
        sz = size_of(model)
        _centre, _axes, half = self.room.frame()
        sides = self._sides()
        spacing = _spacing(self.ctx) * ROOM_LIGHT_GAP
        for pattern in self._wall_patterns(k, half):
            spots = []
            for side, t in pattern:
                if side not in sides:
                    break
                ts, fs = sides[side]
                d = np.abs(ts - t)
                idx = np.nonzero(d <= SET_TOL)[0]
                if not len(idx):
                    break
                spots.append([fs[i] for i in idx[np.argsort(d[idx], kind="stable")]])
            else:
                first = [(s[0].face.x, s[0].face.y) for s in spots]
                if any(math.hypot(a[0] - b[0], a[1] - b[1]) < spacing - 2 * SET_TOL
                       for i, a in enumerate(first) for b in first[i + 1:]):
                    continue
                save = self._save()
                props = []
                for faces in spots:
                    prop = self._put_wall(model, sz, faces, step, line, line.at, spacing)
                    if prop is None:
                        break
                    props.append(prop)
                if len(props) == len(spots) and self._pairs_mirror(pattern, props):
                    return True
                self._restore(save)
        return False

    def _pairs_mirror(self, pattern, props: List[Prop]) -> bool:
        """Whether each pair of a wall set (two spots at one place on opposite walls) stands
        straight across the room: facing each other, each on the other's line out from its
        wall, or each the other's mirror image across the room's middle (S-327: a shaped room's
        inner jog faced the far end wall's light, 20 u from the middle against 53 u, and a set
        read lopsided). Facing is judged on both lines, not by the yaws alone: in a tilted room
        two walls a degree off its axes can face each other with their lights 7 u apart
        sideways (the S-328 forge, mine_delve_ogre_rough room_7)."""
        centre, axes, _half = self.room.frame()
        loc = [axes @ np.array([p.x - centre[0], p.y - centre[1]]) for p in props]
        for i, ((ai, si), ti) in enumerate(pattern):
            for j in range(i + 1, len(pattern)):
                (aj, sj), tj = pattern[j]
                if aj != ai or sj != -si or abs(tj - ti) > 1e-9:
                    continue
                a, b = props[i], props[j]
                facing = (math.cos(a.yaw - b.yaw) < -0.999
                          and all(abs((q.x - p.x) * math.sin(p.yaw) - (q.y - p.y) * math.cos(p.yaw)) <= 2 * SET_TOL
                                  for p, q in ((a, b), (b, a))))
                mirror = math.hypot(loc[i][ai] + loc[j][ai], loc[i][1 - ai] - loc[j][1 - ai]) <= 2 * SET_TOL
                if not (facing or mirror):
                    return False
        # A row along one wall is evenly spaced along it: each spot takes the face nearest it, up
        # to a set tolerance off, so two can drift apart (S-355: warren_kobold_rough room_0's row
        # of three torches stood 35 u and 42 u apart along a bending wall).
        (a0, s0), _t = pattern[0]
        if len(pattern) >= 3 and all(side == (a0, s0) for side, _ in pattern):
            along = np.sort([q[1 - a0] for q in loc])
            if np.ptp(np.diff(along)) > 2 * SET_TOL:
                return False
        return True

    def _corner_set(self, model: Model, line: Line, step: str, k: int) -> bool:
        """Two opposite corners (``k`` 2) or all four, each light near the mirror image of the
        first in the room's axes."""
        sz = size_of(model)
        centre, axes, half = self.room.frame()
        off = sz.w / 2 + WALL_GAP
        quads: Dict[Tuple[int, int], list] = {}
        for f in self.room.faces:   # every wall face, deepest in its corner first: a face
            if f.door:              # turned at the corner itself often leaves no room
                continue
            w = f.face
            x, y = w.x + w.nx * off, w.y + w.ny * off
            u, v = axes @ np.array([x - centre[0], y - centre[1]])
            quads.setdefault((1 if u >= 0 else -1, 1 if v >= 0 else -1), []).append(
                (float(u), float(v), (x, y, math.atan2(w.ny, w.nx))))
        for q in quads.values():        # deepest in the corner first
            q.sort(key=lambda s: -(abs(s[0]) / max(half[0], 1.0) + abs(s[1]) / max(half[1], 1.0)))
        if k >= CORNERS:
            plans = [((1, 1), [(-1, 1), (1, -1), (-1, -1)])]
        else:
            plans = [((1, 1), [(-1, -1)]), ((1, -1), [(-1, -1)])]
            self.rng.shuffle(plans)
        # Each corner's spots where the light stands alone (judged once each, and only when a set
        # could use them: the room check is the cost), then sets of them that mirror.
        alone: Dict[Tuple[Tuple[int, int], int], bool] = {}

        def free(q, i) -> bool:
            if (q, i) not in alone:
                s = quads[q][i][2]
                alone[q, i] = self._floor_ok(model, sz, s[0], s[1], s[2]) is not None
            return alone[q, i]

        for qa, images in plans:
            for ka, (ua, va, spot) in enumerate(quads.get(qa, [])[:CORNER_TRIES]):
                if not free(qa, ka):
                    continue
                rest = []
                for su, sv in images:
                    qi = (qa[0] * su, qa[1] * sv)
                    q = quads.get(qi, [])[:CORNER_TRIES]
                    near = sorted((math.hypot(u - ua * su, v - va * sv), i) for i, (u, v, _s) in enumerate(q))
                    rest.append([q[i][2] for dist, i in near if dist <= CORNER_TOL and free(qi, i)][:3])
                if not all(rest):
                    continue
                save = self._save()
                if self._put_floor(model, sz, [spot], step, line, line.at) is not None and \
                        all(self._put_floor(model, sz, c, step, line, line.at) is not None for c in rest):
                    return True
                self._restore(save)
        return False

    # -- Groups -----------------------------------------------------------------------

    def _draw(self, line: Line, g: Group, step: str, anchor: Optional[Model] = None):
        """The Group's members and models, each member's count drawn (``anchor``: that model
        for the anchor, the members keeping to its culture); None, and a drop, when a member
        has no model. The room's state is left as it was."""
        save = self._save()
        drawn = []
        for m in g.members:
            n = self.rng.randint(*m.count)
            if n <= 0:
                continue
            model = anchor if anchor is not None and not drawn else self.chooser.choose(m.kinds, m.mount)
            if model is None:
                self.out.drops.append(Drop(step, _where(line), _what(line),
                                           f"no model for member {'|'.join(m.kinds)}"))
                self._restore(save)
                return None
            self.chooser.bind(model)            # the members keep to the anchor's culture
            drawn.append((m, model, self.chooser.most(model, n)))
        self._restore(save)
        return drawn

    def group(self, line: Line, g: Group, step: str, defining: bool = False) -> None:
        drawn = self._draw(line, g, step)
        if drawn is None:
            return
        if defining:
            self._defining_group(line, g, step, drawn)
            return
        anchor_m, anchor_model, _ = drawn[0]
        asz = size_of(anchor_model)
        gid = self.groups
        spots = (self._centre_fits(asz) if line.at == "centre"
                 else self.floor_spots(line.at, asz)[:GROUP_TRIES])
        for spot in spots:
            save = self._save()
            a = self._put_floor(anchor_model, asz, [spot], step, line, line.at, group=gid)
            if a is not None and self._members(a, drawn[1:], step, line, gid):
                self.groups += 1
                return
            self._restore(save)
        self.out.drops.append(Drop(step, _where(line), _what(line), "no spot"))

    def _defining_group(self, line: Line, g: Group, step: str, drawn) -> None:
        """A defining set (module doc): its anchor at up to ``TRIES`` spots where its whole plan
        lies on free floor (``_set_spots``), then the anchor kind's smaller models the same way,
        each with its members redrawn to its culture; a member with a count range may stand
        with as few as its low count. S-381: a forge's far end was the free cells nearest the
        far wall, where no forge's plan fits (all 18 drawn lava forge and mine forge sets
        dropped), and a barracks' bunks dropped whole when one more bed found no room in the
        row. A ``far_end`` set none of whose models stands at its far end then tries the rest
        of the free floor, farthest from the way in first, the same way (S-384-Req-3: mine delve
        seed 39 room_3's every far-end spot cut the way between its doors)."""
        anchor_m, first, _ = drawn[0]
        gid = self.groups
        models = [first] + self.chooser.smaller(anchor_m.kinds, anchor_m.mount, first)
        for rest in ((False, True) if line.at == "far_end" else (False,)):
            for k, model in enumerate(models):
                if k or rest:
                    drawn = self._draw(line, g, step, anchor=model)
                    if drawn is None:
                        return
                asz = size_of(model)
                for spot in self._set_spots(line.at, asz, rest):
                    save = self._save()
                    a = self._put_floor(model, asz, [spot], step, line, line.at, group=gid)
                    if a is not None and self._members(a, drawn[1:], step, line, gid, fewer=True):
                        self.groups += 1
                        return
                    self._restore(save)
        self.out.drops.append(Drop(step, _where(line), _what(line), "no spot"))

    def _set_spots(self, at: str, sz: Size, rest: bool = False) -> List[Tuple[float, float, float]]:
        """A defining set's anchor spots: in its arrangement's order, the first ``TRIES`` where
        the anchor's whole plan lies on free floor. ``far_end`` reads the whole free floor,
        farthest from the way in first (its own nearest ``TRIES`` cells all lie by the far
        wall, where a plan as deep as a forge's reaches off the floor); ``rest``: the next
        ``REST_TRIES`` after those (S-384-Req-3)."""
        r = self.room
        free = r.ok & ~r.keep & ~r.occupied & ~r.feature
        if at == "far_end":
            cells = self._free()
            if not len(cells):
                return []
            dx, dy = self._door_xy()
            px, py = r.xs[cells[:, 0]], r.ys[cells[:, 1]]
            cells = self._noisy(cells, -np.hypot(px - dx, py - dy), 8.0)
            spots = ((r.xs[i], r.ys[j], math.atan2(dy - r.ys[j], dx - r.xs[i]) - sz.front) for i, j in cells)
        else:
            spots = iter(self.floor_spots(at, sz))
        out = []
        skip, want = (TRIES, REST_TRIES) if rest else (0, TRIES)
        for x, y, yaw in spots:
            plan = r.rect_cells(x, y, yaw, sz.w, sz.d, 0.25)
            if plan is not None and free[plan].all():
                if skip:
                    skip -= 1
                    continue
                out.append((x, y, yaw))
                if len(out) >= want:
                    break
        return out

    def _centre_fits(self, sz: Size) -> List[Tuple[float, float, float]]:
        """A centre group's anchor spots: of the spots ``floor_spots`` draws near the middle,
        those where its whole plan lies on free floor, not the nearest few whatever their plan
        overlaps (S-355: a box-filled chamber's middle is where its Throats and Spine meet, so
        its 8 nearest free cells all overlapped them and its laid table found no spot). Only
        those near spots: taken from the whole room, a city's centre groups landed wherever
        they fitted (raised Props 0.038 to 0.061 of a city's, over stock's 0.05)."""
        r = self.room
        free = r.ok & ~r.keep & ~r.occupied & ~r.feature
        out = []
        for x, y, yaw in self.floor_spots("centre", sz):
            plan = r.rect_cells(x, y, yaw, sz.w, sz.d, 0.25)
            if plan is not None and free[plan].all():
                out.append((x, y, yaw))
        return out[:GROUP_TRIES]

    def _members(self, a: Prop, drawn, step, line, gid, fewer: bool = False) -> bool:
        """The anchor's members placed; False when one finds no spot. ``fewer`` (a defining
        set): a member stops at the first that finds none once its low count stands."""
        prev = a
        for m, model, n in drawn:
            sz = size_of(model)
            for k in range(n):
                if m.at == "stack":
                    # On the anchor's top: a smaller model of the kinds when this one overhangs
                    # it, and none when nothing fits (a laid table may stand bare; task 14).
                    for pick in [model] + self.chooser.smaller(m.kinds, m.mount, model):
                        got = self._stack(a, pick, size_of(pick), step, line, gid)
                        if got is not None:
                            break
                    continue
                elif m.at == "row":
                    got = self._put_floor(model, sz, self.row_spots(prev, sz), step, line, "row", group=gid)
                    prev = got or prev
                else:
                    got = self._put_floor(model, sz, self._round(a, sz, m.at, k, n), step, line, m.at, group=gid)
                if got is None:
                    if fewer and k >= m.count[0]:
                        break
                    return False
        return True

    def _round(self, a: Prop, sz: Size, at: str, k: int, n: int) -> List[Tuple[float, float, float]]:
        """Spots round the anchor (``round``: facing it, spread about it; ``beside``: at its sides)."""
        out = []
        reach = max(a.w, a.d) / 2 + max(sz.w, sz.d) / 2 + (0.3 if at == "round" else GAP)
        facing = a.yaw + self._front_of(a)
        if at == "beside":
            base = [facing + math.pi / 2, facing - math.pi / 2]
            self.rng.shuffle(base)
            angles = base + [facing + math.pi / 2 + self.rng.uniform(-0.6, 0.6) for _ in range(4)]
            angles += [facing - math.pi / 2 + self.rng.uniform(-0.6, 0.6) for _ in range(4)]
        else:
            start = self.rng.uniform(0, 2 * math.pi)
            angles = [start + 2 * math.pi * (k + t / 4) / max(n, 1) for t in range(4)]
            angles += [self.rng.uniform(0, 2 * math.pi) for _ in range(8)]
        for ang in angles:
            # a footprint's reach along this way (rectangles are wider on the diagonal)
            x, y = a.x + math.cos(ang) * reach, a.y + math.sin(ang) * reach
            yaw = math.atan2(a.y - y, a.x - x) if at == "round" else facing
            out.append((x, y, yaw - sz.front))
        return out

    def _stack(self, a: Prop, model: Model, sz: Size, step, line, gid) -> Optional[Prop]:
        if sz.w > a.w + 0.01 or sz.d > a.d + 0.01:
            return None
        z = a.z + a.h + sz.below + LIFT     # its bottom on the anchor's top
        r = self.room
        if r.ceiling is not None:
            i = int(round((a.x - r.xs[0]) / r.cell))
            j = int(round((a.y - r.ys[0]) / r.cell))
            ce = r.ceiling[i, j]
            if not np.isnan(ce) and ce < z + sz.h + 0.5:
                return None
        jx = self.rng.uniform(-1, 1) * (a.w - sz.w) / 2
        jy = self.rng.uniform(-1, 1) * (a.d - sz.d) / 2
        c, s = math.cos(a.yaw), math.sin(a.yaw)
        x, y = a.x + c * jx - s * jy, a.y + s * jx + c * jy
        yaw = a.yaw + self.rng.uniform(-0.4, 0.4)
        # On a low anchor (a table under a step tall) a stacked model can stand in the gate's
        # band, a step to a head over the floor round it: then it's in the way as a floor Prop
        # is (task 21: a candle on a table narrowed a door's way under the clear width).
        blocks = False
        if _blocking(model):
            foot = r.footprint(x, y, yaw, sz.w, sz.d, self._outline(sz))
            if foot is None:
                return None
            grown, mask = foot
            ground = r.floor[grown]
            ground = ground[~np.isnan(ground)]
            lo = float(ground.min()) if len(ground) else a.z - a.below
            hi = float(ground.max()) if len(ground) else lo
            blocks = z - sz.below < hi + HEAD_HEIGHT and z + sz.h >= lo + STEP_UP - BAND_SLACK
            if blocks:
                if r.poi_spot[grown].any() or (step != "dressing" and (mask[0] & r.by_lane).any()):
                    return None
                blocked, as_read = r.blocked | mask, r.as_read | mask
                if r.problems(blocked) or r.problems(as_read):
                    return None
                r.blocked, r.as_read = blocked, as_read
        return self._prop(model, sz, x, y, z, yaw, "raised", blocks, step, line, "stack", group=gid)

    # -- Dressing -------------------------------------------------------------------

    def dressing(self) -> None:
        for k, poi in enumerate(self.ctx.pois):
            for line in self.rules.dressing_for(poi.get("purpose", "")):
                n = draw_count(line, 1.0, self._roll("dressing", line))
                if n <= 0:
                    continue
                if line.group:              # a Dressing Group: placed round the POI as a recipe's
                    for _ in range(n):
                        self.group(line, self.rules.groups[line.group], "dressing")
                    continue
                model = self.chooser.choose(line.kinds, line.mount)
                if model is None:
                    self.out.drops.append(Drop("dressing", _where(line), _what(line), "no model", k))
                    continue
                behind = line.at == "behind" and line.mount != "wall"
                # The court's fires are the throne's flanking lights. The line is still placed and
                # then taken back, so it draws as it did and no later draw of the room's moves.
                shadow = self._save() if line.at == "flank" and self._court_fires_stand(k) else None
                dropped = len(self.out.drops)
                for t in range(self.chooser.most(model, n)):
                    if behind and self._seats_the_ruler(poi, model) and self._enthrone(k, poi, model, line):
                        continue
                    got, why = self._dress_lower(k, poi, model, line, t, behind)
                    smaller = self.chooser.smaller(line.kinds, line.mount, model)                         if got is None and why == "no spot" else []
                    for other in smaller:
                        got, why = self._dress_lower(k, poi, other, line, t, behind, model)
                        if got is not None:
                            break
                    # A seat behind its POI with no spot behind or beside it, nor a smaller
                    # seat's: anywhere round the POI, as any Dressing (S-365-Req-2).
                    for other in ([model] + smaller if behind and got is None and why == "no spot" else ()):
                        got, why = self._dress(k, poi, other, line, t)
                        if got is not None:
                            break
                    if got is None:
                        self.out.drops.append(Drop("dressing", _where(line), _what(line), why, k))
                if shadow is not None:
                    self._restore(shadow)
                    del self.out.drops[dropped:]
                if behind:
                    self._court(k, poi, line)

    # -- a throne ------------------------------------------------------------------

    def _seats_the_ruler(self, poi: dict, model: Model) -> bool:
        """Is ``model`` the throne of this throne room's boss, the room's focus?"""
        return self.ctx.room_type == "throne" and poi.get("purpose") == "boss" and model.tags.kind == "throne"

    def _enthrone(self, k: int, poi: dict, model: Model, line: Line) -> Optional[Prop]:
        """The throne where the room leads, at its sitter's size, facing the way in: in raw rock
        on the swell of the floor its boss's POI names (S-509-Req-5), else on the room's plinth
        where it has one, else straight behind the POI, as far back as it fits. With the POI on a
        dais or a stage it stays on that top; in a sunken aisle the POI stands on the middle
        line, so this is the walkway's head. None where nothing holds it."""
        sz = size_of(model)
        sz = rescaled(sz, sz.scale * (self.room.ctx.body_height + THRONE_OVER_SITTER) / (sz.h + sz.below))
        px, py = float(poi["x"]), float(poi["y"])
        door = self._door_xy((px, py))

        def facing(x: float, y: float) -> float:
            return math.atan2(door[1] - y, door[0] - x) - sz.front

        seat = self._on_swell(poi, sz, facing) or self._plinth(poi)
        if seat is not None:
            x, y, top = seat
            return self._prop(model, sz, x, y, top + sz.below + LIFT, facing(x, y), "raised", False,
                              "dressing", line, line.at, poi=k)
        ax, ay = self._way_in(poi)
        nearest = sz.d / 2 + PLAYER_HALF_WIDTH
        steps = int((THRONE_REACH - nearest) / THRONE_STEP)
        line_behind = [(px - ax * t, py - ay * t) for t in (nearest + i * THRONE_STEP for i in range(steps, -1, -1))]
        spots = [(x, y, facing(x, y)) for x, y in line_behind]
        allow = None
        fi = poi.get("feature")
        if isinstance(fi, int) and 0 <= fi < len(self.ctx.features) and self.ctx.features[fi].get("kind") == "dais":
            allow = self.room.feature_masks[fi]
            spots = [s for s in spots if self._wholly_on(allow, s, sz)] or spots
        return self._put_floor(model, sz, spots, "dressing", line, line.at, allow, poi=k)

    def _swell(self, poi: dict) -> Optional[int]:
        """The number of the swell of the floor ``poi`` names (raw rock's platform, which has no
        steps), or None."""
        fi = poi.get("feature")
        if not (isinstance(fi, int) and 0 <= fi < len(self.ctx.features)):
            return None
        swell = self.ctx.features[fi]
        return fi if swell.get("kind") == "dais" and not swell.get("steps_side") else None

    def _on_swell(self, poi: dict, sz: Size, facing) -> Optional[Tuple[float, float, float]]:
        """The middle and top of the swell ``poi`` names, where a throne of size ``sz`` stands
        whole on it, else None. Its floor is taken: no other Prop stands in the seat."""
        fi = self._swell(poi)
        if fi is None:
            return None
        swell = self.ctx.features[fi]
        x, y = _middle_of(swell["plan"])
        cells = self.room.rect_cells(x, y, facing(x, y), sz.w, sz.d)
        if cells is None or not self.room.feature_masks[fi][cells].all():
            return None
        self.room.occupied[cells] = True
        return x, y, self.room.ctx.box[2] + float(swell["height"])

    def _wholly_on(self, top: np.ndarray, spot: Tuple[float, float, float], sz: Size) -> bool:
        """Does a Prop of size ``sz`` at ``spot`` stand with its whole plan on the cells ``top``?"""
        cells = self.room.rect_cells(*spot, sz.w, sz.d)
        return cells is not None and bool(top[cells].all())

    def _way_in(self, poi: dict) -> Tuple[float, float]:
        """The way from ``poi`` to the way in, along the room's nearest axis: a throne stands
        square to its room."""
        px, py = float(poi["x"]), float(poi["y"])
        dx, dy = self._door_xy((px, py))
        if abs(dx - px) >= abs(dy - py):
            return (math.copysign(1.0, dx - px), 0.0)
        return (0.0, math.copysign(1.0, dy - py))

    def _plinth(self, poi: dict) -> Optional[Tuple[float, float, float]]:
        """The middle and top of the room's plinth nearest ``poi``, or None."""
        px, py = float(poi["x"]), float(poi["y"])
        found = []
        for feature in self.ctx.features:
            if feature.get("kind") != "plinth":
                continue
            xs, ys = [p[0] for p in feature["plan"]], [p[1] for p in feature["plan"]]
            x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            found.append((math.hypot(x - px, y - py), x, y, self.room.ctx.box[2] + float(feature["height"])))
        return min(found)[1:] if found else None

    # -- a throne's court (S-426 task 7) -------------------------------------------

    def _court(self, k: int, poi: dict, line: Line) -> None:
        """Fires, banners and a runner leading to the throne of a throne room's boss, where one
        stands. A recipe then adds no banner and no rug of its own to what the court laid."""
        if self.ctx.room_type != "throne" or poi.get("purpose") != "boss":
            return
        throne = next((p for p in self.out.props if p.kind == "throne" and p.poi == k), None)
        if throne is None:
            return
        # A stream of its own: the court's draws move no later draw of the room's, so whether
        # the room is bare (and the zone's cap on bare rooms) stays as it was.
        shared, own = self.rng, random.Random(f"{self.salt}/court/{k}")
        self.rng = self.chooser.rng = own
        way = self._way_in(poi)
        swell = self._swell(poi) is not None
        fires = self._court_fires(k, throne, way, line, swell)
        if self._court_banners(k, throne, way, fires, line):
            self.chooser.taken.add("banner")
        if self._court_runner(k, throne, way, line, swell):
            self.chooser.taken.add("rug")
        self.rng = self.chooser.rng = shared

    def _court_fires_stand(self, k: int) -> bool:
        """Do the court's two fires stand by POI ``k``?"""
        return sum(1 for p in self.out.props
                   if p.poi == k and p.at == "flank" and p.kind in COURT_FIRE_KINDS) >= 2

    def _footing(self, throne: Prop) -> Tuple[float, float]:
        """What the throne stands on, as the fires must clear it: half its width (u), and how far
        over the floor round it the throne's foot is."""
        half = max(throne.w, throne.d) / 2
        for feature in self.ctx.features:
            if feature.get("kind") != "plinth" or len(feature.get("plan") or ()) < 3:
                continue
            plan = np.asarray(feature["plan"], dtype=np.float64)
            if _polygon_depth(np.array([throne.x]), np.array([throne.y]), plan)[0] > 0.0:
                half = max(half, float((plan.max(axis=0) - plan.min(axis=0)).max()) / 2)
        r = self.room
        near = r.ok & (np.hypot(r.gx - throne.x, r.gy - throne.y) <= half + COURT_FIRE_REACH / 2)
        foot = throne.z - throne.below
        return half, max(foot - float(np.median(r.floor[near])), 0.0) if near.any() else 0.0

    def _court_fires(self, k: int, throne: Prop, way: Tuple[float, float], line: Line,
                     on_swell: bool = False) -> List[Prop]:
        """Two fires alike, the same way to each side of the throne and at one height, facing the
        way in: the pair, or nothing. Beside a swell of the floor (``on_swell``), where a fire too
        wide finds no level spot, a smaller one stands."""
        model = self.chooser.choose(COURT_FIRE_KINDS, "floor")
        if model is None:
            return []
        pair = self._fire_pair(k, model, throne, way, line)
        if not pair and on_swell:
            for other in self.chooser.smaller(COURT_FIRE_KINDS, "floor", model):
                pair = self._fire_pair(k, other, throne, way, line)
                if pair:
                    break
        return pair

    def _fire_pair(self, k: int, model: Model, throne: Prop, way: Tuple[float, float],
                   line: Line) -> List[Prop]:
        """``_court_fires`` of one ``model``."""
        stock = size_of(model)
        half, rise = self._footing(throne)
        tall = COURT_FIRE_SHARE * (throne.h + throne.below + rise)
        sz = rescaled(stock, stock.scale * tall / (stock.h + stock.below))
        ax, ay = way
        yaw = math.atan2(ay, ax) - sz.front
        nearest = half + max(sz.w, sz.d) / 2 + COURT_FIRE_GAP
        steps = int((max(COURT_FIRE_REACH, nearest + 12.0) - nearest) / COURT_STEP) + 1
        for along in COURT_FIRE_ALONG:
            for i in range(steps):
                side = nearest + i * COURT_STEP
                saved = self._save()
                pair = []
                for hand in (1.0, -1.0):
                    spot = (throne.x + ax * along - ay * side * hand, throne.y + ay * along + ax * side * hand, yaw)
                    got = self._put_floor(model, sz, [spot], "dressing", line, "flank", self.room.dais, poi=k)
                    if got is None:
                        break
                    pair.append(got)
                if len(pair) == 2 and abs(pair[0].z - pair[1].z) <= COURT_LEVEL and pair[0].scale == pair[1].scale:
                    return pair
                self._restore(saved)
        return []

    def _faces_behind(self, throne: Prop, way: Tuple[float, float]) -> List[Tuple[float, float, _Face]]:
        """The wall faces behind the throne that look toward the way in, clear of doors, each with
        how far to the side of the throne it is (u, with a sign) and how far behind it."""
        ax, ay = way
        out = []
        for f in self.room.faces:
            dx, dy = f.face.x - throne.x, f.face.y - throne.y
            behind = -(dx * ax + dy * ay)
            if not f.door and behind > 0.0 and f.face.nx * ax + f.face.ny * ay > 0.5:
                out.append((dy * ax - dx * ay, behind, f))
        return out

    def _court_banners(self, k: int, throne: Prop, way: Tuple[float, float], fires: Sequence[Prop],
                       line: Line) -> List[Prop]:
        """Two banners on the wall behind the throne, set evenly about it, outside its fires and as
        large as their wall is tall: the pair, or nothing."""
        model = self.chooser.choose(("banner",), "wall")
        faces = self._faces_behind(throne, way)
        if model is None or not faces:
            return []
        stock = size_of(model)
        fire_side = max((abs((p.x - throne.x) * way[1] - (p.y - throne.y) * way[0]) + max(p.w, p.d) / 2
                         for p in fires), default=max(throne.w, throne.d) / 2)
        for share in COURT_BANNER_SIZES:
            for spread in COURT_BANNER_SPREAD:
                pair = self._banner_pair(k, model, stock, share, fire_side, spread, faces, line)
                if pair:
                    return pair
        return []

    def _banner_pair(self, k: int, model: Model, stock: Size, share: float, fire_side: float, spread: float,
                     faces: Sequence[Tuple[float, float, _Face]], line: Line) -> List[Prop]:
        """The two banners at ``share`` of their full size, ``spread`` u past their first place to
        each side: each on the nearest wall behind the throne there. Nothing unless both hang."""
        full = stock.h + stock.below
        # How tall the wall behind the throne is: the middle one of its faces' heights.
        tops = [f.face.top - f.floor for _, _, f in faces]
        wall = sorted(tops)[len(tops) // 2]
        tall = max(full, min(COURT_BANNER_SHARE * wall, COURT_BANNER_MOST)) * share
        half = max(stock.w, stock.d) / 2 * tall / full
        side = fire_side + COURT_BANNER_OUT + half + spread
        if side < half + GAP:
            return []                       # the two would run into each other
        found = []
        for hand in (1.0, -1.0):
            near = [(behind, f) for lat, behind, f in faces if abs(lat - side * hand) <= self.room.cell * 2]
            if not near:
                return []
            found.append(min(near, key=lambda bf: (bf[0], abs(bf[1].face.x), abs(bf[1].face.y))))
        if abs(found[0][0] - found[1][0]) > COURT_BANNER_DEPTHS:
            return []
        floor = max(f.floor for _, f in found)
        top = min(f.face.top for _, f in found)
        sz = rescaled(stock, stock.scale * tall / full)
        foot = max(min(floor + COURT_BANNER_FOOT * (top - floor), top - tall - 0.5), floor + HEAD_HEIGHT)
        if foot + tall > top - 0.5:
            return []                       # no room over a head for it
        saved = self._save()
        pair = []
        for _, f in found:
            got = self._put_wall(model, sz, [f], "dressing", line, "on_wall", 0.0, poi=k, at_z=foot + sz.below)
            if got is None:
                self._restore(saved)
                return []
            pair.append(got)
        return pair

    def _court_runner(self, k: int, throne: Prop, way: Tuple[float, float], line: Line,
                      at_foot: bool = False) -> List[Prop]:
        """A runner on the throne's middle line from the foot of what it stands on toward the
        door's end of the room, in lengths laid end to end on flat floor: the longest run of them,
        or on a swell of the floor (``at_foot``) the run that begins at its foot, so it leads to
        the seat; the widest that lies (nearly) as long as any."""
        model = self.chooser.runner(self.ctx.style in RAW_ROCK_STYLES)
        if model is None:
            return []
        stock = size_of(model)
        wide = COURT_RUNNER_SHARE * min(throne.w, throne.d)
        runs = []
        for share in COURT_RUNNER_WIDTHS:
            sz = rescaled(stock, stock.scale * wide * share / stock.wide)
            run = self._runner_run(sz, throne, way, at_foot)
            runs.append((len(run) * sz.deep, sz, run))
        longest = max(length for length, _, _ in runs)
        if not longest:
            return []
        _, sz, run = next(r for r in runs if r[0] >= 0.8 * longest)
        yaw = math.atan2(way[1], way[0]) - sz.front
        laid = []
        for x, y, z, cells in run:
            self.room.occupied[cells] = True
            laid.append(self._prop(model, sz, x, y, z, yaw, "floor", False, "dressing", line, "centre", poi=k))
        return laid

    def _runner_run(self, sz: Size, throne: Prop, way: Tuple[float, float],
                    first: bool = False) -> List[tuple]:
        """The longest run of lengths of a runner of size ``sz`` on the line from the throne toward
        the way in, or the ``first`` one from the throne: (x, y, z, cells) each, from the throne's
        end."""
        ax, ay = way
        yaw = math.atan2(ay, ax) - sz.front
        far = float(np.hypot(self.room.gx - throne.x, self.room.gy - throne.y).max())
        t = max(throne.w, throne.d) / 2 + sz.deep / 2
        best: List[tuple] = []
        run: List[tuple] = []
        while t < far:
            x, y = throne.x + ax * t, throne.y + ay * t
            laid = self._runner_lies(sz, x, y, yaw)
            if laid is not None:
                run.append((x, y) + laid)
                t += sz.deep
            elif run and first:
                break
            else:
                run = []
                t += 1.0
            if len(run) > len(best):
                best = list(run)
        return best

    def _runner_lies(self, sz: Size, x: float, y: float, yaw: float) -> Optional[tuple]:
        """(z, cells) where one length of a runner lies flat at (x, y): all on reached floor that
        is level, on no Feature, under no other Prop and in no wall; else None."""
        r = self.room
        cells = r.rect_cells(x, y, yaw, sz.w, sz.d)
        if cells is None or not r.ok[cells].all() or r.occupied[cells].any() or r.feature[cells].any():
            return None
        floor = r.floor[cells]
        if float(floor.max() - floor.min()) > COURT_RUNNER_FLAT or \
                r.wall_gap(_SiteBounds.corners(x, y, yaw, sz.w, sz.d)) < 0.0 or self._on_feature(x, y, yaw, sz):
            return None
        return float(floor.max()) + sz.below + LIFT, cells

    def _dress_lower(self, k: int, poi: dict, model: Model, line: Line, t: int, behind: bool,
                     within: Optional[Model] = None) -> Tuple[Optional[Prop], str]:
        """``_dress``, and where ``model`` was too tall for the room even at stock's smallest
        scale, the lower models of its kind (``_Chooser.lower``) in turn, tallest first
        (S-382-Req-2: cave seed 7's boss lost its stalagmite, SLCSTALAG404 over ``HANG_SHARE``
        of room_4 at its one stock scale, where a smaller stalagmite stands). ``within``: a
        model too big in plan that this one stands in for; a lower one is smaller in plan too."""
        self.too_tall = False
        got, why = self._dress(k, poi, model, line, t, behind)
        if got is not None or why != "no spot" or not self.too_tall or line.mount == "wall":
            return got, why
        limit = _plan_area(within) if within is not None else math.inf
        for other in self.chooser.lower(line.mount, model):
            if _plan_area(other) >= limit - 1e-9:
                continue
            got, why = self._dress(k, poi, other, line, t, behind)
            if got is not None:
                break
        return got, why

    def _dress(self, k: int, poi: dict, model: Model, line: Line, t: int, behind: bool = False
               ) -> Tuple[Optional[Prop], str]:
        """One item of a POI's Dressing line. ``behind``: only spots within ``BEHIND_SPREAD`` of
        straight behind the POI, seen from its way in (``_behind``)."""
        sz = size_of(model)
        r = self.room
        px, py = float(poi["x"]), float(poi["y"])
        if line.mount == "wall":
            if not r.faces:
                return None, "no wall"
            faces = sorted((f for f in r.faces if not f.door), key=lambda f: math.hypot(f.face.x - px, f.face.y - py))
            return self._put_wall(model, sz, faces[:TRIES * 2], "dressing", line, line.at,
                                  _spacing(self.ctx) * ROOM_LIGHT_GAP, poi=k), "no spot"
        spots, allow = self._dress_spots(poi, sz, line.at, t, model.tags.kind)
        if behind:
            spots = self._behind(poi, spots, sz)
        got = self._put_floor(model, sz, spots, "dressing", line, line.at, allow, poi=k)
        if got is None:     # every ring spot on the walkway: the nearest floor off it
            spots = self._dress_off_way(poi, sz, line.at, t, allow, model.tags.kind)
            got = self._put_floor(model, sz, self._behind(poi, spots, sz) if behind else spots,
                                  "dressing", line, line.at, allow, poi=k)
        return got, "no spot"

    def _behind(self, poi: dict, spots, sz: Size):
        """Of ``spots``, those behind or beside ``poi``, not out in front of it between it and
        the door (S-365-Req-2: a boss at the back wall had its throne out on the floor in front
        of it): no further round from straight behind it, seen from its way in, than
        ``BEHIND_SPREAD``; and where the POI stands at a wall (nearer it than a seat's ring
        reach, so nothing fits behind), beside it along that wall too: a spot no further out
        from that wall than the POI plus half the seat's span and ``WALL_GAP`` (with the door off
        to one side, a spot beside the boss reads well round from behind it)."""
        r = self.room
        px, py = float(poi["x"]), float(poi["y"])
        dx, dy = self._door_xy((px, py))
        ax, ay = px - dx, py - dy
        n = math.hypot(ax, ay)
        if n < 1e-6:
            return list(spots)
        lim = math.cos(math.radians(BEHIND_SPREAD))
        wall = _wall_behind(r, px, py)
        span = max(sz.w, sz.d) / 2
        if wall is not None and wall[1] > span + PLAYER_HALF_WIDTH + r.cell:
            wall = None                     # room behind it: behind it is the spot
        out = []
        for s in spots:
            if (s[0] - px) * ax + (s[1] - py) * ay >= lim * n * math.hypot(s[0] - px, s[1] - py):
                out.append(s)
            elif wall is not None and                     (s[0] - wall[0][0]) * wall[0][2] + (s[1] - wall[0][1]) * wall[0][3] <= wall[1] + span + WALL_GAP:
                out.append(s)
        return out

    def _dress_spots(self, poi: dict, sz: Size, at: str, t: int, kind: str = ""):
        """The floor spots a POI's Dressing of size ``sz`` is tried at (rings round the POI, as
        its ``at`` asks; ``t``: its count on its line), and the Feature cells it may stand on."""
        r = self.room
        px, py = float(poi["x"]), float(poi["y"])
        allow = None
        fi = poi.get("feature")
        if isinstance(fi, int) and 0 <= fi < len(self.ctx.features) and \
                self.ctx.features[fi].get("kind") == "dais":
            allow = r.feature_masks[fi]
        dx, dy = self._door_xy((px, py))
        away = math.atan2(py - dy, px - dx) if math.hypot(px - dx, py - dy) > 1e-6 else 0.0
        reach0 = max(sz.w, sz.d) / 2 + PLAYER_HALF_WIDTH + r.cell
        spots = []
        for ring in range(9):
            reach = reach0 + (ring % 6) * 2.0
            if ring >= 6:                                   # a wall where it asks: round it
                angs = [self.rng.uniform(0, 2 * math.pi) for _ in range(6)]
            elif at == "behind":
                angs = [away + self.rng.uniform(-0.5, 0.5) * (1 + ring * 0.3) for _ in range(3)]
            elif at == "flank":
                side = math.pi / 2 if t % 2 == 0 else -math.pi / 2
                angs = [away + side + self.rng.uniform(-0.4, 0.4) for _ in range(3)]
            else:                                           # beside, round
                angs = [self.rng.uniform(0, 2 * math.pi) for _ in range(4)]
            for ang in angs:
                x, y = px + math.cos(ang) * reach, py + math.sin(ang) * reach
                spots.append((x, y, self._dress_facing(at, kind, x, y, px, py, dx, dy, away) - sz.front))
        return spots, allow

    @staticmethod
    def _dress_facing(at: str, kind: str, x, y, px, py, dx, dy, away) -> float:
        """The way a POI's Dressing at (x, y) faces: a Flank the way the POI does (away + half a
        turn, toward the way in); a seat ``behind`` a POI (a boss's throne) the way in itself, the
        door's middle at (dx, dy), from wherever it found room (S-349-Req-1: off the walkway it
        faced the POI, its back to the door); a ``BACKED_KINDS`` model (a treasure's chest) the
        way in too, its front to the room, not to a POI in a corner (``_backed`` then turns one
        by a wall to back onto it); the rest the POI."""
        if at == "flank":
            return away + math.pi
        if (at == "behind" or kind in BACKED_KINDS) and math.hypot(dx - x, dy - y) > 1e-6:
            return math.atan2(dy - y, dx - x)
        return math.atan2(py - y, px - x)

    def _dress_off_way(self, poi: dict, sz: Size, at: str, t: int, allow, kind: str = ""
                       ) -> List[Tuple[float, float, float]]:
        """Where every ring spot of ``_dress_spots`` failed: free floor off the walkway, nearest
        the POI first, from the rings' nearest reach out to ``DRESS_FAR`` past their farthest.
        A Flank takes its own side of the way in where that side has any. No draws from the
        room's stream, so a room whose rings serve is placed as it was (S-145: an altar on the
        walkway through a room with only its E and W doors got none, every ring spot on it)."""
        r = self.room
        px, py = float(poi["x"]), float(poi["y"])
        cells = self._free(allow)
        cells = cells[~r.keep_dressing[cells[:, 0], cells[:, 1]]] if len(cells) else cells
        if not len(cells):
            return []
        x, y = r.xs[cells[:, 0]], r.ys[cells[:, 1]]
        dist = np.hypot(x - px, y - py)
        reach0 = max(sz.w, sz.d) / 2 + PLAYER_HALF_WIDTH + r.cell
        near = (dist >= reach0) & (dist <= reach0 + 10.0 + DRESS_FAR)
        dx, dy = self._door_xy((px, py))
        away = math.atan2(py - dy, px - dx) if math.hypot(px - dx, py - dy) > 1e-6 else 0.0
        if at == "flank":
            side = away + (math.pi / 2 if t % 2 == 0 else -math.pi / 2)
            own = near & ((x - px) * math.cos(side) + (y - py) * math.sin(side) > 0.0)
            if own.any():
                near = own
        order = np.nonzero(near)[0]
        order = order[np.argsort(dist[order], kind="stable")][:TRIES]
        return [(float(x[i]), float(y[i]),
                 self._dress_facing(at, kind, float(x[i]), float(y[i]), px, py, dx, dy, away) - sz.front)
                for i in order]

    # -- a corridor --------------------------------------------------------------------

    def corridor(self, lines: Sequence[Line], weights: Mapping[str, float],
                 scales: Optional[Mapping[str, int]] = None) -> None:
        """A corridor's Props (S-377). ``lines``: its zone type's corridor recipe, each line drawn
        once for each ``CORRIDOR_AREA`` of reached floor (the remainder by chance, drawn once for
        the corridor), in a room's order: Groups, then single Props, its wall lights first (as many
        as its on_wall light line draws, spread evenly along it and never nearer than
        ``LIGHT_SPACING``), then debris. A zone type with no corridor recipe takes a light every
        ``LIGHT_SPACING`` from the ``every`` light line, and nothing else."""
        area = float(self.room.ok.sum()) * self.room.cell ** 2 / CORRIDOR_AREA
        times = int(area) + (1 if self.rng.random() < area - int(area) else 0) if lines else 0
        factor = weights.get("light", 1.0)
        lit = [ln for ln in lines if ln.mount == "wall" and ln.category == "light"][:1]
        rest = [ln for ln in lines if not (lit and ln is lit[0])]
        groups = [ln for ln in rest if ln.group]
        debris = [ln for ln in rest if not ln.group and ln.category == "debris"]
        single = [ln for ln in rest if not ln.group and ln.category != "debris"]
        for ln in groups:
            for _ in range(times):
                self.line(ln, "group", self.rules.factor(ln, weights, scales))
        if lit:
            n = sum(draw_count(lit[0], self.rules.factor(lit[0], weights, scales), self._roll("prop", lit[0]))
                    for _ in range(times))
            if n:
                self.corridor_lights(lit[0], factor, n)
        elif not lines:
            every = [ln for ln in self.rules.every.lines if ln.mount == "wall" and ln.category == "light"]
            if every and factor > 0:
                self.corridor_lights(every[0], factor, None)
        for step, todo in (("prop", single), ("debris", debris)):
            for ln in todo:
                for _ in range(times):
                    self.line(ln, step, self.rules.factor(ln, weights, scales))

    def corridor_lights(self, line: Line, factor: float, n: Optional[int]) -> None:
        """Wall lights along a corridor from ``line``'s kinds: ``n`` of them (a corridor recipe's)
        spread evenly along it, never nearer than ``LIGHT_SPACING`` (the Weight is in their
        count), of a model that hangs under its walls' tops at its own height where any does (a
        torch stock hangs at 16.8 u never lit a 14.8 u entry tunnel); None, one every
        ``LIGHT_SPACING`` over ``factor``, of any model of the kind, as before S-377 (a city's:
        archive follow-up)."""
        faces = [f for f in self.room.faces if not f.door]
        tallest = max((f.face.top - f.floor for f in faces), default=0.0)

        def fit(m: Model) -> bool:
            sz = size_of(m)
            over = sz.over if sz.over is not None and 0.5 <= sz.over <= 40 else \
                WALL_HEIGHT.get(m.tags.category, DEFAULT_WALL_HEIGHT)
            return over + sz.h <= tallest - 0.25

        model = self.chooser.choose(line.kinds, "wall", fit if n is not None else None)
        if model is None:
            self.out.drops.append(Drop("prop", _where(line), _what(line), "no model"))
            return
        if not faces:
            self.out.drops.append(Drop("prop", _where(line), _what(line), "no wall"))
            return
        pts = np.array([(f.face.x, f.face.y) for f in faces])
        centred = pts - pts.mean(axis=0)
        axis = np.linalg.svd(centred, full_matrices=False)[2][0] if len(pts) > 1 else np.array([1.0, 0.0])
        along = centred @ axis
        order = np.argsort(along, kind="stable")
        spacing = _spacing(self.ctx) / max(factor, 0.25) if n is None else \
            max(_spacing(self.ctx), float(np.ptp(along)) / n)
        start = float(along[order[0]]) + self.rng.uniform(0, spacing / 2)
        sz = size_of(model)
        placed = 0
        for idx in order:
            if along[idx] < start:
                continue
            if self._put_wall(model, sz, [faces[idx]], "prop", line, line.at, spacing) is not None:
                placed += 1
                if n is not None and placed >= n:
                    break


# ---------------------------------------------------------------------------
# The entry points
# ---------------------------------------------------------------------------

@dataclass
class _Spilling:
    rules: DecorRules
    chooser: _Chooser
    weights: Mapping[str, float]


def stream(ctx: RoomContext, decor_seed: Optional[int] = None) -> random.Random:
    """The room's own random stream: salted with ``decor``, so it draws nothing the room stage
    draws, and keyed by the room, so rooms don't share draws."""
    return random.Random(_salt(ctx, decor_seed))


def _salt(ctx: RoomContext, decor_seed: Optional[int] = None) -> str:
    seed = ctx.seed if decor_seed is None else decor_seed
    return f"decor/{int(seed)}/{ctx.source}/{ctx.id}"


def defining_set(rules: DecorRules, context: RoomContext) -> Optional[Line]:
    """The room's defining set (module doc): its room type's own recipe's first line, when that
    is a Group it always takes; None for any other room, a corridor or a Site."""
    return rules.defining(context.room_type, context.source)


def place(context: RoomContext, rules: Optional[DecorRules] = None, catalogue: Optional[Catalogue] = None,
          control: str = DEFAULT_CONTROL, decor_seed: Optional[int] = None,
          may_be_bare: bool = True, spill: Optional[Spill] = None) -> Decorated:
    """Decorate one room (or Site, or corridor) from its context alone. ``rules`` and
    ``catalogue`` default to the shipped ones; ``control`` is the Decor control (``none``
    places nothing); ``decor_seed`` salts the stream (default: the context's seed).
    ``may_be_bare=False`` places the room in full even when it draws ``bare`` (the draw is
    still made, so the rest of the stream is the same): the build's cap on a zone's bare rooms
    (``generators.builder.decor_for``). ``spill`` (task 8): the room is a host a breach enters,
    and one line in ``SPILL_SHARE`` of its non-light recipe lines comes from the intruder
    (module doc, "Spill"); None, and for a corridor or Site, nothing changes."""
    if rules is None:
        from generators.decor.rules import load_decor
        rules = load_decor()
    if catalogue is None:
        from generators.decor.catalogue import shipped
        catalogue = shipped()
    rng = stream(context, decor_seed)
    p = _Placer(context, rules, catalogue, rng, _salt(context, decor_seed))
    if control == "none":
        return p.out
    if control != "dense" and context.source == "room":
        p.rock_cap = rock_cap(context)
    weights = rules.weights_for(context.zone_type, context.race, context.theme, context.kind,
                                context.room_type, control, context.source)
    if context.source == CORRIDOR:
        p.corridor([ln for recipe in rules.recipe_for(source=CORRIDOR, zone_type=context.zone_type)
                    for ln in recipe.lines], weights, context.scales)
        return p.out
    p.dressing()
    p.out.bare = rng.random() < weights[BARE] and may_be_bare
    first = defining_set(rules, context)
    if first is not None:
        # Its kind's Weights left out (module doc, "Defining set"); the control and Scales kept.
        own = rules.weights_for(context.zone_type, context.race, context.theme, "", context.room_type,
                                control, context.source)
        p.defining(first, rules.factor(first, own, context.scales))
    if p.out.bare:
        return p.out
    lines = [ln for recipe in rules.recipe_for(context.room_type, context.kind, context.source, context.zone_type,
                                               _room_facts(context))
             for ln in recipe.lines if ln is not first]
    groups = [ln for ln in lines if ln.group]
    debris = [ln for ln in lines if not ln.group and ln.category == "debris"]
    single = [ln for ln in lines if not ln.group and ln.category != "debris"]
    sp = None
    if spill is not None and context.source == "room":
        from dataclasses import replace
        them = replace(context, race=spill.race, theme=spill.theme)
        sp = _Spilling(spill.rules, _Chooser(catalogue, spill.rules, them, rng),
                       spill.rules.weights_for(context.zone_type, spill.race, spill.theme, context.kind,
                                               context.room_type, control, context.source))
        off, j, spilled = spill_offset(context, decor_seed), 0, []
    for step, todo in (("group", groups), ("prop", single), ("debris", debris)):
        for ln in todo:
            # A light line stays the host's; so does a Group only the host's layers have.
            if sp is not None and ln.category != "light" and not (ln.group and ln.group not in sp.rules.groups):
                j += 1
                if (j - 1) % SPILL_SHARE == off:
                    spilled.append(f"{step} {_where(ln)} {_what(ln)}")
                    p.spilled(ln, step, sp.rules.factor(ln, sp.weights, context.scales), sp)
                    continue
            p.line(ln, step, rules.factor(ln, weights, context.scales))
    if sp is not None:
        p.out.spill, p.out.spill_sets = tuple(spilled), sp.chooser.sets
    return p.out


#: How many other spots a Prop the build's floor-cut check finds cutting floor is tried at before
#: it drops (S-109-Req-2, ``move_spots``): each costs the build one more cut check.
MOVE_TRIES = 3


def move_spots(context: RoomContext, props: Sequence[Prop], i: int, catalogue: Catalogue,
               salt: str = "", n: Optional[int] = None) -> List[Prop]:
    """Up to ``n`` (default ``MOVE_TRIES``) other spots for ``props[i]`` that its line's arrangement allows, each the
    Prop moved there (S-109-Req-2): the spots placement would try for it (``floor_spots`` on
    its ``at``), in the order a stream keyed by ``salt``, the room and the Prop draws them, each
    one placement takes (``_floor_ok``: on free floor, clear of the room's other Props, keeping
    the room joined) with every other Prop of ``props`` standing where it is. ``props`` are
    the room's Props as placement placed them (each floor Prop's ``x, y`` the middle of its
    plan). A POI's Dressing is tried round its POI (``_dress_spots``, as its line asks), then off
    the walkway as placement tries it (``_dress_off_way``); a scattered Prop at the spots
    ``floor_spots`` draws, then every other free cell (:func:`_rest_of_floor`, S-167-Req-1). A wall
    Prop is tried at the next wall faces its line takes (S-112-Req-2, :func:`_wall_moves`).
    Only a floor or wall Prop on its own is moved here: a Group's member and a stacked Prop
    move with their Group (:func:`group_moves`); a ceiling Prop, or one whose model the
    catalogue lacks, has none ([])."""
    n = MOVE_TRIES if n is None else n
    p = props[i]
    model = catalogue.models.get(p.key)
    dressing = p.step == "dressing"
    pois = context.pois
    if p.mount not in ("floor", "wall") or p.group is not None or model is None or \
            (dressing and not (p.poi is not None and 0 <= p.poi < len(pois))):
        return []
    rng = random.Random(f"decor-move/{salt}/{context.source}/{context.id}/{i}/{p.key}")
    mover = _Mover(context, rng, p, [q for k, q in enumerate(props) if k != i])
    r = mover.room
    for k, q in enumerate(props):
        if k != i:
            _stand(r, q)
    sz = size_of(model)
    if p.mount == "wall":
        return _wall_moves(mover, props, i, model, sz, catalogue, n)
    if dressing:
        t = sum(1 for q in props[:i] if (q.step, q.line, q.poi) == (p.step, p.line, p.poi))
        spots, allow = mover._dress_spots(pois[p.poi], sz, p.at, t, model.tags.kind)
        # Then off the walkway, as placing it does when its rings fail (S-167-Req-1).
        spots = spots + mover._dress_off_way(pois[p.poi], sz, p.at, t, allow, model.tags.kind)
    else:
        allow = r.dais if p.at == "on_dais" else None
        spots = mover.floor_spots(p.at, sz, allow)
        if p.at not in ("along_wall", "corners", "by_door", "rows", "on_dais", "centre", "far_end"):
            spots = spots + _rest_of_floor(mover, spots, allow)
    out: List[Prop] = []
    for x, y, yaw in mover._backed(model, sz, spots, p.at):
        if len(out) >= n:
            break
        if math.hypot(x - p.x, y - p.y) < r.cell:          # where it stood
            continue
        if mover._by_a_light(model, p.mount, _SiteBounds.corners(x, y, yaw, sz.w, sz.d)):
            continue
        got = mover._floor_ok(model, sz, x, y, yaw, allow, dressing)
        if got is None:
            continue
        cells, z, blocked, blocks, fit = got
        r.occupied[cells] = True                            # the next spot not on this one
        out.append(replace(p, x=float(x), y=float(y), z=float(z), yaw=float(yaw) % (2 * math.pi),
                           blocks=blocks, scale=fit.scale, w=fit.w, d=fit.d, h=fit.h, below=fit.below))
    return out


def _rest_of_floor(mover: "_Mover", spots: Sequence[Tuple[float, float, float]], allow=None
                   ) -> List[Tuple[float, float, float]]:
    """A scattered Prop's every other free cell, after the ``floor_spots`` drew (S-167-Req-1:
    a full room's first draws can all be taken), in the mover's stream's order, each at a drawn
    turn. Drawn after the first, so a move those serve is as it was."""
    r = mover.room
    cells = mover._free(allow)
    if not len(cells):
        return []
    took = {(float(x), float(y)) for x, y, _ in spots}
    rest = [k for k in range(len(cells)) if (float(r.xs[cells[k, 0]]), float(r.ys[cells[k, 1]])) not in took]
    order = mover.rng.sample(rest, len(rest))
    return [(r.xs[cells[k, 0]], r.ys[cells[k, 1]], mover.rng.uniform(0, 2 * math.pi)) for k in order]


class _Mover(_Placer):
    """The room and its spots alone, for :func:`move_spots`: no chooser, no draws of its own;
    a spot ``_put_wall`` takes is the Prop being moved (``moving``) moved there. ``standing``:
    the room's Props that stay where they are, which a moved seat keeps ``SEAT_LIGHT_GAP`` off
    the lights of, and a moved light off the seats of (``_by_a_light``, S-384-Req-1)."""

    def __init__(self, ctx: RoomContext, rng: random.Random, moving: Prop, standing: Sequence[Prop] = ()):
        self.ctx, self.rng, self.room, self.groups = ctx, rng, Room(ctx), 0
        self.moving = moving
        self.out = Decorated(ctx.id, props=list(standing))

    def _prop(self, model, sz, x, y, z, yaw, mount, blocks, step, line, at, poi=None, group=None) -> Prop:
        return replace(self.moving, x=float(x), y=float(y), z=float(z), yaw=float(yaw) % (2 * math.pi),
                       blocks=blocks)


def _wall_half(q: Prop, catalogue: Catalogue) -> float:
    """A wall Prop's half-span along its wall, as ``_put_wall`` reads it."""
    m = catalogue.models.get(q.key)
    if m is None:
        return max(q.w, q.d) / 2
    sz = size_of(m)
    return (sz.d if sz.side[1] == 0.0 else sz.w) / 2


def _wall_moves(mover: _Mover, props: Sequence[Prop], i: int, model: Model, sz: Size,
                catalogue: Catalogue, n: int) -> List[Prop]:
    """:func:`move_spots` for a wall Prop (S-112-Req-2): the wall faces its line takes (a POI's
    Dressing the faces nearest its POI, a ``by_door`` line the faces by a door, else every
    wall face, in the mover's stream's order), each where ``_put_wall`` takes it with the
    room's other wall Props standing (their spacing kept, a light at the room's light height)
    and not on the spot it stood at."""
    p = props[i]
    r = mover.room
    if not r.faces:
        return []
    others = [q for k, q in enumerate(props) if k != i and q.mount == "wall"]
    for q in others:
        r.wall_props.append((q.x, q.y, _wall_half(q, catalogue), q.light))
    # Where it stood, as a Prop no other spot may overlap.
    r.wall_props.append((p.x, p.y, _wall_half(p, catalogue), False))
    if p.light:                             # the room's one wall-light height: its own
        here = min(r.faces, key=lambda f: math.hypot(f.face.x - p.x, f.face.y - p.y))
        r.light_over = p.z - here.floor
        r.light_levels = list(dict.fromkeys(q.z - r.light_over for q in others + [p] if q.light))
    if p.step == "dressing":
        poi = mover.ctx.pois[p.poi]
        px, py = float(poi["x"]), float(poi["y"])
        faces = sorted((f for f in r.faces if not f.door),
                       key=lambda f: math.hypot(f.face.x - px, f.face.y - py))[:TRIES * 2]
    else:
        faces = mover._faces("by_door" if p.at == "by_door" else "on_wall")
    spacing = _spacing(mover.ctx) * ROOM_LIGHT_GAP
    out: List[Prop] = []
    for f in faces:
        if len(out) >= n:
            break
        got = mover._put_wall(model, sz, [f], p.step, None, p.at, spacing, poi=p.poi)
        if got is not None:                 # ``_put_wall`` keeps the next spot off this one
            out.append(got)
    return out


def group_moves(context: RoomContext, props: Sequence[Prop], i: int, catalogue: Catalogue,
                salt: str = "", n: Optional[int] = None) -> List[List[Tuple[int, Prop]]]:
    """Up to ``n`` (default ``MOVE_TRIES``) other spots for the whole Group ``props[i]`` is in
    (S-121-Req-1), each the Group's members moved there as (index in ``props``, the member
    moved): the anchor (its first member) at the spots its line's arrangement allows
    (``floor_spots`` on its ``at``, every one, not ``group``'s first ``GROUP_TRIES``: a room
    already full takes few, in the order a stream keyed by
    ``salt``, the room and the Group draws them; not where it stood), every member carried with
    it as one piece (turned by the anchor's turn), a floor member where ``_floor_ok`` takes it
    and a stacked one on the anchor's top as ``_stack`` takes it, with every Prop of ``props``
    outside the Group standing where it is. A spot any member can't take is left out. A Prop
    in no Group, or a Group with a model the catalogue lacks, has none ([])."""
    n = MOVE_TRIES if n is None else n
    gid = props[i].group
    if gid is None:
        return []
    members = [k for k, q in enumerate(props) if q.group == gid and q.mount in ("floor", "raised")]
    if not members or props[members[0]].mount != "floor" or \
            len(members) != sum(1 for q in props if q.group == gid):
        return []
    a = props[members[0]]
    models = {k: catalogue.models.get(props[k].key) for k in members}
    if any(m is None for m in models.values()):
        return []
    rng = random.Random(f"decor-move/{salt}/{context.source}/{context.id}/group{gid}/{a.key}")
    mover = _Mover(context, rng, a, [q for k, q in enumerate(props) if k not in members])
    r = mover.room
    for k, q in enumerate(props):
        if k not in members:
            _stand(r, q)
    dressing = a.step == "dressing"
    asz = size_of(models[members[0]])
    spots = mover.floor_spots(a.at, asz)
    out: List[List[Tuple[int, Prop]]] = []
    for x, y, yaw in spots:
        if len(out) >= n:
            break
        if math.hypot(x - a.x, y - a.y) < r.cell:          # where it stood
            continue
        turn = yaw - a.yaw
        c, s = math.cos(turn), math.sin(turn)
        save = (r.occupied.copy(), r.blocked.copy(), r.as_read.copy(), len(r.plans),
                len(r.site.props) if r.site is not None else 0)
        moved: List[Tuple[int, Prop]] = []
        for k in members:
            q = props[k]
            qx, qy = x + c * (q.x - a.x) - s * (q.y - a.y), y + s * (q.x - a.x) + c * (q.y - a.y)
            qyaw = (q.yaw + turn) % (2 * math.pi)
            sz = size_of(models[k])
            if q.mount == "floor":
                if mover._by_a_light(models[k], "floor", _SiteBounds.corners(qx, qy, qyaw, sz.w, sz.d)):
                    break
                got = mover._floor_ok(models[k], sz, qx, qy, qyaw, None, dressing, gid)
                if got is None:
                    break
                cells, z, blocked, blocks, sz = got
                r.occupied[cells] = True
                if r.site is not None:
                    r.site.add(qx, qy, qyaw, sz.w, sz.d, gid)
                r.blocked, r.as_read = blocked
                if blocks:
                    r.plans.append((r.plan_of(qx, qy, qyaw, sz.w, sz.d, mover._outline(sz)), gid))
            else:                                           # on the anchor's top, as it stood
                base = moved[0][1]
                z = base.z + (q.z - a.z)
                got = _stacked_ok(mover, models[k], sz, base, qx, qy, qyaw, z, q.step)
                if got is None:
                    break
                blocks = got
            moved.append((k, replace(q, x=float(qx), y=float(qy), z=float(z), yaw=float(qyaw), blocks=blocks,
                                     scale=sz.scale, w=sz.w, d=sz.d, h=sz.h, below=sz.below)))
        ok = len(moved) == len(members)
        r.occupied, r.blocked, r.as_read = save[0], save[1], save[2]
        del r.plans[save[3]:]
        if r.site is not None:
            del r.site.props[save[4]:]
        if ok:
            out.append(moved)
            first = moved[0][1]                             # the next spot not on this one
            cells = r.rect_cells(first.x, first.y, first.yaw, first.w, first.d, 0.25)
            if cells is not None:
                r.occupied[cells] = True
    return out


def _stacked_ok(mover: _Mover, model: Model, sz: Size, a: Prop, x: float, y: float, yaw: float, z: float,
                step: str) -> Optional[bool]:
    """Whether a stacked Prop can stand at (x, y, z) on the anchor ``a`` (as ``_stack`` takes
    it: under the ceiling, and where it stands in the gate's band, off a POI's spot and a lane,
    keeping the room joined): None when it can't, else whether it blocks (the room's blocked
    floor then takes its footprint)."""
    r = mover.room
    if r.ceiling is not None:
        i = int(round((a.x - r.xs[0]) / r.cell))
        j = int(round((a.y - r.ys[0]) / r.cell))
        if not (0 <= i < r.ceiling.shape[0] and 0 <= j < r.ceiling.shape[1]):
            return None
        ce = r.ceiling[i, j]
        if not np.isnan(ce) and ce < z + sz.h + 0.5:
            return None
    if not _blocking(model):
        return False
    foot = r.footprint(x, y, yaw, sz.w, sz.d, mover._outline(sz))
    if foot is None:
        return None
    grown, mask = foot
    ground = r.floor[grown]
    ground = ground[~np.isnan(ground)]
    lo = float(ground.min()) if len(ground) else a.z - a.below
    hi = float(ground.max()) if len(ground) else lo
    blocks = z - sz.below < hi + HEAD_HEIGHT and z + sz.h >= lo + STEP_UP - BAND_SLACK
    if blocks:
        if r.poi_spot[grown].any() or (step != "dressing" and (mask[0] & r.by_lane).any()):
            return None
        blocked, as_read = r.blocked | mask, r.as_read | mask
        if r.problems(blocked) or r.problems(as_read):
            return None
        r.blocked, r.as_read = blocked, as_read
    return blocks


def _stand(r: Room, q: Prop) -> None:
    """Reserve a Prop placed elsewhere on ``r``, as placing it there reserves it."""
    if q.mount == "floor":
        cells = r.rect_cells(q.x, q.y, q.yaw, q.w, q.d, 0.25)
        if cells is not None:
            r.occupied[cells] = True
        if r.site is not None:
            r.site.add(q.x, q.y, q.yaw, q.w, q.d, q.group)
    if not q.blocks or q.mount == "ceiling":
        return
    foot = r.footprint(q.x, q.y, q.yaw, q.w, q.d, q.outline if q.mount != "wall" else None)
    if foot is None:
        return
    r.blocked, r.as_read = r.blocked | foot[1], r.as_read | foot[1]
    if q.mount == "floor":
        r.plans.append((r.plan_of(q.x, q.y, q.yaw, q.w, q.d, q.outline), q.group))


def check(context: RoomContext, decorated: Decorated) -> List[str]:
    """Decor's own room check (Req 13.4) on a finished result: with every blocking Prop's
    footprint (grown by the player's half-width) taken out, reached floor stays joined to the
    doors, each door is reached and each POI keeps reached floor near it. [] when it holds."""
    room = Room(context)
    blocked = np.zeros((LAYERS,) + room.shape, bool)
    for p in decorated.props:
        if not p.blocks:
            continue
        foot = room.footprint(p.x, p.y, p.yaw, p.w, p.d, p.outline)
        if foot is None:
            return [f"{p.key} at ({p.x:.0f}, {p.y:.0f}) stands outside the room"]
        blocked |= foot[1]
    return room.problems(blocked)


__all__ = ["CORRIDOR", "Decorated", "Drop", "FRAME", "HEAD_HEIGHT", "LIGHT_SPACING", "PLAYER_HALF_WIDTH",
           "MOVE_TRIES", "POI_REACH", "Prop", "Room", "SITE_MARGIN", "SPILL_SHARE", "STEPS", "Size", "Spill", "check", "place",
           "group_moves", "move_spots", "size_of", "spill_offset", "stream"]
