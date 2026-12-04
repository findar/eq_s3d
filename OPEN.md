# Open items

Every known open item in one list, rolled up from the pillars' `OPEN.md` files under
[`docs/pillars/`](docs/pillars/README.md). Each pillar file has the item's full text and says how
it was checked. Each ID below links to that row.

The list was built at master `c3d9b99` (2026-11-27, the commit that opened the project-docs
spec) from these sources:

- every step spec's `archive.md` "Follow-ups";
- in [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md): the "Carried from step N" lists in "Pick up here", "Known issues" and "Design work
  captured";
- the umbrella design's [Known Limitations](docs/umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them);
- the gaps found on 2026-11-27, listed in [project-docs requirement 3](docs/pillars/P-9-engineering/slices/S-project-docs/requirements.md#requirements).

It was reconciled on 2026-11-28 in project-docs task 6 (steps 32 to 35 closed, step 33 parked,
step 36 opened). Duplicates were merged. Each item was checked against the code; the ones already fixed are
listed at the end with their commit.

IDs are `P-<n>-<k>`: pillar number, then item number ([`docs/STYLE.md`](docs/STYLE.md)).
**Status**: **open** (to do), **parked** (known, deliberately left), **waiting** (on the user's
word or eyes), **in flight** (an active step covers it). **Source**: where the item was first
recorded; "step N archive" is that step's `archive.md` "Follow-ups".

## Summary

| Pillar | Open | In flight | Parked | Waiting | Total | Already fixed |
|---|---|---|---|---|---|---|
| [P-1 Web app and controls](docs/pillars/P-1-web-app/OPEN.md) | 24 | 0 | 4 | 2 | 30 | 16 |
| [P-2 Traversable](docs/pillars/P-2-traversable/OPEN.md) | 26 | 0 | 3 | 1 | 30 | 37 |
| [P-3 Usable in RoF2 and EQEmu](docs/pillars/P-3-rof2-eqemu/OPEN.md) | 6 | 0 | 1 | 7 | 14 | 6 |
| [P-4 True-layout artifacts](docs/pillars/P-4-true-layout/OPEN.md) | 7 | 0 | 0 | 1 | 8 | 7 |
| [P-5 EverQuest look and feel](docs/pillars/P-5-look-and-feel/OPEN.md) | 49 | 0 | 4 | 5 | 58 | 36 |
| [P-6 Iterative feedback](docs/pillars/P-6-iterative-feedback/OPEN.md) | 15 | 0 | 0 | 1 | 16 | 8 |
| [P-7 Engaging every time](docs/pillars/P-7-engaging/OPEN.md) | 39 | 1 | 2 | 6 | 48 | 41 |
| [P-8 World](docs/pillars/P-8-world/OPEN.md) | 2 | 0 | 0 | 1 | 3 | 2 |
| [P-9 Engineering](docs/pillars/P-9-engineering/OPEN.md) | 10 | 0 | 2 | 0 | 12 | 42 |
| **All** | **178** | **1** | **16** | **24** | **219** | **195** |

## Waiting on the user

These need a decision or a look; nothing else unblocks them.

| ID | Item | Pillar |
|---|---|---|
| [S-140 task 4](docs/pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) | Look at step 140's stair walls: a tower with its divider and one without (re-asks 117.1) ([acceptance](docs/acceptance/S-140-stair-walls.md)) | P-2 |
| [S-139 task 3](docs/pillars/P-2-traversable/slices/S-139-water-sources/tasks.md) | Look at step 139's water sources: a seep from a lip (re-asks 125.2) and a stream's spring ([acceptance](docs/acceptance/S-139-water-sources.md)) | P-2 |
| [S-126 task 4](docs/pillars/P-2-traversable/slices/S-126-stair-followups/tasks.md) | Step 126's stairs passed the look (2026-12-03); the walk checks up and down (126.1 to 126.3) wait on an in-game test ([acceptance](docs/acceptance/S-126-stair-followups.md)) | P-2 |
| [S-125 task 3](docs/pillars/P-2-traversable/slices/S-125-water-feeds/tasks.md) | Step 125's seep (125.2) failed the look; 125.1 passed. Waits on [step 139](docs/pillars/P-2-traversable/slices/S-139-water-sources/tasks.md)'s look ([acceptance](docs/acceptance/S-125-water-feeds.md)) | P-2 |
| [S-117 task 5](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/tasks.md) | Step 117's stair shapes: 117.1 tight, no divider thickness, and 117.3's link builds no spiral (both [step 140](docs/pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md)); 117.2 fine but for its source ([step 139](docs/pillars/P-2-traversable/slices/S-139-water-sources/tasks.md)) ([acceptance](docs/acceptance/S-117-stair-shapes.md)) | P-2 |
| [S-114 task 3](docs/pillars/P-7-engaging/slices/S-114-raced-drops/tasks.md) | Look at step 114's raced drops: a raced return and a race-less stair breach ([acceptance](docs/acceptance/S-114-raced-drops.md)) | P-7 |
| [S-112 task 4](docs/pillars/P-5-look-and-feel/slices/S-112-reroll-walls/tasks.md) | Look at step 112's quick reroll and wall Props ([acceptance](docs/acceptance/S-112-reroll-walls.md)) | P-5 |
| [S-110 task 4](docs/pillars/P-5-look-and-feel/slices/S-110-decor-scale/tasks.md) | Look at step 110's decor scale: big Props in a fortress and a cave ([acceptance](docs/acceptance/S-110-decor-scale.md)) | P-5 |
| [S-109 task 4](docs/pillars/P-5-look-and-feel/slices/S-109-props-kept/tasks.md) | Look at step 109's props kept: the outdoor dungeon's kept throne and a quick open ([acceptance](docs/acceptance/S-109-props-kept.md)) | P-5 |
| [S-106 task 4](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/tasks.md) | Look at step 106's decor data: the slab, the crate and city seed 11's climax ([acceptance](docs/acceptance/S-106-decor-data.md)) | P-5 |
| [S-105 task 3](docs/pillars/P-3-rof2-eqemu/slices/S-105-door-fit/tasks.md) | Look in the test client at step 105's doors: a giant's and a human's fortress door ([acceptance](docs/acceptance/S-105-door-fit.md)) | P-3 |
| [S-102 task 3](docs/pillars/P-2-traversable/slices/S-102-stair-labels/tasks.md) | Look at step 102's stair labels: both maps agree, a label on each layer ([acceptance](docs/acceptance/S-102-stair-labels.md)) | P-2 |
| [S-100 task 4](docs/pillars/P-5-look-and-feel/slices/S-100-shown-warm/tasks.md) | Look at step 100's shown warm: an older build's room view and reroll ([acceptance](docs/acceptance/S-100-shown-warm.md)) | P-5 |
| [S-99 task 4](docs/pillars/P-6-iterative-feedback/slices/S-99-hill-edits/tasks.md) | Look at step 99's hill edits: a resized room under a hill, the entrance room's refusal, the depths ([acceptance](docs/acceptance/S-99-hill-edits.md)) | P-6 |
| [S-98 task 4](docs/pillars/P-1-web-app/slices/S-98-page-tidy/tasks.md) | Look at step 98's page tidy: an outdoor loop prompt's Topology line and loops, District names ([acceptance](docs/acceptance/S-98-page-tidy.md)) | P-1 |
| [S-93 task 4](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/tasks.md) | Look at step 93's outdoor edits: room edits on a hill ([acceptance](docs/acceptance/S-93-outdoor-edits.md)) | P-6 |
| [S-90 task 3](docs/pillars/P-2-traversable/slices/S-90-stair-maps/tasks.md) | Look at step 90's stair maps: stair marks on the Map and the client map ([acceptance](docs/acceptance/S-90-stair-maps.md)) | P-2 |
| [S-89 task 4](docs/pillars/P-1-web-app/slices/S-89-planner-followups/tasks.md) | Look at step 89's planner follow-ups: topology words and the plan readout ([acceptance](docs/acceptance/S-89-planner-followups.md)) | P-1 |
| [S-86 task 5](docs/pillars/P-7-engaging/slices/S-86-outdoor-followups/tasks.md) | Look at step 86's outdoor follow-ups: a giant's approach, human Small and Medium ([acceptance](docs/acceptance/S-86-outdoor-followups.md)) | P-7 |
| [S-85 task 4](docs/pillars/P-6-iterative-feedback/slices/S-85-room-edits/tasks.md) | Look at step 85's room edits: added and removed rooms ([acceptance](docs/acceptance/S-85-room-edits.md)) | P-6 |
| [S-84 task 4](docs/pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/tasks.md) | Look in the test client at step 84's zone row and doors: sky and fog, a fortress door ([acceptance](docs/acceptance/S-84-zone-row-doors.md)) | P-3 |
| [S-82 task 4](docs/pillars/P-1-web-app/slices/S-82-page-words/tasks.md) | Look at step 82's page and words: W after Generate, a linear prompt's plan ([acceptance](docs/acceptance/S-82-page-words.md)) | P-1 |
| [S-80 task 4](docs/pillars/P-6-iterative-feedback/slices/S-80-edit-tint/tasks.md) | Look at step 80's edit tint: classic, city and District edits; one answer also ticks step 50's task 4 ([acceptance](docs/acceptance/S-80-edit-tint.md)) | P-6 |
| [S-79 task 4](docs/pillars/P-2-traversable/slices/S-79-floor-fingers/tasks.md) | Look at step 79's floor fingers: shaved rough rooms ([acceptance](docs/acceptance/S-79-floor-fingers.md)) | P-2 |
| [S-78 task 4](docs/pillars/P-4-true-layout/slices/S-78-district-map/tasks.md) | Look at step 78's District map: a stacked District, a wrapping District ([acceptance](docs/acceptance/S-78-district-map.md)) | P-4 |
| [S-77 task 4](docs/pillars/P-1-web-app/slices/S-77-page-readout/tasks.md) | Look at step 77's page readout: the rule set, the page in a background tab ([acceptance](docs/acceptance/S-77-page-readout.md)) | P-1 |
| [S-73 task 4](docs/pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/tasks.md) | Look at step 73's rebuild edits: more loops, fewer loops, make it linear ([acceptance](docs/acceptance/S-73-rebuild-edits.md)) | P-6 |
| [S-72 task 4](docs/pillars/P-7-engaging/slices/S-72-outdoor-sizes/tasks.md) | Look at step 72's outdoor sizes: the four Sizes in order, the farmstead point ([acceptance](docs/acceptance/S-72-outdoor-sizes.md)) | P-7 |
| [S-70 task 4](docs/pillars/P-1-web-app/slices/S-70-page-followups/tasks.md) | Look at step 70's page follow-ups: header-button keys, race homes ([acceptance](docs/acceptance/S-70-page-followups.md)) | P-1 |
| [S-67 task 4](docs/pillars/P-4-true-layout/slices/S-67-map-names/tasks.md) | Look at step 67's map names: labels apart, District regions edge to edge ([acceptance](docs/acceptance/S-67-map-names.md)) | P-4 |
| [S-66 task 5](docs/pillars/P-7-engaging/slices/S-66-outdoor-fixes/tasks.md) | Look at step 66's outdoor dungeon fixes: dragon seed 15, the four Sizes, an unbacked approach ([acceptance](docs/acceptance/S-66-outdoor-fixes.md)) | P-7 |
| [S-63 task 3](docs/pillars/P-1-web-app/slices/S-63-page-fixes/tasks.md) | Look at step 63's page fixes: tooltips, script-set values, WASD on focus, the rule set ([acceptance](docs/acceptance/S-63-page-fixes.md)) | P-1 |
| [S-43 task 4](docs/pillars/P-5-look-and-feel/slices/S-43-feature-tops/tasks.md) | Look at step 43's Feature tops: plinths, altars and rocks seen from above ([acceptance](docs/acceptance/S-43-feature-tops.md)) | P-5 |
| [S-38 task 8](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md) | Look at step 38's vertical travel: landings, spirals and water columns ([acceptance](docs/acceptance/S-38-vertical-travel.md)) | P-2 |
| [S-62 task 5](docs/pillars/P-7-engaging/slices/S-62-district-looks/tasks.md) | Look at step 62's District looks: light across a Threshold, each cave District's grotto boss ([acceptance](docs/acceptance/S-62-district-looks.md)) | P-7 |
| [S-61 task 3](docs/pillars/P-6-iterative-feedback/slices/S-61-edit-ops/tasks.md) | Look at step 61's edit ops: water, lava and ice put in and taken out, flatter and steeper ([acceptance](docs/acceptance/S-61-edit-ops.md)) | P-6 |
| [S-60 task 5](docs/pillars/P-7-engaging/slices/S-60-site-weights/tasks.md) | Look at step 60's Site weights: a wilderness's Site kinds and an outdoor dungeon's farmstead ([acceptance](docs/acceptance/S-60-site-weights.md)) | P-7 |
| [S-59 task 4](docs/pillars/P-5-look-and-feel/slices/S-59-room-view/tasks.md) | Look at step 59's room view: a Site in the list, a reroll dropping the blocking Prop ([acceptance](docs/acceptance/S-59-room-view.md)) | P-5 |
| [S-58 task 3](docs/pillars/P-1-web-app/slices/S-58-prompt-words/tasks.md) | Look at step 58's prompt words ([acceptance](docs/acceptance/S-58-prompt-words.md)) | P-1 |
| [S-57 task 4](docs/pillars/P-5-look-and-feel/slices/S-57-room-tools/tasks.md) | Look at step 57's room tools ([acceptance](docs/acceptance/S-57-room-tools.md)) | P-5 |
| [S-54 task 4](docs/pillars/P-7-engaging/slices/S-54-district-purpose/tasks.md) | Look at step 54's District purposes ([acceptance](docs/acceptance/S-54-district-purpose.md)) | P-7 |
| [S-48 task 4](docs/pillars/P-1-web-app/slices/S-48-names/tasks.md) | Look at step 48's names and map labels ([acceptance](docs/acceptance/S-48-names.md)) | P-1 |
| [S-50 task 4](docs/pillars/P-6-iterative-feedback/slices/S-50-edit-followups/tasks.md) | Look at step 50's edit follow-ups ([acceptance](docs/acceptance/S-50-edit-followups.md)) | P-6 |
| [S-53 task 5](docs/pillars/P-7-engaging/slices/S-53-sites/tasks.md) | Look at step 53's wilderness sites ([acceptance](docs/acceptance/S-53-sites.md)) | P-7 |
| [S-55 task 4](docs/pillars/P-3-rof2-eqemu/slices/S-55-door-models/tasks.md) | Check step 55's door models in the client ([acceptance](docs/acceptance/S-55-door-models.md)) | P-3 |
| [S-51 task 3](docs/pillars/P-5-look-and-feel/slices/S-51-preview-water/tasks.md) | Look at step 51's water in the preview ([acceptance](docs/acceptance/S-51-preview-water.md)); not looked at in the browser | P-5 |
| [S-46 task 5](docs/pillars/P-1-web-app/slices/S-46-cli-planner/tasks.md) | Look at step 46's CLI flags, race homes and cave words ([acceptance](docs/acceptance/S-46-cli-planner.md)) | P-1 |
| [S-45 task 3](docs/pillars/P-4-true-layout/slices/S-45-map-labels/tasks.md) | Look at step 45's map labels and layers ([acceptance](docs/acceptance/S-45-map-labels.md)) | P-4 |
| [S-39 task 5](docs/pillars/P-2-traversable/slices/S-39-walk-surface/tasks.md) | Look at step 39's walk surface fixes ([acceptance](docs/acceptance/S-39-walk-surface.md)) | P-2 |
| [S-42 task 5](docs/pillars/P-7-engaging/slices/S-42-entrance-gap/tasks.md) | Look at step 42's entrance gap ([acceptance](docs/acceptance/S-42-entrance-gap.md)) | P-7 |
| [S-44 task 3](docs/pillars/P-1-web-app/slices/S-44-web-polish/tasks.md) | Look at step 44's web polish ([acceptance](docs/acceptance/S-44-web-polish.md)) | P-1 |
| [S-47 task 4](docs/pillars/P-3-rof2-eqemu/slices/S-47-zone-row/tasks.md) | Check step 47's zone row in the client ([acceptance](docs/acceptance/S-47-zone-row.md)) | P-3 |
| [P-1-20](docs/pillars/P-1-web-app/OPEN.md#p-1-20) | Look at decor off by default in the browser (the Decor list on None, a page generate building bare rooms) | P-1 |
| [P-1-21](docs/pillars/P-1-web-app/OPEN.md#p-1-21) | The map labels a District with its raw Purpose | open | [step 41 archive](docs/pillars/P-1-web-app/slices/S-41-web-followups/archive.md#follow-ups) |
| [P-3-1](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-1) | Load an exported zone in the RoF2 client and apply its SQL on an EQEmu server (never done) | P-3 |
| [P-3-2](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-2), [P-3-3](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-3), [P-3-10](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-10) | In the client: door swing, object rotation direction, a hand-renamed export | P-3 |
| [P-3-7](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-7) | Spawns: should the tool populate a zone at all? | P-3 |
| [P-3-8](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-8) | Client art in exports: how to treat a build that packs models from the user's install | P-3 |
| [P-3-9](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-9) | `.s3d` era output: wanted? | P-3 |
| [P-4-5](docs/pillars/P-4-true-layout/OPEN.md#p-4-5) | The in-client map window (follows [P-3-1](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-1)) | P-4 |
| [P-1-15](docs/pillars/P-1-web-app/OPEN.md#p-1-15) | [Umbrella decision 19](docs/umbrella/design.md#decisions-made-in-this-revision)'s content renames (`purpose`, `builder`, `inhabitants`, `element`, `condition`): still wanted? | P-1 |
| [P-7-1](docs/pillars/P-7-engaging/OPEN.md#p-7-1) | Topology control ([P-7-Req-2](docs/pillars/P-7-engaging/PLAN.md#p-7-req-2)): still wanted, given Graph rule sets? | P-7 |
| [P-7-2](docs/pillars/P-7-engaging/OPEN.md#p-7-2) | Districts on by default for 8+ rooms? | P-7 |
| [P-8-1](docs/pillars/P-8-world/OPEN.md#p-8-1) | The multi-zone world design review | P-8 |
| [P-2-11](docs/pillars/P-2-traversable/OPEN.md#p-2-11) | The [M1](docs/pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md) human acceptance walk (M1 task 22.5) | P-2 |
| [P-5-33](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-33) to [P-5-37](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-37), [P-6-4](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-4), [P-7-34](docs/pillars/P-7-engaging/OPEN.md#p-7-34) to [P-7-37](docs/pillars/P-7-engaging/OPEN.md#p-7-37) | Looks not taken: steps whose result nobody has looked at in 3D (listed below) | P-5, P-6, P-7 |

## The gaps found on 2026-11-27

| Gap | Item |
|---|---|
| No in-client proof | [P-3-1](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-1) (and [P-3-2](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-2), [P-3-3](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-3), [P-4-5](docs/pillars/P-4-true-layout/OPEN.md#p-4-5)) |
| EQEmu server map, water and nav files | [P-3-6](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-6) |
| Authoring hand-off | [P-6-8](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-8): the manual finishing pass has no export to an editing tool and no guide beyond the sidecar |
| Spawns | [P-3-7](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-7) |
| Client performance | [P-3-12](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-12) |
| `.s3d` era | [P-3-9](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-9) |
| Client art in exports | [P-3-8](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-8) |
| CI, releases, migrations, user docs | [P-9-1](docs/pillars/P-9-engineering/OPEN.md#p-9-1) |
| Failure dashboard | [P-9-2](docs/pillars/P-9-engineering/OPEN.md#p-9-2) |

## Every open item

### P-1 Web app and controls

| ID | Item | Status | Source |
|---|---|---|---|
| [P-1-3](docs/pillars/P-1-web-app/OPEN.md#p-1-3) | Hidden controls still sent (sidecar records them) | parked | [step 14 archive](docs/pillars/P-1-web-app/slices/S-14-web-cleanup/archive.md) |
| [P-1-5](docs/pillars/P-1-web-app/OPEN.md#p-1-5) | Decor tooltip says "in the rooms" | open | [step 11 archive](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) |
| [P-1-6](docs/pillars/P-1-web-app/OPEN.md#p-1-6) | Control values set by script don't reach the page's state | open | [step 17 archive](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/archive.md) |
| [P-1-7](docs/pillars/P-1-web-app/OPEN.md#p-1-7) | WASD while the Hall length slider has focus: unchecked | open | [step 30 archive](docs/pillars/P-7-engaging/slices/S-30-hall-length/archive.md) |
| [P-1-8](docs/pillars/P-1-web-app/OPEN.md#p-1-8) | CLI has no theme, race, tint, winding or hall-length flags | open | [step 6 archive](docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md); found by [project-docs task 1](docs/pillars/P-9-engineering/slices/S-project-docs/cards/01-proposal.md) |
| [P-1-10](docs/pillars/P-1-web-app/OPEN.md#p-1-10) | A race with no theme builds fortress rooms | open | [step 6 archive](docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md) |
| [P-1-12](docs/pillars/P-1-web-app/OPEN.md#p-1-12) | `tsc` errors; `@types/three` deferred | parked | [step 17 archive](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/archive.md); [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-1-13](docs/pillars/P-1-web-app/OPEN.md#p-1-13) | `.js` served as `text/plain` via port 8000 on this machine | open | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-1-14](docs/pillars/P-1-web-app/OPEN.md#p-1-14) | One ~570 kB web bundle chunk | parked | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-1-15](docs/pillars/P-1-web-app/OPEN.md#p-1-15) | [Umbrella decision 19](docs/umbrella/design.md#decisions-made-in-this-revision)'s content renames never landed | waiting | found by [project-docs task 1](docs/pillars/P-9-engineering/slices/S-project-docs/cards/01-proposal.md) |
| [P-1-16](docs/pillars/P-1-web-app/OPEN.md#p-1-16) | Server doesn't auto-reload | parked | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-1-20](docs/pillars/P-1-web-app/OPEN.md#p-1-20) | Decor off by default not looked at in the browser | waiting | [step 34 archive](docs/pillars/P-5-look-and-feel/slices/S-34-decor-off/archive.md#follow-ups) |
| [P-1-22](docs/pillars/P-1-web-app/OPEN.md#p-1-22) | A value set by script shows on the panel only at the next Generate | open | [step 44 archive](docs/pillars/P-1-web-app/slices/S-44-web-polish/archive.md#follow-ups) |
| [P-1-23](docs/pillars/P-1-web-app/OPEN.md#p-1-23) | The plain-word rule is written twice (page and map) | open | [step 45 archive](docs/pillars/P-4-true-layout/slices/S-45-map-labels/archive.md#follow-ups) |
| [P-1-24](docs/pillars/P-1-web-app/OPEN.md#p-1-24) | A race's home theme is set in code, not rule data | open | [step 46 archive](docs/pillars/P-1-web-app/slices/S-46-cli-planner/archive.md#follow-ups) |
| [P-1-25](docs/pillars/P-1-web-app/OPEN.md#p-1-25) | The panel doesn't show the rule set a description chose | open | [step 58 archive](docs/pillars/P-1-web-app/slices/S-58-prompt-words/archive.md#follow-ups) |
| [P-1-27](docs/pillars/P-1-web-app/OPEN.md#p-1-27) | WASD acts while a header button has focus | open | [step 63 archive](docs/pillars/P-1-web-app/slices/S-63-page-fixes/archive.md#follow-ups) |
| [P-1-28](docs/pillars/P-1-web-app/OPEN.md#p-1-28) | The page's plan types lag the server | open | [step 63 archive](docs/pillars/P-1-web-app/slices/S-63-page-fixes/archive.md#follow-ups) |
| [P-1-29](docs/pillars/P-1-web-app/OPEN.md#p-1-29) | The page hangs in a hidden Browser pane | open | [step 63 archive](docs/pillars/P-1-web-app/slices/S-63-page-fixes/archive.md#follow-ups) |
| [P-1-30](docs/pillars/P-1-web-app/OPEN.md#p-1-30) | Step 46's acceptance names the old race table | open | [step 70 archive](docs/pillars/P-1-web-app/slices/S-70-page-followups/archive.md#follow-ups) |
| [P-1-31](docs/pillars/P-1-web-app/OPEN.md#p-1-31) | `scene.ts` widens the sidecar for `edit.tint` | open | [step 70 archive](docs/pillars/P-1-web-app/slices/S-70-page-followups/archive.md#follow-ups) |
| [P-1-32](docs/pillars/P-1-web-app/OPEN.md#p-1-32) | W does nothing after Generate until the view is clicked | open | [step 70 archive](docs/pillars/P-1-web-app/slices/S-70-page-followups/archive.md#follow-ups) |
| [P-1-33](docs/pillars/P-1-web-app/OPEN.md#p-1-33) | Prompt topology words don't set the `topology` field | open | [step 73 archive](docs/pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/archive.md#follow-ups) |
| [P-1-34](docs/pillars/P-1-web-app/OPEN.md#p-1-34) | The plan readout doesn't show the topology | open | [step 82 archive](docs/pillars/P-1-web-app/slices/S-82-page-words/archive.md#follow-ups) |
| [P-1-35](docs/pillars/P-1-web-app/OPEN.md#p-1-35) | The LLM planner ignores topology words | open | [step 82 archive](docs/pillars/P-1-web-app/slices/S-82-page-words/archive.md#follow-ups) |
| [P-1-36](docs/pillars/P-1-web-app/OPEN.md#p-1-36) | Stale "only an edit sets it" comments | open | [step 89 archive](docs/pillars/P-1-web-app/slices/S-89-planner-followups/archive.md#follow-ups) |
| [P-1-37](docs/pillars/P-1-web-app/OPEN.md#p-1-37) | The topology zone-type list has a third copy | open | [step 89 archive](docs/pillars/P-1-web-app/slices/S-89-planner-followups/archive.md#follow-ups) |
| [P-1-38](docs/pillars/P-1-web-app/OPEN.md#p-1-38) | Outdoor loop words pick the rule set | open | [step 93 archive](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/archive.md#follow-ups) |
| [P-1-43](docs/pillars/P-1-web-app/OPEN.md#p-1-43) | A village in the wilderness plans a city | open | [step 129 archive](docs/pillars/P-1-web-app/slices/S-129-city-words/archive.md#follow-ups) |

### P-2 Traversable

| ID | Item | Status | Source |
|---|---|---|---|
| [P-5-38](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-38) | Decor cuts into a room floor (cave classic dramatic 21 s1866540615; moved from P-2-5: decor generation, not cave generation) | parked | steps [30](docs/pillars/P-7-engaging/slices/S-30-hall-length/archive.md) and [31](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md) archives |
| [P-2-9](docs/pillars/P-2-traversable/OPEN.md#p-2-9) | Check the plan before the mesh | parked | [step 30 archive](docs/pillars/P-7-engaging/slices/S-30-hall-length/archive.md) |
| [P-2-10](docs/pillars/P-2-traversable/OPEN.md#p-2-10) | Intersecting corridors on the elevated path (seed 105770060) | parked | [M1](docs/pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md) |
| [P-2-11](docs/pillars/P-2-traversable/OPEN.md#p-2-11) | [M1](docs/pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md) human acceptance walk (22.5) | waiting | M1 |
| [P-2-14](docs/pillars/P-2-traversable/OPEN.md#p-2-14) | Loops-first planning; corridors as placed blocks | parked (step 33 stopped) | [step 33 archive](docs/pillars/P-2-traversable/slices/S-33-layout-repair/archive.md) |
| [P-2-15](docs/pillars/P-2-traversable/OPEN.md#p-2-15) | Outlines keep dead-end floor fingers narrower than the player | open | [step 35](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 4 review |
| [P-2-17](docs/pillars/P-2-traversable/OPEN.md#p-2-17) | The rebuild's shell key leaves out the spec's water regions | open | [step 38 archive](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) |
| [P-2-18](docs/pillars/P-2-traversable/OPEN.md#p-2-18) | `corridor_continuity` doesn't know about swims | open | [step 38 archive](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) |
| [P-2-19](docs/pillars/P-2-traversable/OPEN.md#p-2-19) | Four short floor fingers (about 4 u) remain in rough rooms | open | [step 39 archive](docs/pillars/P-2-traversable/slices/S-39-walk-surface/archive.md#follow-ups) |
| [P-2-23](docs/pillars/P-2-traversable/OPEN.md#p-2-23) | A room edit leaves a shaft's water region behind | open | [step 38 archive](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) |
| [P-2-24](docs/pillars/P-2-traversable/OPEN.md#p-2-24) | The map's Stairs layer has no legend row | open | [step 71 archive](docs/pillars/P-2-traversable/slices/S-71-stair-records/archive.md#follow-ups) |
| [P-2-25](docs/pillars/P-2-traversable/OPEN.md#p-2-25) | Client map files carry no stair labels | open | [step 71 archive](docs/pillars/P-2-traversable/slices/S-71-stair-records/archive.md#follow-ups) |
| [P-2-29](docs/pillars/P-2-traversable/OPEN.md#p-2-29) | Two stair finders for the two maps | open | [step 90 archive](docs/pillars/P-2-traversable/slices/S-90-stair-maps/archive.md#follow-ups) |
| [P-2-30](docs/pillars/P-2-traversable/OPEN.md#p-2-30) | A tall stair is labelled on one layer only | open | [step 90 archive](docs/pillars/P-2-traversable/slices/S-90-stair-maps/archive.md#follow-ups) |
| [P-2-34](docs/pillars/P-2-traversable/OPEN.md#p-2-34) | A water column should be a waterfall pillar, not a flooded room | open | the user, 2026-12-02, a quick look at master 58eb5e3 |
| [P-2-35](docs/pillars/P-2-traversable/OPEN.md#p-2-35) | Stair landings don't follow real-world flight lengths | open | the user, 2026-12-02, a quick look at master 58eb5e3 |
| [P-2-36](docs/pillars/P-2-traversable/OPEN.md#p-2-36) | A spiral stair's ceiling is stepped like its floor | open | the user, 2026-12-02, a quick look at master 58eb5e3 |
| [P-2-39](docs/pillars/P-2-traversable/OPEN.md#p-2-39) | Spirals are rarer | open | [step 117 archive](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/archive.md#follow-ups) |
| [P-2-41](docs/pillars/P-2-traversable/OPEN.md#p-2-41) | Risers 1.7 u, not stock's 2 u | open | [step 117 archive](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/archive.md#follow-ups) |
| [P-2-42](docs/pillars/P-2-traversable/OPEN.md#p-2-42) | Mid-size climbs still run flights in a line | open | [step 118 archive](docs/pillars/P-2-traversable/slices/S-118-stair-towers/archive.md#follow-ups) |
| [P-2-43](docs/pillars/P-2-traversable/OPEN.md#p-2-43) | A stair walked down has a riser less headroom | open | [step 118 archive](docs/pillars/P-2-traversable/slices/S-118-stair-towers/archive.md#follow-ups) |
| [P-2-44](docs/pillars/P-2-traversable/OPEN.md#p-2-44) | Water columns need a level water feed, such as a river | open | [step 118 archive](docs/pillars/P-2-traversable/slices/S-118-stair-towers/archive.md#follow-ups) |
| [P-2-47](docs/pillars/P-2-traversable/OPEN.md#p-2-47) | A water column's stream is waded, not swum | open | [step 125 archive](docs/pillars/P-2-traversable/slices/S-125-water-feeds/archive.md#follow-ups) |
| [P-2-48](docs/pillars/P-2-traversable/OPEN.md#p-2-48) | Most water columns stay seeps | open | [step 125 archive](docs/pillars/P-2-traversable/slices/S-125-water-feeds/archive.md#follow-ups) |
| [P-2-50](docs/pillars/P-2-traversable/OPEN.md#p-2-50) | No quarter-turn or straight big climbs | open | [step 126 archive](docs/pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups) |
| [P-2-52](docs/pillars/P-2-traversable/OPEN.md#p-2-52) | Tight spirals' long landings | open | [step 126 archive](docs/pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups) |
| [P-2-55](docs/pillars/P-2-traversable/OPEN.md#p-2-55) | Only stacked builds keep a stairwell off its own legs | open | [step 130 archive](docs/pillars/P-2-traversable/slices/S-130-gate-failures/archive.md#follow-ups) |
| [P-2-56](docs/pillars/P-2-traversable/OPEN.md#p-2-56) | Spiral draw measured on dungeon graph builds only | open | [step 131 archive](docs/pillars/P-2-traversable/slices/S-131-stair-share/archive.md#follow-ups) |
| [P-2-59](docs/pillars/P-2-traversable/OPEN.md#p-2-59) | A sink at its band's floor has no room | open | [step 134 archive](docs/pillars/P-2-traversable/slices/S-134-level-groups/archive.md#follow-ups) |
| [P-2-60](docs/pillars/P-2-traversable/OPEN.md#p-2-60) | A level group behind a throat keeps its floor | open | [step 134 archive](docs/pillars/P-2-traversable/slices/S-134-level-groups/archive.md#follow-ups) |
| [P-2-61](docs/pillars/P-2-traversable/OPEN.md#p-2-61) | Hand-count stairs only in hand-written plans | open | [step 137 archive](docs/pillars/P-2-traversable/slices/S-137-handcount-down/archive.md#follow-ups) |
| [P-2-62](docs/pillars/P-2-traversable/OPEN.md#p-2-62) | Water columns lost to plan changes | open | [step 136 archive](docs/pillars/P-2-traversable/slices/S-136-column-count/archive.md#follow-ups) |
| [P-2-63](docs/pillars/P-2-traversable/OPEN.md#p-2-63) | Two seeps have no lip | open | [step 139 archive](docs/pillars/P-2-traversable/slices/S-139-water-sources/archive.md#follow-ups) |
| [P-2-65](docs/pillars/P-2-traversable/OPEN.md#p-2-65) | Open stair wells unmeasured | open | [step 140 archive](docs/pillars/P-2-traversable/slices/S-140-stair-walls/archive.md#follow-ups) |

### P-3 Usable in RoF2 and EQEmu

| ID | Item | Status | Source |
|---|---|---|---|
| [P-3-1](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-1) | No in-client load, no SQL applied on a server | waiting | [step 17 archive](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/archive.md); gap 2026-11-27 |
| [P-3-2](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-2) | Door swing and hinge unchecked in the client | waiting | [step 17 archive](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/archive.md) |
| [P-3-3](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-3) | `.eqg` rotation direction unchecked in the client | waiting | [step 11 archive](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) |
| [P-3-4](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-4) | Zone row sets only safe point and `underworld`; no `ztype`/sky mapping | open | [step 17 archive](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/archive.md); [umbrella decision 19](docs/umbrella/design.md#decisions-made-in-this-revision) |
| [P-3-5](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-5) | Key items are placeholders | parked | [step 17 archive](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/archive.md) |
| [P-3-6](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-6) | No EQEmu server map, water map or navmesh | open | gap 2026-11-27 |
| [P-3-7](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-7) | No spawns | waiting | gap 2026-11-27 |
| [P-3-8](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-8) | Client art packed into exports | waiting | gap 2026-11-27 |
| [P-3-9](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-9) | No `.s3d` output | waiting | gap 2026-11-27 |
| [P-3-10](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-10) | Hand-renamed export: does it load? | waiting | [umbrella decision 15](docs/umbrella/design.md#decisions-made-in-this-revision) |
| [P-3-11](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-11) | Door model catalogue (every door is `BBDOOR1`) | open | [ROADMAP "Design work captured"](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#design-work-captured-not-yet-built) |
| [P-3-12](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-12) | Client performance not measured | open | gap 2026-11-27 |
| [P-3-14](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-14) | A door model can be scaled far past its own width | open | [step 84 archive](docs/pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md#follow-ups) |
| [P-3-15](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-15) | lava_forge has only narrow doors | open | [step 105 archive](docs/pillars/P-3-rof2-eqemu/slices/S-105-door-fit/archive.md#follow-ups) |

### P-4 True-layout artifacts

| ID | Item | Status | Source |
|---|---|---|---|
| [P-4-2](docs/pillars/P-4-true-layout/OPEN.md#p-4-2) | District hulls overlap; a label under the legend | open | steps [20](docs/pillars/P-7-engaging/slices/S-20-districts/archive.md) and [31](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md) archives |
| [P-4-3](docs/pillars/P-4-true-layout/OPEN.md#p-4-3) | A failed outline trace gets no layers | open | [step 31 archive](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md) |
| [P-4-4](docs/pillars/P-4-true-layout/OPEN.md#p-4-4) | Extra depth band at seed 403 | open | [step 13 archive](docs/pillars/P-7-engaging/slices/S-13-site-sockets/archive.md) |
| [P-4-5](docs/pillars/P-4-true-layout/OPEN.md#p-4-5) | In-client map window unproven | waiting | [umbrella decision 21](docs/umbrella/design.md#decisions-made-in-this-revision), part c |
| [P-4-7](docs/pillars/P-4-true-layout/OPEN.md#p-4-7) | Stacked Districts: the map's shared spot goes to the lower id | open | [step 67 archive](docs/pillars/P-4-true-layout/slices/S-67-map-names/archive.md#follow-ups) |
| [P-4-8](docs/pillars/P-4-true-layout/OPEN.md#p-4-8) | District labels pushed off small regions | open | [step 152 archive](docs/pillars/P-4-true-layout/slices/S-152-labels-apart/archive.md#follow-ups) |
| [P-4-11](docs/pillars/P-4-true-layout/OPEN.md#p-4-11) | Room label blocks moved off their rooms | open | [step 155 archive](docs/pillars/P-4-true-layout/slices/S-155-room-labels/archive.md#follow-ups) |
| [P-4-12](docs/pillars/P-4-true-layout/OPEN.md#p-4-12) | Moved depth numbers crowd District labels and tags | open | [step 160 archive](docs/pillars/P-4-true-layout/slices/S-160-depth-numbers/archive.md#follow-ups) |

### P-5 EverQuest look and feel

| ID | Item | Status | Source |
|---|---|---|---|
| [P-5-1](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-1) | Normal maps ([ZG-Req-16](docs/umbrella/requirements.md#requirement-16-procedural-normal-maps)) and the preview's normal half | parked | [step 4 archive](docs/pillars/P-5-look-and-feel/slices/S-4-interesting-textures/archive.md) |
| [P-5-2](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-2) | The conformance report ([ZG-Req-15](docs/umbrella/requirements.md#requirement-15-era-fidelity-and-measured-conformance)) never built | open | umbrella spec |
| [P-5-3](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-3) | Wilderness ground, water and tree textures | open | [step 4 archive](docs/pillars/P-5-look-and-feel/slices/S-4-interesting-textures/archive.md) |
| [P-5-4](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-4) | Stairs: two shapes, all alike, square in caves | open | the user, 2026-11-22, in [ROADMAP "Known issues"](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes); steps [8](docs/pillars/P-5-look-and-feel/slices/S-8-room-walls/archive.md) and [9](docs/pillars/P-7-engaging/slices/S-9-room-layouts/archive.md) archives |
| [P-5-5](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-5) | Lava rooms: raised box, no pit, no source | open | the user, 2026-11-22, in [ROADMAP "Known issues"](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes) |
| [P-5-7](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-7) | Classic-layout caves keep box walls | open | [step 21 archive](docs/pillars/P-5-look-and-feel/slices/S-21-cave/archive.md) |
| [P-5-8](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-8) | Built corridors, stairs and Bridges axis-aligned | open | [M1](docs/pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md); [umbrella decision 42](docs/umbrella/design.md#decisions-made-in-this-revision) |
| [P-5-9](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-9) | Warrens and short, Z and U corridors barely wind | open | steps [25](docs/pillars/P-5-look-and-feel/slices/S-25-winding-routes/archive.md) and [26](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/archive.md) archives |
| [P-5-10](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-10) | Seam lines at the hewn doorway | open | [step 26 archive](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/archive.md) |
| [P-5-11](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-11) | No water in an outdoor cave's flooded galleries | open | [step 21 archive](docs/pillars/P-5-look-and-feel/slices/S-21-cave/archive.md) |
| [P-5-12](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-12) | Water a flat colour in the preview | open | [step 24 archive](docs/pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/archive.md) |
| [P-5-13](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-13) | Shoreline below water; 150 u vs 160 u position drift (size half fixed, `a21413f`) | open | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-5-14](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-14) | One biome only (plains) | open | [step 13 archive](docs/pillars/P-7-engaging/slices/S-13-site-sockets/archive.md) |
| [P-5-15](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-15) | City style profile thin (6 zones) | open | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-5-16](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-16) | Cave corridors dark; no decor in winding tunnels | open | steps [22](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) and [23](docs/pillars/P-5-look-and-feel/slices/S-23-winding-tunnels/archive.md) archives |
| [P-5-17](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-17) | Sparse cave Districts | open | [step 22 archive](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) |
| [P-5-18](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-18) | A cave District drawing mostly `hewn` | open | [step 22 archive](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) |
| [P-5-19](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-19) | VSPBLOCK301 tagged rock | open | [step 21 archive](docs/pillars/P-5-look-and-feel/slices/S-21-cave/archive.md) |
| [P-5-20](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-20) | Assemblies placed whole | open | [step 11 archive](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) |
| [P-5-21](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-21) | Wall Props into walls; +X front assumed | open | [step 11 archive](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) |
| [P-5-22](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-22) | GENMETCRATE700 twice stock size | open | [step 11 archive](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) |
| [P-5-23](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-23) | City decor near band tops; city seed 53 | open | steps [11](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) and [12](docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md) archives |
| [P-5-24](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-24) | Later-era models; generated Props | open | [step 11 archive](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) |
| [P-5-25](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-25) | Decor survey reads the tallest room as open sky | open | [step 27 archive](docs/pillars/P-7-engaging/slices/S-27-random-placement/archive.md) |
| [P-5-26](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-26) | Stair and Bridge corridors get no decor | open | [step 12 archive](docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md) |
| [P-5-27](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-27) | Dais fallback looser than the gate | open | [step 26 archive](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/archive.md) |
| [P-5-29](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-29) | [`decor_room.py`](scripts/decor_room.py) ignores Districts | open | [step 22 archive](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) |
| [P-5-30](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-30) | Sites not in the room view | open | [step 15 archive](docs/pillars/P-5-look-and-feel/slices/S-15-decor-rules/archive.md) |
| [P-5-31](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-31) | Room view's slow first call | parked | [step 15 archive](docs/pillars/P-5-look-and-feel/slices/S-15-decor-rules/archive.md) |
| [P-5-32](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-32) | Boulders as short pillars; sunken court; flared columns | parked | [step 9 archive](docs/pillars/P-7-engaging/slices/S-9-room-layouts/archive.md) |
| [P-5-33](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-33) | Look: water's edge at a doorway | waiting | [step 24 archive](docs/pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/archive.md) |
| [P-5-34](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-34) | Look: [step 25](docs/pillars/P-5-look-and-feel/slices/S-25-winding-routes/tasks.md) task 5's boss and dais fixes | waiting | [step 25 archive](docs/pillars/P-5-look-and-feel/slices/S-25-winding-routes/archive.md) |
| [P-5-35](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-35) | Look: [step 26](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/tasks.md) task 10's Bridges, dais decor, stalactite | waiting | [step 26 archive](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/archive.md) |
| [P-5-36](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-36) | Look: [step 29](docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/tasks.md) cave clumps | waiting | [step 29 archive](docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/archive.md) |
| [P-5-37](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-37) | Look: [step 21](docs/pillars/P-5-look-and-feel/slices/S-21-cave/tasks.md) caves (acceptance skipped) | waiting | [step 21 archive](docs/pillars/P-5-look-and-feel/slices/S-21-cave/archive.md) |
| [P-5-39](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-39) | Lava on also changes the Sites and trees near the patch | open | [step 35 archive](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/archive.md#follow-ups) |
| [P-5-40](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-40) | Stock water shafts not checked in 3D | open | [step 38 archive](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) |
| [P-5-41](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-41) | Short pillars and plinths have no top texture from above (the lid faces down) | open | the user, 2026-11-29 |
| [P-5-42](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-42) | A Prop that cuts floor is dropped, not moved or redrawn | open | [step 39 archive](docs/pillars/P-2-traversable/slices/S-39-walk-surface/archive.md#follow-ups) |
| [P-5-44](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-44) | The page's room list has no Sites | open | [step 57 archive](docs/pillars/P-5-look-and-feel/slices/S-57-room-tools/archive.md#follow-ups) |
| [P-5-45](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-45) | A room-view reroll skips the floor-cut check | open | [step 57 archive](docs/pillars/P-5-look-and-feel/slices/S-57-room-tools/archive.md#follow-ups) |
| [P-5-46](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-46) | The room view and `decor_room.py` each redraw a room their own way | open | [step 57 archive](docs/pillars/P-5-look-and-feel/slices/S-57-room-tools/archive.md#follow-ups) |
| [P-5-48](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-48) | A water column's lower doorway not looked at | open | [step 38 archive](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) |
| [P-5-55](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-55) | Doorways are wider than stock doors are tall | open | [step 84 archive](docs/pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md#follow-ups) |
| [P-5-58](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-58) | Older builds' floors aren't warmed | open | [step 92 archive](docs/pillars/P-5-look-and-feel/slices/S-92-room-view-speed/archive.md#follow-ups) |
| [P-5-59](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-59) | An open right after a show competes with the warm | open | [step 100 archive](docs/pillars/P-5-look-and-feel/slices/S-100-shown-warm/archive.md#follow-ups) |
| [P-5-60](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-60) | More BLOCK models tagged rock | open | [step 106 archive](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups) |
| [P-5-61](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-61) | `open_ground` measured at the old scale | open | [step 106 archive](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups) |
| [P-5-62](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-62) | Some Props now draw much bigger | open | [step 106 archive](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups) |
| [P-5-63](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-63) | Two surveys still read a top ceiling as sky | open | [step 106 archive](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups) |
| [P-5-64](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-64) | A reroll right after a show still waits | open | [step 109 archive](docs/pillars/P-5-look-and-feel/slices/S-109-props-kept/archive.md#follow-ups) |
| [P-5-65](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-65) | Only floor Props move off a cut | open | [step 109 archive](docs/pillars/P-5-look-and-feel/slices/S-109-props-kept/archive.md#follow-ups) |
| [P-5-66](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-66) | The decor survey loses a Prop by a cut floor | open | [step 106 archive](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups) |
| [P-5-72](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-72) | The auto-tagger's proposed suits read the old zone types | open | [step 119 archive](docs/pillars/P-5-look-and-feel/slices/S-119-stock-bands/archive.md#follow-ups) |
| [P-5-73](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-73) | The Group move is checked on a forced cut only | open | [step 121 archive](docs/pillars/P-5-look-and-feel/slices/S-121-cut-moves/archive.md#follow-ups) |
| [P-5-74](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-74) | A stream channel is a box cut | open | [step 125 archive](docs/pillars/P-2-traversable/slices/S-125-water-feeds/archive.md#follow-ups) |
| [P-5-75](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-75) | A seep's lip is a square block | open | [step 139 archive](docs/pillars/P-2-traversable/slices/S-139-water-sources/archive.md#follow-ups) |
| [P-5-80](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-80) | No recorded room exercises `far_end` | open | [step 156 archive](docs/pillars/P-5-look-and-feel/slices/S-156-far-end/archive.md#follow-ups) |

### P-6 Iterative feedback

| ID | Item | Status | Source |
|---|---|---|---|
| [P-6-1](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-1) | Six edit ops answer "not yet supported" | open | [step 18 archive](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/archive.md) |
| [P-6-2](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-2) | A `rooms_seed` rebuild drops an edited version's edits | open | [step 18 archive](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/archive.md) |
| [P-6-3](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-3) | Edit tint a disc on classic/city; corridors untinted | open | [step 18 archive](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/archive.md) |
| [P-6-4](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-4) | Look: [step 18](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/tasks.md)'s resizes, tint, "the boss room" | waiting | [step 18 archive](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/archive.md) |
| [P-6-6](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-6) | A contents seed for Structure and Clutter | open | steps [9](docs/pillars/P-7-engaging/slices/S-9-room-layouts/archive.md), [11](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) and [12](docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md) archives |
| [P-6-7](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-7) | Editing rule recipes from the page or a prompt | open | [step 6 archive](docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md) |
| [P-6-8](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-8) | The authoring hand-off: nothing supports the manual finishing pass | open | gap 2026-11-27 |
| [P-6-9](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-9) | `set_topology` is not yet supported | open | [step 61 archive](docs/pillars/P-6-iterative-feedback/slices/S-61-edit-ops/archive.md#follow-ups) |
| [P-6-10](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-10) | `more loops` on a small zone makes an unchanged version | open | [step 73 archive](docs/pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/archive.md#follow-ups) |
| [P-6-11](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-11) | Outdoor dungeons refuse `set_topology` | open | [step 73 archive](docs/pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/archive.md#follow-ups) |
| [P-6-13](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-13) | `add_room` refuses crowded or stacked anchors | open | [step 85 archive](docs/pillars/P-6-iterative-feedback/slices/S-85-room-edits/archive.md#follow-ups) |
| [P-6-14](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-14) | Outdoor zones refuse room edits | open | [step 85 archive](docs/pillars/P-6-iterative-feedback/slices/S-85-room-edits/archive.md#follow-ups) |
| [P-6-16](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-16) | Saved room depths disagree with the halls | open | [step 93 archive](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/archive.md#follow-ups) |
| [P-6-17](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-17) | Rooms under a hill can't be resized | open | [step 93 archive](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/archive.md#follow-ups) |
| [P-6-18](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-18) | More loops on a small hill is mostly refused | open | [step 93 archive](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/archive.md#follow-ups) |
| [P-6-19](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-19) | No loop between floors from an edit | open | [step 99 archive](docs/pillars/P-6-iterative-feedback/slices/S-99-hill-edits/archive.md#follow-ups) |

### P-7 Engaging every time

| ID | Item | Status | Source |
|---|---|---|---|
| [P-7-1](docs/pillars/P-7-engaging/OPEN.md#p-7-1) | Topology control ([P-7-Req-2](docs/pillars/P-7-engaging/PLAN.md#p-7-req-2)), never built | waiting | umbrella spec |
| [P-7-2](docs/pillars/P-7-engaging/OPEN.md#p-7-2) | Districts default-on for 8+ rooms? | waiting | [step 20 archive](docs/pillars/P-7-engaging/slices/S-20-districts/archive.md) |
| [P-7-5](docs/pillars/P-7-engaging/OPEN.md#p-7-5) | One-way walls via doors | open | umbrella design "Scope of open task files" |
| [P-7-8](docs/pillars/P-7-engaging/OPEN.md#p-7-8) | Short drops into the goblins | open | [step 31 archive](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md) |
| [P-7-9](docs/pillars/P-7-engaging/OPEN.md#p-7-9) | Classic breaches have no rough form | open | [step 31 archive](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md) |
| [P-7-10](docs/pillars/P-7-engaging/OPEN.md#p-7-10) | A third District breached too | open | [step 31 archive](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md) |
| [P-7-11](docs/pillars/P-7-engaging/OPEN.md#p-7-11) | Similar light across some Thresholds | open | [step 20 archive](docs/pillars/P-7-engaging/slices/S-20-districts/archive.md) |
| [P-7-12](docs/pillars/P-7-engaging/OPEN.md#p-7-12) | Repeated Purpose alternates; `ruined` never appears | open | [step 20 archive](docs/pillars/P-7-engaging/slices/S-20-districts/archive.md) |
| [P-7-13](docs/pillars/P-7-engaging/OPEN.md#p-7-13) | Second cave District has no crystal grotto boss | open | [step 22 archive](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) |
| [P-7-14](docs/pillars/P-7-engaging/OPEN.md#p-7-14) | `layout.rooms.<id>.district` reads 0 | open | [step 22 archive](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) |
| [P-7-15](docs/pillars/P-7-engaging/OPEN.md#p-7-15) | Low stacking room type | open | steps [7](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/archive.md), [8](docs/pillars/P-5-look-and-feel/slices/S-8-room-walls/archive.md) and [9](docs/pillars/P-7-engaging/slices/S-9-room-layouts/archive.md) archives |
| [P-7-16](docs/pillars/P-7-engaging/OPEN.md#p-7-16) | Cities share dungeon geometry; no city room types | open | steps [7](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/archive.md) and [11](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md) archives |
| [P-7-17](docs/pillars/P-7-engaging/OPEN.md#p-7-17) | Dragon stairs very long | open | [step 7 archive](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/archive.md) |
| [P-7-18](docs/pillars/P-7-engaging/OPEN.md#p-7-18) | Dramatic barely more than Moderate | open | [step 7 archive](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/archive.md) |
| [P-7-21](docs/pillars/P-7-engaging/OPEN.md#p-7-21) | Height bands overlap at the top | parked | [step 7 archive](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/archive.md) |
| [P-7-22](docs/pillars/P-7-engaging/OPEN.md#p-7-22) | Rule-format gaps (wildcard kind, reattach side, budgets) | open | [step 6 archive](docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md) |
| [P-7-23](docs/pillars/P-7-engaging/OPEN.md#p-7-23) | Warren bands rest on one stock zone | open | [step 6 archive](docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md) |
| [P-7-24](docs/pillars/P-7-engaging/OPEN.md#p-7-24) | Outdoor loop corridors lost to bigger rooms | open | [step 27 archive](docs/pillars/P-7-engaging/slices/S-27-random-placement/archive.md) |
| [P-7-25](docs/pillars/P-7-engaging/OPEN.md#p-7-25) | Fit `dungeon_keep_clear` to the rooms | open | [step 27 archive](docs/pillars/P-7-engaging/slices/S-27-random-placement/archive.md) |
| [P-7-26](docs/pillars/P-7-engaging/OPEN.md#p-7-26) | Fortress's bigger median room; an outdoor dungeon's lost stair | open | [step 27 archive](docs/pillars/P-7-engaging/slices/S-27-random-placement/archive.md) |
| [P-7-27](docs/pillars/P-7-engaging/OPEN.md#p-7-27) | Cave stairs, flat quality fails 5.0%, entrance clump in a row | open | [step 29 archive](docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/archive.md) |
| [P-7-28](docs/pillars/P-7-engaging/OPEN.md#p-7-28) | Outdoor halls stop at ~1.6× | parked | [step 30 archive](docs/pillars/P-7-engaging/slices/S-30-hall-length/archive.md) |
| [P-7-38](docs/pillars/P-7-engaging/OPEN.md#p-7-38) | Vertical travel: rests on long stairs, other stair and ramp types, water columns | open | the user, 2026-11-28 (step 32 look) |
| [P-7-41](docs/pillars/P-7-engaging/OPEN.md#p-7-41) | Sinkholes, ravines, ruin stairs and wells not built (no survey signal for wells) | open | [step 35 archive](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/archive.md#follow-ups) |
| [P-7-42](docs/pillars/P-7-engaging/OPEN.md#p-7-42) | Steps 5 and 10's surveys pick a flat sheet under the map as main ground | open | [step 35 archive](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/archive.md#follow-ups) |
| [P-7-43](docs/pillars/P-7-engaging/OPEN.md#p-7-43) | No drop return drawn at the default drop chance in raced zones | open | [step 32 archive](docs/pillars/P-7-engaging/slices/S-32-races-followups/archive.md#follow-ups) |
| [P-7-44](docs/pillars/P-7-engaging/OPEN.md#p-7-44) | Stair breaches held to raced zones only for byte-identity | open | [step 32 archive](docs/pillars/P-7-engaging/slices/S-32-races-followups/archive.md#follow-ups) |
| [P-7-47](docs/pillars/P-7-engaging/OPEN.md#p-7-47) | Dramatic human 12 seed 1 now takes a Mouth: its three-Level layout can't reach the face | open | [step 40 archive](docs/pillars/P-7-engaging/slices/S-40-levels/archive.md#follow-ups) |
| [P-7-48](docs/pillars/P-7-engaging/OPEN.md#p-7-48) | Outdoor dungeon entrances sit close to the zone's edge (about 340 u); no approach | in flight ([step 42](docs/pillars/P-7-engaging/slices/S-42-entrance-gap/tasks.md)) | the user, 2026-11-29 |
| [P-7-29](docs/pillars/P-7-engaging/OPEN.md#p-7-29) | Site weights vs a stock kind survey | open | [step 13 archive](docs/pillars/P-7-engaging/slices/S-13-site-sockets/archive.md) |
| [P-7-30](docs/pillars/P-7-engaging/OPEN.md#p-7-30) | Outdoor-dungeon points favour small recipes | open | [step 13 archive](docs/pillars/P-7-engaging/slices/S-13-site-sockets/archive.md) |
| [P-7-31](docs/pillars/P-7-engaging/OPEN.md#p-7-31) | Dense gathers less than Normal | open | [step 13 archive](docs/pillars/P-7-engaging/slices/S-13-site-sockets/archive.md) |
| [P-7-32](docs/pillars/P-7-engaging/OPEN.md#p-7-32) | Farmsteads lose their barn; the survey splits farmsteads | open | steps [10](docs/pillars/P-7-engaging/slices/S-10-wilderness-pois/archive.md) and [13](docs/pillars/P-7-engaging/slices/S-13-site-sockets/archive.md) archives |
| [P-7-33](docs/pillars/P-7-engaging/OPEN.md#p-7-33) | `altar_stone` built, never placed | open | [step 10 archive](docs/pillars/P-7-engaging/slices/S-10-wilderness-pois/archive.md) |
| [P-7-34](docs/pillars/P-7-engaging/OPEN.md#p-7-34) | Look: the quality banner | waiting | [step 19 archive](docs/pillars/P-7-engaging/slices/S-19-quality/archive.md) |
| [P-7-35](docs/pillars/P-7-engaging/OPEN.md#p-7-35) | Look: palette and light across a Threshold | waiting | [step 20 archive](docs/pillars/P-7-engaging/slices/S-20-districts/archive.md) |
| [P-7-36](docs/pillars/P-7-engaging/OPEN.md#p-7-36) | Look: [step 22](docs/pillars/P-7-engaging/slices/S-22-district-looks/tasks.md) District looks | waiting | [step 22 archive](docs/pillars/P-7-engaging/slices/S-22-district-looks/archive.md) |
| [P-7-37](docs/pillars/P-7-engaging/OPEN.md#p-7-37) | Look: [step 27](docs/pillars/P-7-engaging/slices/S-27-random-placement/tasks.md)'s angled openings and tunnels | waiting | [step 27 archive](docs/pillars/P-7-engaging/slices/S-27-random-placement/archive.md) |
| [P-7-49](docs/pillars/P-7-engaging/OPEN.md#p-7-49) | An approach with no mountain behind keeps the old entrance gap | open | [step 42 archive](docs/pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md#follow-ups) |
| [P-7-50](docs/pillars/P-7-engaging/OPEN.md#p-7-50) | Human Small and Medium hosts get the same 1800 u zone | open | [step 42 archive](docs/pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md#follow-ups) |
| [P-7-54](docs/pillars/P-7-engaging/OPEN.md#p-7-54) | The rooms can take an outdoor dungeon's only farmstead point | open | [step 60 archive](docs/pillars/P-7-engaging/slices/S-60-site-weights/archive.md#follow-ups) |
| [P-7-55](docs/pillars/P-7-engaging/OPEN.md#p-7-55) | A human 12 huge zone outgrows a human 30 one | open | [step 66 archive](docs/pillars/P-7-engaging/slices/S-66-outdoor-fixes/archive.md#follow-ups) |
| [P-7-56](docs/pillars/P-7-engaging/OPEN.md#p-7-56) | 195 outdoor plans changed by step 68, not looked at | open | [step 68 archive](docs/pillars/P-9-engineering/slices/S-68-speed-flakes/archive.md#follow-ups) |
| [P-7-58](docs/pillars/P-7-engaging/OPEN.md#p-7-58) | The biggest hosts get one zone for every Size | open | [step 72 archive](docs/pillars/P-7-engaging/slices/S-72-outdoor-sizes/archive.md#follow-ups) |
| [P-7-60](docs/pillars/P-7-engaging/OPEN.md#p-7-60) | `APPROACH_CLEAR` unmeasured for wide Aprons | open | [step 72 archive](docs/pillars/P-7-engaging/slices/S-72-outdoor-sizes/archive.md#follow-ups) |
| [P-7-62](docs/pillars/P-7-engaging/OPEN.md#p-7-62) | No linear build looked at in 3D | open | [step 75 archive](docs/pillars/P-7-engaging/slices/S-75-rule-gaps/archive.md#follow-ups) |
| [P-7-66](docs/pillars/P-7-engaging/OPEN.md#p-7-66) | The approach band covers most of the hill's front | open | [step 94 archive](docs/pillars/P-7-engaging/slices/S-94-approach-tunnel/archive.md#follow-ups) |
| [P-7-71](docs/pillars/P-7-engaging/OPEN.md#p-7-71) | Drop returns stay rare | open | [step 114 archive](docs/pillars/P-7-engaging/slices/S-114-raced-drops/archive.md#follow-ups) |
| [P-7-75](docs/pillars/P-7-engaging/OPEN.md#p-7-75) | 111 intrusion pairs still have no breach | open | [step 142 archive](docs/pillars/P-7-engaging/slices/S-142-seat-heights/archive.md#follow-ups) |
| [P-7-80](docs/pillars/P-7-engaging/OPEN.md#p-7-80) | 41 intrusion pairs still have no breach | open | [step 150 archive](docs/pillars/P-7-engaging/slices/S-150-breach-walls/archive.md#follow-ups) |

### P-8 World

| ID | Item | Status | Source |
|---|---|---|---|
| [P-8-1](docs/pillars/P-8-world/OPEN.md#p-8-1) | Multi-zone worlds and zone lines | waiting | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md); [step 12 archive](docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md) |
| [P-8-2](docs/pillars/P-8-world/OPEN.md#p-8-2) | The `door` Socket kind is reserved, never made | open | [step 12 archive](docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md) |
| [P-8-3](docs/pillars/P-8-world/OPEN.md#p-8-3) | An exact Mouth Socket; several dungeons per World | open | [step 12 archive](docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md) |

### P-9 Engineering

| ID | Item | Status | Source |
|---|---|---|---|
| [P-9-1](docs/pillars/P-9-engineering/OPEN.md#p-9-1) | No continuous integration (CI), releases, migrations or user docs | open | gap 2026-11-27 |
| [P-9-2](docs/pillars/P-9-engineering/OPEN.md#p-9-2) | No failure dashboard | open | gap 2026-11-27 |
| [P-9-4](docs/pillars/P-9-engineering/OPEN.md#p-9-4) | Build time outside the gate | open | [step 28 archive](docs/pillars/P-9-engineering/slices/S-28-test-speed/archive.md) |
| [P-9-7](docs/pillars/P-9-engineering/OPEN.md#p-9-7) | Cave draw time outside [`embed.py`](generators/topology/embed.py) | open | steps [27](docs/pillars/P-7-engaging/slices/S-27-random-placement/archive.md) and [29](docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/archive.md) archives |
| [P-9-10](docs/pillars/P-9-engineering/OPEN.md#p-9-10) | A parallel run that once hung | parked | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-9-11](docs/pillars/P-9-engineering/OPEN.md#p-9-11) | Shared Python env drifts from the pins | open | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-9-12](docs/pillars/P-9-engineering/OPEN.md#p-9-12) | PFS footer timestamp | parked | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-9-13](docs/pillars/P-9-engineering/OPEN.md#p-9-13) | Inspector has no side-elevation view | open | [old roadmap](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md) |
| [P-9-15](docs/pillars/P-9-engineering/OPEN.md#p-9-15) | Umbrella design and steering describe modules and behaviour the code doesn't have | open | found by [project-docs task 1](docs/pillars/P-9-engineering/slices/S-project-docs/cards/01-proposal.md) |
| [P-9-20](docs/pillars/P-9-engineering/OPEN.md#p-9-20) | Traceability tables kept by hand | open | [project-docs archive](docs/pillars/P-9-engineering/slices/S-project-docs/archive.md#follow-ups) |
| [P-9-41](docs/pillars/P-9-engineering/OPEN.md#p-9-41) | What dense trees still cost | open | [step 127 archive](docs/pillars/P-9-engineering/slices/S-127-gate-speed/archive.md#follow-ups) |
| [P-9-47](docs/pillars/P-9-engineering/OPEN.md#p-9-47) | The shaft file alone builds its summary serially | open | [step 144 archive](docs/pillars/P-9-engineering/slices/S-144-shaft-test-split/archive.md#follow-ups) |
| [P-9-52](docs/pillars/P-9-engineering/OPEN.md#p-9-52) | Seating intruders leads a stacked layout's time | open | [step 158 archive](docs/pillars/P-9-engineering/slices/S-158-spiral-speed/archive.md#follow-ups) |
| [P-9-53](docs/pillars/P-9-engineering/OPEN.md#p-9-53) | The rough gate's continuity and outline checks lead | open | [step 159 archive](docs/pillars/P-9-engineering/slices/S-159-conflicts-speed/archive.md#follow-ups) |

## Already fixed (dropped)

187 items recorded as open somewhere turned out to be fixed or superseded. Each pillar's
`OPEN.md` lists its own under "Fixed". These are the ones fixed by a single commit:

| Item | Fixed by | Pillar |
|---|---|---|
| [P-6-15](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-15): Depths and drop labels go stale after a removal | `e11b6082` ([step 161](docs/pillars/P-6-iterative-feedback/slices/S-161-district-sync/tasks.md) task 1: already right since step 93's `_true_depths`; proven; filed from the [step 85 archive](docs/pillars/P-6-iterative-feedback/slices/S-85-room-edits/archive.md#follow-ups)) | P-6 |
| [P-6-12](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-12): District links go stale when rooms come and go | `e11b6082` ([step 161](docs/pillars/P-6-iterative-feedback/slices/S-161-district-sync/tasks.md) task 1: already right since step 85's `_relink`; proven; filed from the [step 80 archive](docs/pillars/P-6-iterative-feedback/slices/S-80-edit-tint/archive.md#follow-ups)) | P-6 |
| [P-6-5](docs/pillars/P-6-iterative-feedback/OPEN.md#p-6-5): Stale District `room_ids` after removing rooms (latent) | `e11b6082` ([step 161](docs/pillars/P-6-iterative-feedback/slices/S-161-district-sync/tasks.md) task 1: already right since step 80's `_sync_districts`; proven; filed from the [step 20 archive](docs/pillars/P-7-engaging/slices/S-20-districts/archive.md)) | P-6 |
| [P-4-10](docs/pillars/P-4-true-layout/OPEN.md#p-4-10): Depth numbers pinned to room centres overlap | `68193298` ([step 160](docs/pillars/P-4-true-layout/slices/S-160-depth-numbers/tasks.md) task 1: depth numbers apart; filed from the [step 155 archive](docs/pillars/P-4-true-layout/slices/S-155-room-labels/archive.md#follow-ups)) | P-4 |
| [P-9-51](docs/pillars/P-9-engineering/OPEN.md#p-9-51): The rough gate's corridor conflicts and continuity lead again | `7f711278` ([step 159](docs/pillars/P-9-engineering/slices/S-159-conflicts-speed/tasks.md) task 1: conflicts; filed from the [step 157 archive](docs/pillars/P-9-engineering/slices/S-157-walk-surface-speed/archive.md#follow-ups)) | P-9 |
| [P-9-50](docs/pillars/P-9-engineering/OPEN.md#p-9-50): Spiral clearance checks loop per point | `52e578c8` ([step 158](docs/pillars/P-9-engineering/slices/S-158-spiral-speed/tasks.md) task 1: spiral clears; filed from the [step 154 archive](docs/pillars/P-9-engineering/slices/S-154-judge-cost/archive.md#follow-ups)) | P-9 |
| [P-5-79](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-79): Door-depth ties and `far_end` still use nearest or mean | `33af2f1e` ([step 156](docs/pillars/P-5-look-and-feel/slices/S-156-far-end/tasks.md) task 1: far end; the depth-tie half stays nearest-door by design; filed from the [step 151 archive](docs/pillars/P-5-look-and-feel/slices/S-151-entrance-door/archive.md#follow-ups)) | P-5 |
| [P-4-9](docs/pillars/P-4-true-layout/OPEN.md#p-4-9): Room labels overlap each other | `6514d439` ([step 155](docs/pillars/P-4-true-layout/slices/S-155-room-labels/tasks.md) task 1: stack room labels; filed from the [step 152 archive](docs/pillars/P-4-true-layout/slices/S-152-labels-apart/archive.md#follow-ups)) | P-4 |
| [P-9-49](docs/pillars/P-9-engineering/OPEN.md#p-9-49): The rough gate's walk surface is its slowest step | `32910cce` ([step 157](docs/pillars/P-9-engineering/slices/S-157-walk-surface-speed/tasks.md) task 1: walk surface; filed from the [step 153 archive](docs/pillars/P-9-engineering/slices/S-153-continuity-speed/archive.md#follow-ups)) | P-9 |
| [P-9-48](docs/pillars/P-9-engineering/OPEN.md#p-9-48): The breach judge re-plans stairs uncached | `1f55e5a8` ([step 154](docs/pillars/P-9-engineering/slices/S-154-judge-cost/tasks.md) task 1: cache the judge; filed from the [step 149 archive](docs/pillars/P-7-engaging/slices/S-149-breach-leftovers/archive.md#follow-ups)) | P-9 |
| [P-9-44](docs/pillars/P-9-engineering/OPEN.md#p-9-44): The rough gate's corridor continuity is its slowest step again | `f0935d19` ([step 153](docs/pillars/P-9-engineering/slices/S-153-continuity-speed/tasks.md) task 1: continuity; filed from the [step 138 archive](docs/pillars/P-9-engineering/slices/S-138-outline-speed/archive.md#follow-ups)) | P-9 |
| [P-4-6](docs/pillars/P-4-true-layout/OPEN.md#p-4-6): Two District labels can overlap | `a2eeceaf` ([step 152](docs/pillars/P-4-true-layout/slices/S-152-labels-apart/tasks.md) task 1: labels apart; District on District already 0 since step 48 `a7656613`; filed from the [step 45 archive](docs/pillars/P-4-true-layout/slices/S-45-map-labels/archive.md#follow-ups)) | P-4 |
| [P-5-78](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-78): Decor doesn't know the entrance-side door | `a938b821` ([step 151](docs/pillars/P-5-look-and-feel/slices/S-151-entrance-door/tasks.md) task 1: door depth; filed from the [step 148 archive](docs/pillars/P-5-look-and-feel/slices/S-148-poi-way-in/archive.md#follow-ups)) | P-5 |
| [P-7-79](docs/pillars/P-7-engaging/OPEN.md#p-7-79): A second breach can block another pair's only one | `6d36859b` ([step 150](docs/pillars/P-7-engaging/slices/S-150-breach-walls/tasks.md) task 1: another wall; filed from the [step 149 archive](docs/pillars/P-7-engaging/slices/S-149-breach-leftovers/archive.md#follow-ups)) | P-7 |
| [P-7-78](docs/pillars/P-7-engaging/OPEN.md#p-7-78): 66 intrusion pairs still have no breach | `6d36859b` ([step 150](docs/pillars/P-7-engaging/slices/S-150-breach-walls/tasks.md) task 1: another wall; filed from the [step 149 archive](docs/pillars/P-7-engaging/slices/S-149-breach-leftovers/archive.md#follow-ups)) | P-7 |
| [P-7-77](docs/pillars/P-7-engaging/OPEN.md#p-7-77): 93 intrusion pairs still have no breach | `36f08b7d` ([step 149](docs/pillars/P-7-engaging/slices/S-149-breach-leftovers/tasks.md) task 1: leftovers; filed from the [step 146 archive](docs/pillars/P-7-engaging/slices/S-146-breach-bound/archive.md#follow-ups)) | P-7 |
| [P-5-77](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-77): A POI's way in is the doors' mean | `93a0d59d` ([step 148](docs/pillars/P-5-look-and-feel/slices/S-148-poi-way-in/tasks.md) task 1: way in; filed from the [step 145 archive](docs/pillars/P-5-look-and-feel/slices/S-145-odd-room-decor/archive.md#follow-ups)) | P-5 |
| [P-9-46](docs/pillars/P-9-engineering/OPEN.md#p-9-46): A texture timing test flakes under load | `6db073d2` ([step 147](docs/pillars/P-9-engineering/slices/S-147-timing-flake/tasks.md) task 1: steady timing; filed from the [step 144 archive](docs/pillars/P-9-engineering/slices/S-144-shaft-test-split/archive.md#follow-ups)) | P-9 |
| [P-7-76](docs/pillars/P-7-engaging/OPEN.md#p-7-76): The breach bound shrinks after the seat | `e747e7de` ([step 146](docs/pillars/P-7-engaging/slices/S-146-breach-bound/tasks.md) task 1: one bound; filed from the [step 142 archive](docs/pillars/P-7-engaging/slices/S-142-seat-heights/archive.md#follow-ups)) | P-7 |
| [P-5-76](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-76): Torch sets and altar dressing on odd rooms | `70559759` ([step 145](docs/pillars/P-5-look-and-feel/slices/S-145-odd-room-decor/tasks.md) task 1: frame and off-way dressing; filed from the [step 140 archive](docs/pillars/P-2-traversable/slices/S-140-stair-walls/archive.md#follow-ups)) | P-5 |
| [P-9-45](docs/pillars/P-9-engineering/OPEN.md#p-9-45): The full run is bound by total build work | `5fc67bdb` ([step 144](docs/pillars/P-9-engineering/slices/S-144-shaft-test-split/tasks.md) task 1: shaft sweep spread; filed from the [step 141 archive](docs/pillars/P-9-engineering/slices/S-141-site-band-split/archive.md#follow-ups)) | P-9 |
| [P-2-64](docs/pillars/P-2-traversable/OPEN.md#p-2-64): Old stair tests name a moved climb | `84d14a45` ([step 140](docs/pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) acceptance notes; filed from the [step 140 archive](docs/pillars/P-2-traversable/slices/S-140-stair-walls/archive.md#follow-ups)) | P-2 |
| [P-7-74](docs/pillars/P-7-engaging/OPEN.md#p-7-74): A seat is chosen before floor heights | `095429a9` ([step 142](docs/pillars/P-7-engaging/slices/S-142-seat-heights/tasks.md) task 1: seat on floors; filed from the [step 133 archive](docs/pillars/P-7-engaging/slices/S-133-raceless-seats/archive.md#follow-ups)) | P-7 |
| [P-9-43](docs/pillars/P-9-engineering/OPEN.md#p-9-43): One site-band test sets the full run's length | `b3a6b90d` ([step 141](docs/pillars/P-9-engineering/slices/S-141-site-band-split/tasks.md) task 1: sweep pieces spread; filed from the [step 135 archive](docs/pillars/P-9-engineering/slices/S-135-shared-builds/archive.md#follow-ups)) | P-9 |
| [P-2-58](docs/pillars/P-2-traversable/OPEN.md#p-2-58): Fewer water columns since step 126 | `5858d74e` ([step 136](docs/pillars/P-2-traversable/slices/S-136-column-count/tasks.md) task 1: a column's own shaft footprint; filed from the [step 131 archive](docs/pillars/P-2-traversable/slices/S-131-stair-share/archive.md#follow-ups)) | P-2 |
| [P-9-42](docs/pillars/P-9-engineering/OPEN.md#p-9-42): The rough gate's outline checks are its slowest step | `eff2e42c` ([step 138](docs/pillars/P-9-engineering/slices/S-138-outline-speed/tasks.md) task 1: outline checks batched; filed from the [step 132 archive](docs/pillars/P-9-engineering/slices/S-132-adjacency-speed/archive.md#follow-ups)) | P-9 |
| [P-2-57](docs/pillars/P-2-traversable/OPEN.md#p-2-57): A hand-count stair walked down is a riser short | `b2bd4ca4` ([step 137](docs/pillars/P-2-traversable/slices/S-137-handcount-down/tasks.md) task 1: built from its foot, asked in the gate; filed from the [step 131 archive](docs/pillars/P-2-traversable/slices/S-131-stair-share/archive.md#follow-ups)) | P-2 |
| [P-7-72](docs/pillars/P-7-engaging/OPEN.md#p-7-72): Intrusion pairs with no breach | `c01df99c` ([step 133](docs/pillars/P-7-engaging/slices/S-133-raceless-seats/tasks.md) task 1: race-less seats; filed from the [step 120 archive](docs/pillars/P-7-engaging/slices/S-120-breach-marks/archive.md#follow-ups)) | P-7 |
| [P-2-54](docs/pillars/P-2-traversable/OPEN.md#p-2-54): Level groups held by a ramp or the entrance lose their sink | `46fc04ca` ([step 134](docs/pillars/P-2-traversable/slices/S-134-level-groups/tasks.md) task 1: stair first, entrance group; filed from the [step 128 archive](docs/pillars/P-2-traversable/slices/S-128-level-partners/archive.md#follow-ups)) | P-2 |
| [P-9-40](docs/pillars/P-9-engineering/OPEN.md#p-9-40): The rough gate's adjacency and walk surface are its slowest steps | `f0b3ab7d` ([step 132](docs/pillars/P-9-engineering/slices/S-132-adjacency-speed/tasks.md) task 1: seam answers reused; filed from the [step 127 archive](docs/pillars/P-9-engineering/slices/S-127-gate-speed/archive.md#follow-ups)) | P-9 |
| [P-2-53](docs/pillars/P-2-traversable/OPEN.md#p-2-53): The gate allows a riser less stair headroom | `0f73ee5a` ([step 131](docs/pillars/P-2-traversable/slices/S-131-stair-share/tasks.md) task 2: full headroom in the gate; filed from the [step 126 archive](docs/pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups)) | P-2 |
| [P-2-51](docs/pillars/P-2-traversable/OPEN.md#p-2-51): Spirals over stock's share | `9a3e065e` ([step 131](docs/pillars/P-2-traversable/slices/S-131-stair-share/tasks.md) task 1: the draw counts the overlap; filed from the [step 126 archive](docs/pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups)) | P-2 |
| [P-2-49](docs/pillars/P-2-traversable/OPEN.md#p-2-49): Cave dramatic 30 seed 17 fails the gate | `4080ebed` ([step 130](docs/pillars/P-2-traversable/slices/S-130-gate-failures/tasks.md) task 2: stairwell off its own rooms; filed from the [step 125 archive](docs/pillars/P-2-traversable/slices/S-125-water-feeds/archive.md#follow-ups)) | P-2 |
| [P-2-46](docs/pillars/P-2-traversable/OPEN.md#p-2-46): Three intrusion builds fail corridor continuity | `c538b7f2` ([step 130](docs/pillars/P-2-traversable/slices/S-130-gate-failures/tasks.md) task 1: stairwell off its own legs; filed from the [step 120 archive](docs/pillars/P-7-engaging/slices/S-120-breach-marks/archive.md#follow-ups)) | P-2 |
| [P-7-70](docs/pillars/P-7-engaging/OPEN.md#p-7-70): A Threshold return shows only as a Threshold | `93be15e2` ([step 120](docs/pillars/P-7-engaging/slices/S-120-breach-marks/tasks.md) task 2: marked as both; filed from the [step 114 archive](docs/pillars/P-7-engaging/slices/S-114-raced-drops/archive.md#follow-ups)) | P-7 |
| [P-7-7](docs/pillars/P-7-engaging/OPEN.md#p-7-7): An intrusion with no breach on Dramatic | `dced18d7` ([step 120](docs/pillars/P-7-engaging/slices/S-120-breach-marks/tasks.md) task 1: a clash keeps the last breach, seats on final sizes; filed from the [step 31 archive](docs/pillars/P-7-engaging/slices/S-31-district-races/archive.md); [step 32 archive](docs/pillars/P-7-engaging/slices/S-32-races-followups/archive.md#follow-ups)) | P-7 |
| [P-7-73](docs/pillars/P-7-engaging/OPEN.md#p-7-73): The breach bound reads the Threshold and its own breaches | `dced18d7` ([step 120](docs/pillars/P-7-engaging/slices/S-120-breach-marks/tasks.md) task 1: one hall bound; filed from the [step 120 archive](docs/pillars/P-7-engaging/slices/S-120-breach-marks/archive.md#follow-ups)) | P-7 |
| [P-1-42](docs/pillars/P-1-web-app/OPEN.md#p-1-42): A city word beside a wilderness word plans a wilderness | `1f6dad42` ([step 129](docs/pillars/P-1-web-app/slices/S-129-city-words/tasks.md) task 1: city words; filed from the [step 123 archive](docs/pillars/P-1-web-app/slices/S-123-prompt-words/archive.md#follow-ups)) | P-1 |
| [P-2-45](docs/pillars/P-2-traversable/OPEN.md#p-2-45): A stair room with a Level partner drops its sink | `9f122e11` ([step 128](docs/pillars/P-2-traversable/slices/S-128-level-partners/tasks.md) task 1: partners share the bias; filed from the [step 124 archive](docs/pillars/P-2-traversable/slices/S-124-stacked-sinks/archive.md#follow-ups)) | P-2 |
| [P-9-38](docs/pillars/P-9-engineering/OPEN.md#p-9-38): What dense trees still add | `2477680d` ([step 127](docs/pillars/P-9-engineering/slices/S-127-gate-speed/tasks.md) task 2: cheaper clips and reads; filed from the [step 122 archive](docs/pillars/P-9-engineering/slices/S-122-build-speed/archive.md#follow-ups)) | P-9 |
| [P-9-39](docs/pillars/P-9-engineering/OPEN.md#p-9-39): The rough gate's corridor continuity is its slowest step | `2ac6a4ea` ([step 127](docs/pillars/P-9-engineering/slices/S-127-gate-speed/tasks.md) task 1: corridor continuity batched; filed from the [step 122 archive](docs/pillars/P-9-engineering/slices/S-122-build-speed/archive.md#follow-ups)) | P-9 |
| [P-2-40](docs/pillars/P-2-traversable/OPEN.md#p-2-40): A cave stair is dropped for its deeper stairwell; the winding test passes by chance | `3747dcfc` ([step 118](docs/pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md) task 1: cave seed 2's stair kept; the wind-share check dropped in `9ebd3f30`; filed from the [step 117 archive](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/archive.md#follow-ups)) | P-2 |
| [P-2-38](docs/pillars/P-2-traversable/OPEN.md#p-2-38): A long stair turns only once | `3747dcfc` ([step 118](docs/pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md) task 1: stair towers; filed from the [step 117 archive](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/archive.md#follow-ups)) | P-2 |
| [P-2-4](docs/pillars/P-2-traversable/OPEN.md#p-2-4): Three gate residuals (footprint cuts, seeds named) | `981f9568` ([step 124](docs/pillars/P-2-traversable/slices/S-124-stacked-sinks/tasks.md) task 2: residuals pinned; filed from the steps [23](docs/pillars/P-5-look-and-feel/slices/S-23-winding-tunnels/archive.md), [26](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/archive.md) archives) | P-2 |
| [P-2-37](docs/pillars/P-2-traversable/OPEN.md#p-2-37): Stacked builds keep fewer sinks | `e3e1898a` ([step 124](docs/pillars/P-2-traversable/slices/S-124-stacked-sinks/tasks.md) task 1: floors fold off the band edge; filed from the [step 116 archive](docs/pillars/P-2-traversable/slices/S-116-elevation-bias/archive.md#follow-ups)) | P-2 |
| [P-1-9](docs/pillars/P-1-web-app/OPEN.md#p-1-9): Prompt words don't choose a layout or rule set | `827b4ccc` ([step 123](docs/pillars/P-1-web-app/slices/S-123-prompt-words/tasks.md) task 2: layout words; filed from the [step 6 archive](docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md) ([ZG-Req-22](docs/umbrella/requirements.md#requirement-22-topology-control))) | P-1 |
| [P-1-41](docs/pillars/P-1-web-app/OPEN.md#p-1-41): Landscape words beside dungeon words plan inconsistently | `e5f1f340` ([step 123](docs/pillars/P-1-web-app/slices/S-123-prompt-words/tasks.md) task 1: outdoor dungeon words; filed from the [step 115 archive](docs/pillars/P-1-web-app/slices/S-115-landscape-words/archive.md#follow-ups)) | P-1 |
| [P-9-9](docs/pillars/P-9-engineering/OPEN.md#p-9-9): Rough 30-room builds ~32 s: re-measure | `2a27eadb` ([step 122](docs/pillars/P-9-engineering/slices/S-122-build-speed/tasks.md) task 2: the seam test halved; filed from the [step 8 archive](docs/pillars/P-5-look-and-feel/slices/S-8-room-walls/archive.md)) | P-9 |
| [P-9-37](docs/pillars/P-9-engineering/OPEN.md#p-9-37): Dense trees still add about 1.5 s | `b4c96a6a` ([step 122](docs/pillars/P-9-engineering/slices/S-122-build-speed/tasks.md) task 1: cheaper trees; filed from the [step 113 archive](docs/pillars/P-9-engineering/slices/S-113-draw-speed/archive.md#follow-ups)) | P-9 |
| [P-5-71](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-71): The room-only cut check has few real cuts behind it | `a1f27079` ([step 121](docs/pillars/P-5-look-and-feel/slices/S-121-cut-moves/tasks.md) task 2: 1030 real cuts, 0 wrong; filed from the [step 112 archive](docs/pillars/P-5-look-and-feel/slices/S-112-reroll-walls/archive.md#follow-ups)) | P-5 |
| [P-5-69](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-69): A cutting reroll still waits for the whole floor | `a1f27079` ([step 121](docs/pillars/P-5-look-and-feel/slices/S-121-cut-moves/tasks.md) task 2: local moves; filed from the [step 112 archive](docs/pillars/P-5-look-and-feel/slices/S-112-reroll-walls/archive.md#follow-ups)) | P-5 |
| [P-5-70](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-70): Stacked and Group Props still drop on a cut | `101de7e8` ([step 121](docs/pillars/P-5-look-and-feel/slices/S-121-cut-moves/tasks.md) task 1: stacked and Group moves; filed from the [step 112 archive](docs/pillars/P-5-look-and-feel/slices/S-112-reroll-walls/archive.md#follow-ups)) | P-5 |
| [P-5-68](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-68): Catalogue observed fields read under the old lid | `6f266871` ([step 119](docs/pillars/P-5-look-and-feel/slices/S-119-stock-bands/tasks.md) task 1: catalogue fields re-read; filed from the [step 110 archive](docs/pillars/P-5-look-and-feel/slices/S-110-decor-scale/archive.md#follow-ups)) | P-5 |
| [P-5-67](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-67): Decor bands need re-deriving from the corrected survey | `1d5e2b5d` ([step 119](docs/pillars/P-5-look-and-feel/slices/S-119-stock-bands/tasks.md) task 1: bands re-derived; filed from the [step 110 archive](docs/pillars/P-5-look-and-feel/slices/S-110-decor-scale/archive.md#follow-ups)) | P-5 |
| [P-2-33](docs/pillars/P-2-traversable/OPEN.md#p-2-33): A three-layer stair seen only in a unit test | `3a401299` ([step 116](docs/pillars/P-2-traversable/slices/S-116-elevation-bias/tasks.md) task 2: a real three-layer stair; filed from the [step 102 archive](docs/pillars/P-2-traversable/slices/S-102-stair-labels/archive.md#follow-ups)) | P-2 |
| [P-2-12](docs/pillars/P-2-traversable/OPEN.md#p-2-12): Elevation on drops the semantic sink/raise | `bbc1c728` ([step 116](docs/pillars/P-2-traversable/slices/S-116-elevation-bias/tasks.md) task 1: the bias kept; filed from the [ROADMAP "Known issues"](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes)) | P-2 |
| [P-1-40](docs/pillars/P-1-web-app/OPEN.md#p-1-40): "a hilly plain" plans a dungeon | `156d1d17` ([step 115](docs/pillars/P-1-web-app/slices/S-115-landscape-words/tasks.md) task 1: landscape words; filed from the [step 104 archive](docs/pillars/P-1-web-app/slices/S-104-hill-words/archive.md#follow-ups)) | P-1 |
| [P-9-31](docs/pillars/P-9-engineering/OPEN.md#p-9-31): Rough rooms draw about 0.05 s slower each | `989d7101` ([step 113](docs/pillars/P-9-engineering/slices/S-113-draw-speed/tasks.md) task 2: cheaper floor samples; filed from the [step 79 archive](docs/pillars/P-2-traversable/slices/S-79-floor-fingers/archive.md#follow-ups)) | P-9 |
| [P-9-36](docs/pillars/P-9-engineering/OPEN.md#p-9-36): The trees' remaining cost | `ea520ca8` ([step 113](docs/pillars/P-9-engineering/slices/S-113-draw-speed/tasks.md) task 1: cheaper coverage, placement and GLB node; filed from the [step 96 archive](docs/pillars/P-9-engineering/slices/S-96-cheaper-trees/archive.md#follow-ups)) | P-9 |
| [P-7-69](docs/pillars/P-7-engaging/OPEN.md#p-7-69): The Tunnel-bar refusal is untested | `50d4c94b` ([step 111](docs/pillars/P-7-engaging/slices/S-111-altars-refusal/tasks.md) task 2: the refusal pinned; filed from the [step 107 archive](docs/pillars/P-7-engaging/slices/S-107-deep-scarps/archive.md#follow-ups)) | P-7 |
| [P-7-68](docs/pillars/P-7-engaging/OPEN.md#p-7-68): A shrine plinth's altar POI is never made | `57164f91` ([step 111](docs/pillars/P-7-engaging/slices/S-111-altars-refusal/tasks.md) task 1: the altar on the dais top; filed from the [step 103 archive](docs/pillars/P-2-traversable/slices/S-103-cut-faces/archive.md#follow-ups)) | P-7 |
| [P-9-35](docs/pillars/P-9-engineering/OPEN.md#p-9-35): The huge-trees timing test fails under load | `5a69d9c2` ([step 96](docs/pillars/P-9-engineering/slices/S-96-cheaper-trees/tasks.md) task 1: alternating CPU-time pairs, the user's call; filed from the [step 88 archive](docs/pillars/P-9-engineering/slices/S-88-speed-tidy/archive.md#follow-ups) and the [step 95 archive](docs/pillars/P-9-engineering/slices/S-95-steady-tests/archive.md#follow-ups)) | P-9 |
| [P-2-26](docs/pillars/P-2-traversable/OPEN.md#p-2-26): The grade cap's oracle guesses bearing doors | `c950b642` ([step 108](docs/pillars/P-2-traversable/slices/S-108-record-bearing/tasks.md) task 1: bearing recorded; filed from the [step 74 archive](docs/pillars/P-2-traversable/slices/S-74-grade-cap/archive.md#follow-ups)) | P-2 |
| [P-7-67](docs/pillars/P-7-engaging/OPEN.md#p-7-67): Deep scarp plans are refused | `b16b9675` ([step 107](docs/pillars/P-7-engaging/slices/S-107-deep-scarps/tasks.md) task 1: moved across before refusal; filed from the [step 101 archive](docs/pillars/P-7-engaging/slices/S-101-tunnel-bar/archive.md#follow-ups)) | P-7 |
| [P-1-39](docs/pillars/P-1-web-app/OPEN.md#p-1-39): "hill" alone doesn't name an outdoor dungeon | `40e77cb5` ([step 104](docs/pillars/P-1-web-app/slices/S-104-hill-words/tasks.md) task 1: hill words; filed from the [step 98 archive](docs/pillars/P-1-web-app/slices/S-98-page-tidy/archive.md#follow-ups)) | P-1 |
| [P-2-3](docs/pillars/P-2-traversable/OPEN.md#p-2-3): A solid Feature's hollow reads as floor | `3a49c444` ([step 103](docs/pillars/P-2-traversable/slices/S-103-cut-faces/tasks.md) task 3: no floor inside a solid; filed from the [step 29 archive](docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/archive.md)) | P-2 |
| [P-2-32](docs/pillars/P-2-traversable/OPEN.md#p-2-32): The dais check probes under the plinth | `5615857b` ([step 103](docs/pillars/P-2-traversable/slices/S-103-cut-faces/tasks.md) task 2: the dais check on reached floor; filed from the [step 97 archive](docs/pillars/P-2-traversable/slices/S-97-gate-readings/archive.md#follow-ups)) | P-2 |
| [P-2-28](docs/pillars/P-2-traversable/OPEN.md#p-2-28): Headroom judged at a face's centre only | `de23443f` ([step 103](docs/pillars/P-2-traversable/slices/S-103-cut-faces/tasks.md) task 1: faces cut at the ceiling's edge; filed from the [step 83 archive](docs/pillars/P-2-traversable/slices/S-83-headroom-seams/archive.md#follow-ups)) | P-2 |
| [P-7-61](docs/pillars/P-7-engaging/OPEN.md#p-7-61): The rule-set docs don't list `linear.toml` | `9f9b535f` ([step 101](docs/pillars/P-7-engaging/slices/S-101-tunnel-bar/tasks.md) task 2: found already listed) | P-7 |
| [P-7-59](docs/pillars/P-7-engaging/OPEN.md#p-7-59): `record_worlds.py`'s `outdoor_hill` comment is stale | `7fe6351c` ([step 101](docs/pillars/P-7-engaging/slices/S-101-tunnel-bar/tasks.md) task 2: the comment matches the points) | P-7 |
| [P-7-65](docs/pillars/P-7-engaging/OPEN.md#p-7-65): The approach band assumes the Tunnel bar | `766f49c3` ([step 101](docs/pillars/P-7-engaging/slices/S-101-tunnel-bar/tasks.md) task 1: the run is capped at the bar) | P-7 |
| [P-2-31](docs/pillars/P-2-traversable/OPEN.md#p-2-31): A diagonal neck reads as walled off | `fe957442` ([step 97](docs/pillars/P-2-traversable/slices/S-97-gate-readings/tasks.md) task 1: diagonal necks join; filed from the [step 91 archive](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/archive.md#follow-ups)) | P-2 |
| [P-2-8](docs/pillars/P-2-traversable/OPEN.md#p-2-8): Thorough-profile failures (`test_raw_navigable`, `test_room_placement` f4, the tent, the outline at 300 examples) | `ab43b14d` ([step 95](docs/pillars/P-9-engineering/slices/S-95-steady-tests/tasks.md) task 2: thorough failures fixed and pinned) | P-2 |
| [P-9-34](docs/pillars/P-9-engineering/OPEN.md#p-9-34): The bridge-count test sits near 15 s | `03ec4953` ([step 95](docs/pillars/P-9-engineering/slices/S-95-steady-tests/tasks.md) task 1: the bridge count skips the dressing) | P-9 |
| [P-7-64](docs/pillars/P-7-engaging/OPEN.md#p-7-64): `APPROACH_CLEAR` rests on seeds 1-39 | `f203425a` ([step 94](docs/pillars/P-7-engaging/slices/S-94-approach-tunnel/tasks.md) task 2: the band rests on the planner's rules, not seeds; filed from the [step 86 archive](docs/pillars/P-7-engaging/slices/S-86-outdoor-followups/archive.md#follow-ups)) | P-7 |
| [P-7-63](docs/pillars/P-7-engaging/OPEN.md#p-7-63): The approach band runs past the Apron | `f203425a` ([step 94](docs/pillars/P-7-engaging/slices/S-94-approach-tunnel/tasks.md) task 2: the band ends at the Apron's reach; filed from the [step 86 archive](docs/pillars/P-7-engaging/slices/S-86-outdoor-followups/archive.md#follow-ups)) | P-7 |
| [P-7-57](docs/pillars/P-7-engaging/OPEN.md#p-7-57): An Entrance Tunnel may cross a stairwell | `3d3de177` ([step 94](docs/pillars/P-7-engaging/slices/S-94-approach-tunnel/tasks.md) task 1: the Tunnel keeps off stairwells) | P-7 |
| [P-5-57](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-57): The map writer's outline call has no spec | `d69091e7` ([step 92](docs/pillars/P-5-look-and-feel/slices/S-92-room-view-speed/tasks.md) task 2: the map writer passes its spec; filed from the [step 87 archive](docs/pillars/P-5-look-and-feel/slices/S-87-spec-readers-warm/archive.md#follow-ups)) | P-5 |
| [P-5-56](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-56): A reroll right after opening waits for the warm | `1cdcd137` ([step 92](docs/pillars/P-5-look-and-feel/slices/S-92-room-view-speed/tasks.md) task 1: warm at server start; filed from the [step 87 archive](docs/pillars/P-5-look-and-feel/slices/S-87-spec-readers-warm/archive.md#follow-ups)) | P-5 |
| [P-5-53](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-53): A build's first room-view open pays stock-model loads | `1cdcd137` ([step 92](docs/pillars/P-5-look-and-feel/slices/S-92-room-view-speed/tasks.md) task 1: warm at server start; filed from the [step 69 archive](docs/pillars/P-5-look-and-feel/slices/S-69-first-reroll/archive.md#follow-ups)) | P-5 |
| [P-2-27](docs/pillars/P-2-traversable/OPEN.md#p-2-27): The drop corridor's 4 u seam gap can retire | `6aa0b0c0` ([step 91](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/tasks.md) task 2: the drop seam gap retired) | P-2 |
| [P-2-6](docs/pillars/P-2-traversable/OPEN.md#p-2-6): Two `--pair` seeds fail on master | `e398c5ec` ([step 91](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/tasks.md) task 1: ice_keep fixed by `d745e9dc`; sunken_ruin rerolled by `8b3dd115`, its residual filed as a diagonal neck) | P-2 |
| [P-2-7](docs/pillars/P-2-traversable/OPEN.md#p-2-7): 16-room Graph seed 26 open seam with Decor none | `c31edefc` ([step 91](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/tasks.md) task 1: found fixed by step 22) | P-2 |
| [P-2-16](docs/pillars/P-2-traversable/OPEN.md#p-2-16): Outdoor dungeon seed 1020 (1800 u zone): "room_1: wall across throat" | `81b1730a` ([step 91](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/tasks.md) task 1: found fixed by step 39's slit fill) | P-2 |
| [P-9-33](docs/pillars/P-9-engineering/OPEN.md#p-9-33): Two tests still take 20-30 s | `7207df6e` ([step 88](docs/pillars/P-9-engineering/slices/S-88-speed-tidy/tasks.md) task 2: the stacked test split, the bridge count stops at 12; filed from the [step 81 archive](docs/pillars/P-9-engineering/slices/S-81-split-sweeps/archive.md#follow-ups)) | P-9 |
| [P-9-32](docs/pillars/P-9-engineering/OPEN.md#p-9-32): `stair_survey` repeats `site_survey`'s region reading | `7207df6e` ([step 88](docs/pillars/P-9-engineering/slices/S-88-speed-tidy/tasks.md) task 2: one region reader; filed from the [step 81 archive](docs/pillars/P-9-engineering/slices/S-81-split-sweeps/archive.md#follow-ups)) | P-9 |
| [P-5-52](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-52): The floor warm slows a build's first room-view open | `80ae2255` ([step 87](docs/pillars/P-5-look-and-feel/slices/S-87-spec-readers-warm/tasks.md) task 2: the warm starts after the draw) | P-5 |
| [P-5-54](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-54): Three generator readers build walk surfaces without the spec | `da09bb3c` ([step 87](docs/pillars/P-5-look-and-feel/slices/S-87-spec-readers-warm/tasks.md) task 1: three generator readers take the spec; filed from the [step 76 archive](docs/pillars/P-5-look-and-feel/slices/S-76-decor-readers/archive.md#follow-ups)) | P-5 |
| [P-2-2](docs/pillars/P-2-traversable/OPEN.md#p-2-2): Seam rule joins floors with no wall test | `47b0bebc` ([step 83](docs/pillars/P-2-traversable/slices/S-83-headroom-seams/tasks.md) task 2: no seam joins through a wall) | P-2 |
| [P-2-1](docs/pillars/P-2-traversable/OPEN.md#p-2-1): No headroom check over ordinary standable faces | `b146f3bf` ([step 83](docs/pillars/P-2-traversable/slices/S-83-headroom-seams/tasks.md) task 1: headroom over every standable face) | P-2 |
| [P-9-22](docs/pillars/P-9-engineering/OPEN.md#p-9-22): `site_survey` misses region types kept in user data | `3e25de2c` ([step 81](docs/pillars/P-9-engineering/slices/S-81-split-sweeps/tasks.md) task 2: 6707 water and 288 zone-line regions found) | P-9 |
| [P-9-5](docs/pillars/P-9-engineering/OPEN.md#p-9-5): Split the 271 s corridor-clearance sweep test | `75ae464a` ([step 81](docs/pillars/P-9-engineering/slices/S-81-split-sweeps/tasks.md) task 1: the longest test 184.6 s to 24.2 s) | P-9 |
| [P-5-49](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-49): Walk surfaces built without the spec read a Feature top as floor | `82a7e036` ([step 76](docs/pillars/P-5-look-and-feel/slices/S-76-decor-readers/tasks.md) task 2: five readers take the spec; filed from the [step 43 archive](docs/pillars/P-5-look-and-feel/slices/S-43-feature-tops/archive.md#follow-ups)) | P-5 |
| [P-5-43](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-43): `decor_stage` skips the build's cut drops and decor seeds | `22dbac71` ([step 76](docs/pillars/P-5-look-and-feel/slices/S-76-decor-readers/tasks.md) task 1: the staged drops checked against the build's; filed from the [step 49 archive](docs/pillars/P-9-engineering/slices/S-49-decor-cost/archive.md#follow-ups)) | P-5 |
| [P-7-51](docs/pillars/P-7-engaging/OPEN.md#p-7-51): The `draw-sites` schematic ignores `instead` | `6051582` ([step 75](docs/pillars/P-7-engaging/slices/S-75-rule-gaps/tasks.md) found fixed by step 57 task 2; filed from the [step 53 archive](docs/pillars/P-7-engaging/slices/S-53-sites/archive.md#follow-ups)) | P-7 |
| [P-7-53](docs/pillars/P-7-engaging/OPEN.md#p-7-53): Two dragon 30-room outdoor dungeons crash in the placement retry | `931a79a` ([step 75](docs/pillars/P-7-engaging/slices/S-75-rule-gaps/tasks.md) found fixed by step 66 task 1) | P-7 |
| [P-7-52](docs/pillars/P-7-engaging/OPEN.md#p-7-52): The linear prompt words have no linear rule set to pick | `eda72190` ([step 75](docs/pillars/P-7-engaging/slices/S-75-rule-gaps/tasks.md) task 2: `linear.toml`, picked by the linear words) | P-7 |
| [P-2-13](docs/pillars/P-2-traversable/OPEN.md#p-2-13): `corridor_conflicts` measures the straight route, not the path | `b4e3ca90` ([step 74](docs/pillars/P-2-traversable/slices/S-74-grade-cap/tasks.md) task 2: conflicts read the built path) | P-2 |
| [P-2-20](docs/pillars/P-2-traversable/OPEN.md#p-2-20): A dramatic 2-room cave corridor climbs past the grade cap | `2cbdc660` ([step 74](docs/pillars/P-2-traversable/slices/S-74-grade-cap/tasks.md) task 1: the oracle's doors, not the layout; 0 of 1440 over) | P-2 |
| [P-2-22](docs/pillars/P-2-traversable/OPEN.md#p-2-22): A spiral or water column reads as a switchback | `0538cedc` ([step 71](docs/pillars/P-2-traversable/slices/S-71-stair-records/tasks.md) task 1: spirals and water columns named as such) | P-2 |
| [P-2-21](docs/pillars/P-2-traversable/OPEN.md#p-2-21): The Sidecar doesn't say a stair's flights and landings | `0538cedc` ([step 71](docs/pillars/P-2-traversable/slices/S-71-stair-records/tasks.md) task 1: flights and landings in each connector record) | P-2 |
| [P-5-51](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-51): A build's first reroll takes about 7 s | `5153e53f` ([step 69](docs/pillars/P-5-look-and-feel/slices/S-69-first-reroll/tasks.md) task 2: the first reroll 2.2 s to 0.35 s; filed from the [step 65 archive](docs/pillars/P-5-look-and-feel/slices/S-65-reroll-speed/archive.md#follow-ups)) | P-5 |
| [P-5-50](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-50): The staged chain test no longer covers a cut | `1f14ce60` ([step 69](docs/pillars/P-5-look-and-feel/slices/S-69-first-reroll/tasks.md) task 1: the chain starts from the pinned spec; filed from the [step 65 archive](docs/pillars/P-5-look-and-feel/slices/S-65-reroll-speed/archive.md#follow-ups)) | P-5 |
| [P-9-30](docs/pillars/P-9-engineering/OPEN.md#p-9-30): A version test may time out under load | `d95e6055` ([step 68](docs/pillars/P-9-engineering/slices/S-68-speed-flakes/tasks.md) task 2: the gate waits on events; filed from the [step 64 archive](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/archive.md#follow-ups)) | P-9 |
| [P-9-29](docs/pillars/P-9-engineering/OPEN.md#p-9-29): The zone list still copies each archive's tail | `08ddb903` ([step 68](docs/pillars/P-9-engineering/slices/S-68-speed-flakes/tasks.md) task 2: the name block read in place; filed from the [step 64 archive](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/archive.md#follow-ups)) | P-9 |
| [P-9-28](docs/pillars/P-9-engineering/OPEN.md#p-9-28): Outdoor graph Draws 15% slower since landings | `e37002e1` ([step 68](docs/pillars/P-9-engineering/slices/S-68-speed-flakes/tasks.md) task 1: 600 Draws 1521 s to 1336 s, p99 19.6 s to 12.4 s) | P-9 |
| [P-5-47](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-47): A room-view reroll takes 4 to 9 s | `98a2bf84` ([step 65](docs/pillars/P-5-look-and-feel/slices/S-65-reroll-speed/tasks.md) task 1: a reroll 4.8-6.9 s to 0.5-0.6 s; filed from the [step 59 archive](docs/pillars/P-5-look-and-feel/slices/S-59-room-view/archive.md#follow-ups)) | P-5 |
| [P-1-17](docs/pillars/P-1-web-app/OPEN.md#p-1-17): `test_cave_words_mean_dungeon` thorough failure ("cave outdoor dungeon") | `96c1f547` ([step 64](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/tasks.md) found fixed by step 46 task 3) | P-1 |
| [P-1-26](docs/pillars/P-1-web-app/OPEN.md#p-1-26): `test_zoneplan_normalisation` fails on the thorough profile | `c2ed6311` ([step 64](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/tasks.md) task 2: the test asserts the outdoor no-size rule) | P-1 |
| [P-9-27](docs/pillars/P-9-engineering/OPEN.md#p-9-27): `test_versions` depends on test order | `c2ed6311` ([step 64](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/tasks.md) task 2: the test makes its own decor rebuild) | P-9 |
| [P-9-26](docs/pillars/P-9-engineering/OPEN.md#p-9-26): Reading a PFS entry copies the rest of the archive | `5558eb52` ([step 64](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/tasks.md) task 1: each entry read in place, 0.3-0.7 s on 20 MB archives; filed from the [step 56 archive](docs/pillars/P-9-engineering/slices/S-56-generate-speed/archive.md#follow-ups)) | P-9 |
| [P-9-19](docs/pillars/P-9-engineering/OPEN.md#p-9-19): Map files 57% of generate time with decor off | `55786d8` ([step 56](docs/pillars/P-9-engineering/slices/S-56-generate-speed/tasks.md) task 1: map writing 8.23 s to 2.88 s over four decor-off builds) | P-9 |
| [P-9-24](docs/pillars/P-9-engineering/OPEN.md#p-9-24): TER readers outside the gate still build per-vertex objects | `3eef71b` ([step 56](docs/pillars/P-9-engineering/slices/S-56-generate-speed/tasks.md) task 2: every TER reader reads whole columns; filed from the [step 52 archive](docs/pillars/P-9-engineering/slices/S-52-tidy/archive.md#follow-ups)) | P-9 |
| [P-9-25](docs/pillars/P-9-engineering/OPEN.md#p-9-25): Outdoor dungeons' gate checks the Props twice | `afeeee9` ([step 56](docs/pillars/P-9-engineering/slices/S-56-generate-speed/tasks.md) task 2: outdoor dungeons 33.9 s to 26.1 s, the no-cut base) | P-9 |
| [P-5-28](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-28): `stage.py decor_stage` doesn't `settle_room` | `09a1d54` ([step 49](docs/pillars/P-9-engineering/slices/S-49-decor-cost/tasks.md)) | P-5 |
| [P-9-23](docs/pillars/P-9-engineering/OPEN.md#p-9-23): The decor cut check builds the gate's floor twice (about 1.3 s per decor build) | `c4a2399` ([step 49](docs/pillars/P-9-engineering/slices/S-49-decor-cost/tasks.md)) | P-9 |
| [P-9-6](docs/pillars/P-9-engineering/OPEN.md#p-9-6): Stale "no `slow` marker" comments | `9a6b768` ([step 52](docs/pillars/P-9-engineering/slices/S-52-tidy/tasks.md) task 2: the comments say the tiers as they are) | P-9 |
| [P-9-14](docs/pillars/P-9-engineering/OPEN.md#p-9-14): [ZG-Req-33](docs/umbrella/requirements.md#requirement-33-the-cave-purpose) cited but never written | `9a6b768` ([step 52](docs/pillars/P-9-engineering/slices/S-52-tidy/tasks.md) task 2: ZG-Req-33 written, links retargeted) | P-9 |
| [P-9-17](docs/pillars/P-9-engineering/OPEN.md#p-9-17): TER parsing per-vertex Python in [`core/ter.py`](core/ter.py) | `f830de8` ([step 52](docs/pillars/P-9-engineering/slices/S-52-tidy/tasks.md) task 1: TER read as whole arrays; the gate's read 0.76 s to 0.006 s) | P-9 |
| [P-3-13](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-13): Step 17's acceptance X.2 describes the old zone row | `e911e88` (the lead; filed from [step 47 archive](docs/pillars/P-3-rof2-eqemu/slices/S-47-zone-row/archive.md#follow-ups)) | P-3 |
| [P-7-19](docs/pillars/P-7-engaging/OPEN.md#p-7-19): Outdoor dungeons rarely reach three Levels | `45403af` ([step 40](docs/pillars/P-7-engaging/slices/S-40-levels/tasks.md) task 1: Dramatic outdoor dungeons reach three Levels, 30 of 30 seeds at every size and race) | P-7 |
| [P-7-46](docs/pillars/P-7-engaging/OPEN.md#p-7-46): Giant 30 seed 3's Tunnel misses the scarp face, so it keeps a Mouth | `0716d58` ([step 40](docs/pillars/P-7-engaging/slices/S-40-levels/tasks.md) task 2: a scarp host's layout moves across to meet the face; giant 30 seed 3 takes a cliff opening) | P-7 |
| [P-7-45](docs/pillars/P-7-engaging/OPEN.md#p-7-45): Giant scarp hosts at 12 rooms get Mouths, not cliff openings | `b5e510b` ([step 37](docs/pillars/P-7-engaging/slices/S-37-entrance-followups/tasks.md) task 2: a scarp host's Mouth is laid out short of its move, so giant 12 seeds 1, 3, 7 and 15 take cliff openings) | P-7 |
| [P-9-21](docs/pillars/P-9-engineering/OPEN.md#p-9-21): The Tunnel retry can plan for 80 s on a wide giant layout | `43eb9a3` ([step 37](docs/pillars/P-7-engaging/slices/S-37-entrance-followups/tasks.md) task 1: the retry plans the tries nearer the way in first, and a missed Envelope draw is rejected before its corridors (`89694a3`); giant 30 rng 10 77.8 to 9.3 s) | P-9 |
| [P-7-39](docs/pillars/P-7-engaging/OPEN.md#p-7-39): Giant and dragon cliff openings squat (the scarp's ~110 u face caps them) | `0a1c0c9` ([step 36](docs/pillars/P-7-engaging/slices/S-36-area-followups/tasks.md) task 2: a giant's or dragon's scarp stands as tall as its cliff opening needs; none under 0.48 of its width) | P-7 |
| [P-7-40](docs/pillars/P-7-engaging/OPEN.md#p-7-40): Long cliff-opening Tunnels on big hills (scarp 150–320 u past the footprint) | `5b65e39` ([step 36](docs/pillars/P-7-engaging/slices/S-36-area-followups/tasks.md) task 1: the face at the hill's reach; a Tunnel past the 380 u bar tries the next layout (`1d819a0`)) | P-7 |
| [P-9-18](docs/pillars/P-9-engineering/OPEN.md#p-9-18): Unpinned generates don't retry a `StrandedAreaError` | `d1e5cae` ([step 36](docs/pillars/P-7-engaging/slices/S-36-area-followups/tasks.md) task 3: an unpinned generate redraws a stranded area) | P-9 |
| [P-1-1](docs/pillars/P-1-web-app/OPEN.md#p-1-1): Stale-code banner covers the Controls, can't be dismissed, fires on docs-only merges | `624c36a` ([step 41](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 1: the banner keys on the source and can be dismissed) | P-1 |
| [P-1-2](docs/pillars/P-1-web-app/OPEN.md#p-1-2): Open Controls cover the top of the 3D view | `624c36a` ([step 41](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 1: the open Controls are a column beside the view) | P-1 |
| [P-1-4](docs/pillars/P-1-web-app/OPEN.md#p-1-4): Rule set, Theme and Race lists hard-coded in [`web/index.html`](web/index.html) | `3e08838` ([step 41](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 2: the selects fill from `/api/controls`) | P-1 |
| [P-1-11](docs/pillars/P-1-web-app/OPEN.md#p-1-11): Districts numbered 1 on the page, 0 in warnings; raw Purpose names | `3e08838` ([step 41](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 2: Districts numbered from 1, Purposes in plain words) | P-1 |
| [P-1-18](docs/pillars/P-1-web-app/OPEN.md#p-1-18): No Element select in the Controls (lava only by prompt words on the page) | `3e08838` ([step 41](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 2: an Element select) | P-1 |
| [P-1-19](docs/pillars/P-1-web-app/OPEN.md#p-1-19): The rule planner's "bare" picks `sparse`, more decor than the default now | `3e08838` ([step 41](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 2: "bare" plans Decor none) | P-1 |
| [P-4-1](docs/pillars/P-4-true-layout/OPEN.md#p-4-1): map return marks inferred | `a8efa1e` ([step 32](docs/pillars/P-7-engaging/slices/S-32-races-followups/tasks.md) task 3: returns come from the layout's record) | P-4 |
| [P-7-6](docs/pillars/P-7-engaging/OPEN.md#p-7-6): breach pairs at 2+ links down to 68% | `1edd2f4` ([step 32](docs/pillars/P-7-engaging/slices/S-32-races-followups/tasks.md) task 1: intruders seated against their host; 91.7%) | P-7 |
| [P-9-3](docs/pillars/P-9-engineering/OPEN.md#p-9-3): heavy-run lock across agents | project-docs task 5 ([`scripts/heavy.py`](scripts/heavy.py)) | P-9 |
| [P-9-16](docs/pillars/P-9-engineering/OPEN.md#p-9-16): docs organised by history | project-docs tasks 3 to 6 | P-9 |
| `ZONE_PLAN_JSON_SCHEMA` lacks `winding`, `hall_length` | `2e325f3` ([step 31](docs/pillars/P-7-engaging/slices/S-31-district-races/tasks.md) task 9: District race and intrusion controls and LLM fields) | P-1 |
| Walk surface takes ceilings as floor | `e25abe6` ([step 7](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) task 18: the walk gate stands on floors only) | P-2 |
| [Step 23](docs/pillars/P-5-look-and-feel/slices/S-23-winding-tunnels/tasks.md) residuals: outline slit; decor clear width | `7566697` and `74ae74e` ([step 26](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/tasks.md) task 10: a hairline gap counts as touching; decor aims its clear way where the gate does) | P-2 |
| Map outline depends on face order | `0af5124` (the outline no longer depends on face order) | P-4 |
| Socket markers infer the map frame | `bd394c6` ([step 13](docs/pillars/P-7-engaging/slices/S-13-site-sockets/tasks.md) task 9: the map SVG carries its frame) | P-4 |
| Race scale placeholders (`RACE_SCALE`) | `e5c3601` ([step 7](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) task 17: rooms sized for their race at stock scale) | P-5 |
| No corridor RoomContexts (corridor lights) | `c498ef0` ([step 12](docs/pillars/P-8-world/slices/S-12-world-sockets/tasks.md) task 14: corridor RoomContexts, so decor lights corridors) | P-5 |
| `edit_outside_bands` waits on quality bands | `7466fef` ([step 19](docs/pillars/P-7-engaging/slices/S-19-quality/tasks.md): the quality gate in the pipeline) | P-6 |
| `keep_clear_shapes` duplicates `entrance_keep_clear` | `570ff4f` ([step 13](docs/pillars/P-7-engaging/slices/S-13-site-sockets/tasks.md) task 7: the outdoor dungeon keeps its rooms clear, not its hill) | P-7 |
| Same seed, different build in one process | `6781622` ([step 32](docs/pillars/P-7-engaging/slices/S-32-races-followups/tasks.md) task 2: the stock model cache is keyed by actor, not mesh) | P-7, P-9 |
| [P-5-6](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-6): every wilderness gets a lava patch | `cb15198` ([step 35](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 2: the lava patch follows the plan's theme) | P-5 |
| [P-7-20](docs/pillars/P-7-engaging/OPEN.md#p-7-20): giant and dragon outdoor dungeons drop rooms | `e214593` ([step 35](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 4: the host hill sized to the dungeon it holds) | P-7 |
| [P-8-4](docs/pillars/P-8-world/OPEN.md#p-8-4): outdoor-dungeon helpers re-derive the landscape | `1f859da` ([step 35](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 3: they read the area's World) | P-8 |
| [P-9-8](docs/pillars/P-9-engineering/OPEN.md#p-9-8): slow outdoor-dungeon Draws (223 s worst) | `e214593` ([step 35](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 4: that plan 1.5 s; giant 30-room generates 26–33 s after task 14, merge `cb1392c`) | P-9 |

The rest were closed by whole steps (for example multi-level dungeons by [step 7](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/tasks.md), the district
look by [step 22](docs/pillars/P-7-engaging/slices/S-22-district-looks/tasks.md), the flooded-room square by [step 24](docs/pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/tasks.md), the rest of [M4](docs/umbrella/design.md#delivery-plan) by [step 18](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/tasks.md), the SQL export by
[step 17](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md), wilderness size ([P-7-3](docs/pillars/P-7-engaging/OPEN.md#p-7-3)) and the wide Mouth and cliff opening ([P-7-4](docs/pillars/P-7-engaging/OPEN.md#p-7-4)) by [step 35](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md)) and are listed with their step in the pillar files.
