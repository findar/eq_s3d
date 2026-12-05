# Design — S-246 Lava pools (roadmap step 246)

Written at master `02d5d679`. Verify against the code before working a task.
Requirement: [S-246-Req-1](requirements.md#s-246-req-1). Tasks: [`tasks.md`](tasks.md).

## Today

A room whose Room_Type asks for lava (`forge`: the `lava_forge` hub and arc, and the
`mine_delve` arc's deep end) gets one `RegionSpec(kind="lava")` from
`semantics._add_room_region`: a box 76% of the room each way, from the floor up to
`max(8, 0.18 x height)` above it, so at least 16 u tall. Nothing is built for it: no
surface, no pit, no source. A player walks into an invisible lava box standing on an
ordinary floor ([P-5-5](../../OPEN.md#p-5-5)). `ai/expand._add_regions` puts the same
kind of floor-up box in a room for a plan's `regions` list when no theme placed one.

Water already went the real-world way: a flooded room gets a surface at its water line
(`geometry._add_flood`), and a water column is a waterfall pillar
(`generators/shafts.py`), each read from its region, never from the advisory Room_Type.

## Stock lava (task 1, `scripts/lava_survey.py`)

Read only from `F:\everquest_rof2`. A scan of every `.s3d` for 0x29 region types tagged
`LA...` (`LAN_`, `LA_ZONE`, `LAVA`) found lava in 22 zones; the survey reads the
Classic to PoP ones. The lava surface is every up-facing face with a point just under it
in a lava region. A piece is a connected patch of it on a 2 u grid; the bank is the
solid walkable floor within 12 u of a piece's edge, over its surface; the bed is the
first solid face under the surface; the share is a piece's area over lava plus floor
within 80 u of its middle. Medians per zone, p10/p50/p90 over its pieces:

| Zone | Era | Surface passable | Pools / channels | Width (u) | Bank over lava (u) | Bed under lava (u) | Region under surface (u) | Share | Lava-drawn sides / a fall or seep |
|---|---|---|---|---|---|---|---|---|---|
| soldunga (Solusek's Eye) | Classic | 100% | 6 / 6 | 12 / 26 / 42 | 1 / 24 / 49 | 12 / 15 / 20 | 9 / 14 / 22 | 0.13 / 0.35 / 0.94 | 12 / 2 |
| soldungb (Nagafen's Lair) | Classic | 100% | 10 / 7 | 17 / 38 / 76 | 1 / 16 / 30 | 12 / 15 / 21 | 10 / 17 / 23 | 0.24 / 0.60 / 0.96 | 17 / 5 |
| soltemple (Temple of Solusek Ro) | Classic | 100% | 2 / 2 | 18 / 22 / 37 | 2 / 10 / 16 | 6 / 7 / 8 | 6 / 8 / 11 | 0.17 / 0.27 / 0.36 | 4 / 0 |
| veeshan (Veeshan's Peak) | Kunark | 80% | 13 / 2 | 20 / 124 / 348 | -2 / 4 / 23 | 1 / 5 / 86 | 1 / 6 / 60 | 0.09 / 0.88 / 1.00 | 4 / 7 |
| soldungc (Caverns of Exile) | Luclin | 86% | 28 / 0 | 40 / 84 / 148 | 1 / 3 / 14 | 12 / 30 / 48 | 10 / 16 / 25 | 0.62 / 0.80 / 1.00 | 28 / 0 |
| solrotower (Tower of Solusek Ro) | PoP | 73% | 15 / 4 | 148 / 156 / 320 | 2 / 6 / 27 | 42 / 141 / 141 | 20 / 30 / 42 | 0.46 / 1.00 / 1.00 | 19 / 5 |
| pofire, skyfire, templeveeshan, necropolis, fearplane | outdoor or lakes | | | lava seas and moats 25 to 1850 u wide | | | | | |

What it says for a dungeon room (the Classic three, 33 pieces):

- **The lava is sunk below the floor.** The bank stands 10 to 24 u (p50) over the lava,
  one and a half to four bodies; a few pieces lie flush with the floor (p10 1 u).
- **The surface is a passable sheet** drawn with a lava material (`LAVA001`): the client
  sinks into it. Under it a solid bed lies about 15 u down (soltemple 7 u).
- **The lava region is the lava, not the room:** its top is flush with the surface (0 u
  over it in every zone) and it reaches about 15 u under it, down to the bed.
- **Pools and channels about half and half** (18 pools, 15 channels), 12 to 76 u across.
- **It takes a quarter to three fifths of the floor round it** (share p50 0.27 to 0.60),
  never the whole room in the Classic dungeons; the later zones' lava seas take it all.
- **The sides are drawn as lava or hot rock** (33 of 33), and **7 of 33 have a fall or
  seep** reaching down from over the bank. The rest are fed from nowhere visible.

## The build

One idea: **a lava room's lava is a pit in its floor, and everything about it is read
from its regions.** The Room_Type only asks; the regions are the realised content, as
for water.

### The pool's shape (`semantics.place_lava`)

- **Where:** on the room's plan grid (`room_layouts.RoomGrid`, the one Features stand
  on): floor cells a bank of 1 H in from the walls, off each door's strip, off the grid's
  wall margin, and clear of what's taken (Bridge slots, Features and POIs when an edit adds
  lava to a dressed room); the entrance keeps its Spine (the spawn) clear too. The ways
  stay a corridor wide (`_wide_ways`): with the floor 1 H round the lava and a body from
  the walls taken away, every door joins the same doors and the Core as in the bare room.
  `RoomGrid.doors_stay_joined` must hold too (no pocket cut off) in a room whose bare
  floor passes it. A quarter of the Core stays floor, so the gate's Core-to-Throat walk
  has a start. The pool may reach into a Throat: it lies under the floor, so it is no
  wall there, and the vent stays under a player's waist (below).
- **Which middles:** up to 40 cells drawn over the whole room from those far enough from
  what the lava keeps off for the size tried, widest first, so a cross-shaped room tries
  its arms, not only its crossing.
- **What:** a pool (an ellipse, aspect 1 to 1.6) or, with chance 0.45 (stock's 15 of 33),
  a channel (aspect 3 to 4.5), along whichever axis has the longer free run. Its outline
  is 14 points round the ellipse, each radius jittered by up to 12%, then its convex hull:
  an irregular, natural rim with no straight run.
- **How big:** a share of the room's floor drawn from 0.25 to 0.45 (stock 0.27 to 0.60,
  kept under it so the room stays a room with a pool in it). The largest size up to that
  share that fits is taken, shrinking 15% a try; the narrow way is never under 2 H
  across (stock's narrowest p10 is 12 u). A channel that fits nowhere is tried as a pool.
  A room where even that doesn't fit gets no lava and a `lava_no_room` layout note.
- **How deep:** the surface 1.5 to 3 H under the floor (9 to 18 u for a human: stock
  10 to 24 u), the bed 2.5 H under the surface (15 u: stock 15 u). Never into what lies
  under the room: the bed stays 6 u over the top of any room (and 2 u over any corridor)
  under the pool (each corridor leg read as its own box), shallowing the surface to 1 H
  and the bed to 1 H under it at the least; a middle with less room than that is passed
  over for the next.

### The regions

The lava's own volume only, from the bed up to the surface, as stock's are. A ZON region
is an axis-aligned box, so the hull is cut into strips 3 u deep (along the hull's shorter
plan axis), each strip the widest box inside the hull over its whole depth. Every box is
lava; no floor is under any of them. The first box is `lava_<n>` (so an edit's
`lava_<n>` test for a free id still works), the rest `lava_<n>_<k>`. A pool's regions
are one group: their shared `lava_<n>` stem.

`semantics.settle_floods` (the layout runs it after floors move) re-seats each lava
room's pool on its final floor, and `ai/expand._dress_rooms` re-seats it once more after
the room's walls are drawn and before its Features stand (it knows the Outline then); a
forge room with no pool yet is tried again there.
`room_layouts.apply_features` takes the pools' boxes as taken, so no Feature, POI or
dais stands in the lava, however late Features are re-run (an edit, a resize).

`ai/expand._add_regions` (a plan naming `lava` with no theme to place it) seats a pool the
same way in its room, instead of the floor-up box.

### The mesh (`geometry`)

For each pool (a stem's group), read back from the regions: its rim is the convex hull of
its boxes' plan corners, its surface the boxes' top, its bed their bottom; its room is the
one whose plan holds it with the nearest floor over it.

- **The floor:** every floor triangle of the room (the Box's two, or each Outline Cell's
  fan, relief and all) is clipped against the rim: the parts outside it stay, the part
  inside goes (`_tri_less_rim`: round the triangle, and on meeting the rim round it
  clockwise to the first exit along it, then ear-clipped). Clip points are worked from
  each edge's ends in one order, so two triangles sharing an edge share its points: one
  welded floor with no T-junction against a wall or a neighbour.
- **The sides:** down from the rim (the floor's own clip points along each rim edge, so
  the floor meets them on shared corners) to the bed, in the room's floor material, facing
  into the pit: rock, as stock's hot-rock sides are.
- **The bed:** a solid face over the rim's plan at the bed, the floor material.
- **The surface:** the rim's plan at the surface, `liquid_lava`, `FLAG_PASSABLE` (stock's
  sheet the client sinks into; a `liquid_` name is what the format check allows to be
  passable).
- **The source, a vent:** a rock cone standing in the lava toward the pool's far end (the
  rim point farthest from its middle, 45% of the way out), from the bed to 0.5 H over the
  floor but no more than 2.5 u (under a player's waist, so it is no wall in a Throat), so
  it shows over the rim from across the room; 8 sides, too steep to stand on
  (over 60 degrees). A lava sheet fills its crater, and a crack of lava runs down its side
  facing the pool's middle into the surface (`liquid_lava`, passable, a hair proud of the
  rock). It is the seep and the crack together, and needs no wall or door to stand by.

### What the walk gate reads

- The surface is passable: never floor. The sides and the cone are too steep to stand on.
- The bed lies at least 2.5 H under the floor, past the room's floor band
  (`FLOOR_Z_TOL`, 8 u): it is no room's floor. The agent can fall to it (a one-way
  drop) but never climb back, so it is never in the two-way reach; the room is reached on
  its floor round the pool.
- `check_outline`'s closure test reads only faces wholly in the room's Box, so the floor's
  rim edges have no face beside them there. It holds an edge on or inside a lava pool's
  rim (`semantics.lava_pools`) as it holds a door's or a slot's: the pit's sides close the
  rim below the Box, and the vent's crater and crack stand in the pit. This is the one
  gate change.

### What else changes

- `edits`: adding lava to a room seats a pool and so rebuilds the mesh (`full`, the
  `liquid_lava` material with it), all its boxes recorded, and is refused where no pool
  fits; a room's lava is found under its floor down to the deepest bed
  (`semantics.LAVA_DEEPEST`); taking it out takes every box of the pool, and the material
  when no lava is left (`full`).
- `room_layouts.apply_features` takes the pools' boxes as slots (`semantics.lava_slots`).
- The textures draw `liquid_lava` as any liquid without pack art: its colour, waves.

### Not done here (follow-ups)

- A wall seep, a fall from a crack in the room's wall or a forge's sluice: needs the pool
  against a wall with no door, which the room's Outline decides only later.
- Channels that cross the room under a bridge, or run from wall to wall.
- An emissive lava look in the viewer's GLB.
- A resize (`generators/resize.py`) moves rooms without their regions: water and lava both.
