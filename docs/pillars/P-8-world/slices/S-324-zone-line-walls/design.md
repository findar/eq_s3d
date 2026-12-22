# Design — S-324 Zone line walls (roadmap step 324)

> Requirement: [S-324-Req-1](requirements.md#s-324-req-1). The survey:
> [`scripts/zone_wall_survey.py`](../../../../../scripts/zone_wall_survey.py) (task 1).

The user, 2026-12-06: "we should investigate how everquest handles invisible walls on some zone
lines like the karanas and see about using those at times."

## What stock does

Measured over 36 Classic to Velious outdoor zones shipped as `.s3d` (the Karanas, Qeynos Hills,
East Commons, Butcherblock, Everfrost and 31 more; Commonlands, Misty, Lavastorm, Highpass and
Kithicor ship as `.eqg` in RoF2). Run it with `python scripts/zone_wall_survey.py --plots <dir>`;
the numbers are in task 1's commit.

**One invisible material, everywhere.** All 36 zones have solid faces in `M0000_MDF`: a
material with render method 0 and no bitmap, so the client never draws it, while its faces
carry no passable flag, so they collide. Everfrost adds a second (`M0002_MDF`). No zone hides a
wall any other way (no clear texture, no transparent method).

**A sealed shell round the play area.** The invisible faces make one shell:

- a **lid** over the zone, in all 36 (a median 769 u over the ground, 157 to 1915);
- a **floor** under the terrain, in 35 (a median 192 u under it);
- **sides** standing on the terrain: plumb faces a median 742 u over the ground and sunk a
  median 269 u into it, so they meet the lid and the floor. The ground mesh runs on under them
  uncut.

Where the sides stand (the cells where a wall crosses a player's body beside walkable ground):

- **Across open ground, with the ground going on past (88% of their length).** The terrain
  past the wall is level with the terrain before it. The zone's visible ground runs on outside
  the shell as scenery: a median 76% of the walkable ground is inside it (North Karana 71%,
  about 1100 u of grass and hills to the west and east). This is the Karanas look the user
  named: an open plain that stops at nothing you can see.
- **At a drop (6%)**: a shore or a cliff top (Butcherblock's coast, South Karana, Everfrost).
- **Before a rise (6%)**: the foot of a slope.
- **Up the mountainsides** (31% of all wall length stands off walkable ground): a fence a
  median 40 u up the slope from the last walkable cell and 35 u above it. Butcherblock rings
  every rock massif this way, so a player who climbs a slope the client allows (steeper than
  our 40 degree walk cap) still stops below the ridge.
- **Along both sides of a road through steep ground**: East Karana's canyon up to Highpass,
  Qeynos Hills' road to Blackburrow.

Some shells are a plain box (North, South and West Karana: four straight sides, a flat lid and floor); most
follow the land (Butcherblock, Everfrost, East Commons, the Kunark and Velious zones).

**Zone lines.** A line is a BSP region (a `DRNTP` region type) the client tests the player
against. 125 lines in the 36 zones; 32 stand where there is no open ground (cave mouths,
doorways, water), and the other 93 were read where a player stands:

- **A line in the open sits against the shell.** 63 of the 93 touch a side wall (within one
  8 u cell). 49 of those reach into the play area in front of it, by a median 18 u (8 to 70);
  the rest lie wholly past the wall in the scenery.
- **Two shapes.** A **curtain** along a whole side or a long stretch of it, long and thin
  (North Karana to West Karana 7984 by 552 u; Oasis, North Ro, Swamp of No Hope, Firiona: 24 to
  32 u deep, 1100 to 3000 u long), or a **gate** across a road or pass, a median 32 u by 136 u
  (North Karana to East and South Karana, the Faydark gates).
- **The road goes on past it.** A median 40% of a line's outline touches walkable ground
  outside the play area: the road or pass runs on through the wall as scenery, so the player
  walks up a road that seems to keep going and zones a step before the wall.
- **Tall.** The region reaches a median 164 u over its ground (up to the 388 u the survey
  steps): a jumping or levitating player still zones.
- The wall behind is the backstop: if the zone change lags, the player stands against nothing
  visible instead of walking off the map.

**Maps.** Stock's in-game map of North Karana (`maps/northkarana.txt`) draws only inside the
shell (its lines span x -4503 to 1499; the shell's sides are at -4598 and 1501): the map shows
the play area, not the scenery past the walls.

**GoD-on (`.eqg`).** Of the stock `.ter` zone meshes, 8 have solid faces in a clear texture
(`alpha_c.dds`, `alpha.dds`), and only Discord Tower's stand up as walls. The later zones bound
themselves by terrain, or with placed models, which this survey did not read.

## What we do now

- The wilderness bowl ([`generators/wilderness/bowl.py`](../../../../../generators/wilderness/bowl.py))
  seals a `mountain` edge by slope. It "seals" a `river` edge with an `invisible_wall` that is
  an `APV` region box (a generic volume, not collision), and its gate (`_invisible_wall_faces`)
  drops the ground inside that box from the flood. Nothing in the mesh stops a player there
  (not checked in the client).
- A `zoneline` edge is a flat walkable gap leading off the map, with an `ATP` region on it.
  Nothing stands behind it: the ground ends at the bowl's rim.
- We already write invisible solid faces in two places: stock decor imports a render-method-0
  material as `Boundary.fx` over a clear texture
  ([`generators/decor/stock.py`](https://github.com/findar/eq_s3d/blob/caa17cca/generators/decor/stock.py)), and the ladder's
  slab is `Alpha` over a fully clear texture ([`generators/ladder.py`](../../../../../generators/ladder.py)).
  Neither has been walked into in the client as a wall.
- The walk gate ([`analyzer/traverse.py`](../../../../../analyzer/traverse.py)) tests a wall only
  across a seam (step 83, `_seam_joins`): two floor faces that share a vertex join whatever
  stands on the edge between them. A stock-style wall on uncut ground would not stop its flood.

## When our zones would use invisible walls

"At times": per edge and per place, never everywhere.

1. **A vista edge** (a new edge type beside `mountain`, `river` and `zoneline`): the terrain
   goes on past the play edge as open scenery (a plain, a lake, a valley) for 600 to 1200 u,
   and an invisible side stands on the ground at the play edge, sunk about 250 u and tall to
   the lid. This is the Karanas plain; it gives the open look a mountain rim can't.
2. **A river edge**: the same wall at the water's edge, replacing today's `APV` box, so the
   seal is real collision.
3. **Beside a zone line**: every `zoneline` gap gets a wall across its outer end, and its `ATP`
   region becomes a gate: as wide as the road, about 130 u along it, starting 20 to 70 u in
   front of the wall and running on past it, from the ground to 300 u up. The road and its
   ground go on past the wall as scenery (200 u or more), so the player walks up a road that
   seems to keep going and zones before the wall. A whole open side can take one curtain (a
   region 30 to 60 u deep along the wall) instead.
4. **Up a climbable slope** (Butcherblock): where a mountain rim's slope is under the client's
   climb limit but over our 40 degree cap, a fence about 40 u up the slope, so the rim needn't
   be raised into a cliff. Optional; the slope seal stays the default.
5. **A lid and a floor** over and under the zone (about 770 u over the highest walkable ground,
   200 u under the lowest), whenever a zone has walls, if the client check shows a wall leaks
   without them.

## What a build must learn

| Area | Change | Files |
|---|---|---|
| Edge types | `vista` beside `mountain`, `river`, `zoneline`; the scenery band past a vista or zone line (terrain kept, not walked) | `generators/wilderness/matrix.py`, `synth.py`, `bowl.py` |
| Wall geometry | wall faces (and lid, floor) in one hidden solid material, written into the terrain `.ter`; the ground under them uncut; the `APV` river box retired | `generators/wilderness/bowl.py`, `build.py`, `generators/builder.py` |
| Material | one hidden material: `Boundary.fx` or `Alpha` over a clear texture, whichever the client check shows blocks a player and draws nothing | `generators/textures/library.py`, `analyzer/rof2check.py` |
| Zone line region | the `ATP` box as a gate (or curtain) straddling the wall, 20 to 70 u in front of it, 300 u tall | `generators/wilderness/bowl.py` |
| Walk gate | a hidden solid face blocks a join even across a shared edge (the step 83 wall test run on welded joins, against hidden walls); the bowl gate reads walls from the mesh, not region boxes; the seal check expects the play area to stop at the walls and every zone line reachable in front of one | `analyzer/traverse.py`, `generators/wilderness/bowl.py` |
| Map | outline the play area (inside the walls), not the terrain's edge; draw the zone line at its wall; leave the scenery past it out | `generators/eqmap.py`, `generators/mapview.py`, `generators/mapgeom.py` |
| Sidecar and viewer | `invisible_walls` as polylines with heights, not region boxes; the 3D view can show the hidden faces (off by default) | `generators/builder.py`, `generators/export.py`, `web/src` |
| Zone points | when a line goes to a real zone, its EQEmu `zone_points` row ([P-8-Req-2](../../PLAN.md#p-8-req-2)) | `generators/sqlexport.py` |

**First, a client check** (a human task): a test zone with one wall in each candidate material,
walked into on the local EQEmu server. It settles the material, whether a wall holds without
the lid and floor, and what a player meets at a zone line whose zone change lags.

**Not here**: the GoD-on zones' placed boundary models, and zone lines that go somewhere (one
zone per World, [P-8 DESIGN "Not yet"](../../DESIGN.md#not-yet)).
