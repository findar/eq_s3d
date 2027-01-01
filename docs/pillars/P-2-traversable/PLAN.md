# P-2 Traversable — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

Every zone the tool hands over is walkable end to end by an EQ-scale player (slope at most 40°,
step-up at most 3 u), proven on the real mesh, not on the room graph. A zone that strands a room is
never shown; it is drawn again.

## Scope

- The walk gate ([`analyzer/traverse.py`](../../../analyzer/traverse.py), [`analyzer/footprints.py`](../../../analyzer/footprints.py)) and its place in the
  pipeline ([`generators/pipeline.py`](../../../generators/pipeline.py): retries, blame, budget, failure log).
- What makes geometry walkable: corridor routing and openings ([`generators/routing.py`](../../../generators/routing.py),
  [`generators/geometry.py`](../../../generators/geometry.py)), elevation and its grade cap ([`generators/layout.py`](../../../generators/layout.py)), stairs,
  bridges, drops.
- Zone-type availability, as far as the gate decides it ([ZG-Req-3](../../umbrella/requirements.md#requirement-3-zone-type-availability), shared with P-1).
- Catching failures earlier than the mesh ([step 33](slices/S-33-layout-repair/tasks.md)'s plan check).

## Non-goals

- How a room looks (P-5) or how the layout is composed (P-7); this pillar only says whether a
  player can walk it.
- An automated in-client walk (needs a running EQEmu server; [umbrella decision 4](../../umbrella/design.md#decisions-made-in-this-revision)).
- Ceiling headroom over every standable face ([umbrella Known Limitation 10](../../umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them); see [P-2-1](OPEN.md#p-2-1)).

## Requirements

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-2-req-1"></a>P-2-Req-1 | The walk gate runs on every zone type | [ZG-Req-4](../../umbrella/requirements.md#requirement-4-traversability-gate) | Built for all four types: room-based types by the mesh walk, landscapes by the bowl gate plus the outdoor dungeon's rooms |
| <a id="p-2-req-2"></a>P-2-Req-2 | Corridors meet rooms flush and climb at walkable grades | [ZG-Req-5](../../umbrella/requirements.md#requirement-5-walkable-connections) | Built: one router (straight, Z or L route), a grade cap of 0.5, ramps split into rises of at most 2.5 u, stairs with risers of at most 2 u, Bridges, one-way drops |
| <a id="p-2-req-3"></a>P-2-Req-3 | Wilderness terrain lines up with the zone (the umbrella asked for rooms on pads in the room graph's frame) | [ZG-Req-6](../../umbrella/requirements.md#requirement-6-wilderness-terrain-alignment) | Superseded: laying the room graph over terrain was rejected in [M1](slices/S-M1-controls-traversability/tasks.md) wave 3. A wilderness is an open landscape with its own bowl gate ([step 1](../P-5-look-and-feel/slices/S-1-wilderness/tasks.md)). [Umbrella decision 42](../../umbrella/design.md#decisions-made-in-this-revision) amended the parent for winding corridors |
| <a id="p-2-req-4"></a>P-2-Req-4 | A natural geometry style for dungeons that stays one connected walkable space | [ZG-Req-7](../../umbrella/requirements.md#requirement-7-natural-geometry-style-for-dungeons) | Served differently: the `rough` wall style ([step 8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md), [umbrella decision 28](../../umbrella/design.md#decisions-made-in-this-revision)) and the `cave` Purpose ([step 21](../P-5-look-and-feel/slices/S-21-cave/tasks.md)). The [M5](../../umbrella/design.md#delivery-plan) `natural.py` transform was never built and is superseded |

This pillar shares [ZG-Req-3](../../umbrella/requirements.md#requirement-3-zone-type-availability) (only zone types that pass the gate are offered) with P-1, which
holds it as [P-1-Req-3](../P-1-web-app/PLAN.md#p-1-req-3).

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-2-Req-1](#p-2-req-1) | [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md) (the gate made sound), [M1](slices/S-M1-controls-traversability/tasks.md) (the gate on every enabled type), steps [1](../P-5-look-and-feel/slices/S-1-wilderness/tasks.md) and [5](../P-7-engaging/slices/S-5-outdoor-dungeon/tasks.md) (the bowl gate), steps [7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md), [8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md), [9](../P-7-engaging/slices/S-9-room-layouts/tasks.md), [10](../P-7-engaging/slices/S-10-wilderness-pois/tasks.md) and [11](../P-5-look-and-feel/slices/S-11-room-decor/tasks.md) (the gate learns each new kind of geometry), [step 28](../P-9-engineering/slices/S-28-test-speed/tasks.md) (the gate's speed), [step 489](slices/S-489-closed-rooms/tasks.md) (a dungeon a player can see out of is refused) |
| [P-2-Req-2](#p-2-req-2) | [M1](slices/S-M1-controls-traversability/tasks.md) (one router, corridor continuity), [step 7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) (stairs and Bridges), steps [23](../P-5-look-and-feel/slices/S-23-winding-tunnels/tasks.md) and [25](../P-5-look-and-feel/slices/S-25-winding-routes/tasks.md) (winding), [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) (drops), [step 33](slices/S-33-layout-repair/tasks.md) (in progress), [step 489](slices/S-489-closed-rooms/tasks.md) (no gap at a doorway) |
| [P-2-Req-3](#p-2-req-3) | [M1](slices/S-M1-controls-traversability/tasks.md) wave 3 (rejected the drape), [step 1](../P-5-look-and-feel/slices/S-1-wilderness/tasks.md) (the landscape) |
| [P-2-Req-4](#p-2-req-4) | [step 8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md) (the `rough` wall style), [step 21](../P-5-look-and-feel/slices/S-21-cave/tasks.md) (the `cave` Purpose) |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| Phase 2 and 2.5 (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#phase-2--25--procedural-geometry--elevation)) | — | done | (before specs) | Box rooms and corridors; elevation, ramps and stairs |
| Organic caves (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#organic-caves--features-removed-in-m0)) | — | removed in [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md) | (before specs) | A cave pipeline built from signed distance fields (SDF); rendered as disconnected blobs |
| [M1](slices/S-M1-controls-traversability/tasks.md) | [`zone-generator-m1-controls-traversability`](slices/S-M1-controls-traversability/tasks.md) | done except the human walk (M1 task 22.5) | 133 | 30-room connectivity, one router, corridor continuity and conflict checks, backend registry, the gate on every enabled type, modes and controls (P-1), Build_Name and the format gate (P-3) |
| 33 | [`zone-generator-layout-repair`](slices/S-33-layout-repair/tasks.md) | parked: stopped after its measure, 2026-11-27 | 4 | Measured where a generate's time goes (210 generates: no gate rejection, 0–0.05% to save; decor 44%, finish 28%, gate 16%, plan 6%), so the plan check and local repair were not built |
| 38 | [`S-38-vertical-travel`](slices/S-38-vertical-travel/tasks.md) | done 2026-12-23 | 5 merges | Rests on long climbs, a spiral stair, a water column swum between Levels ([P-7-38](../P-7-engaging/OPEN.md#p-7-38)) |
| 39 | [`S-39-walk-surface`](slices/S-39-walk-surface/tasks.md) | done 2026-12-23 | 1 merge | Seed 1020's wall across the throat, thin dead-end floor fingers ([P-2-16](OPEN.md#p-2-16), [P-2-15](OPEN.md#p-2-15)) |
| 71 | [`S-71-stair-records`](slices/S-71-stair-records/tasks.md) | done 2026-12-01 | 2 | Stair kinds, flights and landings in the Sidecar and map (P-2-21, P-2-22) |
| 74 | [`S-74-grade-cap`](slices/S-74-grade-cap/tasks.md) | done 2026-12-01 | 2 | The grade cap; conflicts on the path (P-2-13, P-2-20) |
| 79 | [`S-79-floor-fingers`](slices/S-79-floor-fingers/tasks.md) | done 2026-12-23 | 5 | Outline fingers; swims in continuity (P-2-15, P-2-18, P-2-19) |
| 83 | [`S-83-headroom-seams`](slices/S-83-headroom-seams/tasks.md) | done 2026-12-01 | 2 | Headroom over standable faces; seams through walls (P-2-1, P-2-2) |
| 90 | [`S-90-stair-maps`](slices/S-90-stair-maps/tasks.md) | done 2026-12-09 | 4 | Stairs legend; client map labels (P-2-24, P-2-25) |
| 91 | [`S-91-gate-residuals`](slices/S-91-gate-residuals/tasks.md) | done 2026-12-01 | 2 | The named seeds; retire the drop seam gap (P-2-6, P-2-7, P-2-16, P-2-27) |
| 97 | [`S-97-gate-readings`](slices/S-97-gate-readings/tasks.md) | done 2026-12-01 | 2 | Diagonal necks; headroom by area (P-2-28, P-2-31) |
| 102 | [`S-102-stair-labels`](slices/S-102-stair-labels/tasks.md) | done 2026-12-23 | 3 | One finder, every layer (P-2-29, P-2-30) |
| 103 | [`S-103-cut-faces`](slices/S-103-cut-faces/tasks.md) | done 2026-12-02 | 6 | Cut at the ceiling's edge; dais probe; solid hollows (P-2-3, P-2-28, P-2-32) |
| 108 | [`S-108-record-bearing`](slices/S-108-record-bearing/tasks.md) | done 2026-12-02 | 2 | Record bearing (P-2-26) |
| 116 | [`S-116-elevation-bias`](slices/S-116-elevation-bias/tasks.md) | done 2026-12-02 | 4 | Keep the bias; a three-layer stair (P-2-12, P-2-33) |
| 117 | [`S-117-stair-shapes`](slices/S-117-stair-shapes/tasks.md) | done 2026-12-23 | 2 merges | Real flights; waterfall column; smooth ceilings (P-2-34, P-2-35, P-2-36) |
| 118 | [`S-118-stair-towers`](slices/S-118-stair-towers/tasks.md) | done 2026-12-02 | 4 | Stair towers (P-2-38, P-2-40, P-2-41) |
| 124 | [`S-124-stacked-sinks`](slices/S-124-stacked-sinks/tasks.md) | done 2026-12-02 | 3 | Stacked sinks; gate residuals (P-2-4, P-2-37) |
| 125 | [`S-125-water-feeds`](slices/S-125-water-feeds/tasks.md) | done 2026-12-23 | 1 merge | A stream into a water column (P-2-44) |
| 126 | [`S-126-stair-followups`](slices/S-126-stair-followups/tasks.md) | done 2026-12-23 | 2 merges | Spirals, mid-size climbs, headroom both ways (P-2-39, P-2-41, P-2-42, P-2-43) |
| 128 | [`S-128-level-partners`](slices/S-128-level-partners/tasks.md) | done 2026-12-02 | 2 | Level partners keep their sink (P-2-45) |
| 130 | [`S-130-gate-failures`](slices/S-130-gate-failures/tasks.md) | done 2026-12-02 | 3 | Four builds that fail the gate on master (P-2-46, P-2-49) |
| 131 | [`S-131-stair-share`](slices/S-131-stair-share/tasks.md) | done 2026-12-02 | 3 | Spiral share; stair headroom in the gate (P-2-51, P-2-53) |
| 134 | [`S-134-level-groups`](slices/S-134-level-groups/tasks.md) | done 2026-12-02 | 2 | Level groups keep their sink (P-2-54) |
| 136 | [`S-136-column-count`](slices/S-136-column-count/tasks.md) | done 2026-12-03 | 2 | Water columns back to their share (P-2-58) |
| 137 | [`S-137-handcount-down`](slices/S-137-handcount-down/tasks.md) | done 2026-12-03 | 2 | A hand-count stair's full headroom walked down (P-2-57) |
| 139 | [`S-139-water-sources`](slices/S-139-water-sources/tasks.md) | done 2026-12-23 | 1 merge | A seep and a spring with a visible source (the user's look at step 125, P-5-74) |
| 140 | [`S-140-stair-walls`](slices/S-140-stair-walls/tasks.md) | done 2026-12-08 | 5 | A turning stair's divider wall and lane width; 117.3's spiral link (the user's look at step 117) |
| 143 | [`S-143-stairwell-band`](slices/S-143-stairwell-band/tasks.md) | done 2026-12-03 | 2 | A water column checked at its own height band (step 136's follow-up) |
| 177 | [`S-177-open-wells`](slices/S-177-open-wells/tasks.md) | done 2026-12-03 | 2 | Stock stair wells surveyed (P-2-65) |
| 178 | [`S-178-built-wells`](slices/S-178-built-wells/tasks.md) | done 2026-12-04 | 2 | Railed and open stair wells (P-2-66) |
| 182 | [`S-182-flat-steps`](slices/S-182-flat-steps/tasks.md) | done 2026-12-04 | 2 | The stair survey finishes (P-2-67) |
| 185 | [`S-185-text-zones`](slices/S-185-text-zones/tasks.md) | done 2026-12-04 | 2 | Surveys read EQTZ zones (P-2-68) |
| 193 | [`S-193-safe-wells`](slices/S-193-safe-wells/tasks.md) | done 2026-12-04 | 2 | Open wells under fall damage (P-2-70) |
| 194 | [`S-194-roofed-stairs`](slices/S-194-roofed-stairs/tasks.md) | done 2026-12-04 | 2 | Indoor stairs judged one by one (P-2-71, P-2-74) |
| 200 | [`S-200-survey-roofs`](slices/S-200-survey-roofs/tasks.md) | done 2026-12-04 | 2 | stair_survey judges each stair (P-2-78) |
| 201 | [`S-201-reachable-stairs`](slices/S-201-reachable-stairs/tasks.md) | done 2026-12-04 | 2 | Surveys count reachable stairs (P-2-79) |
| 202 | [`S-202-survey-reach`](slices/S-202-survey-reach/tasks.md) | done 2026-12-04 | 2 | stair_survey counts reached stairs (P-2-83) |
| 206 | [`S-206-eqtz-water`](slices/S-206-eqtz-water/tasks.md) | done 2026-12-04 | 2 | EQTZ water against the server (P-2-73) |
| 210 | [`S-210-water-by-type`](slices/S-210-water-by-type/tasks.md) | done 2026-12-04 | 2 | EQTZ water by its type (P-2-85) |
| 216 | [`S-216-big-race-wells`](slices/S-216-big-race-wells/tasks.md) | done 2026-12-04 | 2 | Options for big races' open wells (P-2-76) |
| 218 | [`S-218-pit-ramps`](slices/S-218-pit-ramps/tasks.md) | done 2026-12-05 | 6 | A digging race climbs by a dug pit ramp |
| 225 | [`S-225-part-open-wells`](slices/S-225-part-open-wells/tasks.md) | done 2026-12-23 | 1 merge | A well opens only where its fall is safe |
| 228 | [`S-228-corr5-seam`](slices/S-228-corr5-seam/tasks.md) | done 2026-12-04 | 2 | Seed 2003's open corridor seam closed at its root |
| 231 | [`S-231-pit-gap`](slices/S-231-pit-gap/tasks.md) | done 2026-12-04 | 2 | Seed 2016's pit ramp gap found and fixed |
| 233 | [`S-233-railed-stock`](slices/S-233-railed-stock/tasks.md) | done 2026-12-05 | 2 | Railed wells measured against stock's, then built to match |
| 239 | [`S-239-uneven-pits`](slices/S-239-uneven-pits/tasks.md) | done 2026-12-05 | 2 | A pit ramp dug unevenly: oval, its path's width changing |
| 240 | [`S-240-ladders`](slices/S-240-ladders/tasks.md) | done 2026-12-05 | 2 | How stock builds ladders, and how ours would |
| 242 | [`S-242-ladder-model`](slices/S-242-ladder-model/tasks.md) | done 2026-12-23 | 4 | A marked ladder model, tried in the client |
| 259 | [`S-259-kobold-paths`](slices/S-259-kobold-paths/tasks.md) | done 2026-12-05 | 2 | Small races' pit paths vary in width |
| 260 | [`S-260-ramp-runs`](slices/S-260-ramp-runs/tasks.md) | done 2026-12-05 | 3 | Grade caps read the built run; bridge decks at the plane |
| 265 | [`S-265-inside-bends`](slices/S-265-inside-bends/tasks.md) | done 2026-12-05 | 2 | Bends capped by their inner edge |
| 270 | [`S-270-relax-residual`](slices/S-270-relax-residual/tasks.md) | done 2026-12-05 | 2 | No rounding past the grade cap |
| 302 | [`S-302-ladder-wood`](slices/S-302-ladder-wood/tasks.md) | done 2026-12-06 | 2 | Ladders in the zone's wood |
| 304 | [`S-304-dug-straight-ramp`](slices/S-304-dug-straight-ramp/tasks.md) | done 2026-12-06 | 2 | A digging race's short climb is dug |
| 306 | [`S-306-edit-stair-pits`](slices/S-306-edit-stair-pits/tasks.md) | done 2026-12-06 | 2 | Edit-added stairs dug as pits |
| 308 | [`S-308-build-ladders`](slices/S-308-build-ladders/tasks.md) | done 2026-12-08 | 6 | Ladders chosen, placed and climbed (P-2-100) |
| 310 | [`S-310-edit-dug-climbs`](slices/S-310-edit-dug-climbs/tasks.md) | done 2026-12-07 | 2 | Short edit-joined climbs dug (P-2-117) |
| 318 | [`S-318-water-below-doors`](slices/S-318-water-below-doors/tasks.md) | done 2026-12-08 | 4 | Water never above an adjacent floor (281.3) |
| 322 | [`S-322-real-rails`](slices/S-322-real-rails/tasks.md) | done 2026-12-08 | 4 | A well's rail with posts and gaps (225) |
| 323 | [`S-323-spring-curve`](slices/S-323-spring-curve/tasks.md) | done 2026-12-23 | 1 merge | A spring's fall curves into the stream (139.2) |
| 330 | [`S-330-gate-residuals`](slices/S-330-gate-residuals/tasks.md) | done 2026-12-08 | 2 | Mine_delve seed 30 and a raced forge seam (P-7-133, P-5-168) |
| 351 | [`S-351-grade-cap`](slices/S-351-grade-cap/tasks.md) | done 2026-12-08 | 2 | Every corridor's rise within the grade cap, flat cities too (P-2-126) |
| 403 | [`S-403-frame-gap`](slices/S-403-frame-gap/tasks.md) | done 2026-12-10 | 2 | One plane at every door: no "no floor through the frame" rejects (P-2-129) |
| 489 | [`S-489-closed-rooms`](slices/S-489-closed-rooms/tasks.md) | done 2026-12-26 | 5 merges | A check that says whether a player can see out of a built dungeon; the two faults that left gaps over doorways fixed; a dungeon with a gap is refused |
| 510 | [`S-510-short-stairs`](slices/S-510-short-stairs/tasks.md) | in flight | — | A stair takes about a third of the time it did: floors nearer together, longer flights |

Also served by: [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md) (the gate's adjacency made sound; filed under P-9), [step 7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) (the gate
learns stairs and bridges and stands on floors only; P-7), [step 8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md) (Outline floors and Throats;
P-5), [step 9](../P-7-engaging/slices/S-9-room-layouts/tasks.md) (Features and Transitions; P-7), [step 10](../P-7-engaging/slices/S-10-wilderness-pois/tasks.md) (Footprints of placed models; P-7),
[step 11](../P-5-look-and-feel/slices/S-11-room-decor/tasks.md) (placed Props; P-5), [step 16](../P-6-iterative-feedback/slices/S-16-partial-rebuild/tasks.md) (the partial gate against a kept shell; P-6), [step 28](../P-9-engineering/slices/S-28-test-speed/tasks.md) (the
gate's hot loops on arrays; P-9), [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) (one-way drops, strong connectivity; P-7).

The gate learns each new kind of geometry before any generator makes it; that rule is why most
of this pillar's work sits inside other pillars' slices.
