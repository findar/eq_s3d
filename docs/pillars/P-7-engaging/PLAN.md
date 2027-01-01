# P-7 Engaging every time — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

Every zone is composed, varied and paced, not a random scatter: a clear entrance, a climax,
loops, solvable locks, distinct areas joined at deliberate crossings, rooms that hold things,
and a gate that redraws a dull layout the way it redraws an unwalkable one, saying plainly when
the best it found still falls short.

## Scope

- Layout: the two engines ([`generators/layout.py`](../../../generators/layout.py), [`layout_engine.py`](../../../generators/layout_engine.py), [`generators/topology/`](../../../generators/topology),
  [`rules/topology/`](../../../rules/topology)), elevation and Levels, sizing, placement, hall length.
- Pacing and gating ([`layout.py`](../../../generators/layout.py)), Districts ([`generators/districts.py`](../../../generators/districts.py)).
- What a room holds: Features, POIs, Scales, Transitions ([`room_layouts.py`](../../../generators/room_layouts.py), [`room_scales.py`](../../../generators/room_scales.py),
  [`transitions.py`](../../../generators/transitions.py), [`rules/rooms/`](../../../rules/rooms)).
- Wilderness Sites ([`generators/sites/`](../../../generators/sites), [`rules/sites/`](../../../rules/sites)) and the outdoor dungeon's composition
  ([`outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py), [`envelope.py`](../../../generators/envelope.py)).
- The quality meter and its bands ([`generators/quality.py`](../../../generators/quality.py), [`scripts/quality_sweep.py`](../../../scripts/quality_sweep.py)).

## Non-goals

- Surfaces, wall shapes and decor models (P-5); whether it's walkable (P-2).
- A full mission-graph grammar (the approach from Joris Dormans' work on generated game levels): EverQuest gates by depth and danger, not by chains of locks.
- Pacing or gates in geometry: they stay advisory in the sidecar.

## Requirements

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-7-req-1"></a>P-7-Req-1 | A composed, solvable layout: an entrance, a climax, locks that can always be opened | [ZG-Req-21](../../umbrella/requirements.md#requirement-21-composed-solvable-layout) | Built (the pre-spec layout, pacing and gating; on Graph layouts the climax is the rules' `deep` room) |
| <a id="p-7-req-2"></a>P-7-Req-2 | Topology control: linear, branching or looped, chosen by a control | [ZG-Req-22](../../umbrella/requirements.md#requirement-22-topology-control) | Built without a slice of its own: the plan's `topology` field (`layout.shape_topology`), set by the `set_topology` edit ([step 73](../P-6-iterative-feedback/slices/S-73-rebuild-edits/tasks.md)) once a zone is built; choosing it before a build is [P-1-59](../P-1-web-app/OPEN.md#p-1-59). Corrected 2026-12-09; whether its layouts are interesting is [step 390](slices/S-390-layout-review/tasks.md)'s question |
| <a id="p-7-req-3"></a>P-7-Req-3 | Districts: 2 or 3 distinct areas joined at deliberate crossings | [ZG-Req-23](../../umbrella/requirements.md#requirement-23-districts) | Built ([step 20](slices/S-20-districts/tasks.md)), each with its own look ([step 22](slices/S-22-district-looks/tasks.md)) and its own race, intrusion and drops ([step 31](slices/S-31-district-races/tasks.md)). Off by default, and they stay so ([P-7-2](OPEN.md#p-7-2), closed 2026-12-24) |
| <a id="p-7-req-4"></a>P-7-Req-4 | A quality gate redraws dull layouts | [ZG-Req-24](../../umbrella/requirements.md#requirement-24-quality-gate) | Built ([step 19](slices/S-19-quality/tasks.md)): 11 metrics, with bands set from about 24,000 of the generator's own Draws |
| <a id="p-7-req-5"></a>P-7-Req-5 | A degraded build always says so | [ZG-Req-25](../../umbrella/requirements.md#requirement-25-quality_degraded-is-always-visible) | Built ([step 19](slices/S-19-quality/tasks.md)): in the sidecar, the responses, the warnings, a banner and the metrics list |

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-7-Req-1](#p-7-req-1) | pre-spec layout, pacing and gating; steps [6](slices/S-6-graph-layout/tasks.md) and [7](slices/S-7-dungeon-verticality/tasks.md) (Graph layouts, Levels) |
| [P-7-Req-2](#p-7-req-2) | steps [73](../P-6-iterative-feedback/slices/S-73-rebuild-edits/tasks.md) and [82](../P-1-web-app/slices/S-82-page-words/tasks.md) |
| [P-7-Req-3](#p-7-req-3) | steps [20](slices/S-20-districts/tasks.md), [22](slices/S-22-district-looks/tasks.md) and [31](slices/S-31-district-races/tasks.md); [step 32](slices/S-32-races-followups/tasks.md) (in progress) |
| [P-7-Req-4](#p-7-req-4) | [step 19](slices/S-19-quality/tasks.md) |
| [P-7-Req-5](#p-7-req-5) | [step 19](slices/S-19-quality/tasks.md) |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| Layout, pacing, gating, and the first content layer (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#layout--pacing--gating)) | — | done | (before specs) | TinyKeep; roles read off the room graph; solvable locks; Purpose × race × Element |
| (the follow-up runway) | [`zone-generator-followup`](slices/S-followup/tasks.md) | retired, its tasks moved into steps [5](slices/S-5-outdoor-dungeon/tasks.md), [6](slices/S-6-graph-layout/tasks.md) and [7](slices/S-7-dungeon-verticality/tasks.md) | 1 | The Envelope, the gate learning connectors, the `LayoutEngine` seam |
| 5 | [`zone-generator-outdoor-dungeon`](slices/S-5-outdoor-dungeon/tasks.md) | done 2026-11-03 | 29 | A hillside dungeon in a compact wilderness, inside a 3D Envelope |
| 6 | [`zone-generator-graph-layout`](slices/S-6-graph-layout/tasks.md) | done 2026-11-04 | 59 | Graph rewriting from TOML rule sets; the default layout |
| 7 | [`zone-generator-dungeon-verticality`](slices/S-7-dungeon-verticality/tasks.md) | done 2026-11-06 | 55 | Levels, stairs, Bridges; rooms sized from the race's body height |
| 9 | [`zone-generator-room-layouts`](slices/S-9-room-layouts/tasks.md) | done 2026-11-07 | 55 | Features and POIs; Scales from layered rules; Transitions |
| 10 | [`zone-generator-wilderness-pois`](slices/S-10-wilderness-pois/tasks.md) | done 2026-11-08 | 45 | Sites: camps, huts, farmsteads, watchtowers, shrines, ruins |
| 13 | [`zone-generator-site-sockets`](slices/S-13-site-sockets/tasks.md) | done 2026-11-14 | 38 | Sites on point Sockets in Groups, clustered as stock |
| 19 | [`zone-generator-quality`](slices/S-19-quality/tasks.md) | done 2026-11-18, acceptance skipped | 15 | The quality meter, bands and soft gate |
| 20 | [`zone-generator-districts`](slices/S-20-districts/tasks.md) | done 2026-11-19, acceptance skipped | 23 | Districts with Purposes, palettes, light, climaxes, Thresholds |
| 22 | [`zone-generator-district-looks`](slices/S-22-district-looks/tasks.md) | done 2026-11-20, acceptance skipped | 27 | Each District's walls and decor follow its Purpose |
| 27 | [`zone-generator-random-placement`](slices/S-27-random-placement/tasks.md) | done 2026-11-25 | 49 | Cave and outdoor rooms off the lattice; stock room-size spread everywhere |
| 30 | [`zone-generator-hall-length`](slices/S-30-hall-length/tasks.md) | done 2026-11-26 | 22 | The Hall length scalar and slider |
| 31 | [`zone-generator-district-races`](slices/S-31-district-races/tasks.md) | done 2026-11-27 | 58 | A race per District, intruder Districts, one-way drops, map layers |
| 32 | [`zone-generator-races-followups`](slices/S-32-races-followups/tasks.md) | done 2026-11-28 | 16 | Breach rate, map returns, same seed same build |
| 35 | [`zone-generator-outdoor-area`](slices/S-35-outdoor-area/tasks.md) | done 2026-11-28 | 71 | The area first: extent from the Size, lava by theme, a host sized to its dungeon, a wide Mouth and a cliff opening, the dungeon laid toward its way in |
| 36 | [`S-36-area-followups`](slices/S-36-area-followups/tasks.md) | done 2026-11-29 | 16 | The scarp at the dungeon's reach, tall cliff openings, a stranded area redrawn ([P-7-39](OPEN.md#p-7-39), [P-7-40](OPEN.md#p-7-40), [P-9-18](../P-9-engineering/OPEN.md#p-9-18)) |
| 37 | [`S-37-entrance-followups`](slices/S-37-entrance-followups/tasks.md) | done 2026-11-29 | 10 | The Tunnel retry in bounded time, a giant's scarp host taking a cliff opening ([P-9-21](../P-9-engineering/OPEN.md#p-9-21), [P-7-45](OPEN.md#p-7-45)) |
| 40 | [`S-40-levels`](slices/S-40-levels/tasks.md) | done 2026-11-29 | 6 | Dramatic reaching three Levels, the layout moving across to meet the scarp face ([P-7-19](OPEN.md#p-7-19), [P-7-46](OPEN.md#p-7-46)) |
| 42 | [`S-42-entrance-gap`](slices/S-42-entrance-gap/tasks.md) | done 2026-12-17 | 6 | Stock's entrance gap measured; the area keeps it and the Spawn stands across the approach ([P-7-48](OPEN.md#p-7-48)) |
| 53 | [`S-53-sites`](slices/S-53-sites/tasks.md) | done 2026-12-23 | 6 | The altar stone placed, farmsteads keep the barn, Dense gathers more ([P-7-31](OPEN.md#p-7-31), [P-7-32](OPEN.md#p-7-32), [P-7-33](OPEN.md#p-7-33)) |
| 54 | [`S-54-district-purpose`](slices/S-54-district-purpose/tasks.md) | in flight | — | `ruined` Districts; the sidecar's District field ([P-7-12](OPEN.md#p-7-12), [P-7-14](OPEN.md#p-7-14)) |
| 60 | [`S-60-site-weights`](slices/S-60-site-weights/tasks.md) | done 2026-12-23 | 2 merges | Site kinds in stock's shares; big recipes fit outdoors ([P-7-29](OPEN.md#p-7-29), [P-7-30](OPEN.md#p-7-30)) |
| 62 | [`S-62-district-looks`](slices/S-62-district-looks/tasks.md) | done 2026-12-23 | 1 merge | Light differs across a Threshold; each cave District's grotto boss ([P-7-11](OPEN.md#p-7-11), [P-7-13](OPEN.md#p-7-13)) |
| 66 | [`S-66-outdoor-fixes`](slices/S-66-outdoor-fixes/tasks.md) | done 2026-12-09 | 6 | The placement retry crash, Small vs Medium zone size, the unbacked approach ([P-7-49](OPEN.md#p-7-49), [P-7-50](OPEN.md#p-7-50), [P-7-53](OPEN.md#p-7-53)) |
| 72 | [`S-72-outdoor-sizes`](slices/S-72-outdoor-sizes/tasks.md) | done 2026-12-09 | 5 | Zone size order; the farmstead point (P-7-54, P-7-55) |
| 75 | [`S-75-rule-gaps`](slices/S-75-rule-gaps/tasks.md) | done 2026-12-01 | 2 | The placement crash; a linear rule set; draw-sites stand-ins (P-7-51, P-7-52, P-7-53) |
| 86 | [`S-86-outdoor-followups`](slices/S-86-outdoor-followups/tasks.md) | done 2026-12-09 | 6 | Approach clear; host sizes; docs (P-7-49, P-7-50, P-7-59, P-7-60, P-7-61) |
| 94 | [`S-94-approach-tunnel`](slices/S-94-approach-tunnel/tasks.md) | done 2026-12-01 | 3 | Tunnel blockers; the approach band (P-7-57, P-7-63, P-7-64) |
| 101 | [`S-101-tunnel-bar`](slices/S-101-tunnel-bar/tasks.md) | done 2026-12-01 | 3 | Cap the run; docs (P-7-59, P-7-61, P-7-65) |
| 107 | [`S-107-deep-scarps`](slices/S-107-deep-scarps/tasks.md) | done 2026-12-02 | 2 | Shallow under a scarp (P-7-67) |
| 111 | [`S-111-altars-refusal`](slices/S-111-altars-refusal/tasks.md) | done 2026-12-02 | 3 | Shrine altars; pin the refusal (P-7-68, P-7-69) |
| 114 | [`S-114-raced-drops`](slices/S-114-raced-drops/tasks.md) | done 2026-12-08 | 4 | Returns and breaches (P-7-43, P-7-44) |
| 120 | [`S-120-breach-marks`](slices/S-120-breach-marks/tasks.md) | done 2026-12-02 | 3 | A breach survives; return marks (P-7-7, P-7-70) |
| 133 | [`S-133-raceless-seats`](slices/S-133-raceless-seats/tasks.md) | done 2026-12-03 | 2 | Seat race-less intruders (P-7-72) |
| 142 | [`S-142-seat-heights`](slices/S-142-seat-heights/tasks.md) | done 2026-12-03 | 2 | Seat intruders where breaches survive the heights (P-7-74) |
| 146 | [`S-146-breach-bound`](slices/S-146-breach-bound/tasks.md) | done 2026-12-03 | 2 | One breach bound for the seat and the breach pass (P-7-76) |
| 149 | [`S-149-breach-leftovers`](slices/S-149-breach-leftovers/tasks.md) | done 2026-12-03 | 2 | The last pairs with no breach (P-7-77) |
| 150 | [`S-150-breach-walls`](slices/S-150-breach-walls/tasks.md) | done 2026-12-03 | 2 | A breach through another wall (P-7-78, P-7-79) |
| 169 | [`S-169-threshold-door`](slices/S-169-threshold-door/tasks.md) | done 2026-12-03 | 2 | The last pairs with no breach, by cause (P-7-80) |
| 187 | [`S-187-breach-leftovers-4`](slices/S-187-breach-leftovers-4/tasks.md) | done 2026-12-04 | 2 | Breaches out of reach (P-7-81) |
| 190 | [`S-190-wide-seat-cost`](slices/S-190-wide-seat-cost/tasks.md) | done 2026-12-04 | 2 | The wide seat cheaper (P-7-84) |
| 196 | [`S-196-reroute-cost`](slices/S-196-reroute-cost/tasks.md) | done 2026-12-04 | 2 | Rerouting a stair cheaper (P-7-86) |
| 203 | [`S-203-breach-stair-bound`](slices/S-203-breach-stair-bound/tasks.md) | done 2026-12-04 | 2 | A breach stair bounded as built (P-7-83) |
| 208 | [`S-208-judge-hall-cap`](slices/S-208-judge-hall-cap/tasks.md) | done 2026-12-04 | 2 | The breach judge sees the hall cap (P-7-88) |
| 214 | [`S-214-unstacked-cap`](slices/S-214-unstacked-cap/tasks.md) | done 2026-12-04 | 2 | The hall cap judged on every build (P-7-90) |
| 217 | [`S-217-near-districts`](slices/S-217-near-districts/tasks.md) | done 2026-12-08 | 4 | An intruding District sits near the rooms it breaks into |
| 226 | [`S-226-shared-levels`](slices/S-226-shared-levels/tasks.md) | done 2026-12-04 | 2 | An intruder's own storeys on shared Levels; near breaches |
| 227 | [`S-227-near-seats`](slices/S-227-near-seats/tasks.md) | done 2026-12-04 | 2 | An intruder is seated where its breaches climb little |
| 232 | [`S-232-seat-under-levels`](slices/S-232-seat-under-levels/tasks.md) | done 2026-12-05 | 3 | A seat reads heights, not plan only; any new graph change undoes a floor move |
| 236 | [`S-236-seat-cap`](slices/S-236-seat-cap/tasks.md) | done 2026-12-05 | 2 | A seat counts only the breaches the cap allows |
| 245 | [`S-245-giant-third-link`](slices/S-245-giant-third-link/tasks.md) | done 2026-12-05 | 2 | A pair's third link laid on a shared Level |
| 273 | [`S-273-seat-detours`](slices/S-273-seat-detours/tasks.md) | done 2026-12-05 | 2 | Seat counts see breach detours |
| 276 | [`S-276-own-threshold`](slices/S-276-own-threshold/tasks.md) | done 2026-12-05 | 2 | Seat counts its own Threshold |
| 279 | [`S-279-stair-tier-cap`](slices/S-279-stair-tier-cap/tasks.md) | done 2026-12-06 | 2 | Stair breaches at real flight lengths |
| 282 | [`S-282-cap-as-built`](slices/S-282-cap-as-built/tasks.md) | done 2026-12-06 | 2 | Stair cap holds on the finished zone |
| 287 | [`S-287-seed-2011-link`](slices/S-287-seed-2011-link/tasks.md) | done 2026-12-06 | 2 | A capped pair's link won back |
| 295 | [`S-295-seat-count-judge`](slices/S-295-seat-count-judge/tasks.md) | done 2026-12-06 | 2 | Seat count asks the conflict judge |
| 299 | [`S-299-seat-count-low`](slices/S-299-seat-count-low/tasks.md) | done 2026-12-06 | 2 | Seat count sees later links |
| 320 | [`S-320-floor-features`](slices/S-320-floor-features/tasks.md) | done 2026-12-07 | 2 | More floor features like the lava pool (281.3) |
| 325 | [`S-325-hidden-walls`](slices/S-325-hidden-walls/tasks.md) | done 2026-12-07 | 2 | Drawn walls a player walks through (Mistmoore, Lower Guk) |
| 328 | [`S-328-floor-features-build`](slices/S-328-floor-features-build/tasks.md) | done 2026-12-08 | 6 | Pools of every kind, sunken floors, pits, the lava set (S-320 design) |
| 329 | [`S-329-hidden-walls-build`](slices/S-329-hidden-walls-build/tasks.md) | done 2026-12-08 | 6 | Passable wall panels, one-way too (S-325 design) |
| 332 | [`S-332-edit-pools-locks`](slices/S-332-edit-pools-locks/tasks.md) | done 2026-12-08 | 2 | Edits add every pool kind; no key behind a panel (P-7-128, P-7-136) |
| 333 | [`S-333-cut-fit`](slices/S-333-cut-fit/tasks.md) | done 2026-12-09 | 4 | Sunken floors and pits placed more often (P-7-129, P-7-130) |
| 339 | [`S-339-cracks-and-basins`](slices/S-339-cracks-and-basins/tasks.md) | done 2026-12-09 | 4 | Cracks shaped like cracks, basins by District finish, the bridge channel (328 look) |
| 340 | [`S-340-hidden-wall-ends`](slices/S-340-hidden-wall-ends/tasks.md) | done 2026-12-09 | 4 | One-way walls solid once passed, back doors hidden at both ends, one-way in the map (329 look) |
| 346 | [`S-346-entryways`](slices/S-346-entryways/tasks.md) | done 2026-12-09 | 5 | A Z or L entryway from the zone-in to the first room |
| 353 | [`S-353-label-speed`](slices/S-353-label-speed/tasks.md) | done 2026-12-08 | 2 | Builds as fast as before entryways: the Map label search (P-7-152) |
| 361 | [`S-361-entryway-edits`](slices/S-361-entryway-edits/tasks.md) | done 2026-12-09 | 4 | Every edit keeps the entryway joined |
| 363 | [`S-363-entry-light`](slices/S-363-entry-light/tasks.md) | done 2026-12-09 | 4 | A light at the entryway; no black wall props (P-7-151, P-5-219) |
| 364 | [`S-364-zone-in-marker`](slices/S-364-zone-in-marker/tasks.md) | done 2026-12-09 | 4 | The zone-in marked on the maps (P-7-149) |
| 369 | [`S-369-entry-turns`](slices/S-369-entry-turns/tasks.md) | done 2026-12-23 | 7 | The entryway takes varied routes, as stock's do (364 look) |
| 370 | [`S-370-view-lights`](slices/S-370-view-lights/tasks.md) | done 2026-12-09 | 4 | The 3D view lights a zone by its own lights (363 finding) |
| 371 | [`S-371-basin-symmetry`](slices/S-371-basin-symmetry/tasks.md) | done 2026-12-23 | 1 merge | A built basin sits on the room's axis (339 look) |
| 372 | [`S-372-rule-features`](slices/S-372-rule-features/tasks.md) | done 2026-12-16 | 4 | Design: room types from the rewrite, features from one rule table |
| 389 | [`S-389-intruder-links`](slices/S-389-intruder-links/tasks.md) | done 2026-12-23 | 1 merge | A cross-race link takes the smaller race's style; 2009 strip (P-7-168) |
| 390 | [`S-390-layout-review`](slices/S-390-layout-review/tasks.md) | done 2026-12-15 | 3 | Measure our layouts against stock and rank what would make them interesting (design) |
| 391 | [`S-391-door-places`](slices/S-391-door-places/tasks.md) | done 2026-12-23 | 1 merge | Doors sit clear of their room's corners (P-7-169) |
| 393 | [`S-393-hall-lengths`](slices/S-393-hall-lengths/tasks.md) | done 2026-12-15 | 4 | Halls at stock's length by race; no long giant strips (P-7-174) |
| 425 | [`S-425-lock-geometry`](slices/S-425-lock-geometry/tasks.md) | done 2026-12-12 | 2 | A lock never changes the TER (P-7-180, seed 1835) |
| 432 | [`S-432-deep-climax`](slices/S-432-deep-climax/tasks.md) | done 2026-12-17 | 10 | Climax at the deep end, the way goes down, branching that branches (step 390 proposals 1, 3, 8) |
| 438 | [`S-438-climax-room-branch-band`](slices/S-438-climax-room-branch-band/tasks.md) | done 2026-12-17 | 5 | The climax room is shaped as a climax; branching builds inside its band (P-7-184, P-7-188) |
| 439 | [`S-439-wing-budget-boss-types`](slices/S-439-wing-budget-boss-types/tasks.md) | done 2026-12-17 | 5 | A wing takes its own room budget; the loader refuses a boss type off the deep room (P-7-186, P-7-187) |
| 440 | [`S-440-climax-size-small-wings`](slices/S-440-climax-size-small-wings/tasks.md) | done 2026-12-23 | 34 | The climax takes the climax's sizes; small zones keep their wings; docs and preview follow the claim (P-7-189, P-7-192..195) |
| 454 | [`S-454-graph-tags`](slices/S-454-graph-tags/tasks.md) | done | — | Step 372's graph layer: `swim`, `hidden`, `breach` and `way_in` edge tags written by topology rules, checked at rewrite, at today's rates |
| 455 | [`S-455-theme-grammars`](slices/S-455-theme-grammars/tasks.md) | done 2026-12-23 | 7 merges | A grammar per theme: tomb, mine delve and fortress grow base sets of their own, held by stock-set bands (step 390 proposal 2) |
| 456 | [`S-456-district-shapes`](slices/S-456-district-shapes/tasks.md) | done 2026-12-23 | 13 | Districts that keep their loops: the cut drops the fewest links, and the relationship shapes where it falls (step 390 proposal 4) |
| 457 | [`S-457-drops`](slices/S-457-drops/tasks.md) | done 2026-12-23 | 20 | Drops outside Districts: a `drop` tag in the rule sets at about 1 link in 10, one-way past a point with a climax always reachable, intruders entered one way whole (step 390 proposal 6) |
| 458 | [`S-458-stock-size`](slices/S-458-stock-size/tasks.md) | done 2026-12-23 | 7 | Stock-sized dungeons: the room cap rises to 60 after a timing run, quality bands past 30, and the defaults draw stock's 16 to 40 rooms (step 390 proposal 5) |
| 459 | [`S-459-hall-variety`](slices/S-459-hall-variety/tasks.md) | done 2026-12-31 | — | Halls that vary: a hall length per theme from its stock analogue, and rooms that open into each other in built themes (step 390 proposal 7) |

Also served by: [step 8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md) (room kinds shown through wall shapes; P-5), [step 12](../P-8-world/slices/S-12-world-sockets/tasks.md) (Sites attach to
Sockets; P-8), [step 33](../P-2-traversable/slices/S-33-layout-repair/tasks.md) (contact scoring for breaches; P-2).

With P-5 this pillar holds most of the project's work since [step 5](slices/S-5-outdoor-dungeon/tasks.md) (14 slices, about 480
commits). Its [P-7-Req-2](#p-7-req-2) (topology control) was built without a slice of its own (steps 73 and 82).
