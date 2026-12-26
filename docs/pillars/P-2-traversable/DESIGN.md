# P-2 Traversable — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

This is how walkability is made and proven today. It was checked against the code at master `c282884` (2026-12-21, after re-architecture phase 4).

## The agent

[`analyzer/traverse.py`](../../../analyzer/traverse.py) `AgentModel`: 1 u is about 1 foot, a player is about 6 u tall, and Z is up. A
triangle is standable when its slope is at most 40 degrees and a player's height is clear above it. Two standable triangles
connect when they really touch (shared geometry or touching footprints) at matching floor height, within the 3 u
step-up. A seam joins two floors only when no wall stands between them ([step 83](slices/S-83-headroom-seams/tasks.md)).
EQ collision is per triangle ([lessons-learned](../../LESSONS.md#file-formats)), so a walk over the mesh matches what the client does.

## What the gate checks

`validate(zone, spec, check_corridors=True, placed=...)` takes a build's scene (or the path of an
archive, which `scene_of` reads into one), builds a walk surface from the scene's world mesh and
floods it from the safe point.

| Check | Function | Fails when |
|---|---|---|
| Walk surface | `build_walk_surface` | (built once) only floor-wound faces count, so a ceiling never reads as floor. A floor face partly under a low ceiling is cut where the ceiling ends, and no floor counts inside a solid Feature's plan ([step 103](slices/S-103-cut-faces/tasks.md)) |
| Room reach | the flood | a room's floor footprint isn't reached from the safe point |
| Way on | `find_drops` + `layout.one_way_reach` | a room is reached only by a one-way drop and has no way on to a climax: "trapped". A zone may be one way past a point ([step 457](../P-7-engaging/slices/S-457-drops/tasks.md)): the gate floods forward from the entrance and backward from the climax rooms over the reversed links, by the rule the layout keeps its drops by. A zone with no climax keeps the older rule, a way back to the entrance (strong connectivity); with no drop the check is one undirected flood |
| Corridors | continuity and conflicts | a corridor's floor has a gap, or two corridors clash. A water column is judged by its swim: its two floors join through its water, and with the water gone, short of the upper floor or off the lower one it fails ([step 38](slices/S-38-vertical-travel/tasks.md), `tests/test_shafts.py`) |
| Outlines | `check_outline` | a shaped room's floor is walled off, or a Throat (the floor a door needs) is narrow. Two diagonal free cells join when the corner between them clears a body ([step 97](slices/S-97-gate-readings/tasks.md)) |
| Features | `check_features` | a pillar, boulder or dais walls part of the room off. A dais passes when any reached floor is on its top |
| Transitions | `check_transition` | a Seam, Frame or Breach leaves under 2 H of headroom or a narrow way |
| Connectors | `check_connector` | a stair or Bridge isn't climbable or is walled through a room |
| Placed models | [`analyzer/footprints.py`](../../../analyzer/footprints.py) | a Prop, Structure or tree cuts the way (`footprint_cut`), or an Enterable opening is under 8 u wide or high |

A dungeon that passes is then asked whether it is **closed**: can a player standing in it see out of
it ([`analyzer/closed.py`](../../../analyzer/closed.py) `closed_report`,
[step 489](slices/S-489-closed-rooms/archive.md))? It finds every edge that meets no other face, drops
those a wall hides, and looks at the rest from the nearest places a player fits at. It also looks all
round from one place in every room and corridor, which finds a wall that is missing or faces out. A
look that gets through refuses the attempt as an unwalkable one is refused. Three things it leaves alone:

- a slit narrower than 0.3 u, seen from no more than a step away: a dungeon has about eight;
- what is never drawn or is seen through, such as the clear panel of a rail;
- cities, wilderness and outdoor dungeons.

It refused none of 130 first builds over every theme; where it does refuse one, the next draw takes its
place. A drop's floor ends at the wall it comes through, so a player under it sees no open underside. The
check adds about 0.2 s to a 16-room dungeon.

Landscapes (`wilderness`, `outdoor_dungeon`) also run the bowl gate
([`analyzer/bowl_gate.py`](../../../analyzer/bowl_gate.py) `bowl_report` and `outdoor_dungeon_report`). It checks
that nothing falls out of the world, that the Spawn reaches the playable ground, and that every
outdoor-dungeon room is reached from the outdoor Spawn.

## In the pipeline

[`generators/pipeline.py`](../../../generators/pipeline.py) `generate_validated`:

- Each attempt builds into `output/.attempts/<zone>/a<k>/`. An attempt passes when every room is reached, the corridors
  pass, a dungeon is closed and the format check passes. A pass moves into `v<n>/`. A fail is logged to
  `output/validation_failures.jsonl` and removed, so a rejected attempt leaves nothing behind.
- Blame: on a random seed, the pipeline rerolls only the stage it blames: Decor (a new
  `decor_seed`) or the rooms (a new `rooms_seed`), at most twice per World (`MAX_STAGE_REROLLS`). After
  that it tries a fresh `seed`. A pinned seed that fails raises `GenerationFailed`; it is never swapped.
- Budget: at most 8 attempts (`DEFAULT_MAX_ATTEMPTS`), a timeout per zone type (20 s for dungeons
  and cities, 60 s for wilderness and outdoor dungeons), and an overall budget of 240 s (`DEFAULT_BUDGET_S`).
- Partial gate: a decor rebuild re-checks only what changed, against the parent's kept
  result (`shell_report`), and must agree with the full gate.

## Making geometry walkable

- **Routing** ([`generators/routing.py`](../../../generators/routing.py), `geometry.add_corridor` to `_emit_route`): a straight
  corridor for openings in line, a Z-corridor (three legs) for parallel walls, and an L only for a
  real cross-axis pair. The whole rise sits on one leg, so both openings land flush.
- **Grade cap**: room heights come from a breadth-first walk over the room graph, each step capped at
  `run × 0.5` (about 26.6 degrees). `_relax_elevation` then pulls every room into the walkable band of
  all its neighbours, loop edges included, and finishes exactly, so rounding never puts a corridor over its cap
  ([step 270](slices/S-270-relax-residual/tasks.md)). A room's content sink or raise sits on top of its walked floor, within the
  cap ([step 116](slices/S-116-elevation-bias/tasks.md)). A stacked floor folds back off the edge of its Level band so its sink has room
  ([step 124](slices/S-124-stacked-sinks/tasks.md)). Rooms tied by a `level` relation share one bias
  ([step 128](slices/S-128-level-partners/tasks.md)), entering over a stair before a ramp
  ([step 134](slices/S-134-level-groups/tasks.md)). A cave's layout record says `bearing` when its doors sit on the bearing line,
  so the cap's test oracle reads it instead of working it out again ([step 108](slices/S-108-record-bearing/tasks.md)).
- **Ramps** are split into segments that rise at most 2.5 u (`MAX_SEG_RISE`), because the agent
  compares triangle heights and a single-quad ramp reads as a cliff.
- **Stairs** (`StairPlan`): a straight flight or a Switchback (two half-rise flights and one
  landing), with risers of at most 2 u. A long climb rests at landings: it climbs in real flights, with landings as
  wide as the stair and stock-deep between flights in a line ([step 38](slices/S-38-vertical-travel/tasks.md),
  [step 117](slices/S-117-stair-shapes/tasks.md)).
  - Records and maps: the Sidecar's connector record names the stair's shape, flights and
    landings, and the map labels it ([step 71](slices/S-71-stair-records/tasks.md)). The Map's legend has a `stair (by its shape)`
    row, and the in-game map file labels each stair `Stair`, `Switchback`, `Spiral_stair` or `Water_column`
    (`eqmap.stair_marks`, [step 90](slices/S-90-stair-maps/tasks.md)). Both maps find stairs with that one finder, and a
    stair is labelled in every map layer it crosses (`eqmap.stair_layers`); a stair inside one layer keeps one label at
    its mid height ([step 102](slices/S-102-stair-labels/tasks.md)).
  - Towers: a long climb is a stair tower. Its flights stack and turn at every landing, in a stairwell about one
    flight long ([step 118](slices/S-118-stair-towers/tasks.md)). A stacked stairwell keeps clear of its own legs and its own rooms' walls
    ([step 130](slices/S-130-gate-failures/tasks.md)).
  - A spiral stair serves a big climb. It may turn more than once, under a smooth sloped lid, and a short tower
    staggers its flights ([step 117](slices/S-117-stair-shapes/tasks.md), [step 126](slices/S-126-stair-followups/tasks.md)).
  - Spirals are drawn to land near stock's 7 % with the overlap's own, and a planned stair has the corridor's full
    headroom walked up or down, as the gate asks ([step 131](slices/S-131-stair-share/tasks.md)). A hand-count stair does too
    ([step 137](slices/S-137-handcount-down/tasks.md)).
  - A **water column** stands in a Switchback's stairwell. It is a waterfall in a dry shaft, swum between its floors
    ([step 117](slices/S-117-stair-shapes/tasks.md)). A stream feeds it from the level run at its top where there is one
    ([step 125](slices/S-125-water-feeds/tasks.md)); otherwise it is a seep, which comes out of a lip and rounds over its
    edge ([step 139](slices/S-139-water-sources/tasks.md)). Where the layout planned a spiral, its stairwell is just
    its dry shaft's footprint ([step 136](slices/S-136-column-count/tasks.md)), checked against its own legs at its own height band
    ([step 143](slices/S-143-stairwell-band/tasks.md)).
  - Wells: stock's turning stairs' wells are 66% walled, 9% railed and 26% open (`styles/dungeon.json` `stair_wells`,
    [step 177](slices/S-177-open-wells/tasks.md)), and ours are drawn at that share. A railed well has a 4.25 u rail; an open one's lanes
    abut, and the gate reads the falls between them ([step 178](slices/S-178-built-wells/tasks.md)). A well stays open only where its fall is
    within a safe 9.5 u ([step 193](slices/S-193-safe-wells/tasks.md)); one whose fall would pass it stays open over the
    floor pairs within it and rails the rest, where that is most of its opening ([step 225](slices/S-225-part-open-wells/tasks.md)). A big race's fall is its corridor's height less the player,
    whatever its flight ([step 216](slices/S-216-big-race-wells/tasks.md)). A railed well rails its whole edge, as stock's do
    ([step 233](slices/S-233-railed-stock/tasks.md)), but where its two floors are of one height, which has nothing to fall from
    ([step 497](../P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md)).
  - Ends and joins: a rough piece or ramp ends exactly on its end point, so a corridor split at a frame closes
    ([step 228](slices/S-228-corr5-seam/tasks.md)). A corridor's floor ends at its room's wall plane
    ([step 252](../P-5-look-and-feel/slices/S-252-floor-joins/tasks.md)), and so do its walls, ceiling and slope
    ([step 256](../P-5-look-and-feel/slices/S-256-door-joins/tasks.md)) and a Bridge's deck. Every grade cap measures that run
    plane to plane ([step 260](slices/S-260-ramp-runs/tasks.md)). A door is cut where its corridor, as built, crosses
    the wall ([step 263](../P-5-look-and-feel/slices/S-263-door-cuts/tasks.md)). A bending line climbs at one grade across its
    width, its inner edge included ([step 265](slices/S-265-inside-bends/tasks.md)).
  - Digging races: a digging race's folding climb is a **pit ramp**, a rough spiral rim dug round a pit with a rubble
    lip, or else the turning stair ([step 218](slices/S-218-pit-ramps/tasks.md)). The pit is dug slightly oval, with a path that narrows
    and widens along the climb ([step 239](slices/S-239-uneven-pits/tasks.md)), and widens into the shaft for a small race
    ([step 259](slices/S-259-kobold-paths/tasks.md)). A straight climb is a dug ramp
    ([step 304](slices/S-304-dug-straight-ramp/tasks.md)), and an edit's joined stair is dug the same way
    ([step 306](slices/S-306-edit-stair-pits/tasks.md)).
  - Stock **ladders** are climbed by the model's mark, not a ramp. [Step 240](slices/S-240-ladders/design.md) has the survey and
    the design, and [step 308](slices/S-308-build-ladders/tasks.md) builds them (see Ladders below). The ladder model wears its theme's wood
    ([step 302](slices/S-302-ladder-wood/tasks.md)).
  - The stair survey reads the `EQTZ` text zones too ([step 185](slices/S-185-text-zones/tasks.md)), with their water as the server's maps
    lay it ([step 206](slices/S-206-eqtz-water/tasks.md)) and by its type ([step 210](slices/S-210-water-by-type/tasks.md)). It keeps a stair there only under a solid roof
    ([step 194](slices/S-194-roofed-stairs/tasks.md)), as `stair_survey` does too ([step 200](slices/S-200-survey-roofs/tasks.md)),
    and both surveys keep one only where a player walks to it from open sky ([step 201](slices/S-201-reachable-stairs/tasks.md),
    [step 202](slices/S-202-survey-reach/tasks.md)).
- **Bridges** cross a lower room through a shaft in its ceiling.
- **Winding**: a rough corridor's centreline winds only into clearance measured from the
  finished spec (`CorridorSpec.path`), keeping a player's half-width from every room and corridor
  that overlaps it in Z. `corridor_conflicts` checks that same path ([step 74](slices/S-74-grade-cap/tasks.md)).
- **Drops**: 1 in 10 links between Districts may be a one-way drop of 6 to 80 u, never the only way
  back. A drop's low legs may run beside the lower room: the gate's seam wall test keeps them
  apart, not a gap in the layout ([step 91](slices/S-91-gate-residuals/tasks.md)).

**Ladders** ([step 308](slices/S-308-build-ladders/tasks.md)): `generators/ladders.py` turns some plain climbs of 14 to 45 u
(a ramp, or a planned stair) into a ladder. It has a ledge, hatch or dry-well end and the race's `OBJ_LADDER` model in its
theme's wood, and it is never the only way to any room. The gate's `traverse.find_climbs` climbs it. An edit's short joined climb
by a digging race is step 304's dug ramp ([step 310](slices/S-310-edit-dug-climbs/tasks.md)). The model is ours
([`generators/ladder.py`](../../../generators/ladder.py), [step 242](slices/S-242-ladder-model/tasks.md)): one model per
length and slab, named as stock's (`obj_ladder_<race>_<length in tenths>[_bare].mod`), its top 0.1 u over the upper
floor, and a leaning one tilted by the ZON roll. `scripts/ladder_test_zone.py` writes a standalone zone of eleven ladders
to try in the client.

**Water stays below its doors** ([step 318](slices/S-318-water-below-doors/tasks.md)): a flooded room keeps its type's sink
under its dry neighbours (its water depth plus 1 u, within each corridor's grade). Its corridors are straightened where the
facing walls line up, so they slope down into the water. Where a door can't slope (a stair, a cave throat, an angled
line), the water is a deep pool sunk in the floor toward the room's far end, with a 2 u dry ledge at every door.

A rail, over a well or along a bridge, is a low wall or posts and beams
([P-5's design](../P-5-look-and-feel/DESIGN.md#walls-generatorswall_stylespy-ruleswalls) has their look). What stops a body is
invisible (`RAIL_CLEAR`): a face on the well's plane, one on a deck's edge where a timber rail has gaps, and a steep ridge over
each flat top, so that no one stands on a rail ([step 322](slices/S-322-real-rails/tasks.md),
[step 497](../P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md)). A check that reads up-facing faces as floor leaves a
rail's faces out. A spring's fall curls over its lip downstream into the stream's line
([step 323](slices/S-323-spring-curve/tasks.md)).

A 5 u wall splits a turning stair's two lanes at stock's 12.2 u lane width, where its leg has room for them
([step 140](slices/S-140-stair-walls/tasks.md)). Where no route has room, the lanes fold down to stock's narrowest,
10 u, side by side with no wall. A walled stairwell that overlaps a room or leg tries the wall-less one first, and a
water column's stair lays no wall. A flooded room's sink grades each door on the same slope run every grade cap uses
(`layout.slope_run`, [step 351](slices/S-351-grade-cap/tasks.md)). A lava pool or fissure keeps every Outline
throat joined to its room's Core, as a water pool does ([step 330](slices/S-330-gate-residuals/tasks.md)).

At every door, a room's floor edge, its door's opening and its corridor's end floor meet on one plane: the Box side
itself. The Outline rounds its vertices to `PLACES`, then puts every vertex within half a place of a Box side back on
that side exactly (`outline._on_box`). The corridor's end cut (`MeshBuilder._door_planes`) and the openings already
used `room.bounds`. The Transition's line stays rounded to 3 decimals, inside the corridor, never on the plane. No draw
fails the gate with "no floor through the frame" any more (home-theme seeds 1-20: from 3 of 200 to 0,
[step 403](slices/S-403-frame-gap/tasks.md)).

The Outline fills a slit Cell left between two floors (`outline._fill_slits`), so no wall stands across a Throat, and
decor leaves out a Prop that would cut floor off from the entrance ([step 39](slices/S-39-walk-surface/tasks.md)).
A rough room's Outline keeps no dead-end finger of floor a body can't enter ([step 79](slices/S-79-floor-fingers/archive.md)).
A finger is floor outside the floor's opening by a 2 u disc (a body, `LINK_MIN` 4 u across), a dead end at least 4 u
long. `outline._shave_fingers` runs last in `draw_outline`, in turn with `_blunt_spikes` until neither cuts: it samples
the floor on a 0.25 u grid and cuts each finger's corners straight, square to the finger's mouth. It never takes floor a
body reaches, a Throat or the Core, and it draws nothing from the rng. Over 578 rough rooms (seeds 1-20) it took five
fingers to none, and no room lost more than 0.05% of its walkable floor.

## Landscapes

Checked at `a5a85b0` ([step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md)'s close).

- **No ground cut off from the Spawn** ([`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py) `build_matrix`): the
  cliff band is laid whole. If that strands playable cells from the Spawn, it is laid again a cell
  at a time, and a cell that would strand anything stays plains. A barrier only shrinks what the
  Spawn reaches, so a band that strands nothing is unchanged. The final check raises
  `StrandedAreaError` (a `ValueError`), which the server returns as a 422 naming the reason
  ([`server/app.py`](../../../server/app.py)). The pipeline doesn't retry it ([P-9-18](../P-9-engineering/OPEN.md#p-9-18)).
- **The way in is walkable both ways** ([`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py)): the Tunnel and Apron ramps keep to
  `MAX_GRADE` 0.5, and a Mouth's flare must fit the Tunnel's run (`_flare_fits`). A cliff opening's
  floor is the scarp's foot, its Apron digs at most 1 u, and no Apron may rise to the floor or fall
  more than `MAX_GRADE` a cell. The bowl gate then floods every room from the outdoor Spawn.
- **One walk surface per gate run**: an outdoor dungeon's room gate builds one walk surface from its
  scene, and the bowl check (`check_bowl`) and the Footprint checks flood that same one.

## Known gaps in the model

The gaps this section once named (headroom over ordinary floor, seams through walls, a solid
Feature's hollow read as floor, conflicts measured on the straight route) are fixed: see
[P-2-1](OPEN.md#p-2-1), [P-2-2](OPEN.md#p-2-2), [P-2-3](OPEN.md#p-2-3) and [P-2-13](OPEN.md#p-2-13) in this pillar's [`OPEN.md`](OPEN.md). These are still open:

- Intersecting corridors on the elevated path can slip past the continuity and conflict checks ([P-2-10](OPEN.md#p-2-10)).
- The cache of kept gate shells (`SHELLS`) ignores ladder placements in its key; only `pipeline._room_gate` checks a shell's ladders before reusing it ([P-2-120](OPEN.md#p-2-120)).
