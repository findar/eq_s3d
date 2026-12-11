# P-2 Traversable — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

How walkability is made and proven now. Checked against the code at master `c3d9b99` (2026-11-27, the commit that opened the project-docs spec).

## The agent

[`analyzer/traverse.py`](../../../analyzer/traverse.py) `AgentModel`: 1 u ≈ 1 foot, a player about 6 u tall, Z up. A triangle is
standable when its slope is under 40° and a player's height is clear above it. Two standable triangles connect when they truly touch
(shared geometry or touching footprints) at matching floor height, within the 3 u step-up, and a seam joins two
floors only when no wall stands between them ([step 83](slices/S-83-headroom-seams/tasks.md)). EQ
collision is per triangle ([lessons-learned](../../LESSONS.md#file-formats)), so a walk over the mesh is faithful to the client.

## What the gate checks

`validate(eqg, spec, check_corridors=True, placed=...)` builds a walk surface from the TER and
floods it from the safe point.

| Check | Function | Fails when |
|---|---|---|
| Walk surface | `build_walk_surface` | (built once) only floor-wound faces count, so a ceiling never reads as floor; a floor face partly under a low ceiling is cut where the ceiling ends, and no floor counts inside a solid Feature's plan ([step 103](slices/S-103-cut-faces/tasks.md)) |
| Room reach | the flood | a room's floor footprint isn't reached from the safe point |
| Way back | `find_drops` + a reverse flood | a room is reached only by a one-way drop with no way back (strong connectivity) |
| Corridors | continuity and conflicts | a corridor's floor has a gap, or two corridors clash |
| Outlines | `check_outline` | a shaped room's floor is walled off or a Throat (the floor a door needs) is narrow; two diagonal free cells join when the corner between them clears a body ([step 97](slices/S-97-gate-readings/tasks.md)) |
| Features | `check_features` | a pillar, boulder or dais walls part of the room off; a dais passes when any reached floor is on its top |
| Transitions | `check_transition` | a Seam, Frame or Breach leaves under 2 H of headroom or a narrow way |
| Connectors | `check_connector` | a stair or Bridge isn't climbable or is walled through a room |
| Placed models | [`analyzer/footprints.py`](../../../analyzer/footprints.py) | a Prop, Structure or tree cuts the way (`footprint_cut`) or an Enterable opening is under 8 u wide or high |

Landscapes (`wilderness`, `outdoor_dungeon`) also run the **bowl gate**: no fall out of the
world, the Spawn reaches the playable ground, every outdoor-dungeon room is reached from the
outdoor Spawn.

## In the pipeline

[`generators/pipeline.py`](../../../generators/pipeline.py) `generate_validated`:

- Each attempt builds into `output/.attempts/<zone>/a<k>/`. An attempt passes when every room is reached, the corridors
  pass and the format check passes. A pass moves into `v<n>/`; a fail is logged to
  `output/validation_failures.jsonl` and removed, so a rejected attempt leaves nothing behind.
- **Blame**: on a random seed the pipeline rerolls only the stage it blames, Decor (new
  `decor_seed`) or rooms (new `rooms_seed`), at most twice per World (`MAX_STAGE_REROLLS`), then a
  fresh `seed`. A pinned seed that fails raises `GenerationFailed`; it is never swapped.
- **Budget**: at most 8 attempts (`DEFAULT_MAX_ATTEMPTS`), a per-type timeout (20 s room types,
  60 s wilderness), and an overall 240 s budget (`DEFAULT_BUDGET_S`).
- **Partial gate**: a decor rebuild re-checks only what changed against the parent's kept
  result (`shell_report`) and must agree with the full gate.

## Making geometry walkable

- **Routing** ([`generators/routing.py`](../../../generators/routing.py), `geometry.add_corridor` → `_emit_route`): straight for
  collinear openings, a Z-corridor (three legs) for parallel walls, an L only for a true
  cross-axis pair. The whole rise sits on one leg, so both openings land flush.
- **Grade cap**: room heights come from a breadth-first walk over the room graph, each step capped at
  `run × 0.5` (about 26.6°); `_relax_elevation` then pulls every room into the walkable band of
  all its neighbours, loop edges included, and finishes exactly, so no corridor is over its cap by rounding
  ([step 270](slices/S-270-relax-residual/tasks.md)). A room's content sink or raise rides on top of its walked floor, within the
  cap ([step 116](slices/S-116-elevation-bias/tasks.md)); a stacked floor folds back off its Level band's edge so its sink has room
  ([step 124](slices/S-124-stacked-sinks/tasks.md)); rooms tied by a `level` relation share one bias
  ([step 128](slices/S-128-level-partners/tasks.md)), entering over a stair before a ramp
  ([step 134](slices/S-134-level-groups/tasks.md)). A cave's layout record says `bearing` when its doors sit on the bearing line,
  so the cap's test oracle reads it rather than re-deriving it ([step 108](slices/S-108-record-bearing/tasks.md)).
- **Ramps** are split into segments rising at most 2.5 u (`MAX_SEG_RISE`), because the agent
  compares triangle heights; a single-quad ramp reads as a cliff.
- **Stairs** (`StairPlan`): a straight flight or a Switchback (two half-rise flights and one
  landing), risers at most 2 u; the Sidecar's connector record names the stair's shape, flights and
  landings, and the map labels it ([step 71](slices/S-71-stair-records/tasks.md)); the Map's legend has a `stair (by its shape)`
  row, and the in-game map file labels each stair `Stair`, `Switchback`, `Spiral_stair` or `Water_column` in the band of
  its mid height (`eqmap.stair_marks`, [step 90](slices/S-90-stair-maps/tasks.md)). A long climb is a stair tower: its flights
  stack and turn at every landing in a stairwell about one flight long ([step 118](slices/S-118-stair-towers/tasks.md)); a stacked
  stairwell keeps off its own legs and its own rooms' walls ([step 130](slices/S-130-gate-failures/tasks.md)). Spirals are drawn
  to land near stock's 7 % with the overlap's own, and a planned stair has the corridor's full headroom walked up or
  down, which the gate asks ([step 131](slices/S-131-stair-share/tasks.md)); a hand-count stair too
  ([step 137](slices/S-137-handcount-down/tasks.md)). A **water column** stands in a Switchback's stairwell; where
  the layout planned a spiral, its stairwell is just its dry shaft's footprint ([step 136](slices/S-136-column-count/tasks.md)),
  checked against its own legs at its own height band ([step 143](slices/S-143-stairwell-band/tasks.md)). Stock's turning stairs' wells are
  66% walled, 9% railed and 26% open (`styles/dungeon.json` `stair_wells`, [step 177](slices/S-177-open-wells/tasks.md)), and ours are drawn at that share: a railed well
  has a 4.25 u rail, an open one's lanes abut and the gate reads the falls between them ([step 178](slices/S-178-built-wells/tasks.md)); a well stays open only where its fall is within
  a safe 9.5 u ([step 193](slices/S-193-safe-wells/tasks.md)). A rough piece or ramp ends exactly on its end point, so a
  corridor split at a frame closes ([step 228](slices/S-228-corr5-seam/tasks.md)), and a corridor's floor ends at its room's wall
  plane ([step 252](../P-5-look-and-feel/slices/S-252-floor-joins/tasks.md)), its walls, ceiling and slope too
  ([step 256](../P-5-look-and-feel/slices/S-256-door-joins/tasks.md)), a Bridge's deck as well, and every grade cap measures that run
  plane to plane ([step 260](slices/S-260-ramp-runs/tasks.md)); a door is cut where its corridor as built crosses
  the wall ([step 263](../P-5-look-and-feel/slices/S-263-door-cuts/tasks.md)). A bending line climbs at one grade across its
  width, its inner edge included ([step 265](slices/S-265-inside-bends/tasks.md)). A big race's fall is its corridor's height less the player,
  whatever its flight ([step 216](slices/S-216-big-race-wells/tasks.md)); a railed well rails its whole edge, as stock's do
  ([step 233](slices/S-233-railed-stock/tasks.md)). A digging race's folding climb is a **pit ramp**, a rough spiral rim dug
  round a pit with a rubble lip, else the turning stair ([step 218](slices/S-218-pit-ramps/tasks.md)), dug slightly oval with a
  path that narrows and widens along the climb ([step 239](slices/S-239-uneven-pits/tasks.md)), a small race's widening
  into the shaft ([step 259](slices/S-259-kobold-paths/tasks.md)); a straight climb is a dug ramp
  ([step 304](slices/S-304-dug-straight-ramp/tasks.md)), and an edit's joined stair is dug the same way
  ([step 306](slices/S-306-edit-stair-pits/tasks.md)). Stock **ladders** are climbed by
  the model's mark, not a ramp; none are generated yet ([step 240](slices/S-240-ladders/design.md) has the survey and the design); the ladder
  model wears its theme's wood when one is placed ([step 302](slices/S-302-ladder-wood/tasks.md)). The survey reads the `EQTZ` text zones too
  ([step 185](slices/S-185-text-zones/tasks.md)), their water as the server's maps lay it ([step 206](slices/S-206-eqtz-water/tasks.md)) and by its type ([step 210](slices/S-210-water-by-type/tasks.md)), keeping a stair there only under a solid roof
  ([step 194](slices/S-194-roofed-stairs/tasks.md)), as `stair_survey` does too ([step 200](slices/S-200-survey-roofs/tasks.md)),
  and both surveys only where a player walks to it from open sky ([step 201](slices/S-201-reachable-stairs/tasks.md),
  [step 202](slices/S-202-survey-reach/tasks.md)). **Bridges** cross a lower room through a shaft in its ceiling.
- **Winding**: a rough corridor's centreline winds only into clearance measured from the
  finished spec (`CorridorSpec.path`), keeping a player's half-width from every room and corridor
  that overlaps it in Z; `corridor_conflicts` checks that same path ([step 74](slices/S-74-grade-cap/tasks.md)).
- **Drops**: 1 in 10 links between Districts may be a one-way drop of 6–80 u; never the only way
  back. A drop's low legs may run beside the lower room: the gate's seam wall test, not a layout gap, keeps them
  apart ([step 91](slices/S-91-gate-residuals/tasks.md)).

**Ladders** ([step 308](slices/S-308-build-ladders/tasks.md)): `generators/ladders.py` turns some plain climbs of 14 to 45 u
(a ramp, or a planned stair) into a ladder with a ledge, hatch or dry-well end and the race's `OBJ_LADDER` model in its
theme's wood, never the only way to any room; the gate's `traverse.find_climbs` climbs it. An edit's short joined climb
by a digging race is step 304's dug ramp ([step 310](slices/S-310-edit-dug-climbs/tasks.md)).

**Water stays below its doors** ([step 318](slices/S-318-water-below-doors/tasks.md)): a flooded room keeps its type's sink
under its dry neighbours (its water depth plus 1 u, within each corridor's grade), its corridors straightened where the
facing walls line up so they slope down into the water; where a door can't slope (a stair, a cave throat, an angled
line) the water is a deep pool sunk in the floor toward the room's far end, with a 2 u dry ledge at every door.

A well's rail is posts and a thick top rail with gaps, an invisible `RAIL_CLEAR` face across them stopping a body
([step 322](slices/S-322-real-rails/tasks.md)); a spring's fall curls over its lip downstream into the stream's line
([step 323](slices/S-323-spring-curve/tasks.md)).

A turning stair's two lanes are split by a 5 u wall at stock's 12.2 u lanes where its leg holds them
([step 140](slices/S-140-stair-walls/tasks.md)); where no route holds that, the lanes fold down to stock's narrowest,
10 u, side by side with no wall, a walled stairwell that overlaps a room or leg tries the wall-less one first, and a
water column's stair lays no wall. A flooded room's sink grades each door on the slope run every grade cap takes
(`layout.slope_run`, [step 351](slices/S-351-grade-cap/tasks.md)), and a lava pool or fissure keeps every Outline
throat joined to its room's Core, as a water pool does ([step 330](slices/S-330-gate-residuals/tasks.md)).

A room's floor edge, its door's opening and its corridor's end floor meet on one plane at every door, the Box side
itself: the Outline rounds its vertices to `PLACES` and then puts every one within half a place of a Box side back on
that side exactly (`outline._on_box`), as the corridor's end cut (`MeshBuilder._door_planes`) and the openings already
used `room.bounds`. The Transition's line stays rounded to 3 decimals, inside the corridor, never on the plane. No draw
fails the gate with "no floor through the frame" (home-theme seeds 1-20: 3 of 200 to 0,
[step 403](slices/S-403-frame-gap/tasks.md)).

## Landscapes

Checked at `a5a85b0` ([step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md)'s close).

- **No ground cut off from the Spawn** ([`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py) `build_matrix`): the
  cliff band is laid whole; if that strands playable cells from the Spawn, it is laid again a cell
  at a time and a cell that would strand anything stays plains. A barrier only shrinks what the
  Spawn reaches, so a band that strands nothing is unchanged. The final check raises
  `StrandedAreaError` (a `ValueError`), which the server returns as a 422 naming the reason
  ([`server/app.py`](../../../server/app.py)); the pipeline doesn't retry it ([P-9-18](../P-9-engineering/OPEN.md#p-9-18)).
- **The way in is walkable both ways** ([`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py)): the Tunnel and Apron ramps keep to
  `MAX_GRADE` 0.5; a Mouth's flare must fit the Tunnel's run (`_flare_fits`); a cliff opening's
  floor is the scarp's foot, its Apron digs at most 1 u, and no Apron may rise to the floor or fall
  more than `MAX_GRADE` a cell. The bowl gate then floods every room from the outdoor Spawn.
- **One walk surface per gate run**: an outdoor dungeon reads its TER once and builds one walk
  surface, shared by `check_bowl` and the Footprint checks.

## Known gaps in the model

- A solid Feature's hollow can read as floor (decor works round it).

See this pillar's [`OPEN.md`](OPEN.md): [P-2-1](OPEN.md#p-2-1), [P-2-2](OPEN.md#p-2-2), [P-2-3](OPEN.md#p-2-3), [P-2-13](OPEN.md#p-2-13).
