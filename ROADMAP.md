# Roadmap

One page: what is in flight, what is next, and every slice with its pillar and status. The work
is organised by pillar under [`docs/pillars/`](docs/pillars/README.md); each slice (one roadmap
step's spec) lives in its pillar's `slices/` folder. Every open item is in [`OPEN.md`](OPEN.md).
The roadmap as it stood up to step 35, with its long "Pick up here", known issues, design notes
and full Done rows, is kept in
[`docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md`](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md).

This file is integration state: it is written only in the integration step from the main
checkout (see [`AGENTS.md`](AGENTS.md), "Trackers").

## First release

What is left of the finish line in [`GOALS.md`](GOALS.md#first-release), part by part. A part is done
when its proof passes, not when its steps close. "Queued" is a slice whose cards are written and that
starts as workers come free, at most three at a time, in the order given; "to slice" has no slice yet.

| Part | Proof | Work, in order | State |
|---|---|---|---|
| No gap a player can see out of | the walk gate refuses a build with one, over every theme and 40 seeds | [step 489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) | done 2026-12-26: every kind of gap we know of is closed, and a dungeon that still had one would be refused and drawn again (none of 130 first builds were) |
| Roofs and floors that match their walls | a test over every theme and many seeds | [step 493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), then colours that belong together ([step 500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md)) and the four themes' own stone ([step 496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md)) | done 2026-12-31: rock rooms have rock roofs, laid floors and roofs lie flat, the four themes have their own stone, and rock roofs keep their picture's size |
| Passes a blind look, theme by theme | twelve verdicts of "pass" in [step 498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md)'s look; [the first one](docs/acceptance/RESULTS-2026-12-25-blind.md) had none | the look as a tool, with real dungeons judged beside ours ([step 498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md), after [a trial](docs/acceptance/RESULTS-2026-12-25-control.md)); a normal build draws the pictures that are judged ([step 501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md)); stone that meets its edges ([step 494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md)); boulders, blocks, platforms and rails from a pick ([step 497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md)); covers, frames, peaks and colours that don't fit, and quieter walls ([step 500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md)); doorways in rock and halls with nothing in them ([step 502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md)); the picked lava, dark water and slime ([step 503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md)); rooms lit so that the stone keeps its colour ([step 504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md)); then the look again | a dungeon draws the painted pictures with no setting since 2026-12-25 (step 501); no large hall stands bare since 2026-12-25 (step 502 task 1); every carving is whole and pits have sides of stone since 2026-12-25 (step 494); **done 2026-12-31: all twelve pass**, ten since [the fourth look](docs/acceptance/RESULTS-2026-12-30-blind.md), the mine and the cave in [the sixth](docs/acceptance/RESULTS-2026-12-31-blind.md); [step 508](docs/pillars/P-5-look-and-feel/slices/S-508-fifth-look/tasks.md) mended what [the fifth](docs/acceptance/RESULTS-2026-12-30-blind-5.md) proved |
| Installs as a package | `scripts/check_install.py` on a clean machine, on every push | [step 491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md); one licence and its notices ([step 495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md)) | done 2026-12-26, green on GitHub; one licence and its notices |
| Opens in the RoF2 client and in Godot | a script walks one level of each theme in Godot; the client walk is left out for now, on the owner's decision of 2026-12-31: what passes in the browser is trusted there | [step 499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md); the file's lamps put where the client reads them ([step 504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) task 1) | Godot done 2026-12-25: 36 of 36 fresh dungeons, three a theme, walked end to end. A dungeon's file holds its light and has its lamps where the client reads them since 2026-12-26; the client's three levels are ready in `output/client3`, not walked; done 2026-12-31 without that walk |
| Cities and wilderness marked as early | the page, the help and [`README.md`](README.md) say so | [step 491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) task 3 | done 2026-12-25 |

## In flight

Only the steps with open work. What a worker can start now: `python scripts/task_status.py --ready`.

- **Shorter stairs**, [step 510](docs/pillars/P-2-traversable/slices/S-510-short-stairs/tasks.md): floors nearer together and longer flights, which the owner picked on 2027-01-01.
- **Decorations**, [step 509](docs/pillars/P-5-look-and-feel/slices/S-509-furnished-warren/tasks.md): the warren first, all the way, then the other themes.
- **A failed look**, step [54](docs/pillars/P-7-engaging/slices/S-54-district-purpose/tasks.md): it comes back with its item's fix ([P-7-201](docs/pillars/P-7-engaging/OPEN.md#p-7-201)).

The first release's steps, 489 to 508, are all closed: the [table above](#first-release) has each part's proof.

The [re-architecture](docs/REARCHITECTURE.md) is paused at phase 5's step 5, which opens next once the
gap's work is done. Phase 4d closed on 2026-12-24
([its "Done when"](docs/pillars/P-9-engineering/slices/S-486-brief-theme-files/archive.md#the-phases-done-when)).

## Next

The priorities are in [`GOALS.md`](GOALS.md#priorities-now), which the owner sets. Work opens only
for a priority listed there, highest first; a failed look files an item and doesn't open a step
by itself ([working order](docs/pillars/README.md#working-order)). A follow-up a step files for a
measure slightly off stock or a rare edge case is filed `parked (low value)`, or left as a note in
the slice's archive ([`AGENTS.md`](AGENTS.md#what-to-work-on)).

## Slices

| Step | Slice | Pillar | Status |
|---|---|---|---|
| M0 | [hygiene](docs/pillars/P-9-engineering/slices/S-M0-hygiene/tasks.md) | P-9 | done 2026-10-21 |
| M1 | [controls and traversability](docs/pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md) | P-2 | done except the human walk (M1 task 22.5) |
| 1 | [wilderness](docs/pillars/P-5-look-and-feel/slices/S-1-wilderness/tasks.md) | P-5 | done 2026-10-29 |
| 1b | [true-layout artifacts](docs/pillars/P-4-true-layout/slices/S-1b-true-layout-artifacts/tasks.md) | P-4 | done 2026-10-31 |
| 2 | [wilderness trees](docs/pillars/P-5-look-and-feel/slices/S-2-wilderness-trees/tasks.md) | P-5 | done 2026-11-01 |
| 3 | [placeholder textures](docs/pillars/P-5-look-and-feel/slices/S-3-placeholder-textures/tasks.md) | P-5 | done 2026-11-01 |
| 4 | [interesting textures](docs/pillars/P-5-look-and-feel/slices/S-4-interesting-textures/tasks.md) | P-5 | done 2026-11-01 |
| — | [follow-up runway](docs/pillars/P-7-engaging/slices/S-followup/tasks.md) | P-7 | retired into steps 5 to 7 |
| 5 | [outdoor dungeon](docs/pillars/P-7-engaging/slices/S-5-outdoor-dungeon/tasks.md) | P-7 | done 2026-11-03 |
| 6 | [graph layout](docs/pillars/P-7-engaging/slices/S-6-graph-layout/tasks.md) | P-7 | done 2026-11-04 |
| 7 | [dungeon verticality](docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) | P-7 | done 2026-11-06 |
| 8 | [room walls](docs/pillars/P-5-look-and-feel/slices/S-8-room-walls/tasks.md) | P-5 | done 2026-11-07 |
| 9 | [room layouts](docs/pillars/P-7-engaging/slices/S-9-room-layouts/tasks.md) | P-7 | done 2026-11-07 |
| 10 | [wilderness POIs](docs/pillars/P-7-engaging/slices/S-10-wilderness-pois/tasks.md) | P-7 | done 2026-11-08 |
| 11 | [room decor](docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/tasks.md) | P-5 | done 2026-11-12 |
| 12 | [World Sockets](docs/pillars/P-8-world/slices/S-12-world-sockets/tasks.md) | P-8 | done 2026-11-13 |
| 13 | [Site Sockets](docs/pillars/P-7-engaging/slices/S-13-site-sockets/tasks.md) | P-7 | done 2026-11-14 |
| 14 | [web cleanup](docs/pillars/P-1-web-app/slices/S-14-web-cleanup/tasks.md) | P-1 | done 2026-11-14 |
| 15 | [decor rules](docs/pillars/P-5-look-and-feel/slices/S-15-decor-rules/tasks.md) | P-5 | done 2026-11-15 |
| 16 | [partial rebuild](docs/pillars/P-6-iterative-feedback/slices/S-16-partial-rebuild/tasks.md) | P-6 | done 2026-11-17 |
| 17 | [export](docs/pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md) | P-3 | done 2026-11-17, acceptance skipped |
| 18 | [edits](docs/pillars/P-6-iterative-feedback/slices/S-18-edits/tasks.md) | P-6 | done 2026-11-18, acceptance skipped |
| 19 | [quality](docs/pillars/P-7-engaging/slices/S-19-quality/tasks.md) | P-7 | done 2026-11-18, acceptance skipped |
| 20 | [Districts](docs/pillars/P-7-engaging/slices/S-20-districts/tasks.md) | P-7 | done 2026-11-19, acceptance skipped |
| 21 | [cave](docs/pillars/P-5-look-and-feel/slices/S-21-cave/tasks.md) | P-5 | done 2026-11-20, acceptance skipped |
| 22 | [District looks](docs/pillars/P-7-engaging/slices/S-22-district-looks/tasks.md) | P-7 | done 2026-11-20, acceptance skipped |
| 23 | [winding tunnels](docs/pillars/P-5-look-and-feel/slices/S-23-winding-tunnels/tasks.md) | P-5 | done 2026-11-20 |
| 24 | [flooded rooms](docs/pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/tasks.md) | P-5 | done 2026-11-21, look skipped |
| 25 | [winding routes](docs/pillars/P-5-look-and-feel/slices/S-25-winding-routes/tasks.md) | P-5 | done 2026-11-21 |
| 26 | [winding control](docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/tasks.md) | P-5 | done 2026-11-22 |
| 27 | [random placement](docs/pillars/P-7-engaging/slices/S-27-random-placement/tasks.md) | P-7 | done 2026-11-25 |
| 28 | [test speed](docs/pillars/P-9-engineering/slices/S-28-test-speed/tasks.md) | P-9 | done 2026-11-25 |
| 29 | [cave clumps](docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/tasks.md) | P-5 | done 2026-11-25, look skipped |
| 30 | [hall length](docs/pillars/P-7-engaging/slices/S-30-hall-length/tasks.md) | P-7 | done 2026-11-26 |
| 31 | [District races](docs/pillars/P-7-engaging/slices/S-31-district-races/tasks.md) | P-7 | done 2026-11-27 |
| 32 | [races follow-ups](docs/pillars/P-7-engaging/slices/S-32-races-followups/tasks.md) | P-7 | done 2026-11-28 |
| 33 | [layout repair](docs/pillars/P-2-traversable/slices/S-33-layout-repair/tasks.md) | P-2 | parked: stopped after its measure, 2026-11-27 |
| 34 | [decor off](docs/pillars/P-5-look-and-feel/slices/S-34-decor-off/tasks.md) | P-5 | done 2026-11-28 |
| 35 | [outdoor area](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md) | P-7 | done 2026-11-28 |
| — | [project-docs](docs/pillars/P-9-engineering/slices/S-project-docs/tasks.md) | P-9 | done 2026-11-28 |
| 36 | [area follow-ups](docs/pillars/P-7-engaging/slices/S-36-area-followups/tasks.md) | P-7 | done 2026-11-29 |
| 37 | [entrance follow-ups](docs/pillars/P-7-engaging/slices/S-37-entrance-followups/tasks.md) | P-7 | done 2026-11-29 |
| 38 | [vertical travel](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md) | P-2 | done 2026-12-23 |
| 39 | [walk surface fixes](docs/pillars/P-2-traversable/slices/S-39-walk-surface/tasks.md) | P-2 | done 2026-12-23 |
| 40 | [three Levels and the cross move](docs/pillars/P-7-engaging/slices/S-40-levels/tasks.md) | P-7 | done 2026-11-29 |
| 41 | [web follow-ups](docs/pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) | P-1 | done 2026-11-29 |
| 42 | [entrance gap](docs/pillars/P-7-engaging/slices/S-42-entrance-gap/tasks.md) | P-7 | done 2026-12-17 |
| 43 | [feature tops](docs/pillars/P-5-look-and-feel/slices/S-43-feature-tops/tasks.md) | P-5 | done 2026-12-23 |
| 44 | [web polish](docs/pillars/P-1-web-app/slices/S-44-web-polish/tasks.md) | P-1 | done 2026-12-23 |
| 45 | [map labels and layers](docs/pillars/P-4-true-layout/slices/S-45-map-labels/tasks.md) | P-4 | done 2026-12-23 |
| 46 | [CLI and planner follow-ups](docs/pillars/P-1-web-app/slices/S-46-cli-planner/tasks.md) | P-1 | done 2026-12-23 |
| 47 | [zone row](docs/pillars/P-3-rof2-eqemu/slices/S-47-zone-row/tasks.md) | P-3 | done 2026-12-23 |
| 48 | [names and labels](docs/pillars/P-1-web-app/slices/S-48-names/tasks.md) | P-1 | done 2026-12-23 |
| 49 | [decor check cost](docs/pillars/P-9-engineering/slices/S-49-decor-cost/tasks.md) | P-9 | done 2026-11-30 |
| 50 | [edit follow-ups](docs/pillars/P-6-iterative-feedback/slices/S-50-edit-followups/tasks.md) | P-6 | done 2026-12-23 |
| 51 | [water in the preview](docs/pillars/P-5-look-and-feel/slices/S-51-preview-water/tasks.md) | P-5 | done 2026-12-16 |
| 52 | [terrain read and doc tidy](docs/pillars/P-9-engineering/slices/S-52-tidy/tasks.md) | P-9 | done 2026-11-30 |
| 53 | [wilderness sites](docs/pillars/P-7-engaging/slices/S-53-sites/tasks.md) | P-7 | done 2026-12-22 |
| 54 | [District purposes](docs/pillars/P-7-engaging/slices/S-54-district-purpose/tasks.md) | P-7 | waiting on the user's look |
| 55 | [door models](docs/pillars/P-3-rof2-eqemu/slices/S-55-door-models/tasks.md) | P-3 | done 2026-12-23 |
| 56 | [generate speed](docs/pillars/P-9-engineering/slices/S-56-generate-speed/tasks.md) | P-9 | done 2026-11-30 |
| 57 | [room tools](docs/pillars/P-5-look-and-feel/slices/S-57-room-tools/tasks.md) | P-5 | done 2026-12-23 |
| 58 | [prompt words](docs/pillars/P-1-web-app/slices/S-58-prompt-words/tasks.md) | P-1 | retired: the prompt layer goes in the re-architecture's phase 4 |
| 59 | [room view follow-ups](docs/pillars/P-5-look-and-feel/slices/S-59-room-view/tasks.md) | P-5 | done 2026-12-23 |
| 60 | [site weights](docs/pillars/P-7-engaging/slices/S-60-site-weights/tasks.md) | P-7 | done 2026-12-23 |
| 61 | [more edit ops](docs/pillars/P-6-iterative-feedback/slices/S-61-edit-ops/tasks.md) | P-6 | done 2026-12-23 |
| 62 | [District looks](docs/pillars/P-7-engaging/slices/S-62-district-looks/tasks.md) | P-7 | done 2026-12-23 |
| 63 | [page fixes](docs/pillars/P-1-web-app/slices/S-63-page-fixes/tasks.md) | P-1 | done 2026-12-23 |
| 64 | [test hygiene](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/tasks.md) | P-9 | done 2026-12-01 |
| 65 | [reroll speed](docs/pillars/P-5-look-and-feel/slices/S-65-reroll-speed/tasks.md) | P-5 | done 2026-12-01 |
| 66 | [outdoor dungeon fixes](docs/pillars/P-7-engaging/slices/S-66-outdoor-fixes/tasks.md) | P-7 | done 2026-12-09 |
| 67 | [map names](docs/pillars/P-4-true-layout/slices/S-67-map-names/tasks.md) | P-4 | done 2026-12-09 |
| 68 | [speed and flakes](docs/pillars/P-9-engineering/slices/S-68-speed-flakes/tasks.md) | P-9 | done 2026-12-01 |
| 69 | [first reroll](docs/pillars/P-5-look-and-feel/slices/S-69-first-reroll/tasks.md) | P-5 | done 2026-12-01 |
| 70 | [page follow-ups](docs/pillars/P-1-web-app/slices/S-70-page-followups/tasks.md) | P-1 | done 2026-12-09 |
| 71 | [stair records](docs/pillars/P-2-traversable/slices/S-71-stair-records/tasks.md) | P-2 | done 2026-12-01 |
| 72 | [outdoor sizes](docs/pillars/P-7-engaging/slices/S-72-outdoor-sizes/tasks.md) | P-7 | done 2026-12-09 |
| 73 | [rebuild and edits](docs/pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/tasks.md) | P-6 | done 2026-12-09 |
| 74 | [grade cap](docs/pillars/P-2-traversable/slices/S-74-grade-cap/tasks.md) | P-2 | done 2026-12-01 |
| 75 | [rule gaps](docs/pillars/P-7-engaging/slices/S-75-rule-gaps/tasks.md) | P-7 | done 2026-12-01 |
| 76 | [decor readers](docs/pillars/P-5-look-and-feel/slices/S-76-decor-readers/tasks.md) | P-5 | done 2026-12-01 |
| 77 | [page readout](docs/pillars/P-1-web-app/slices/S-77-page-readout/tasks.md) | P-1 | done 2026-12-09 |
| 78 | [district map](docs/pillars/P-4-true-layout/slices/S-78-district-map/tasks.md) | P-4 | done 2026-12-09 |
| 79 | [floor fingers](docs/pillars/P-2-traversable/slices/S-79-floor-fingers/tasks.md) | P-2 | done 2026-12-23 |
| 80 | [edit tint](docs/pillars/P-6-iterative-feedback/slices/S-80-edit-tint/tasks.md) | P-6 | done 2026-12-23 |
| 81 | [split sweeps](docs/pillars/P-9-engineering/slices/S-81-split-sweeps/tasks.md) | P-9 | done 2026-12-01 |
| 82 | [page and words](docs/pillars/P-1-web-app/slices/S-82-page-words/tasks.md) | P-1 | done 2026-12-09 |
| 83 | [headroom and seams](docs/pillars/P-2-traversable/slices/S-83-headroom-seams/tasks.md) | P-2 | done 2026-12-01 |
| 84 | [zone row and doors](docs/pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/tasks.md) | P-3 | done 2026-12-23 |
| 85 | [room edits](docs/pillars/P-6-iterative-feedback/slices/S-85-room-edits/tasks.md) | P-6 | done 2026-12-09 |
| 86 | [outdoor follow-ups](docs/pillars/P-7-engaging/slices/S-86-outdoor-followups/tasks.md) | P-7 | done 2026-12-09 |
| 87 | [spec readers and warm](docs/pillars/P-5-look-and-feel/slices/S-87-spec-readers-warm/tasks.md) | P-5 | done 2026-12-01 |
| 88 | [speed and tidy](docs/pillars/P-9-engineering/slices/S-88-speed-tidy/tasks.md) | P-9 | done 2026-12-01 |
| 89 | [planner follow-ups](docs/pillars/P-1-web-app/slices/S-89-planner-followups/tasks.md) | P-1 | done 2026-12-23 |
| 90 | [stair maps](docs/pillars/P-2-traversable/slices/S-90-stair-maps/tasks.md) | P-2 | done 2026-12-09 |
| 91 | [gate residuals](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/tasks.md) | P-2 | done 2026-12-01 |
| 92 | [room view speed](docs/pillars/P-5-look-and-feel/slices/S-92-room-view-speed/tasks.md) | P-5 | done 2026-12-01 |
| 93 | [outdoor edits](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/tasks.md) | P-6 | done 2026-12-23 |
| 94 | [approach and tunnel](docs/pillars/P-7-engaging/slices/S-94-approach-tunnel/tasks.md) | P-7 | done 2026-12-01 |
| 95 | [steady tests](docs/pillars/P-9-engineering/slices/S-95-steady-tests/tasks.md) | P-9 | done 2026-12-01 |
| 96 | [cheaper trees](docs/pillars/P-9-engineering/slices/S-96-cheaper-trees/tasks.md) | P-9 | done 2026-12-02 |
| 97 | [gate readings](docs/pillars/P-2-traversable/slices/S-97-gate-readings/tasks.md) | P-2 | done 2026-12-01 |
| 98 | [page tidy](docs/pillars/P-1-web-app/slices/S-98-page-tidy/tasks.md) | P-1 | done 2026-12-23 |
| 99 | [hill edits](docs/pillars/P-6-iterative-feedback/slices/S-99-hill-edits/tasks.md) | P-6 | done 2026-12-09 |
| 100 | [shown warm](docs/pillars/P-5-look-and-feel/slices/S-100-shown-warm/tasks.md) | P-5 | done 2026-12-08 |
| 101 | [tunnel bar](docs/pillars/P-7-engaging/slices/S-101-tunnel-bar/tasks.md) | P-7 | done 2026-12-01 |
| 102 | [stair labels](docs/pillars/P-2-traversable/slices/S-102-stair-labels/tasks.md) | P-2 | done 2026-12-23 |
| 103 | [cut faces](docs/pillars/P-2-traversable/slices/S-103-cut-faces/tasks.md) | P-2 | done 2026-12-02 |
| 104 | [hill words](docs/pillars/P-1-web-app/slices/S-104-hill-words/tasks.md) | P-1 | done 2026-12-02 |
| 105 | [door fit](docs/pillars/P-3-rof2-eqemu/slices/S-105-door-fit/tasks.md) | P-3 | done 2026-12-23 |
| 106 | [decor data](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/tasks.md) | P-5 | done 2026-12-08 |
| 107 | [deep scarps](docs/pillars/P-7-engaging/slices/S-107-deep-scarps/tasks.md) | P-7 | done 2026-12-02 |
| 108 | [record bearing](docs/pillars/P-2-traversable/slices/S-108-record-bearing/tasks.md) | P-2 | done 2026-12-02 |
| 109 | [props kept](docs/pillars/P-5-look-and-feel/slices/S-109-props-kept/tasks.md) | P-5 | done 2026-12-08 |
| 110 | [decor scale](docs/pillars/P-5-look-and-feel/slices/S-110-decor-scale/tasks.md) | P-5 | done 2026-12-08 |
| 111 | [altars and refusal](docs/pillars/P-7-engaging/slices/S-111-altars-refusal/tasks.md) | P-7 | done 2026-12-02 |
| 112 | [reroll and walls](docs/pillars/P-5-look-and-feel/slices/S-112-reroll-walls/tasks.md) | P-5 | done 2026-12-08 |
| 113 | [draw speed](docs/pillars/P-9-engineering/slices/S-113-draw-speed/tasks.md) | P-9 | done 2026-12-02 |
| 114 | [raced drops](docs/pillars/P-7-engaging/slices/S-114-raced-drops/tasks.md) | P-7 | done 2026-12-08 |
| 115 | [landscape words](docs/pillars/P-1-web-app/slices/S-115-landscape-words/tasks.md) | P-1 | done 2026-12-02 |
| 116 | [elevation bias](docs/pillars/P-2-traversable/slices/S-116-elevation-bias/tasks.md) | P-2 | done 2026-12-02 |
| 117 | [stair shapes](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/tasks.md) | P-2 | done 2026-12-23 |
| 118 | [stair towers](docs/pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md) | P-2 | done 2026-12-02 |
| 119 | [stock bands](docs/pillars/P-5-look-and-feel/slices/S-119-stock-bands/tasks.md) | P-5 | done 2026-12-02 |
| 120 | [breach marks](docs/pillars/P-7-engaging/slices/S-120-breach-marks/tasks.md) | P-7 | done 2026-12-02 |
| 121 | [cut moves](docs/pillars/P-5-look-and-feel/slices/S-121-cut-moves/tasks.md) | P-5 | done 2026-12-02 |
| 122 | [build speed](docs/pillars/P-9-engineering/slices/S-122-build-speed/tasks.md) | P-9 | done 2026-12-02 |
| 123 | [prompt words](docs/pillars/P-1-web-app/slices/S-123-prompt-words/tasks.md) | P-1 | done 2026-12-02 |
| 124 | [stacked sinks](docs/pillars/P-2-traversable/slices/S-124-stacked-sinks/tasks.md) | P-2 | done 2026-12-02 |
| 125 | [water feeds](docs/pillars/P-2-traversable/slices/S-125-water-feeds/tasks.md) | P-2 | done 2026-12-23 |
| 126 | [stair follow-ups](docs/pillars/P-2-traversable/slices/S-126-stair-followups/tasks.md) | P-2 | done 2026-12-23 |
| 127 | [gate speed](docs/pillars/P-9-engineering/slices/S-127-gate-speed/tasks.md) | P-9 | done 2026-12-02 |
| 128 | [level partners](docs/pillars/P-2-traversable/slices/S-128-level-partners/tasks.md) | P-2 | done 2026-12-02 |
| 129 | [city words](docs/pillars/P-1-web-app/slices/S-129-city-words/tasks.md) | P-1 | done 2026-12-02 |
| 130 | [gate failures](docs/pillars/P-2-traversable/slices/S-130-gate-failures/tasks.md) | P-2 | done 2026-12-02 |
| 131 | [stair share](docs/pillars/P-2-traversable/slices/S-131-stair-share/tasks.md) | P-2 | done 2026-12-02 |
| 132 | [adjacency speed](docs/pillars/P-9-engineering/slices/S-132-adjacency-speed/tasks.md) | P-9 | done 2026-12-02 |
| 133 | [race-less seats](docs/pillars/P-7-engaging/slices/S-133-raceless-seats/tasks.md) | P-7 | done 2026-12-03 |
| 134 | [level groups](docs/pillars/P-2-traversable/slices/S-134-level-groups/tasks.md) | P-2 | done 2026-12-02 |
| 135 | [shared builds](docs/pillars/P-9-engineering/slices/S-135-shared-builds/tasks.md) | P-9 | done 2026-12-03 |
| 136 | [column count](docs/pillars/P-2-traversable/slices/S-136-column-count/tasks.md) | P-2 | done 2026-12-03 |
| 137 | [hand-count down](docs/pillars/P-2-traversable/slices/S-137-handcount-down/tasks.md) | P-2 | done 2026-12-03 |
| 138 | [outline speed](docs/pillars/P-9-engineering/slices/S-138-outline-speed/tasks.md) | P-9 | done 2026-12-03 |
| 139 | [water sources](docs/pillars/P-2-traversable/slices/S-139-water-sources/tasks.md) | P-2 | done 2026-12-23 |
| 140 | [stair walls](docs/pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) | P-2 | done 2026-12-08 |
| 141 | [site band split](docs/pillars/P-9-engineering/slices/S-141-site-band-split/tasks.md) | P-9 | done 2026-12-03 |
| 142 | [seat heights](docs/pillars/P-7-engaging/slices/S-142-seat-heights/tasks.md) | P-7 | done 2026-12-03 |
| 143 | [stairwell band](docs/pillars/P-2-traversable/slices/S-143-stairwell-band/tasks.md) | P-2 | done 2026-12-03 |
| 144 | [shaft test split](docs/pillars/P-9-engineering/slices/S-144-shaft-test-split/tasks.md) | P-9 | done 2026-12-03 |
| 145 | [odd room decor](docs/pillars/P-5-look-and-feel/slices/S-145-odd-room-decor/tasks.md) | P-5 | done 2026-12-03 |
| 146 | [breach bound](docs/pillars/P-7-engaging/slices/S-146-breach-bound/tasks.md) | P-7 | done 2026-12-03 |
| 147 | [timing flake](docs/pillars/P-9-engineering/slices/S-147-timing-flake/tasks.md) | P-9 | done 2026-12-03 |
| 148 | [POI way in](docs/pillars/P-5-look-and-feel/slices/S-148-poi-way-in/tasks.md) | P-5 | done 2026-12-03 |
| 149 | [breach leftovers](docs/pillars/P-7-engaging/slices/S-149-breach-leftovers/tasks.md) | P-7 | done 2026-12-03 |
| 150 | [breach walls](docs/pillars/P-7-engaging/slices/S-150-breach-walls/tasks.md) | P-7 | done 2026-12-03 |
| 151 | [entrance door](docs/pillars/P-5-look-and-feel/slices/S-151-entrance-door/tasks.md) | P-5 | done 2026-12-03 |
| 152 | [labels apart](docs/pillars/P-4-true-layout/slices/S-152-labels-apart/tasks.md) | P-4 | done 2026-12-03 |
| 153 | [continuity speed](docs/pillars/P-9-engineering/slices/S-153-continuity-speed/tasks.md) | P-9 | done 2026-12-03 |
| 154 | [judge cost](docs/pillars/P-9-engineering/slices/S-154-judge-cost/tasks.md) | P-9 | done 2026-12-03 |
| 155 | [room labels](docs/pillars/P-4-true-layout/slices/S-155-room-labels/tasks.md) | P-4 | done 2026-12-03 |
| 156 | [far end](docs/pillars/P-5-look-and-feel/slices/S-156-far-end/tasks.md) | P-5 | done 2026-12-03 |
| 157 | [walk surface speed](docs/pillars/P-9-engineering/slices/S-157-walk-surface-speed/tasks.md) | P-9 | done 2026-12-03 |
| 158 | [spiral speed](docs/pillars/P-9-engineering/slices/S-158-spiral-speed/tasks.md) | P-9 | done 2026-12-03 |
| 159 | [conflicts speed](docs/pillars/P-9-engineering/slices/S-159-conflicts-speed/tasks.md) | P-9 | done 2026-12-03 |
| 160 | [depth numbers](docs/pillars/P-4-true-layout/slices/S-160-depth-numbers/tasks.md) | P-4 | done 2026-12-03 |
| 161 | [District sync](docs/pillars/P-6-iterative-feedback/slices/S-161-district-sync/tasks.md) | P-6 | done 2026-12-03 |
| 162 | [seat speed](docs/pillars/P-9-engineering/slices/S-162-seat-speed/tasks.md) | P-9 | done 2026-12-03 |
| 163 | [outline speed 2](docs/pillars/P-9-engineering/slices/S-163-outline-speed-2/tasks.md) | P-9 | done 2026-12-03 |
| 164 | [stacked Districts](docs/pillars/P-4-true-layout/slices/S-164-stacked-districts/tasks.md) | P-4 | done 2026-12-03 |
| 165 | [add room reach](docs/pillars/P-6-iterative-feedback/slices/S-165-add-room-reach/tasks.md) | P-6 | done 2026-12-03 |
| 166 | [real cuts](docs/pillars/P-5-look-and-feel/slices/S-166-real-cuts/tasks.md) | P-5 | done 2026-12-03 |
| 167 | [lone cuts](docs/pillars/P-5-look-and-feel/slices/S-167-lone-cuts/tasks.md) | P-5 | done 2026-12-03 |
| 168 | [room layout speed](docs/pillars/P-9-engineering/slices/S-168-room-layout-speed/tasks.md) | P-9 | done 2026-12-03 |
| 169 | [Threshold door](docs/pillars/P-7-engaging/slices/S-169-threshold-door/tasks.md) | P-7 | done 2026-12-03 |
| 170 | [failed trace](docs/pillars/P-4-true-layout/slices/S-170-failed-trace/tasks.md) | P-4 | done 2026-12-03 |
| 171 | [door width](docs/pillars/P-3-rof2-eqemu/slices/S-171-door-width/tasks.md) | P-3 | done 2026-12-03 |
| 172 | [separate speed](docs/pillars/P-9-engineering/slices/S-172-separate-speed/tasks.md) | P-9 | done 2026-12-03 |
| 173 | [theme doors](docs/pillars/P-3-rof2-eqemu/slices/S-173-theme-doors/tasks.md) | P-3 | done 2026-12-03 |
| 174 | [District hulls](docs/pillars/P-4-true-layout/slices/S-174-district-hulls/tasks.md) | P-4 | done 2026-12-03 |
| 175 | [outdoor room edits](docs/pillars/P-6-iterative-feedback/slices/S-175-outdoor-room-edits/tasks.md) | P-6 | done 2026-12-03 |
| 176 | [tree cost](docs/pillars/P-9-engineering/slices/S-176-tree-cost/tasks.md) | P-9 | done 2026-12-03 |
| 177 | [open wells](docs/pillars/P-2-traversable/slices/S-177-open-wells/tasks.md) | P-2 | done 2026-12-03 |
| 178 | [built wells](docs/pillars/P-2-traversable/slices/S-178-built-wells/tasks.md) | P-2 | done 2026-12-04 |
| 179 | [seat speed 2](docs/pillars/P-9-engineering/slices/S-179-seat-speed-2/tasks.md) | P-9 | done 2026-12-04 |
| 180 | [hill loops](docs/pillars/P-6-iterative-feedback/slices/S-180-hill-loops/tasks.md) | P-6 | done 2026-12-04 |
| 181 | [resize note](docs/pillars/P-6-iterative-feedback/slices/S-181-resize-note/tasks.md) | P-6 | done 2026-12-04 |
| 182 | [flat steps](docs/pillars/P-2-traversable/slices/S-182-flat-steps/tasks.md) | P-2 | done 2026-12-04 |
| 183 | [shaft sweep](docs/pillars/P-9-engineering/slices/S-183-shaft-sweep/tasks.md) | P-9 | done 2026-12-04 |
| 184 | [loop replay](docs/pillars/P-6-iterative-feedback/slices/S-184-loop-replay/tasks.md) | P-6 | done 2026-12-04 |
| 185 | [text zones](docs/pillars/P-2-traversable/slices/S-185-text-zones/tasks.md) | P-2 | done 2026-12-04 |
| 186 | [outline speed 3](docs/pillars/P-9-engineering/slices/S-186-outline-speed-3/tasks.md) | P-9 | done 2026-12-04 |
| 187 | [breach leftovers 4](docs/pillars/P-7-engaging/slices/S-187-breach-leftovers-4/tasks.md) | P-7 | done 2026-12-04 |
| 188 | [tree cost 2](docs/pillars/P-9-engineering/slices/S-188-tree-cost-2/tasks.md) | P-9 | done 2026-12-04 |
| 189 | [narrow clash](docs/pillars/P-6-iterative-feedback/slices/S-189-narrow-clash/tasks.md) | P-6 | done 2026-12-04 |
| 190 | [wide seat cost](docs/pillars/P-7-engaging/slices/S-190-wide-seat-cost/tasks.md) | P-7 | done 2026-12-04 |
| 191 | [door slide](docs/pillars/P-6-iterative-feedback/slices/S-191-door-slide/tasks.md) | P-6 | done 2026-12-04 |
| 192 | [moved loop note](docs/pillars/P-6-iterative-feedback/slices/S-192-moved-loop-note/tasks.md) | P-6 | done 2026-12-04 |
| 193 | [safe wells](docs/pillars/P-2-traversable/slices/S-193-safe-wells/tasks.md) | P-2 | done 2026-12-04 |
| 194 | [roofed stairs](docs/pillars/P-2-traversable/slices/S-194-roofed-stairs/tasks.md) | P-2 | done 2026-12-04 |
| 195 | [shaft config](docs/pillars/P-9-engineering/slices/S-195-shaft-config/tasks.md) | P-9 | done 2026-12-04 |
| 196 | [reroute cost](docs/pillars/P-7-engaging/slices/S-196-reroute-cost/tasks.md) | P-7 | done 2026-12-04 |
| 197 | [both doors](docs/pillars/P-6-iterative-feedback/slices/S-197-both-doors/tasks.md) | P-6 | done 2026-12-04 |
| 198 | [replay words](docs/pillars/P-6-iterative-feedback/slices/S-198-replay-words/tasks.md) | P-6 | done 2026-12-04 |
| 199 | [outdoor layouts](docs/pillars/P-9-engineering/slices/S-199-outdoor-layouts/tasks.md) | P-9 | done 2026-12-04 |
| 200 | [survey roofs](docs/pillars/P-2-traversable/slices/S-200-survey-roofs/tasks.md) | P-2 | done 2026-12-04 |
| 201 | [reachable stairs](docs/pillars/P-2-traversable/slices/S-201-reachable-stairs/tasks.md) | P-2 | done 2026-12-04 |
| 202 | [survey reach](docs/pillars/P-2-traversable/slices/S-202-survey-reach/tasks.md) | P-2 | done 2026-12-04 |
| 203 | [breach stair bound](docs/pillars/P-7-engaging/slices/S-203-breach-stair-bound/tasks.md) | P-7 | done 2026-12-04 |
| 204 | [outline speed 4](docs/pillars/P-9-engineering/slices/S-204-outline-speed-4/tasks.md) | P-9 | done 2026-12-04 |
| 205 | [tree cost 3](docs/pillars/P-9-engineering/slices/S-205-tree-cost-3/tasks.md) | P-9 | done 2026-12-04 |
| 206 | [EQTZ water](docs/pillars/P-2-traversable/slices/S-206-eqtz-water/tasks.md) | P-2 | done 2026-12-04 |
| 207 | [U hall doors](docs/pillars/P-6-iterative-feedback/slices/S-207-u-hall-doors/tasks.md) | P-6 | done 2026-12-04 |
| 208 | [judge hall cap](docs/pillars/P-7-engaging/slices/S-208-judge-hall-cap/tasks.md) | P-7 | done 2026-12-04 |
| 209 | [far doors](docs/pillars/P-6-iterative-feedback/slices/S-209-far-doors/tasks.md) | P-6 | done 2026-12-04 |
| 210 | [water by type](docs/pillars/P-2-traversable/slices/S-210-water-by-type/tasks.md) | P-2 | done 2026-12-04 |
| 211 | [tree tests](docs/pillars/P-9-engineering/slices/S-211-tree-tests/tasks.md) | P-9 | done 2026-12-04 |
| 212 | [room faces](docs/pillars/P-9-engineering/slices/S-212-room-faces/tasks.md) | P-9 | done 2026-12-04 |
| 213 | [narrow speed](docs/pillars/P-6-iterative-feedback/slices/S-213-narrow-speed/tasks.md) | P-6 | done 2026-12-04 |
| 214 | [unstacked cap](docs/pillars/P-7-engaging/slices/S-214-unstacked-cap/tasks.md) | P-7 | done 2026-12-04 |
| 215 | [batched contains](docs/pillars/P-9-engineering/slices/S-215-batched-contains/tasks.md) | P-9 | done 2026-12-04 |
| 216 | [big race wells](docs/pillars/P-2-traversable/slices/S-216-big-race-wells/tasks.md) | P-2 | done 2026-12-04 |
| 217 | [near districts](docs/pillars/P-7-engaging/slices/S-217-near-districts/tasks.md) | P-7 | done 2026-12-08 |
| 218 | [pit ramps](docs/pillars/P-2-traversable/slices/S-218-pit-ramps/tasks.md) | P-2 | done 2026-12-05 |
| 219 | [library textures](docs/pillars/P-5-look-and-feel/slices/S-219-library-textures/tasks.md) | P-5 | done 2026-12-05 |
| 220 | [last narrows](docs/pillars/P-6-iterative-feedback/slices/S-220-last-narrows/tasks.md) | P-6 | done 2026-12-04 |
| 221 | [feature check](docs/pillars/P-9-engineering/slices/S-221-feature-check/tasks.md) | P-9 | done 2026-12-04 |
| 222 | [dense trees](docs/pillars/P-9-engineering/slices/S-222-dense-trees/tasks.md) | P-9 | done 2026-12-04 |
| 223 | [texture control](docs/pillars/P-1-web-app/slices/S-223-texture-control/tasks.md) | P-1 | done 2026-12-08 |
| 224 | [sharp pixels](docs/pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/tasks.md) | P-5 | done 2026-12-23 |
| 225 | [part open wells](docs/pillars/P-2-traversable/slices/S-225-part-open-wells/tasks.md) | P-2 | done 2026-12-23 |
| 226 | [shared levels](docs/pillars/P-7-engaging/slices/S-226-shared-levels/tasks.md) | P-7 | done 2026-12-04 |
| 227 | [near seats](docs/pillars/P-7-engaging/slices/S-227-near-seats/tasks.md) | P-7 | done 2026-12-04 |
| 228 | [corr 5 seam](docs/pillars/P-2-traversable/slices/S-228-corr5-seam/tasks.md) | P-2 | done 2026-12-04 |
| 229 | [texture reach](docs/pillars/P-1-web-app/slices/S-229-texture-reach/tasks.md) | P-1 | done 2026-12-04 |
| 230 | [grid contains](docs/pillars/P-9-engineering/slices/S-230-grid-contains/tasks.md) | P-9 | done 2026-12-04 |
| 231 | [pit gap](docs/pillars/P-2-traversable/slices/S-231-pit-gap/tasks.md) | P-2 | done 2026-12-04 |
| 232 | [seat under levels](docs/pillars/P-7-engaging/slices/S-232-seat-under-levels/tasks.md) | P-7 | done 2026-12-05 |
| 233 | [railed stock](docs/pillars/P-2-traversable/slices/S-233-railed-stock/tasks.md) | P-2 | done 2026-12-05 |
| 234 | [grid clear](docs/pillars/P-9-engineering/slices/S-234-grid-clear/tasks.md) | P-9 | done 2026-12-05 |
| 235 | [tree coverage](docs/pillars/P-9-engineering/slices/S-235-tree-coverage/tasks.md) | P-9 | done 2026-12-05 |
| 236 | [seat cap](docs/pillars/P-7-engaging/slices/S-236-seat-cap/tasks.md) | P-7 | done 2026-12-05 |
| 237 | [convex spans](docs/pillars/P-9-engineering/slices/S-237-convex-spans/tasks.md) | P-9 | done 2026-12-05 |
| 238 | [texture record](docs/pillars/P-1-web-app/slices/S-238-texture-record/tasks.md) | P-1 | done 2026-12-05 |
| 239 | [uneven pits](docs/pillars/P-2-traversable/slices/S-239-uneven-pits/tasks.md) | P-2 | done 2026-12-05 |
| 240 | [ladders](docs/pillars/P-2-traversable/slices/S-240-ladders/tasks.md) | P-2 | done 2026-12-05 |
| 241 | [library default](docs/pillars/P-5-look-and-feel/slices/S-241-library-default/tasks.md) | P-5 | done 2026-12-05 |
| 242 | [ladder model](docs/pillars/P-2-traversable/slices/S-242-ladder-model/tasks.md) | P-2 | done 2026-12-23 |
| 243 | [texture labels](docs/pillars/P-1-web-app/slices/S-243-texture-labels/tasks.md) | P-1 | done 2026-12-05 |
| 244 | [grid batch](docs/pillars/P-9-engineering/slices/S-244-grid-batch/tasks.md) | P-9 | done 2026-12-05 |
| 245 | [giant third link](docs/pillars/P-7-engaging/slices/S-245-giant-third-link/tasks.md) | P-7 | done 2026-12-05 |
| 246 | [lava pools](docs/pillars/P-5-look-and-feel/slices/S-246-lava-pools/tasks.md) | P-5 | done 2026-12-08 |
| 247 | [texture transitions](docs/pillars/P-5-look-and-feel/slices/S-247-texture-transitions/tasks.md) | P-5 | done 2026-12-05 |
| 248 | [jittered ground](docs/pillars/P-5-look-and-feel/slices/S-248-jittered-ground/tasks.md) | P-5 | done 2026-12-08 |
| 249 | [door-line seams](docs/pillars/P-5-look-and-feel/slices/S-249-door-line-seams/tasks.md) | P-5 | done 2026-12-05 |
| 250 | [resize regions](docs/pillars/P-6-iterative-feedback/slices/S-250-resize-regions/tasks.md) | P-6 | done 2026-12-05 |
| 251 | [glowing lava](docs/pillars/P-5-look-and-feel/slices/S-251-glowing-lava/tasks.md) | P-5 | done 2026-12-05 |
| 252 | [floor joins](docs/pillars/P-5-look-and-feel/slices/S-252-floor-joins/tasks.md) | P-5 | done 2026-12-05 |
| 253 | [lava light](docs/pillars/P-1-web-app/slices/S-253-lava-light/tasks.md) | P-1 | done 2026-12-05 |
| 254 | [region edges](docs/pillars/P-5-look-and-feel/slices/S-254-region-edges/tasks.md) | P-5 | done 2026-12-05 |
| 255 | [narrow clamp](docs/pillars/P-6-iterative-feedback/slices/S-255-narrow-clamp/tasks.md) | P-6 | done 2026-12-05 |
| 256 | [door joins](docs/pillars/P-5-look-and-feel/slices/S-256-door-joins/tasks.md) | P-5 | done 2026-12-05 |
| 257 | [grass pictures](docs/pillars/P-5-look-and-feel/slices/S-257-grass-pictures/tasks.md) | P-5 | done 2026-12-05 |
| 258 | [local redraw](docs/pillars/P-5-look-and-feel/slices/S-258-local-redraw/tasks.md) | P-5 | done 2026-12-05 |
| 259 | [kobold paths](docs/pillars/P-2-traversable/slices/S-259-kobold-paths/tasks.md) | P-2 | done 2026-12-05 |
| 260 | [ramp runs](docs/pillars/P-2-traversable/slices/S-260-ramp-runs/tasks.md) | P-2 | done 2026-12-05 |
| 261 | [sites by place](docs/pillars/P-5-look-and-feel/slices/S-261-sites-by-place/tasks.md) | P-5 | done 2026-12-05 |
| 262 | [scarp edges](docs/pillars/P-5-look-and-feel/slices/S-262-scarp-edges/tasks.md) | P-5 | done 2026-12-05 |
| 263 | [door cuts](docs/pillars/P-5-look-and-feel/slices/S-263-door-cuts/tasks.md) | P-5 | done 2026-12-05 |
| 264 | [door rows](docs/pillars/P-3-rof2-eqemu/slices/S-264-door-rows/tasks.md) | P-3 | done 2026-12-05 |
| 265 | [inside bends](docs/pillars/P-2-traversable/slices/S-265-inside-bends/tasks.md) | P-2 | done 2026-12-05 |
| 266 | [scarp notches](docs/pillars/P-5-look-and-feel/slices/S-266-scarp-notches/tasks.md) | P-5 | done 2026-12-05 |
| 267 | [points by place](docs/pillars/P-5-look-and-feel/slices/S-267-points-by-place/tasks.md) | P-5 | done 2026-12-05 |
| 268 | [ground blend](docs/pillars/P-5-look-and-feel/slices/S-268-ground-blend/tasks.md) | P-5 | done 2026-12-23 |
| 269 | [scarp ends](docs/pillars/P-5-look-and-feel/slices/S-269-scarp-ends/tasks.md) | P-5 | done 2026-12-05 |
| 270 | [relax residual](docs/pillars/P-2-traversable/slices/S-270-relax-residual/tasks.md) | P-2 | done 2026-12-05 |
| 271 | [host blend](docs/pillars/P-5-look-and-feel/slices/S-271-host-blend/tasks.md) | P-5 | done 2026-12-05 |
| 272 | [blend edges](docs/pillars/P-5-look-and-feel/slices/S-272-blend-edges/tasks.md) | P-5 | done 2026-12-05 |
| 273 | [seat detours](docs/pillars/P-7-engaging/slices/S-273-seat-detours/tasks.md) | P-7 | done 2026-12-05 |
| 274 | [path blends](docs/pillars/P-5-look-and-feel/slices/S-274-path-blends/tasks.md) | P-5 | done 2026-12-05 |
| 275 | [notch copies](docs/pillars/P-5-look-and-feel/slices/S-275-notch-copies/tasks.md) | P-5 | done 2026-12-05 |
| 276 | [own threshold](docs/pillars/P-7-engaging/slices/S-276-own-threshold/tasks.md) | P-7 | done 2026-12-05 |
| 277 | [blend readout](docs/pillars/P-5-look-and-feel/slices/S-277-blend-readout/tasks.md) | P-5 | done 2026-12-05 |
| 278 | [material kinds](docs/pillars/P-5-look-and-feel/slices/S-278-material-kinds/tasks.md) | P-5 | done 2026-12-06 |
| 279 | [stair tier cap](docs/pillars/P-7-engaging/slices/S-279-stair-tier-cap/tasks.md) | P-7 | done 2026-12-06 |
| 280 | [wall seams](docs/pillars/P-5-look-and-feel/slices/S-280-wall-seams/tasks.md) | P-5 | done 2026-12-06 |
| 281 | [covered floors](docs/pillars/P-5-look-and-feel/slices/S-281-covered-floors/tasks.md) | P-5 | done 2026-12-23 |
| 282 | [cap as built](docs/pillars/P-7-engaging/slices/S-282-cap-as-built/tasks.md) | P-7 | done 2026-12-06 |
| 283 | [wild vertices](docs/pillars/P-5-look-and-feel/slices/S-283-wild-vertices/tasks.md) | P-5 | done 2026-12-06 |
| 284 | [cover causes](docs/pillars/P-5-look-and-feel/slices/S-284-cover-causes/tasks.md) | P-5 | done 2026-12-06 |
| 285 | [covered modes](docs/pillars/P-5-look-and-feel/slices/S-285-covered-modes/tasks.md) | P-5 | done 2026-12-06 |
| 286 | [mixed seams](docs/pillars/P-5-look-and-feel/slices/S-286-mixed-seams/tasks.md) | P-5 | done 2026-12-06 |
| 287 | [seed 2011 link](docs/pillars/P-7-engaging/slices/S-287-seed-2011-link/tasks.md) | P-7 | done 2026-12-06 |
| 288 | [band depth](docs/pillars/P-5-look-and-feel/slices/S-288-band-depth/tasks.md) | P-5 | done 2026-12-06 |
| 289 | [earth recipe](docs/pillars/P-5-look-and-feel/slices/S-289-earth-recipe/tasks.md) | P-5 | done 2026-12-06 |
| 290 | [district seams](docs/pillars/P-5-look-and-feel/slices/S-290-district-seams/tasks.md) | P-5 | done 2026-12-06 |
| 291 | [seam gate](docs/pillars/P-5-look-and-feel/slices/S-291-seam-gate/tasks.md) | P-5 | done 2026-12-06 |
| 292 | [room floor grid](docs/pillars/P-5-look-and-feel/slices/S-292-room-floor-grid/tasks.md) | P-5 | done 2026-12-06 |
| 293 | [rebuild keeps edits](docs/pillars/P-6-iterative-feedback/slices/S-293-rebuild-keeps-edits/tasks.md) | P-6 | done 2026-12-06 |
| 294 | [sweep floor seams](docs/pillars/P-5-look-and-feel/slices/S-294-sweep-floor-seams/tasks.md) | P-5 | done 2026-12-06 |
| 295 | [seat count judge](docs/pillars/P-7-engaging/slices/S-295-seat-count-judge/tasks.md) | P-7 | done 2026-12-06 |
| 296 | [corridor floor grid](docs/pillars/P-5-look-and-feel/slices/S-296-corridor-floor-grid/tasks.md) | P-5 | done 2026-12-06 |
| 297 | [outdoor seams](docs/pillars/P-5-look-and-feel/slices/S-297-outdoor-seams/tasks.md) | P-5 | done 2026-12-06 |
| 298 | [seam report cost](docs/pillars/P-5-look-and-feel/slices/S-298-seam-report-cost/tasks.md) | P-5 | done 2026-12-06 |
| 299 | [seat count low](docs/pillars/P-7-engaging/slices/S-299-seat-count-low/tasks.md) | P-7 | done 2026-12-06 |
| 300 | [fast seam check](docs/pillars/P-5-look-and-feel/slices/S-300-fast-seam-check/tasks.md) | P-5 | done 2026-12-06 |
| 301 | [door sill](docs/pillars/P-5-look-and-feel/slices/S-301-door-sill/tasks.md) | P-5 | done 2026-12-06 |
| 302 | [ladder wood](docs/pillars/P-2-traversable/slices/S-302-ladder-wood/tasks.md) | P-2 | done 2026-12-06 |
| 303 | [small region labels](docs/pillars/P-4-true-layout/slices/S-303-small-region-labels/tasks.md) | P-4 | done 2026-12-06 |
| 304 | [dug straight ramp](docs/pillars/P-2-traversable/slices/S-304-dug-straight-ramp/tasks.md) | P-2 | done 2026-12-06 |
| 305 | [zone row sky](docs/pillars/P-3-rof2-eqemu/slices/S-305-zone-row-sky/tasks.md) | P-3 | done 2026-12-06 |
| 306 | [edit stair pits](docs/pillars/P-2-traversable/slices/S-306-edit-stair-pits/tasks.md) | P-2 | done 2026-12-06 |
| 307 | [mine door](docs/pillars/P-3-rof2-eqemu/slices/S-307-mine-door/tasks.md) | P-3 | done 2026-12-06 |
| 308 | [build ladders](docs/pillars/P-2-traversable/slices/S-308-build-ladders/tasks.md) | P-2 | done 2026-12-08 |
| 309 | [district labels fit](docs/pillars/P-4-true-layout/slices/S-309-district-labels-fit/tasks.md) | P-4 | done 2026-12-07 |
| 310 | [edit dug climbs](docs/pillars/P-2-traversable/slices/S-310-edit-dug-climbs/tasks.md) | P-2 | done 2026-12-07 |
| 311 | [whole tile rooms](docs/pillars/P-5-look-and-feel/slices/S-311-whole-tile-rooms/tasks.md) | P-5 | done 2026-12-07 |
| 312 | [village words](docs/pillars/P-1-web-app/slices/S-312-village-words/tasks.md) | P-1 | done 2026-12-07 |
| 313 | [race homes data](docs/pillars/P-1-web-app/slices/S-313-race-homes-data/tasks.md) | P-1 | done 2026-12-07 |
| 314 | [breach entry](docs/pillars/P-5-look-and-feel/slices/S-314-breach-entry/tasks.md) | P-5 | done 2026-12-08 |
| 315 | [race texture scale](docs/pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/tasks.md) | P-5 | done 2026-12-07 |
| 316 | [covered halls](docs/pillars/P-5-look-and-feel/slices/S-316-covered-halls/tasks.md) | P-5 | done 2026-12-08 |
| 317 | [floor variety](docs/pillars/P-5-look-and-feel/slices/S-317-floor-variety/tasks.md) | P-5 | done 2026-12-08 |
| 318 | [water below doors](docs/pillars/P-2-traversable/slices/S-318-water-below-doors/tasks.md) | P-2 | done 2026-12-08 |
| 319 | [ruin debris fade](docs/pillars/P-5-look-and-feel/slices/S-319-ruin-debris-fade/tasks.md) | P-5 | done 2026-12-08 |
| 320 | [floor features](docs/pillars/P-7-engaging/slices/S-320-floor-features/tasks.md) | P-7 | done 2026-12-07 |
| 321 | [mountain blend](docs/pillars/P-5-look-and-feel/slices/S-321-mountain-blend/tasks.md) | P-5 | done 2026-12-08 |
| 322 | [real rails](docs/pillars/P-2-traversable/slices/S-322-real-rails/tasks.md) | P-2 | done 2026-12-08 |
| 323 | [spring curve](docs/pillars/P-2-traversable/slices/S-323-spring-curve/tasks.md) | P-2 | done 2026-12-23 |
| 324 | [zone line walls](docs/pillars/P-8-world/slices/S-324-zone-line-walls/tasks.md) | P-8 | done 2026-12-07 |
| 325 | [hidden walls](docs/pillars/P-7-engaging/slices/S-325-hidden-walls/tasks.md) | P-7 | done 2026-12-07 |
| 326 | [zone walls build](docs/pillars/P-8-world/slices/S-326-zone-walls-build/tasks.md) | P-8 | done 2026-12-23 |
| 327 | [race scale build](docs/pillars/P-5-look-and-feel/slices/S-327-race-scale-build/tasks.md) | P-5 | done 2026-12-08 |
| 328 | [floor features build](docs/pillars/P-7-engaging/slices/S-328-floor-features-build/tasks.md) | P-7 | done 2026-12-08 |
| 329 | [hidden walls build](docs/pillars/P-7-engaging/slices/S-329-hidden-walls-build/tasks.md) | P-7 | done 2026-12-08 |
| 330 | [gate residuals](docs/pillars/P-2-traversable/slices/S-330-gate-residuals/tasks.md) | P-2 | done 2026-12-08 |
| 331 | [giant bands](docs/pillars/P-5-look-and-feel/slices/S-331-giant-bands/tasks.md) | P-5 | done 2026-12-23 |
| 332 | [edit pools and locks](docs/pillars/P-7-engaging/slices/S-332-edit-pools-locks/tasks.md) | P-7 | done 2026-12-08 |
| 333 | [cut fit](docs/pillars/P-7-engaging/slices/S-333-cut-fit/tasks.md) | P-7 | done 2026-12-09 |
| 334 | [rock edge fade](docs/pillars/P-5-look-and-feel/slices/S-334-rock-edge-fade/tasks.md) | P-5 | done 2026-12-16 |
| 335 | [water column shape](docs/pillars/P-5-look-and-feel/slices/S-335-water-column-shape/tasks.md) | P-5 | done 2026-12-23 |
| 336 | [breach break](docs/pillars/P-5-look-and-feel/slices/S-336-breach-break/tasks.md) | P-5 | done 2026-12-08 |
| 337 | [floor seam](docs/pillars/P-5-look-and-feel/slices/S-337-floor-seam/tasks.md) | P-5 | done 2026-12-08 |
| 338 | [covered fades](docs/pillars/P-5-look-and-feel/slices/S-338-covered-fades/tasks.md) | P-5 | done 2026-12-23 |
| 339 | [cracks and basins](docs/pillars/P-7-engaging/slices/S-339-cracks-and-basins/tasks.md) | P-7 | done 2026-12-09 |
| 340 | [hidden wall ends](docs/pillars/P-7-engaging/slices/S-340-hidden-wall-ends/tasks.md) | P-7 | done 2026-12-09 |
| 341 | [climb and slick](docs/pillars/P-3-rof2-eqemu/slices/S-341-climb-and-slick/tasks.md) | P-3 | done 2026-12-08 |
| 342 | [look focus](docs/pillars/P-6-iterative-feedback/slices/S-342-look-focus/tasks.md) | P-6 | done 2026-12-09 |
| 343 | [dirt drifts](docs/pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/tasks.md) | P-5 | done 2026-12-23 |
| 344 | [column top](docs/pillars/P-5-look-and-feel/slices/S-344-column-top/tasks.md) | P-5 | done 2026-12-23 |
| 345 | [tree feet and banks](docs/pillars/P-5-look-and-feel/slices/S-345-tree-feet-banks/tasks.md) | P-5 | done 2026-12-23 |
| 346 | [entryways](docs/pillars/P-7-engaging/slices/S-346-entryways/tasks.md) | P-7 | done 2026-12-09 |
| 347 | [design review](docs/pillars/P-9-engineering/slices/S-347-design-review/tasks.md) | P-9 | done 2026-12-23 |
| 348 | [hanging props](docs/pillars/P-5-look-and-feel/slices/S-348-hanging-props/tasks.md) | P-5 | done 2026-12-08 |
| 349 | [prop facing](docs/pillars/P-5-look-and-feel/slices/S-349-prop-facing/tasks.md) | P-5 | done 2026-12-23 |
| 350 | [breach throat](docs/pillars/P-5-look-and-feel/slices/S-350-breach-throat/tasks.md) | P-5 | done 2026-12-23 |
| 351 | [grade cap](docs/pillars/P-2-traversable/slices/S-351-grade-cap/tasks.md) | P-2 | done 2026-12-08 |
| 352 | [test bars](docs/pillars/P-9-engineering/slices/S-352-test-bars/tasks.md) | P-9 | done 2026-12-08 |
| 353 | [label speed](docs/pillars/P-7-engaging/slices/S-353-label-speed/tasks.md) | P-7 | done 2026-12-08 |
| 354 | [pour join](docs/pillars/P-5-look-and-feel/slices/S-354-pour-join/tasks.md) | P-5 | done 2026-12-23 |
| 355 | [door shape](docs/pillars/P-5-look-and-feel/slices/S-355-door-shape/tasks.md) | P-5 | done 2026-12-23 |
| 356 | [dirt sources](docs/pillars/P-5-look-and-feel/slices/S-356-dirt-sources/tasks.md) | P-5 | done 2026-12-09 |
| 357 | [wall spindle](docs/pillars/P-5-look-and-feel/slices/S-357-wall-spindle/tasks.md) | P-5 | done 2026-12-23 |
| 358 | [dry dirt edge](docs/pillars/P-5-look-and-feel/slices/S-358-dry-dirt-edge/tasks.md) | P-5 | done 2026-12-09 |
| 359 | [sunk stalagmites](docs/pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/tasks.md) | P-5 | done 2026-12-23 |
| 360 | [breach dirt](docs/pillars/P-5-look-and-feel/slices/S-360-breach-dirt/tasks.md) | P-5 | done 2026-12-09 |
| 361 | [entryway edits](docs/pillars/P-7-engaging/slices/S-361-entryway-edits/tasks.md) | P-7 | done 2026-12-09 |
| 362 | [plan speed](docs/pillars/P-9-engineering/slices/S-362-plan-speed/tasks.md) | P-9 | done 2026-12-09 |
| 363 | [entry light](docs/pillars/P-7-engaging/slices/S-363-entry-light/tasks.md) | P-7 | done 2026-12-09 |
| 364 | [zone-in marker](docs/pillars/P-7-engaging/slices/S-364-zone-in-marker/tasks.md) | P-7 | done 2026-12-09 |
| 365 | [seat spots](docs/pillars/P-5-look-and-feel/slices/S-365-seat-spots/tasks.md) | P-5 | done 2026-12-23 |
| 366 | [hanging stalactites](docs/pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/tasks.md) | P-5 | done 2026-12-23 |
| 367 | [green dirt corner](docs/pillars/P-5-look-and-feel/slices/S-367-green-dirt-corner/tasks.md) | P-5 | done 2026-12-09 |
| 368 | [seep arc](docs/pillars/P-5-look-and-feel/slices/S-368-seep-arc/tasks.md) | P-5 | done 2026-12-09 |
| 369 | [entry turns](docs/pillars/P-7-engaging/slices/S-369-entry-turns/tasks.md) | P-7 | done 2026-12-23 |
| 370 | [view lights](docs/pillars/P-7-engaging/slices/S-370-view-lights/tasks.md) | P-7 | done 2026-12-09 |
| 371 | [basin symmetry](docs/pillars/P-7-engaging/slices/S-371-basin-symmetry/tasks.md) | P-7 | done 2026-12-23 |
| 372 | [rule features](docs/pillars/P-7-engaging/slices/S-372-rule-features/tasks.md) | P-7 | done 2026-12-16 |
| 373 | [edit flash](docs/pillars/P-6-iterative-feedback/slices/S-373-edit-flash/tasks.md) | P-6 | done 2026-12-16 |
| 374 | [natural mouth](docs/pillars/P-5-look-and-feel/slices/S-374-natural-mouth/tasks.md) | P-5 | done 2026-12-16 |
| 375 | [map key](docs/pillars/P-4-true-layout/slices/S-375-map-key/tasks.md) | P-4 | done 2026-12-23 |
| 376 | [seat count](docs/pillars/P-9-engineering/slices/S-376-seat-count/tasks.md) | P-9 | done 2026-12-09 |
| 377 | [light balance](docs/pillars/P-5-look-and-feel/slices/S-377-light-balance/tasks.md) | P-5 | done 2026-12-10 |
| 378 | [district fill](docs/pillars/P-4-true-layout/slices/S-378-district-fill/tasks.md) | P-4 | done 2026-12-23 |
| 379 | [route reuse](docs/pillars/P-9-engineering/slices/S-379-route-reuse/tasks.md) | P-9 | done 2026-12-09 |
| 380 | [typed room swap](docs/pillars/P-5-look-and-feel/slices/S-380-typed-room-swap/tasks.md) | P-5 | done 2026-12-10 |
| 381 | [typed room sets](docs/pillars/P-5-look-and-feel/slices/S-381-typed-room-sets/tasks.md) | P-5 | done 2026-12-23 |
| 382 | [low roof decor](docs/pillars/P-5-look-and-feel/slices/S-382-low-roof-decor/tasks.md) | P-5 | done 2026-12-10 |
| 383 | [grid notches](docs/pillars/P-5-look-and-feel/slices/S-383-grid-notches/tasks.md) | P-5 | done 2026-12-10 |
| 384 | [set tidy](docs/pillars/P-5-look-and-feel/slices/S-384-set-tidy/tasks.md) | P-5 | done 2026-12-23 |
| 385 | [blob notches](docs/pillars/P-5-look-and-feel/slices/S-385-blob-notches/tasks.md) | P-5 | done 2026-12-10 |
| 386 | [door lips](docs/pillars/P-5-look-and-feel/slices/S-386-door-lips/tasks.md) | P-5 | done 2026-12-23 |
| 387 | [hewn door cuts](docs/pillars/P-5-look-and-feel/slices/S-387-hewn-door-cuts/tasks.md) | P-5 | done 2026-12-23 |
| 388 | [door wander](docs/pillars/P-5-look-and-feel/slices/S-388-door-wander/tasks.md) | P-5 | done 2026-12-15 |
| 389 | [intruder links](docs/pillars/P-7-engaging/slices/S-389-intruder-links/tasks.md) | P-7 | done 2026-12-23 |
| 390 | [layout review](docs/pillars/P-7-engaging/slices/S-390-layout-review/tasks.md) | P-7 | done 2026-12-15 |
| 391 | [door places](docs/pillars/P-7-engaging/slices/S-391-door-places/tasks.md) | P-7 | done 2026-12-23 |
| 392 | [dug mouths](docs/pillars/P-5-look-and-feel/slices/S-392-dug-mouths/tasks.md) | P-5 | done 2026-12-15 |
| 393 | [hall lengths](docs/pillars/P-7-engaging/slices/S-393-hall-lengths/tasks.md) | P-7 | done 2026-12-15 |
| 394 | [race homes](docs/pillars/P-5-look-and-feel/slices/S-394-race-homes/tasks.md) | P-5 | done 2026-12-10 |
| 395 | [race baselines](docs/pillars/P-5-look-and-feel/slices/S-395-race-baselines/tasks.md) | P-5 | done 2026-12-10 |
| 396 | [shape contract](docs/pillars/P-5-look-and-feel/slices/S-396-shape-contract/tasks.md) | P-5 | done 2026-12-10 |
| 397 | [race height and finish](docs/pillars/P-5-look-and-feel/slices/S-397-race-height-finish/tasks.md) | P-5 | done 2026-12-23 |
| 398 | [shape templates](docs/pillars/P-5-look-and-feel/slices/S-398-shape-templates/tasks.md) | P-5 | done 2026-12-10 |
| 399 | [contract fixes](docs/pillars/P-5-look-and-feel/slices/S-399-contract-fixes/tasks.md) | P-5 | done 2026-12-23 |
| 400 | [template parts](docs/pillars/P-5-look-and-feel/slices/S-400-template-parts/tasks.md) | P-5 | done 2026-12-10 |
| 401 | [size mix and door places](docs/pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/tasks.md) | P-5 | done 2026-12-23 |
| 402 | [new shapes](docs/pillars/P-5-look-and-feel/slices/S-402-new-shapes/tasks.md) | P-5 | done 2026-12-23 |
| 403 | [frame gap](docs/pillars/P-2-traversable/slices/S-403-frame-gap/tasks.md) | P-2 | done 2026-12-10 |
| 404 | [hewn raised floor](docs/pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/tasks.md) | P-5 | done 2026-12-22 |
| 405 | [room corpus size](docs/pillars/P-9-engineering/slices/S-405-room-corpus-size/tasks.md) | P-9 | done 2026-12-10 |
| 406 | [door width and ceiling](docs/pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/tasks.md) | P-5 | done 2026-12-23 |
| 407 | [dais size](docs/pillars/P-5-look-and-feel/slices/S-407-dais-size/tasks.md) | P-5 | done 2026-12-23 |
| 408 | [great hall first](docs/pillars/P-5-look-and-feel/slices/S-408-great-hall-first/tasks.md) | P-5 | stopped: measured, no change (P-5-318) |
| 409 | [varied roofs](docs/pillars/P-5-look-and-feel/slices/S-409-varied-roofs/tasks.md) | P-5 | done 2026-12-23 |
| 410 | [low room daises](docs/pillars/P-5-look-and-feel/slices/S-410-low-room-daises/tasks.md) | P-5 | done 2026-12-16 |
| 411 | [great hall as a hub](docs/pillars/P-5-look-and-feel/slices/S-411-hub-hall/tasks.md) | P-5 | done 2026-12-23 |
| 412 | [tile rounding](docs/pillars/P-5-look-and-feel/slices/S-412-tile-rounding/tasks.md) | P-5 | done 2026-12-23 |
| 413 | [corridors round a hub hall](docs/pillars/P-5-look-and-feel/slices/S-413-hub-corridors/tasks.md) | P-5 | done 2026-12-23 |
| 414 | [clashing pairs moved together](docs/pillars/P-5-look-and-feel/slices/S-414-pair-moves/tasks.md) | P-5 | done 2026-12-16 |
| 415 | [every hub hall a hub](docs/pillars/P-5-look-and-feel/slices/S-415-hub-links/tasks.md) | P-5 | done 2026-12-11 |
| 416 | [unraced clashes moved, not dropped](docs/pillars/P-5-look-and-feel/slices/S-416-unraced-clashes/tasks.md) | P-5 | done 2026-12-11 |
| 417 | [rule editor](docs/pillars/P-1-web-app/slices/S-417-rule-editor/tasks.md) | P-1 | done 2026-12-23 |
| 418 | [no block roofs](docs/pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/tasks.md) | P-5 | done 2026-12-11 |
| 419 | [painted lava](docs/pillars/P-5-look-and-feel/slices/S-419-painted-lava/tasks.md) | P-5 | done 2026-12-25 |
| 420 | [server axes](docs/pillars/P-3-rof2-eqemu/slices/S-420-server-axes/tasks.md) | P-3 | done 2026-12-12 |
| 421 | [painted liquids](docs/pillars/P-5-look-and-feel/slices/S-421-painted-liquids/requirements.md) | P-5 | done 2026-12-25 |
| 422 | [conflict drops](docs/pillars/P-5-look-and-feel/slices/S-422-conflict-drops/tasks.md) | P-5 | done 2026-12-23 |
| 423 | [own door model](docs/pillars/P-3-rof2-eqemu/slices/S-423-own-door-model/tasks.md) | P-3 | done 2026-12-12 |
| 424 | [liquid test zone and liquid rules](docs/pillars/P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md) | P-5 | queued |
| 425 | [locks leave geometry alone](docs/pillars/P-7-engaging/slices/S-425-lock-geometry/tasks.md) | P-7 | done 2026-12-12 |
| 426 | [dais rooms read important](docs/pillars/P-5-look-and-feel/slices/S-426-dais-halls/tasks.md) | P-5 | done 2026-12-31 |
| 427 | [sunken aisle and bare dais rooms](docs/pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) | P-5 | done 2026-12-31 |
| 428 | [doorway frames](docs/pillars/P-5-look-and-feel/slices/S-428-doorway-frames/tasks.md) | P-5 | done 2026-12-16 |
| 429 | [roof variety](docs/pillars/P-5-look-and-feel/slices/S-429-roof-variety/tasks.md) | P-5 | done 2026-12-16 |
| 430 | [corridor junctions](docs/pillars/P-5-look-and-feel/slices/S-430-junctions/tasks.md) | P-5 | done 2026-12-16 |
| 431 | [material test zone](docs/pillars/P-5-look-and-feel/slices/S-431-material-test-zone/tasks.md) | P-5 | done 2026-12-22 |
| 432 | [deep climax](docs/pillars/P-7-engaging/slices/S-432-deep-climax/tasks.md) | P-7 | done 2026-12-17 |
| 433 | [shapes that read](docs/pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/tasks.md) | P-5 | done 2026-12-16 |
| 435 | [wall texture strip](docs/pillars/P-5-look-and-feel/slices/S-435-wall-strip/tasks.md) | P-5 | done 2026-12-16 |
| 436 | [pillar height and one wall](docs/pillars/P-5-look-and-feel/slices/S-436-pillar-height-one-wall/tasks.md) | P-5 | done 2026-12-22 |
| 437 | [one look list](docs/pillars/P-9-engineering/slices/S-437-one-look-list/tasks.md) | P-9 | done 2026-12-25 |
| 438 | [climax room and branch band](docs/pillars/P-7-engaging/slices/S-438-climax-room-branch-band/tasks.md) | P-7 | done 2026-12-17 |
| 439 | [wing budget and boss types](docs/pillars/P-7-engaging/slices/S-439-wing-budget-boss-types/tasks.md) | P-7 | done 2026-12-17 |
| 440 | [climax size and small-zone wings](docs/pillars/P-7-engaging/slices/S-440-climax-size-small-wings/tasks.md) | P-7 | done 2026-12-22 |
| 454 | [graph tags](docs/pillars/P-7-engaging/slices/S-454-graph-tags/tasks.md) | P-7 | done 2026-12-17 |
| 455 | [theme grammars](docs/pillars/P-7-engaging/slices/S-455-theme-grammars/tasks.md) | P-7 | done 2026-12-23 |
| 456 | [district shapes](docs/pillars/P-7-engaging/slices/S-456-district-shapes/tasks.md) | P-7 | done 2026-12-22 |
| 457 | [drops](docs/pillars/P-7-engaging/slices/S-457-drops/tasks.md) | P-7 | done 2026-12-22 |
| 458 | [stock size](docs/pillars/P-7-engaging/slices/S-458-stock-size/tasks.md) | P-7 | done 2026-12-22 |
| 459 | [hall variety](docs/pillars/P-7-engaging/slices/S-459-hall-variety/tasks.md) | P-7 | done 2026-12-25 |
| 460 | [rearch decisions](docs/pillars/P-9-engineering/slices/S-460-rearch-decisions/tasks.md) | P-9 | done 2026-12-21 |
| 461 | [safety nets](docs/pillars/P-9-engineering/slices/S-461-safety-nets/tasks.md) | P-9 | done 2026-12-21 |
| 462 | [client proof](docs/pillars/P-9-engineering/slices/S-462-client-proof/tasks.md) | P-9 | done 2026-12-21 |
| 463 | [scene](docs/pillars/P-9-engineering/slices/S-463-scene/tasks.md) | P-9 | done 2026-12-21 |
| 464 | [no prompt](docs/pillars/P-9-engineering/slices/S-464-no-prompt/tasks.md) | P-9 | done 2026-12-21 |
| 465 | [packs](docs/pillars/P-9-engineering/slices/S-465-packs/tasks.md) | P-9 | done 2026-12-21 |
| 466 | [texture packs](docs/pillars/P-9-engineering/slices/S-466-texture-packs/tasks.md) | P-9 | done 2026-12-21 |
| 467 | [mesh families](docs/pillars/P-9-engineering/slices/S-467-mesh-families/tasks.md) | P-9 | done 2026-12-22 |
| 468 | [shapes](docs/pillars/P-9-engineering/slices/S-468-shapes/tasks.md) | P-9 | done 2026-12-22 |
| 469 | [theme brief](docs/pillars/P-9-engineering/slices/S-469-theme-brief/tasks.md) | P-9 | done 2026-12-22 |
| 470 | [build context](docs/pillars/P-9-engineering/slices/S-470-build-context/tasks.md) | P-9 | done 2026-12-22 |
| 471 | [passage parts](docs/pillars/P-9-engineering/slices/S-471-passage-parts/tasks.md) | P-9 | done 2026-12-22 |
| 472 | [brief layouts](docs/pillars/P-9-engineering/slices/S-472-brief-layouts/tasks.md) | P-9 | done 2026-12-22 |
| 473 | [brief structure](docs/pillars/P-9-engineering/slices/S-473-brief-structure/tasks.md) | P-9 | done 2026-12-22 |
| 474 | [brief structure more](docs/pillars/P-9-engineering/slices/S-474-brief-structure-more/tasks.md) | P-9 | done 2026-12-22 |
| 475 | [stock fidelity](docs/pillars/P-9-engineering/slices/S-475-stock-fidelity/tasks.md) | P-9 | done 2026-12-22 |
| 476 | [add theme test](docs/pillars/P-9-engineering/slices/S-476-add-theme-test/tasks.md) | P-9 | done 2026-12-23 |
| 477 | [theme files](docs/pillars/P-9-engineering/slices/S-477-theme-files/tasks.md) | P-9 | done 2026-12-23 |
| 478 | [theme flags](docs/pillars/P-9-engineering/slices/S-478-theme-flags/tasks.md) | P-9 | done 2026-12-23 |
| 479 | [brief structure mouldings](docs/pillars/P-9-engineering/slices/S-479-brief-structure-mouldings/tasks.md) | P-9 | done 2026-12-23 |
| 480 | [brief structure shapes](docs/pillars/P-9-engineering/slices/S-480-brief-structure-shapes/tasks.md) | P-9 | done 2026-12-23 |
| 481 | [theme defaults](docs/pillars/P-9-engineering/slices/S-481-theme-defaults/tasks.md) | P-9 | done 2026-12-23 |
| 482 | [tomb roof slabs](docs/pillars/P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md) | P-5 | done 2026-12-24 |
| 483 | [accepted packs](docs/pillars/P-5-look-and-feel/slices/S-483-accepted-packs/tasks.md) | P-5 | done 2026-12-24 |
| 484 | [theme list](docs/pillars/P-9-engineering/slices/S-484-theme-list/tasks.md) | P-9 | done 2026-12-23 |
| 485 | [theme checks](docs/pillars/P-9-engineering/slices/S-485-theme-checks/tasks.md) | P-9 | done 2026-12-23 |
| 486 | [brief theme files](docs/pillars/P-9-engineering/slices/S-486-brief-theme-files/tasks.md) | P-9 | done 2026-12-24 |
| 487 | [ossuary walls](docs/pillars/P-5-look-and-feel/slices/S-487-ossuary-walls/tasks.md) | P-5 | done 2026-12-24 |
| 488 | [rough walls](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | P-5 | done 2026-12-31 |
| 489 | [closed rooms](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) | P-2 | done 2026-12-25 |
| 490 | [true trackers](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md) | P-9 | done 2026-12-25 |
| 491 | [first install](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | P-9 | done 2026-12-25 |
| 492 | [honest runs](docs/pillars/P-9-engineering/slices/S-492-honest-runs/tasks.md) | P-9 | done 2026-12-29 |
| 493 | [roofs match walls](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) | P-5 | done 2026-12-31 |
| 494 | [stone edges](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) | P-5 | done 2026-12-31 |
| 495 | [licence](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md) | P-9 | done 2026-12-25 |
| 496 | [theme materials](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | P-5 | done 2026-12-26 |
| 497 | [picked shapes](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) | P-5 | done 2026-12-29 |
| 498 | [blind look](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md) | P-5 | done 2026-12-27 |
| 499 | [opens in both](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) | P-9 | done 2026-12-31 |
| 500 | [misfits](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) | P-5 | done 2026-12-26 |
| 501 | [painted default](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md) | P-5 | done 2026-12-25 |
| 502 | [doorways and halls](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) | P-5 | done 2026-12-31 |
| 503 | [picked liquids](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md) | P-5 | done 2026-12-25 |
| 504 | [dungeon light](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) | P-5 | done 2026-12-31 |
| 505 | [rock rooms](docs/pillars/P-5-look-and-feel/slices/S-505-rock-rooms/tasks.md) | P-5 | done 2026-12-29 |
| 506 | [third look](docs/pillars/P-5-look-and-feel/slices/S-506-third-look/tasks.md) | P-5 | done 2026-12-30 |
| 507 | [fourth look](docs/pillars/P-5-look-and-feel/slices/S-507-fourth-look/tasks.md) | P-5 | done 2026-12-30 |
| 508 | [fifth look](docs/pillars/P-5-look-and-feel/slices/S-508-fifth-look/tasks.md) | P-5 | done 2026-12-31 |
| 509 | [furnished warren](docs/pillars/P-5-look-and-feel/slices/S-509-furnished-warren/tasks.md) | P-5 | waiting on the user's look |
| 510 | [short stairs](docs/pillars/P-2-traversable/slices/S-510-short-stairs/tasks.md) | P-2 | in flight |
| 511 | [decoration gallery](docs/pillars/P-1-web-app/slices/S-511-decoration-gallery/tasks.md) | P-1 | waiting on the user's look |

Before the specs, phases 0 to 3, the web app, layout, pacing and gating were built without one;
they are listed in each pillar's `PLAN.md` "Slices" and in the history roadmap's
["Completed-work detail"](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#completed-work-detail).

## Done

What each slice landed, with its merge, is the slice's `archive.md` "What landed" and the
history roadmap's [Done table](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#done). A
slice that closes from now on adds one row here.

| Slice | What landed | Merge |
|---|---|---|
| [S-462 client proof](docs/pillars/P-9-engineering/slices/S-462-client-proof/archive.md) | Re-architecture phase 2: the format gate holds exports to stock's versions and pixel formats; three client exports, passed on earlier client testing (not loaded again) | `c796fe46` (1 merge) |
| [S-463 scene](docs/pillars/P-9-engineering/slices/S-463-scene/archive.md) | Re-architecture phase 3: a build makes a neutral scene; the `.eqg`, a glTF for game engines, the browser preview and the sidecar are written from it, and the walk gate and maps read it | `be7737b7` (8 merges) |
| [S-465 packs](docs/pillars/P-9-engineering/slices/S-465-packs/archive.md) | Re-architecture phase 4b: Props come from asset packs (`EQ_S3D_PACKS`, else the committed fixture pack); the EverQuest prop and door import is deleted, so builds and the corpus need no install | `06826e4a` (4 merges) |
| [S-466 texture packs](docs/pillars/P-9-engineering/slices/S-466-texture-packs/archive.md) | Re-architecture phase 4c, its first stopping point: packs carry texture art checked against the texture sheet, a build draws any material a pack names from it, and the Kenney library is the first pack with no build changed | `8ac21802` (5 merges) |
| [S-467 mesh families](docs/pillars/P-9-engineering/slices/S-467-mesh-families/archive.md) | Re-architecture phase 5 step 1: MeshBuilder's 99 family methods moved into `generators/mesh/`, one module per family, with every build byte for byte | `64591110` (1 merge) |
| [S-468 shapes](docs/pillars/P-9-engineering/slices/S-468-shapes/archive.md) | Re-architecture phase 5 step 2: the planners layout, the builder and the walk gate share moved to `generators/shapes/` (154 names, ten modules), with one passage classifier for the Sidecar and the maps; every build byte for byte | `5edfc929` (1 merge) |
| [S-469 theme brief](docs/pillars/P-9-engineering/slices/S-469-theme-brief/archive.md) | Re-architecture phase 4d step 1: the theme brief also writes `brief.json` and `props.json` (format 1), the Prop art style is data in `styles/art_style.json`, the format is `docs/BRIEF_FORMAT.md`, a tomb fixture guards it; no build changed | `b9c1ccfe` (1 merge) |
| [S-471 passage parts](docs/pillars/P-9-engineering/slices/S-471-passage-parts/archive.md) | Re-architecture phase 5 step 4: each corridor part in its own module under `generators/mesh/passage/`, the funnel in `route.py` holding no part's code, `mesh/corridors.py` and `mesh/openings.py` gone; every build byte for byte. Phase 5 now pauses for phase 4d | `8afeed67` (1 merge) |
| [S-472 brief layouts](docs/pillars/P-9-engineering/slices/S-472-brief-layouts/archive.md) | Re-architecture phase 4d, added to step 1: the theme brief writes each material's plain layout picture (`layouts/`, `layout_file`) and each slot's own words (`words`), so an art tool reads the folder alone; format 1 stays; no build changed | `57ea0e3f` (1 merge) |
| [S-473 brief structure](docs/pillars/P-9-engineering/slices/S-473-brief-structure/archive.md) | Re-architecture phase 4d, added to step 1: for a texture laid in pieces the brief writes `structure/<material>.npz` (for every pixel its piece, the offset in it and the distance to its edge), geometry only, so an art tool draws the joints itself; no build changed | `2321b132` (1 merge) |
| [S-474 brief structure more](docs/pillars/P-9-engineering/slices/S-474-brief-structure-more/archive.md) | Re-architecture phase 4d, added to step 1: the brief's structure files also cover a barrel or corbelled vault, cobbles and setts, paving of irregular stones and floor boards; no build changed | `01d00e2a` (1 merge) |
| [S-475 stock fidelity](docs/pillars/P-9-engineering/slices/S-475-stock-fidelity/archive.md) | Re-architecture phase 4d, added to step 1: the four measured style profiles and the brief's `slots.json` (`fidelity_bands`) give how many colours a stock texture uses and the size of its finest detail, as advice for an art tool; no build changed | `c74af9ce` (1 merge) |
| [S-476 add theme test](docs/pillars/P-9-engineering/slices/S-476-add-theme-test/archive.md) | Re-architecture phase 4d step 2: the "add one theme" test, a strict expected failure until step 6: a fresh process builds a zone with a made-up theme that is one file in a folder named by `EQ_S3D_THEMES`; the archive lists the five walls it meets, each with the step (3 to 6) that takes it down; no build changed | `bb11d627` (1 merge) |
| [S-477 theme files](docs/pillars/P-9-engineering/slices/S-477-theme-files/archive.md) | Re-architecture phase 4d step 3: each of the 12 themes is one file, `rules/themes/<name>.toml`, with its colours, words and recipe rows, read by one loader (`ai/themes.py`) with the folders `EQ_S3D_THEMES` names; the palette tables in `semantics.py` and the recipe book are built from the files; the "add one theme" test also checks the file's surface rows; no value and no build changed | `6b7114d8` (1 merge) |
| [S-478 theme flags](docs/pillars/P-9-engineering/slices/S-478-theme-flags/archive.md) | Re-architecture phase 4d step 4: code asks what a theme has, not which theme it is: a theme's liquids, flags (islands, lava, slimy sumps, torch light, dug, digging races), style profile, ladder wood, the themes it sits beside and against and its own floor pools are in `rules/themes/<name>.toml`, and the Python tables keep their names and are built from the files; the "add one theme" test also checks what the theme has; no value and no build changed. The phase is at its stop point after step 4 | `875e3e3a` (1 merge) |
| [S-479 brief structure mouldings](docs/pillars/P-9-engineering/slices/S-479-brief-structure-mouldings/archive.md) | Re-architecture phase 4d step 1, fourth addition: the theme brief gives a ribbed or coffered vault a structure: its pieces, and five new arrays that say where its ribs or rails and its bosses are, in that vault's file only; 47 of 92 dungeon slots now have a structure (45 before); no build changed | `56a33283` (1 merge) |
| [S-480 brief structure shapes](docs/pillars/P-9-engineering/slices/S-480-brief-structure-shapes/archive.md) | Re-architecture phase 4d step 1, fifth addition: the theme brief gives a wall of bones (stacked, set in mortar, a wall of skulls), a brick sill and a knuckle cornice a structure: their pieces, and three new arrays in those files only (`relief`, the placeholder's own height; `kind`, skull, bone, stone or ground; `hole`, sockets and marrow); the painters' shape code is split into functions of its own, 564 pictures the same before and after; 51 of 93 dungeon slots now have a structure (47 before); no build changed | `8e8dd9f4` (1 merge) |
| [S-481 theme defaults](docs/pillars/P-9-engineering/slices/S-481-theme-defaults/archive.md) | Re-architecture phase 4d step 5: a theme with no row takes a stated default: `rules/rooms/purposes.toml` names its default theme (`default = "fortress"`), a theme with a file and no purposes table is built with the default's room types under its own name (`semantics.ARCHETYPES` gains it as the module loads), and `python scripts/theme_defaults.py` lists which themes lean on which table's default; the other tables keyed by theme already had a default or skip; walls 2 and 3 of the "add one theme" test are down, and only the list of themes is left (step 6); no build changed | `4017ba0a` (1 merge) |
| [S-482 tomb roof slabs](docs/pillars/P-5-look-and-feel/slices/S-482-tomb-roof-slabs/archive.md) | A tomb's ceiling is long roof slabs in a running bond, a step darker than its walls, in place of a herringbone; the vault painter reads its brick's size from the recipe's `block`; look TC.1 passed | `9e70bc59` (2 merges) |
| [S-484 theme list](docs/pillars/P-9-engineering/slices/S-484-theme-list/archive.md) | Re-architecture phase 4d step 6: the list of themes is built from the theme files: `VALID_DUNGEON_THEMES` in `ai/schema.py` is the names of the files in `rules/themes/` and in the folders `EQ_S3D_THEMES` names, in each file's `place` order, so the plan, the rule files' checks, the rule editor, the command line and the web page's list (on Pages too) offer a theme that is one new file; the "add one theme" test passes with no mark, so a theme is added by its file alone; the shipped list is the same 12 names in the same order; no build changed | `ede6b5b3` (1 merge) |
| [S-485 theme checks](docs/pillars/P-9-engineering/slices/S-485-theme-checks/archive.md) | Re-architecture phase 4d step 7: three checks keep themes in their files: `python scripts/check_parts.py` fails on a string constant that is a shipped theme's name in a product module or `main.py`, with a hand-written list in `scripts/parts.toml` of the ten constants that are another thing's name (a style profile, a room type, words a person types), each with its count and what it is; a test holds every theme to every colour role and every surface to a recipe, the 15 fallbacks pinned by name; a test holds the world mesh the same with and without a pack of texture sheets; no name was left to move; no build changed | `890d1356` (1 merge) |
| [S-486 brief theme files](docs/pillars/P-9-engineering/slices/S-486-brief-theme-files/archive.md) | Re-architecture phase 4d step 8, the phase's last: the theme brief takes a theme's colours, words and where they hold from its file through `ai/themes.py`, not from the palette tables of `generators/semantics.py`, and the read changed nothing in the tomb fixture; the brief also names every look a role its sampled rooms asked for can pick and the theme's doorway frame, each entry of `slots.json` marked `drawn` or not (the tomb brief has 15 slots, its shelved bone wall the one not drawn); `materials.choices_for` and `materials.register_look` are the two functions it is built on; no build changed. Its close closed phase 4d | `a5e0e6a9` (1 merge) |
| [S-483 accepted packs](docs/pillars/P-5-look-and-feel/slices/S-483-accepted-packs/archive.md) | Accepted art packs are shown on the site through a link setting (`pack=`); a test fails when a theme changed under an accepted picture, and a page counts how many of each theme's surfaces are painted | `3f913337` (5 merges) |
| [S-487 ossuary walls](docs/pillars/P-5-look-and-feel/slices/S-487-ossuary-walls/archive.md) | An ossuary's bone walls redrawn from real ones, shelves of three boards on one upright, a stone cornice of a rope and carved skulls, a sill of long slabs, and skulls sized to the player | `c314648d` (5 merges) |
| [S-489 closed rooms](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/archive.md) | No gap a player can see out of: a check looks out from everywhere a player can stand, every kind of gap it found is closed, and a dungeon that still had one is refused in words that say what to press | `b976d916` (5 merges) |
| [S-490 true trackers](docs/pillars/P-9-engineering/slices/S-490-true-trackers/archive.md) | `task_status.py` says READY only of what a worker can start, and every row in flight was settled against the code; a test holds it | `4628bcfb` (1 merge) |
| [S-491 first install](docs/pillars/P-9-engineering/slices/S-491-first-install/archive.md) | `pip install` of a checkout gives an `eq-s3d` command that builds and exports glTF with no EverQuest install, proved on GitHub on two Python versions; cities and wilderness are marked as early | `0477cb8a` (2 merges) |
| [S-495 licence](docs/pillars/P-9-engineering/slices/S-495-licence/archive.md) | One licence, PolyForm Noncommercial 1.0.0, with its text; no code that follows a GPL program; the notices travel with the package and the site | `caeaf3f3` (1 merge) |
| [S-503 picked liquids](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/archive.md) | The lava, dark water and green slime the owner picked, moving, at the size they were picked; a pack can name one liquid without changing the others | `3df2ee75` (2 merges) |
| [S-501 painted default](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/archive.md) | A dungeon built with no setting draws the painted pictures the owner accepted, and our own where nobody has painted one | `5f1a491c` (1 merge) |
| [S-102 stair labels](docs/pillars/P-2-traversable/slices/S-102-stair-labels/archive.md) | One stair finder for both maps; a stair labelled in every map layer it crosses | `95e10a91` batch (3 commits) |
| [S-242 ladder model](docs/pillars/P-2-traversable/slices/S-242-ladder-model/archive.md) | A generated ladder model and a test zone of eleven ladders; its client look passed on the owner's word | `4cdcfc57` batch (4 commits) |
| [S-47 zone row](docs/pillars/P-3-rof2-eqemu/slices/S-47-zone-row/archive.md) | The exported zone row takes stock's sky, fog, clip planes and indoor or outdoor flag for the build's zone type | `95e10a91` batch (5 commits) |
| [S-84 zone row and doors](docs/pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md) | Tests for the zone row per zone type and for each theme's door fit (both had landed in steps 47 and 55) | `95e10a91` batch (4 commits) |
| [S-224 sharp pixels](docs/pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/archive.md) | Library pixel art stays crisp in the preview; the manifest names its PNG. Its look was dropped: the Kenney pack is leaving | `95e10a91` batch (3 commits) |
| [S-369 entry turns](docs/pillars/P-7-engaging/slices/S-369-entry-turns/archive.md) | The entryway is a Z, an L, straight, a U or winding, with drawn legs and cut corners | `95e10a91` batch (7 commits) |
| [S-326 zone walls build](docs/pillars/P-8-world/slices/S-326-zone-walls-build/archive.md) | Invisible walls, a lid and a floor bound a wilderness; a `vista` edge; the maps stop at the walls | `c6a48746` batch (5 commits) |
| [S-347 design review](docs/pillars/P-9-engineering/slices/S-347-design-review/archive.md) | A review of the code as built with ten ranked proposals; which of them run is decided | `95e10a91` batch (4 commits) |
| [S-417 rule editor](docs/pillars/P-1-web-app/slices/S-417-rule-editor/archive.md) | A typed rule editor in the browser, its lists taken from the loaders | `5bd7df55` (2 merges) |
| [S-44 web polish](docs/pillars/P-1-web-app/slices/S-44-web-polish/archive.md) | The Decor tooltip, control values set by script, keys in sliders | `48a2248d` (1 merge) |
| [S-46 cli planner](docs/pillars/P-1-web-app/slices/S-46-cli-planner/archive.md) | CLI flags for every control, a race with no theme, the cave words | `9cc95f59` (1 merge) |
| [S-63 page fixes](docs/pillars/P-1-web-app/slices/S-63-page-fixes/archive.md) | Script-set values on the panel, tooltips, WASD on focus, the rule set in the readout | `5550e41c` (1 merge) |
| [S-89 planner followups](docs/pillars/P-1-web-app/slices/S-89-planner-followups/archive.md) | Readout and words; planners | `dcc63792` (1 merge) |
| [S-98 page tidy](docs/pillars/P-1-web-app/slices/S-98-page-tidy/archive.md) | Outdoor loop words; one list, plain names | `c58e867c` (1 merge) |
| [S-117 stair shapes](docs/pillars/P-2-traversable/slices/S-117-stair-shapes/archive.md) | Real flights; waterfall column; smooth ceilings | `0138f95b` (2 merges) |
| [S-125 water feeds](docs/pillars/P-2-traversable/slices/S-125-water-feeds/archive.md) | A stream into a water column | `baabf24d` (1 merge) |
| [S-126 stair followups](docs/pillars/P-2-traversable/slices/S-126-stair-followups/archive.md) | Spirals, mid-size climbs, headroom both ways | `cbbec24e` (2 merges) |
| [S-139 water sources](docs/pillars/P-2-traversable/slices/S-139-water-sources/archive.md) | A seep and a spring with a visible source (the user's look at step 125, P-5-74) | `f82fc277` (1 merge) |
| [S-225 part open wells](docs/pillars/P-2-traversable/slices/S-225-part-open-wells/archive.md) | A well opens only where its fall is safe | `80d13699` (1 merge) |
| [S-323 spring curve](docs/pillars/P-2-traversable/slices/S-323-spring-curve/archive.md) | A spring's fall curves into the stream (139.2) | `9f197ef7` (1 merge) |
| [S-38 vertical travel](docs/pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md) | Rests on long climbs, a spiral stair, a water column swum between Levels | `8a267e00` (5 merges) |
| [S-39 walk surface](docs/pillars/P-2-traversable/slices/S-39-walk-surface/archive.md) | Seed 1020's wall across the throat, thin dead-end floor fingers | `d745e9dc` (1 merge) |
| [S-105 door fit](docs/pillars/P-3-rof2-eqemu/slices/S-105-door-fit/archive.md) | Door choice by shape | `a3d079c4` (1 merge) |
| [S-55 door models](docs/pillars/P-3-rof2-eqemu/slices/S-55-door-models/archive.md) | Doors use stock models that fit | `5549c4a8` (1 merge) |
| [S-375 map key](docs/pillars/P-4-true-layout/slices/S-375-map-key/archive.md) | The Map's key stays clear of rooms and names the Districts (67 look) | `6635fdd5` (1 merge) |
| [S-378 district fill](docs/pillars/P-4-true-layout/slices/S-378-district-fill/archive.md) | Rooms on the Map filled by District colour | `31bca155` (2 merges) |
| [S-50 edit followups](docs/pillars/P-6-iterative-feedback/slices/S-50-edit-followups/archive.md) | A rebuild keeps edits; the tint follows the rooms | `5fb29332` (1 merge) |
| [S-61 edit ops](docs/pillars/P-6-iterative-feedback/slices/S-61-edit-ops/archive.md) | Verticality, topology and region edits (P-6-1, four of six ops) | `0d5c392f` (1 merge) |
| [S-80 edit tint](docs/pillars/P-6-iterative-feedback/slices/S-80-edit-tint/archive.md) | Tint shape; District ids | `51b38ee3` (1 merge) |
| [S-93 outdoor edits](docs/pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/archive.md) | Outdoor dungeon edits; depths and drop labels | `6e810172` (1 merge) |
| [S-371 basin symmetry](docs/pillars/P-7-engaging/slices/S-371-basin-symmetry/archive.md) | A built basin sits on the room's axis (339 look) | `cd5bea99` (1 merge) |
| [S-389 intruder links](docs/pillars/P-7-engaging/slices/S-389-intruder-links/archive.md) | A cross-race link takes the smaller race's style; 2009 strip | `3ddabfb9` (1 merge) |
| [S-391 door places](docs/pillars/P-7-engaging/slices/S-391-door-places/archive.md) | Doors sit clear of their room's corners | `3ed9afc9` (1 merge) |
| [S-455 theme grammars](docs/pillars/P-7-engaging/slices/S-455-theme-grammars/archive.md) | A grammar per theme: tomb, mine delve and fortress grow base sets of their own, held by stock-set bands (step 390 proposal 2) | `31277bf5` (7 merges) |
| [S-60 site weights](docs/pillars/P-7-engaging/slices/S-60-site-weights/archive.md) | Site kinds in stock's shares; big recipes fit outdoors | `ba319597` (2 merges) |
| [S-62 district looks](docs/pillars/P-7-engaging/slices/S-62-district-looks/archive.md) | Light differs across a Threshold; each cave District's grotto boss | `16f8cb61` (1 merge) |
| [S-268 ground blend](docs/pillars/P-5-look-and-feel/slices/S-268-ground-blend/archive.md) | Wilderness ground fades between textures | `901f1e88` (1 merge) |
| [S-281 covered floors](docs/pillars/P-5-look-and-feel/slices/S-281-covered-floors/archive.md) | Dirt and rubble over built floors where caused | `f69282ff` (1 merge) |
| [S-331 giant bands](docs/pillars/P-5-look-and-feel/slices/S-331-giant-bands/archive.md) | Giant breach bands and ceilings | `d2feff77` (1 merge) |
| [S-335 water column shape](docs/pillars/P-5-look-and-feel/slices/S-335-water-column-shape/archive.md) | A water column looks like falling water (323 failed look) | `bc163e81` (1 merge) |
| [S-338 covered fades](docs/pillars/P-5-look-and-feel/slices/S-338-covered-fades/archive.md) | The temple's dirt back; debris fades from the door (316, 319 failed looks) | `08fe9e91` (1 merge) |
| [S-343 dirt drifts](docs/pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/archive.md) | Dirt gathers by cause through every level; a lip and a fast fall at tile edges (338 look) | `9a73eb62` (1 merge) |
| [S-344 column top](docs/pillars/P-5-look-and-feel/slices/S-344-column-top/archive.md) | No square left at the water column's top (335 look) | `47e9d71f` (1 merge) |
| [S-345 tree feet banks](docs/pillars/P-5-look-and-feel/slices/S-345-tree-feet-banks/archive.md) | No square under a tree; steeper riverbanks (248 look) | `09866732` (1 merge) |
| [S-349 prop facing](docs/pillars/P-5-look-and-feel/slices/S-349-prop-facing/archive.md) | Thrones face the way in, chests face the room, chairs clear the centre (106, 109 looks) | `03eedc5f` (1 merge) |
| [S-350 breach throat](docs/pillars/P-5-look-and-feel/slices/S-350-breach-throat/archive.md) | A goblin breach breaks straight into a giant room's wall: no giant-tall strip (331, 217 looks) | `79b8573a` (1 merge) |
| [S-354 pour join](docs/pillars/P-5-look-and-feel/slices/S-354-pour-join/archive.md) | The stream runs into the water column as one sheet (344 look) | `8db73b11` (1 merge) |
| [S-355 door shape](docs/pillars/P-5-look-and-feel/slices/S-355-door-shape/archive.md) | A link never reshapes its room: no giant strip, no lip (350 look) | `1842d90c` (2 merges) |
| [S-357 wall spindle](docs/pillars/P-5-look-and-feel/slices/S-357-wall-spindle/archive.md) | No dark spindle stuck to a cave wall (348 look) | `9eb97388` (1 merge) |
| [S-359 sunk stalagmites](docs/pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/archive.md) | Stalagmites sunk as stock sinks them; columns back | `dcee9df5` (1 merge) |
| [S-365 seat spots](docs/pillars/P-5-look-and-feel/slices/S-365-seat-spots/archive.md) | No seat under a light; thrones on their dais; braziers within stock (349 look) | `fda095ba` (1 merge) |
| [S-366 hanging stalactites](docs/pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/archive.md) | Stalactites hang from the roof, under 75% of the room; fewer rocks at normal decor (357, 359 looks) | `7007f519` (1 merge) |
| [S-381 typed room sets](docs/pillars/P-5-look-and-feel/slices/S-381-typed-room-sets/archive.md) | A typed room's defining set always stands | `0595c31d` (1 merge) |
| [S-384 set tidy](docs/pillars/P-5-look-and-feel/slices/S-384-set-tidy/archive.md) | Seat spacing in room tools, expected counts, one forge, blocked far ends (P-5-248, 255-257) | `d4a63228` (1 merge) |
| [S-386 door lips](docs/pillars/P-5-look-and-feel/slices/S-386-door-lips/archive.md) | No lip beside a door: the wall leaves the door straight | `ad90b890` (1 merge) |
| [S-387 hewn door cuts](docs/pillars/P-5-look-and-feel/slices/S-387-hewn-door-cuts/archive.md) | Hewn corners cut clear of doors at 45 degrees | `a36ac727` (1 merge) |
| [S-397 race height finish](docs/pillars/P-5-look-and-feel/slices/S-397-race-height-finish/archive.md) | Each race's room height and finish from its measured profile (P-5-274 fields 1 and 5; P-5-276) | `3ee57128` (1 merge) |
| [S-399 contract fixes](docs/pillars/P-5-look-and-feel/slices/S-399-contract-fixes/archive.md) | Today's shapes hold the contract's lip, narrow, fill and sliver rules (P-5-283 to P-5-285, P-5-288) | `4f70de5b` (2 merges) |
| [S-401 size mix doors](docs/pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/archive.md) | Each race's size mix and door places from its profile (P-5-274 fields 2 and 7) | `9d902972` (1 merge) |
| [S-402 new shapes](docs/pillars/P-5-look-and-feel/slices/S-402-new-shapes/archive.md) | Dog bone, T and clover as data, weighted by room kind (P-5-274 stage D) | `6f8d5bed` (1 merge) |
| [S-406 door width ceiling](docs/pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/archive.md) | Each race's doorway width and roof profile (P-5-274 fields 6 and 9) | `1d614759` (2 merges) |
| [S-407 dais size](docs/pillars/P-5-look-and-feel/slices/S-407-dais-size/archive.md) | Daises keep a quarter of their room against the room's own wall | `cefba347` (1 merge) |
| [S-409 varied roofs](docs/pillars/P-5-look-and-feel/slices/S-409-varied-roofs/archive.md) | Varied ceilings in Box rooms and low rooms | `7c52ada6` (1 merge) |
| [S-411 hub hall](docs/pillars/P-5-look-and-feel/slices/S-411-hub-hall/archive.md) | The topology grows a raced zone's great hall as a hub | `96f967b3` (1 merge) |
| [S-412 tile rounding](docs/pillars/P-5-look-and-feel/slices/S-412-tile-rounding/archive.md) | Whole-tile rounding serves each race's size mix | `34006aac` (1 merge) |
| [S-413 hub corridors](docs/pillars/P-5-look-and-feel/slices/S-413-hub-corridors/archive.md) | Corridor clashes round a hub hall rerouted, not dropped | `c1a5e3ee` (2 merges) |
| [S-422 conflict drops](docs/pillars/P-5-look-and-feel/slices/S-422-conflict-drops/archive.md) | The largest remaining cause of links dropped to conflicts fixed (P-5-334, 342 to 344) | `d4f0fe2e` (1 merge) |
| [S-43 feature tops](docs/pillars/P-5-look-and-feel/slices/S-43-feature-tops/archive.md) | Short pillars, plinths and boulders get a top that draws from above, still not floor | `a29fdebd` (2 merges) |
| [S-57 room tools](docs/pillars/P-5-look-and-feel/slices/S-57-room-tools/archive.md) | Rooms staged as built; schematic stand-ins; inspector side view | `4e2864b7` (1 merge) |
| [S-59 room view](docs/pillars/P-5-look-and-feel/slices/S-59-room-view/archive.md) | One room redraw with the cut check; Sites in the room list | `49ddd97d` (1 merge) |
| [S-79 floor fingers](docs/pillars/P-2-traversable/slices/S-79-floor-fingers/archive.md) | A rough room's outline keeps no dead-end finger of floor a body can't enter (five to none over 578 rough rooms, seeds 1-20); the gate already judged a water column by its swim | `ab4f5cc3` (5 commits) |
| [S-48 names](docs/pillars/P-1-web-app/slices/S-48-names/archive.md) | One plain-word rule for District and Purpose names, on the server; District labels on the map keep clear of each other; a race's home theme is rule data | `a7656613` (5 commits) |
| [S-45 map labels](docs/pillars/P-4-true-layout/slices/S-45-map-labels/archive.md) | The map names a District in plain words and draws it as a region traced round its own rooms, not a hull; a map whose outline trace failed keeps its layers and says so | `6c88f33f` (7 commits) |
| [S-53 sites](docs/pillars/P-7-engaging/slices/S-53-sites/archive.md) | A farmstead keeps its barn and stands together, a shrine's monument is sometimes an altar stone (a recipe line may name stand-ins), and a test holds Dense to at least Normal's POIs of each purpose | `1357dbaf` (6 commits) |
| [S-431 material test zone](docs/pillars/P-5-look-and-feel/slices/S-431-material-test-zone/archive.md) | One zone with a room for every wall, floor, ceiling and doorway material, and a gallery swatch per material at real scale, for judging textures | `97fdeee4` batch (5 commits) |
| [S-404 hewn raised floor](docs/pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/archive.md) | A hewn room's floor rises up to 0.8 H from its style's relief, so hewn zones raise part of the floor as stock's do | `fde1f553` batch (5 commits) |
| [S-436 pillar height and one wall](docs/pillars/P-5-look-and-feel/slices/S-436-pillar-height-one-wall/archive.md) | A room with a pillar or a plinth stands a size-class step taller; one dungeon's rooms wear one wall look unless a room's own type sets it apart | `a88fdd54` batch (16 commits) |
| [S-440 climax size and small-zone wings](docs/pillars/P-7-engaging/slices/S-440-climax-size-small-wings/archive.md) | A graph climax a room of its District outgrows grows in place to the climax's size; a small zone's always-on wing takes a smaller claim, down to one room; the rule preview and the topology rules guide follow the wing claim | `7e0612e0` batch (34 commits) |
| [S-456 district shapes](docs/pillars/P-7-engaging/slices/S-456-district-shapes/archive.md) | Districts keep their loops: the cut drops the fewest links, the relationship shapes the graph before placement (a chain, wings off District 0, or any cut), and an abandoned District collapses half its loop-closing links (step 390 proposal 4) | `4a7a88be` batch (13 commits) |
| [S-457 drops](docs/pillars/P-7-engaging/slices/S-457-drops/archive.md) | A graph dungeon drops links outside Districts from a `drop` tag in its rule set; a zone may be one way past a point while a climax stays reachable from every room; a drop parts its floors and never climbs to its lip (step 390 proposal 6) | `4a7a88be` batch (20 commits) |
| [S-458 stock size](docs/pillars/P-7-engaging/slices/S-458-stock-size/archive.md) | A zone takes up to 60 rooms (stock runs 20 to 30 and up to 77), the quality meter bounds 31 to 60 rooms, and the page starts at a stock-sized 16 (step 390 proposal 5) | `6b33db2c` batch (7 commits) |
| [S-470 build context](docs/pillars/P-9-engineering/slices/S-470-build-context/archive.md) | Re-architecture phase 5 step 3: the 20 values `MeshBuilder` carried besides its mesh go to a `BuildContext` on `mb.ctx` and a per-corridor `PassageContext` passed down the funnel as `passage`; every build byte for byte | `dc9b6d4c` (1 merge) |
| [S-464 no prompt](docs/pillars/P-9-engineering/slices/S-464-no-prompt/archive.md) | Re-architecture phase 4: zones come from controls only and edits are ops; the planners, typed edits and AI textures are gone, and zones saved from a description still build | `41a9fe7e` (2 merges) |
| [S-461 safety nets](docs/pillars/P-9-engineering/slices/S-461-safety-nets/archive.md) | Re-architecture phase 1: 57 pinned builds compared byte for byte, the part map and import checker, the commit check, the quick tier on every push | `aa814a6b` (4 merges) |
| [S-459 halls that vary](docs/pillars/P-7-engaging/slices/S-459-hall-variety/archive.md) | A hall length for each theme, rooms that open into each other in five of them, and a mine's long halls that bend and read dug; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `45f9b75f` |
| [S-460 re-architecture phase 0](docs/pillars/P-9-engineering/slices/S-460-rearch-decisions/archive.md) | The owner's seven decisions and Priority 0 recorded; branches, worktrees and a stash cleared; 36 replaced looks dropped | `130db146` (3 commits) |
| [S-454 graph tags](docs/pillars/P-7-engaging/slices/S-454-graph-tags/archive.md) | Water columns, hidden walls and the entryway's shape come from topology rules at today's rates, checked at rewrite; cities and classic layouts keep their draws | `5f1c2d9b` batch (9 commits) |
| [S-439 wing budget boss types](docs/pillars/P-7-engaging/slices/S-439-wing-budget-boss-types/archive.md) | Wings claim grown branches; a boss type stands only on the deep room | `d44b9a59` batch (20 commits) |
| [S-438 climax room branch band](docs/pillars/P-7-engaging/slices/S-438-climax-room-branch-band/archive.md) | The climax room is laid out as the climax where it ends up; branching builds inside its dead-end band | `9387f897` batch (13 commits) |
| [S-432 deep climax](docs/pillars/P-7-engaging/slices/S-432-deep-climax/archive.md) | Climax at the deep end, the way goes down, branching that branches (step 390 proposals 1, 3 and 8) | `a88fdd54` batch (57 commits) |
| [S-42 entrance gap](docs/pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md) | An outdoor dungeon keeps stock's gap in front of its way in; the Spawn stands out on the approach | `0fc4104e` merge (10 commits) |
| [S-414 pair moves](docs/pillars/P-5-look-and-feel/slices/S-414-pair-moves/archive.md) | A raced clash moves both corridors, or a stair round them | `3c1c2fbc` batch (6 commits) |
| [S-410 low room daises](docs/pillars/P-5-look-and-feel/slices/S-410-low-room-daises/archive.md) | A low room's dais judged by the head room over itself | `60d39736` batch (5 commits) |
| [S-372 rule features](docs/pillars/P-7-engaging/slices/S-372-rule-features/archive.md) | Design: rooms typed from graph tags by the purposes file; features from each type's recipe | `95e10a91` batch (5 commits) |
| [S-374 natural mouth](docs/pillars/P-5-look-and-feel/slices/S-374-natural-mouth/archive.md) | An outdoor dungeon's flared Mouth is an irregular cave arch, not a square cut | `95e10a91` batch (6 commits) |
| [S-373 edit flash](docs/pillars/P-6-iterative-feedback/slices/S-373-edit-flash/archive.md) | An edit's tint flashes and fades, on floors only | `95e10a91` batch (3 commits) |
| [S-334 rock edge fade](docs/pillars/P-5-look-and-feel/slices/S-334-rock-edge-fade/archive.md) | Ground fades into a cliff's and the rim's rock; the rock edge wanders | `2db70742` batch (4 commits) |
| [S-51 preview water](docs/pillars/P-5-look-and-feel/slices/S-51-preview-water/archive.md) | Water in the preview is see-through, rippled and moving | `aa9f37d9`, full run on its branch (4 commits) |
| [S-435 wall strip](docs/pillars/P-5-look-and-feel/slices/S-435-wall-strip/archive.md) | A wall's texture runs on across its pieces; no strip at another scale | `a88fdd54` batch (3 commits) |
| [S-433 shapes that read](docs/pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/archive.md) | Dog bones, Ts and clovers drawn only where they read | `a88fdd54` batch (6 commits) |
| [S-430 junctions](docs/pillars/P-5-look-and-feel/slices/S-430-junctions/archive.md) | Links crossing square on one floor build a junction, not a drop | `97fdeee4` batch (3 commits) |
| [S-429 roof variety](docs/pillars/P-5-look-and-feel/slices/S-429-roof-variety/archive.md) | Froglok and sarnak roofs lean and fall like stock's, no blocks | `97fdeee4` batch (4 commits) |
| [S-428 doorway frames](docs/pillars/P-5-look-and-feel/slices/S-428-doorway-frames/archive.md) | A frame only where the rules mean a door, in a doorway material; Gates frame nothing | `2dce522f` batch (5 commits) |
| [S-393 hall lengths](docs/pillars/P-7-engaging/slices/S-393-hall-lengths/archive.md) | Giant halls at the giants' own length; no long strips | `443b160f` batch (4 commits) |
| [S-392 dug mouths](docs/pillars/P-5-look-and-feel/slices/S-392-dug-mouths/archive.md) | Rough passages' mouths dug out of their walls; no gap under a breach's head | `443b160f` batch (5 commits) |
| [S-390 layout review](docs/pillars/P-7-engaging/slices/S-390-layout-review/archive.md) | Layouts measured against stock; eight proposals, all taken (step 432 on) | `6f36c1cf` batch (4 commits) |
| [S-388 door wander](docs/pillars/P-5-look-and-feel/slices/S-388-door-wander/archive.md) | Rough walls wander again a few units past a door's collar; no lava corner seam | `6f36c1cf` batch (5 commits) |
| [S-423 own door model](docs/pillars/P-3-rof2-eqemu/slices/S-423-own-door-model/archive.md) | Our own door model, packed in the zone | `0698ed93` batch (2 commits) |
| [S-420 server axes](docs/pillars/P-3-rof2-eqemu/slices/S-420-server-axes/archive.md) | Server axes: safe point, doors and goto in the server's frame | `0698ed93` batch (2 commits) |
| [S-425 lock geometry](docs/pillars/P-7-engaging/slices/S-425-lock-geometry/archive.md) | Locks leave geometry alone (seed 1835's water column kept) | `0698ed93` batch (4 commits) |
| [S-418 no block roofs](docs/pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/archive.md) | No block roofs: step 409's panels removed | `f66b00fd` batch (3 commits) |
| [S-416 unraced clashes](docs/pillars/P-5-look-and-feel/slices/S-416-unraced-clashes/archive.md) | Unraced clashes moved, not dropped (unraced drops 332 to 135) | `f66b00fd` batch (5 commits) |
| [S-415 hub links](docs/pillars/P-5-look-and-feel/slices/S-415-hub-links/archive.md) | Every raced great hall a hub with 3+ links, squared and the biggest room | `f66b00fd` batch (14 commits) |
| [S-400 template parts](docs/pillars/P-5-look-and-feel/slices/S-400-template-parts/archive.md) | Hewn rooms take a template's parts; the shape list from the rules | `fde1f553` batch (2 commits) |
| [S-398 shape templates](docs/pillars/P-5-look-and-feel/slices/S-398-shape-templates/archive.md) | Room shapes as data templates; today's five drawn from them | `fde1f553` batch (2 commits) |
| [S-396 shape contract](docs/pillars/P-5-look-and-feel/slices/S-396-shape-contract/archive.md) | One contract and a property test for every room Outline | `443b160f` batch (2 commits) |
| [S-395 race baselines](docs/pillars/P-5-look-and-feel/slices/S-395-race-baselines/archive.md) | Race profile values from named baselines | `443b160f` batch (2 commits) |
| [S-394 race homes](docs/pillars/P-5-look-and-feel/slices/S-394-race-homes/archive.md) | Stock race homes surveyed; a race build profile proposed and picked | `443b160f` batch (1 commits) |
| [S-385 blob notches](docs/pillars/P-5-look-and-feel/slices/S-385-blob-notches/archive.md) | Voronoi rooms keep their shape by their doors | `6f36c1cf` batch (4 commits) |
| [S-383 grid notches](docs/pillars/P-5-look-and-feel/slices/S-383-grid-notches/archive.md) | Grid rooms keep their notches by their doors | `6f36c1cf` batch (4 commits) |
| [S-382 low roof decor](docs/pillars/P-5-look-and-feel/slices/S-382-low-roof-decor/archive.md) | Floor Props fit under low roofs; the boss keeps a backdrop | `6f36c1cf` batch (4 commits) |
| [S-380 typed room swap](docs/pillars/P-5-look-and-feel/slices/S-380-typed-room-swap/archive.md) | Typed rooms take theme Props for the light cut | `6f36c1cf` batch (3 commits) |
| [S-377 light balance](docs/pillars/P-5-look-and-feel/slices/S-377-light-balance/archive.md) | Room lights cut to stock's share; corridors furnished and lit | `1842d90c` batch (5 commits) |
| [S-405 room corpus size](docs/pillars/P-9-engineering/slices/S-405-room-corpus-size/archive.md) | Compact height grids: the room corpus 4.99 to 2.80 MB | `6bd5145c` batch (2 commits) |
| [S-403 frame gap](docs/pillars/P-2-traversable/slices/S-403-frame-gap/archive.md) | One plane at every door: no "no floor through the frame" rejects | `fde1f553` batch (5 commits) |
| [S-379 route reuse](docs/pillars/P-9-engineering/slices/S-379-route-reuse/archive.md) | A stair's candidates and a well's gaps planned once | `1842d90c` batch (2 commits) |
| [S-346 entryways](docs/pillars/P-7-engaging/slices/S-346-entryways/archive.md) | Every dungeon starts in an entryway | `df5af516` batch (6 commits) |
| [S-342 look focus](docs/pillars/P-6-iterative-feedback/slices/S-342-look-focus/archive.md) | Focus links, a feature gallery, warmed looks | `df5af516` batch (6 commits) |
| [S-99 hill edits](docs/pillars/P-6-iterative-feedback/slices/S-99-hill-edits/archive.md) | True depths; resize under a hill | `a205053b` batch (6 commits) |
| [S-86 outdoor followups](docs/pillars/P-7-engaging/slices/S-86-outdoor-followups/archive.md) | The approach clear grows with the host | `6755bb7b` batch (4 commits) |
| [S-85 room edits](docs/pillars/P-6-iterative-feedback/slices/S-85-room-edits/archive.md) | Add and remove rooms; no empty loop versions | `6755bb7b` batch (4 commits) |
| [S-82 page words](docs/pillars/P-1-web-app/slices/S-82-page-words/archive.md) | Generate lets go of focus; topology words | `6755bb7b` batch (4 commits) |
| [S-78 district map](docs/pillars/P-4-true-layout/slices/S-78-district-map/archive.md) | Stacked Districts to the upper room; the extra band gone | `c4e06901` batch (6 commits) |
| [S-77 page readout](docs/pillars/P-1-web-app/slices/S-77-page-readout/archive.md) | The rule set in the readout; scripts served as JavaScript | `c4e06901` batch (4 commits) |
| [S-73 rebuild edits](docs/pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/archive.md) | set_topology; regions through a rebuild | `e1e05dd6` batch (5 commits) |
| [S-72 outdoor sizes](docs/pillars/P-7-engaging/slices/S-72-outdoor-sizes/archive.md) | Zone size order; the farmstead point | `e1e05dd6` batch (6 commits) |
| [S-70 page followups](docs/pillars/P-1-web-app/slices/S-70-page-followups/archive.md) | Header buttons hold the keys; plan types match | `e1e05dd6` batch (3 commits) |
| [S-67 map names](docs/pillars/P-4-true-layout/slices/S-67-map-names/archive.md) | District regions never overlap | `8a267e0` batch (4 commits) |
| [S-66 outdoor fixes](docs/pillars/P-7-engaging/slices/S-66-outdoor-fixes/archive.md) | The retry crash, Sizes and the unbacked approach | `8a267e0` batch (10 commits) |
| [S-376 seat count](docs/pillars/P-9-engineering/slices/S-376-seat-count/archive.md) | The seat counts pits by their square | `95e10a91` batch (2 commits) |
| [S-370 view lights](docs/pillars/P-7-engaging/slices/S-370-view-lights/archive.md) | The 3D view lit by the zone's own lights | `95e10a91` batch (3 commits) |
| [S-368 seep arc](docs/pillars/P-5-look-and-feel/slices/S-368-seep-arc/archive.md) | The seep arcs from its lip; low poly | `95e10a91` batch (4 commits) |
| [S-367 green dirt corner](docs/pillars/P-5-look-and-feel/slices/S-367-green-dirt-corner/archive.md) | Dirt fades into green grass at every corner | `95e10a91` batch (4 commits) |
| [S-364 zone-in marker](docs/pillars/P-7-engaging/slices/S-364-zone-in-marker/archive.md) | The zone-in marked on both maps | `95e10a91` batch (3 commits) |
| [S-363 entry light](docs/pillars/P-7-engaging/slices/S-363-entry-light/archive.md) | A light at the entryway; fill lights over unlit Props | `95e10a91` batch (2 commits) |
| [S-362 plan speed](docs/pillars/P-9-engineering/slices/S-362-plan-speed/archive.md) | Raced plans to spec twice as fast | `95e10a91` batch (2 commits) |
| [S-361 entryway edits](docs/pillars/P-7-engaging/slices/S-361-entryway-edits/archive.md) | Every edit keeps the entryway joined | `95e10a91` batch (3 commits) |
| [S-360 breach dirt](docs/pillars/P-5-look-and-feel/slices/S-360-breach-dirt/archive.md) | Breaches, cracks and dug pits spill dirt | `95e10a91` batch (3 commits) |
| [S-358 dry dirt edge](docs/pillars/P-5-look-and-feel/slices/S-358-dry-dirt-edge/archive.md) | Dirt fades into dry grass | `95e10a91` batch (5 commits) |
| [S-356 dirt sources](docs/pillars/P-5-look-and-feel/slices/S-356-dirt-sources/archive.md) | Dirt heaviest at its sources | `95e10a91` batch (3 commits) |
| [S-340 hidden wall ends](docs/pillars/P-7-engaging/slices/S-340-hidden-wall-ends/archive.md) | One-way walls solid once through, back doors hidden at both ends | `95e10a91` batch (3 commits) |
| [S-339 cracks and basins](docs/pillars/P-7-engaging/slices/S-339-cracks-and-basins/archive.md) | Cracks, built and dug basins, the bridge channel | `95e10a91` batch (6 commits) |
| [S-333 cut fit](docs/pillars/P-7-engaging/slices/S-333-cut-fit/archive.md) | Sunken floors and pits placed more often | `95e10a91` batch (4 commits) |
| [S-90 stair maps](docs/pillars/P-2-traversable/slices/S-90-stair-maps/archive.md) | Stair legend row and client map labels | `95e10a91` batch (3 commits) |
| [S-353 label speed](docs/pillars/P-7-engaging/slices/S-353-label-speed/archive.md) | The Map's label search fast again | `2db70742` batch (2 commits) |
| [S-352 test bars](docs/pillars/P-9-engineering/slices/S-352-test-bars/archive.md) | Three loosened test bars back | `2db70742` batch (4 commits) |
| [S-351 grade cap](docs/pillars/P-2-traversable/slices/S-351-grade-cap/archive.md) | A flooded room's sink within the grade cap | `df5af516` batch (3 commits) |
| [S-348 hanging props](docs/pillars/P-5-look-and-feel/slices/S-348-hanging-props/archive.md) | Ceiling Props hang; columns reach the ceiling | `90823c9a` batch (5 commits) |
| [S-341 climb and slick](docs/pillars/P-3-rof2-eqemu/slices/S-341-climb-and-slick/archive.md) | How stock marks climbs and slick floors | `90823c9a` batch (2 commits) |
| [S-337 floor seam](docs/pillars/P-5-look-and-feel/slices/S-337-floor-seam/archive.md) | No seam between floors of one picture | `90823c9a` batch (5 commits) |
| [S-336 breach break](docs/pillars/P-5-look-and-feel/slices/S-336-breach-break/archive.md) | A breach breaks its host's wall | `90823c9a` batch (9 commits) |
| [S-332 edit pools locks](docs/pillars/P-7-engaging/slices/S-332-edit-pools-locks/archive.md) | Edits add every pool kind; no key behind a panel | `90823c9a` batch (2 commits) |
| [S-330 gate residuals](docs/pillars/P-2-traversable/slices/S-330-gate-residuals/archive.md) | A lava pool keeps an L room's throat joined | `90823c9a` batch (2 commits) |
| [S-329 hidden walls build](docs/pillars/P-7-engaging/slices/S-329-hidden-walls-build/archive.md) | Hidden wall panels, one-way too | `90823c9a` batch (7 commits) |
| [S-328 floor features build](docs/pillars/P-7-engaging/slices/S-328-floor-features-build/archive.md) | Pools of every kind, sunken floors, pits, the lava set | `90823c9a` batch (5 commits) |
| [S-327 race scale build](docs/pillars/P-5-look-and-feel/slices/S-327-race-scale-build/archive.md) | Textures scaled to the builder race | `90823c9a` batch (6 commits) |
| [S-322 real rails](docs/pillars/P-2-traversable/slices/S-322-real-rails/archive.md) | A well's rail with posts and gaps | `90823c9a` batch (2 commits) |
| [S-321 mountain blend](docs/pillars/P-5-look-and-feel/slices/S-321-mountain-blend/archive.md) | Mountain rock laid in its own plane | `90823c9a` batch (3 commits) |
| [S-319 ruin debris fade](docs/pillars/P-5-look-and-feel/slices/S-319-ruin-debris-fade/archive.md) | Ruin debris fades from the door | `90823c9a` batch (4 commits) |
| [S-318 water below doors](docs/pillars/P-2-traversable/slices/S-318-water-below-doors/archive.md) | Water kept below its doors | `90823c9a` batch (17 commits) |
| [S-317 floor variety](docs/pillars/P-5-look-and-feel/slices/S-317-floor-variety/archive.md) | Library floors vary per tile | `90823c9a` batch (5 commits) |
| [S-316 covered halls](docs/pillars/P-5-look-and-feel/slices/S-316-covered-halls/archive.md) | Covered floors carried into halls and stairs | `90823c9a` batch (4 commits) |
| [S-314 breach entry](docs/pillars/P-5-look-and-feel/slices/S-314-breach-entry/archive.md) | A breach entered from its host's door, broken open | `90823c9a` batch (7 commits) |
| [S-308 build ladders](docs/pillars/P-2-traversable/slices/S-308-build-ladders/archive.md) | Ladders chosen, built and climbed | `90823c9a` batch (5 commits) |
| [S-248 jittered ground](docs/pillars/P-5-look-and-feel/slices/S-248-jittered-ground/archive.md) | Ground lines wander off the grid | `90823c9a` batch (3 commits) |
| [S-246 lava pools](docs/pillars/P-5-look-and-feel/slices/S-246-lava-pools/archive.md) | Lava sunk in pools and channels | `90823c9a` batch (6 commits) |
| [S-223 texture control](docs/pillars/P-1-web-app/slices/S-223-texture-control/archive.md) | The page picks a build's textures | `90823c9a` batch (3 commits) |
| [S-217 near districts](docs/pillars/P-7-engaging/slices/S-217-near-districts/archive.md) | An intruding District near its host's floors | `90823c9a` batch (4 commits) |
| [S-140 stair walls](docs/pillars/P-2-traversable/slices/S-140-stair-walls/archive.md) | A turning stair's divider wall and wider lanes | `90823c9a` batch (9 commits) |
| [S-114 raced drops](docs/pillars/P-7-engaging/slices/S-114-raced-drops/archive.md) | Drop returns and race-less stair breaches | `90823c9a` batch (5 commits) |
| [S-112 reroll walls](docs/pillars/P-5-look-and-feel/slices/S-112-reroll-walls/archive.md) | A quick reroll; wall Props move | `90823c9a` batch (4 commits) |
| [S-110 decor scale](docs/pillars/P-5-look-and-feel/slices/S-110-decor-scale/archive.md) | BLOCK tags; decor bands at stock scale | `90823c9a` batch (5 commits) |
| [S-109 props kept](docs/pillars/P-5-look-and-feel/slices/S-109-props-kept/archive.md) | A Prop that cuts floor moves; the warm gives way | `90823c9a` batch (4 commits) |
| [S-106 decor data](docs/pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md) | Props at stock scale; sky read only where there is some | `90823c9a` batch (7 commits) |
| [S-100 shown warm](docs/pillars/P-5-look-and-feel/slices/S-100-shown-warm/archive.md) | A shown build warms its room view | `90823c9a` batch (4 commits) |
| [S-325 hidden walls](docs/pillars/P-7-engaging/slices/S-325-hidden-walls/archive.md) | Hidden walls designed | `c6a48746` batch (3 commits) |
| [S-324 zone line walls](docs/pillars/P-8-world/slices/S-324-zone-line-walls/archive.md) | Stock's invisible zone walls measured | `c6a48746` batch (2 commits) |
| [S-320 floor features](docs/pillars/P-7-engaging/slices/S-320-floor-features/archive.md) | Floor features designed | `c6a48746` batch (2 commits) |
| [S-315 race texture scale](docs/pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/archive.md) | Texture scale by race designed | `c6a48746` batch (2 commits) |
| [S-313 race homes data](docs/pillars/P-1-web-app/slices/S-313-race-homes-data/archive.md) | Race homes as rule data | `c6a48746` batch (1 commits) |
| [S-312 village words](docs/pillars/P-1-web-app/slices/S-312-village-words/archive.md) | A village in open country is a wilderness | `c6a48746` batch (4 commits) |
| [S-311 whole tile rooms](docs/pillars/P-5-look-and-feel/slices/S-311-whole-tile-rooms/archive.md) | Built rooms in whole tiles | `c6a48746` batch (6 commits) |
| [S-310 edit dug climbs](docs/pillars/P-2-traversable/slices/S-310-edit-dug-climbs/archive.md) | Short edit climbs dug | `c6a48746` batch (2 commits) |
| [S-309 district labels fit](docs/pillars/P-4-true-layout/slices/S-309-district-labels-fit/archive.md) | District labels fit their regions | `c6a48746` batch (2 commits) |
| [S-307 mine door](docs/pillars/P-3-rof2-eqemu/slices/S-307-mine-door/archive.md) | A mine's own wide door | `8282fca7` batch (3 commits) |
| [S-306 edit stair pits](docs/pillars/P-2-traversable/slices/S-306-edit-stair-pits/archive.md) | Edit-added stairs dug as pits | `8282fca7` batch (2 commits) |
| [S-305 zone row sky](docs/pillars/P-3-rof2-eqemu/slices/S-305-zone-row-sky/archive.md) | Zone row type, sky, fog and clip | `8282fca7` batch (2 commits) |
| [S-304 dug straight ramp](docs/pillars/P-2-traversable/slices/S-304-dug-straight-ramp/archive.md) | A digging race's short climb is dug | `8282fca7` batch (2 commits) |
| [S-303 small region labels](docs/pillars/P-4-true-layout/slices/S-303-small-region-labels/archive.md) | District labels fit small regions | `9263ff64` batch (2 commits) |
| [S-302 ladder wood](docs/pillars/P-2-traversable/slices/S-302-ladder-wood/archive.md) | Ladders in the zone's wood | `9263ff64` batch (2 commits) |
| [S-301 door sill](docs/pillars/P-5-look-and-feel/slices/S-301-door-sill/archive.md) | A sill where the tile grid changes | `9263ff64` batch (6 commits) |
| [S-300 fast seam check](docs/pillars/P-5-look-and-feel/slices/S-300-fast-seam-check/archive.md) | Seam check in numpy | `9263ff64` batch (2 commits) |
| [S-299 seat count low](docs/pillars/P-7-engaging/slices/S-299-seat-count-low/archive.md) | Seat count sees later links | `90db38d5` batch (2 commits) |
| [S-298 seam report cost](docs/pillars/P-5-look-and-feel/slices/S-298-seam-report-cost/archive.md) | Seam report reuses the mesh | `90db38d5` batch (2 commits) |
| [S-297 outdoor seams](docs/pillars/P-5-look-and-feel/slices/S-297-outdoor-seams/archive.md) | Outdoor dungeons report floor seams | `90db38d5` batch (3 commits) |
| [S-296 corridor floor grid](docs/pillars/P-5-look-and-feel/slices/S-296-corridor-floor-grid/archive.md) | Corridor tiles run on from the room | `90db38d5` batch (4 commits) |
| [S-295 seat count judge](docs/pillars/P-7-engaging/slices/S-295-seat-count-judge/archive.md) | Seat count asks the conflict judge | `0d4c9e78` batch (3 commits) |
| [S-294 sweep floor seams](docs/pillars/P-5-look-and-feel/slices/S-294-sweep-floor-seams/archive.md) | Sweeps report floor seams | `0d4c9e78` batch (2 commits) |
| [S-293 rebuild keeps edits](docs/pillars/P-6-iterative-feedback/slices/S-293-rebuild-keeps-edits/archive.md) | A seed rebuild keeps an edit | `0d4c9e78` batch (2 commits) |
| [S-292 room floor grid](docs/pillars/P-5-look-and-feel/slices/S-292-room-floor-grid/archive.md) | Floor tiles whole at the walls | `0d4c9e78` batch (3 commits) |
| [S-291 seam gate](docs/pillars/P-5-look-and-feel/slices/S-291-seam-gate/archive.md) | Floor seam check in the analyzer | `375f5ffe` batch (2 commits) |
| [S-290 district seams](docs/pillars/P-5-look-and-feel/slices/S-290-district-seams/archive.md) | District wall seams on their doors | `375f5ffe` batch (3 commits) |
| [S-289 earth recipe](docs/pillars/P-5-look-and-feel/slices/S-289-earth-recipe/archive.md) | Packed earth in recipe mode | `375f5ffe` batch (2 commits) |
| [S-288 band depth](docs/pillars/P-5-look-and-feel/slices/S-288-band-depth/archive.md) | Covered bands near stock depth | `375f5ffe` batch (3 commits) |
| [S-287 seed 2011 link](docs/pillars/P-7-engaging/slices/S-287-seed-2011-link/archive.md) | Seed 2011's link measured as a limit | `2b68979b` batch (1 commit) |
| [S-286 mixed seams](docs/pillars/P-5-look-and-feel/slices/S-286-mixed-seams/archive.md) | Wall seams on their doors in mixed-style zones | `2b68979b` batch (2 commits) |
| [S-285 covered modes](docs/pillars/P-5-look-and-feel/slices/S-285-covered-modes/archive.md) | Covered floors in recipe mode and the manifest | `2b68979b` batch (3 commits) |
| [S-284 cover causes](docs/pillars/P-5-look-and-feel/slices/S-284-cover-causes/archive.md) | Collapse patches, two-row bands, a seam check | `2b68979b` batch (5 commits) |
| [S-283 wild vertices](docs/pillars/P-5-look-and-feel/slices/S-283-wild-vertices/archive.md) | No unused vertices in wilderness TERs | `f69282ff` batch (3 commits) |
| [S-282 cap as built](docs/pillars/P-7-engaging/slices/S-282-cap-as-built/archive.md) | Stair cap holds on the finished zone; seats count their Threshold | `f69282ff` batch (3 commits) |
| [S-280 wall seams](docs/pillars/P-5-look-and-feel/slices/S-280-wall-seams/archive.md) | Wall seams measured on their door lines | `65a1bb50` batch (2 commits) |
| [S-279 stair tier cap](docs/pillars/P-7-engaging/slices/S-279-stair-tier-cap/archive.md) | Stair breaches near their climb's length | `65a1bb50` batch (2 commits) |
| [S-278 material kinds](docs/pillars/P-5-look-and-feel/slices/S-278-material-kinds/archive.md) | Blends join natural to natural; caused transitions designed | `65a1bb50` batch (3 commits) |
| [S-277 blend readout](docs/pillars/P-5-look-and-feel/slices/S-277-blend-readout/archive.md) | The readout names a blend's textures | `621796e9` batch (2 commits) |
| [S-276 own threshold](docs/pillars/P-7-engaging/slices/S-276-own-threshold/archive.md) | Seat count measured; waits on a stair-tier cap | `621796e9` batch (1 commit) |
| [S-275 notch copies](docs/pillars/P-5-look-and-feel/slices/S-275-notch-copies/archive.md) | No unused vertices in an outdoor dungeon TER | `621796e9` batch (2 commits) |
| [S-274 path blends](docs/pillars/P-5-look-and-feel/slices/S-274-path-blends/archive.md) | Ground fades into the zone line's road | `621796e9` batch (3 commits) |
| [S-273 seat detours](docs/pillars/P-7-engaging/slices/S-273-seat-detours/archive.md) | No breach lost to a shared host (measured) | `2edd8533` batch (1 commit) |
| [S-272 blend edges](docs/pillars/P-5-look-and-feel/slices/S-272-blend-edges/archive.md) | Blends listed by mode, cut hard at walls | `2edd8533` batch (4 commits) |
| [S-271 host blend](docs/pillars/P-5-look-and-feel/slices/S-271-host-blend/archive.md) | Outdoor dungeon hosts blend their ground | `2edd8533` batch (2 commits) |
| [S-270 relax residual](docs/pillars/P-2-traversable/slices/S-270-relax-residual/archive.md) | No rounding past the grade cap | `43fb4add` batch (4 commits) |
| [S-269 scarp ends](docs/pillars/P-5-look-and-feel/slices/S-269-scarp-ends/archive.md) | Scarp ends step down without a sheer drop | `43fb4add` batch (2 commits) |
| [S-267 points by place](docs/pillars/P-5-look-and-feel/slices/S-267-points-by-place/archive.md) | World points drawn by place | `20684bc1` batch (4 commits) |
| [S-266 scarp notches](docs/pillars/P-5-look-and-feel/slices/S-266-scarp-notches/archive.md) | Scarp backs meet the hill without notches | `20684bc1` batch (2 commits) |
| [S-265 inside bends](docs/pillars/P-2-traversable/slices/S-265-inside-bends/archive.md) | Bends capped by their inner edge | `20684bc1` batch (2 commits) |
| [S-264 door rows](docs/pillars/P-3-rof2-eqemu/slices/S-264-door-rows/archive.md) | SQL door rows centred on the cut | `20684bc1` batch (2 commits) |
| [S-263 door cuts](docs/pillars/P-5-look-and-feel/slices/S-263-door-cuts/archive.md) | Doors cut where their corridor crosses | `fdf1d52b` batch (3 commits) |
| [S-262 scarp edges](docs/pillars/P-5-look-and-feel/slices/S-262-scarp-edges/archive.md) | Scarp cliffs wander off the grid | `fdf1d52b` batch (2 commits) |
| [S-261 sites by place](docs/pillars/P-5-look-and-feel/slices/S-261-sites-by-place/archive.md) | A local terrain edit moves only nearby Sites | `fdf1d52b` batch (5 commits) |
| [S-260 ramp runs](docs/pillars/P-2-traversable/slices/S-260-ramp-runs/archive.md) | Grade caps read the built run; bridge decks start at the wall plane | `fdf1d52b` batch (3 commits) |
| [S-259 kobold paths](docs/pillars/P-2-traversable/slices/S-259-kobold-paths/archive.md) | Small races' pit paths vary in width | `971bdaef` batch (2 commits) |
| [S-258 local redraw](docs/pillars/P-5-look-and-feel/slices/S-258-local-redraw/archive.md) | A local terrain edit stays local | `971bdaef` batch (4 commits) |
| [S-257 grass pictures](docs/pillars/P-5-look-and-feel/slices/S-257-grass-pictures/archive.md) | Dry grass gets its own look | `971bdaef` batch (2 commits) |
| [S-256 door joins](docs/pillars/P-5-look-and-feel/slices/S-256-door-joins/archive.md) | Corridor walls, ceilings and slopes begin at the wall plane | `971bdaef` batch (5 commits) |
| [S-255 narrow clamp](docs/pillars/P-6-iterative-feedback/slices/S-255-narrow-clamp/archive.md) | A narrow clamps to its lava pool | `4d64990e` batch (2 commits) |
| [S-254 region edges](docs/pillars/P-5-look-and-feel/slices/S-254-region-edges/archive.md) | Wilderness region edges wander off the grid | `4d64990e` batch (6 commits) |
| [S-253 lava light](docs/pillars/P-1-web-app/slices/S-253-lava-light/archive.md) | A lava pool lights its pit in the preview | `4d64990e` batch (2 commits) |
| [S-252 floor joins](docs/pillars/P-5-look-and-feel/slices/S-252-floor-joins/archive.md) | Corridor floors end at the wall plane; lava beds join their sides | `4d64990e` batch (3 commits) |
| [S-251 glowing lava](docs/pillars/P-5-look-and-feel/slices/S-251-glowing-lava/archive.md) | Lava glows in the preview | `1df01e3e` batch (2 commits) |
| [S-250 resize regions](docs/pillars/P-6-iterative-feedback/slices/S-250-resize-regions/archive.md) | A resize carries a room's water and lava | `1df01e3e` batch (2 commits) |
| [S-249 door-line seams](docs/pillars/P-5-look-and-feel/slices/S-249-door-line-seams/archive.md) | Floor texture changes on the door line: 68 % to 94 % | `1df01e3e` batch (2 commits) |
| [S-247 texture transitions](docs/pillars/P-5-look-and-feel/slices/S-247-texture-transitions/archive.md) | Stock texture transitions surveyed; a design per kind of edge | `92df35ba` batch (2 commits) |
| [S-245 giant third link](docs/pillars/P-7-engaging/slices/S-245-giant-third-link/archive.md) | A stair breach gives way to one on a shared Level: seed 2016's 269.5 u stair under 20 u | `92df35ba` batch (2 commits) |
| [S-244 grid batch](docs/pillars/P-9-engineering/slices/S-244-grid-batch/archive.md) | One grid call for every room measured and dropped: no gain | `4cdcfc57` batch (1 commit) |
| [S-243 texture labels](docs/pillars/P-1-web-app/slices/S-243-texture-labels/archive.md) | The Textures labels say what each mode draws | `4cdcfc57` batch (2 commits) |
| [S-236 seat cap](docs/pillars/P-7-engaging/slices/S-236-seat-cap/archive.md) | A seat counts the breaches the cap allows: seed 2005's 253 u stair a 4 u ramp | `4cdcfc57` batch (2 commits) |
| [S-241 library default](docs/pillars/P-5-look-and-feel/slices/S-241-library-default/archive.md) | Every zone draws Kenney's textures by default | `2c4d21f8` batch (2 commits) |
| [S-240 ladders](docs/pillars/P-2-traversable/slices/S-240-ladders/archive.md) | Stock ladders surveyed: climbed by the model's mark, not a ramp; a design for ours | `2c4d21f8` batch (2 commits) |
| [S-239 uneven pits](docs/pillars/P-2-traversable/slices/S-239-uneven-pits/archive.md) | Pit ramps dug unevenly: oval, their paths narrowing along the climb | `2c4d21f8` batch (2 commits) |
| [S-238 texture record](docs/pillars/P-1-web-app/slices/S-238-texture-record/archive.md) | A build records the texture mode that drew it; a CLI build saves its request | `2c4d21f8` batch (2 commits) |
| [S-237 convex spans](docs/pillars/P-9-engineering/slices/S-237-convex-spans/archive.md) | Convex spans measured and dropped: same answers, no gain | `2c4d21f8` batch (1 commit) |
| [S-219 library textures](docs/pillars/P-5-look-and-feel/slices/S-219-library-textures/archive.md) | Kenney's CC0 retro textures draw the wilderness by default and any zone on request | `33bbeb0b` batch (4 commits) |
| [S-218 pit ramps](docs/pillars/P-2-traversable/slices/S-218-pit-ramps/archive.md) | A digging race climbs by a dug spiral pit ramp, not a stair tower | `33bbeb0b` batch (5 commits) |
| [S-235 tree coverage](docs/pillars/P-9-engineering/slices/S-235-tree-coverage/archive.md) | Opening probe cached by model: a repeat tree check 0.36 to 0.30 s | `6dfe1554` batch (2 commits) |
| [S-234 grid clear](docs/pillars/P-9-engineering/slices/S-234-grid-clear/archive.md) | Grid clear in a body's-radius window: feature check 104 to 89 ms | `6dfe1554` batch (2 commits) |
| [S-233 railed stock](docs/pillars/P-2-traversable/slices/S-233-railed-stock/archive.md) | Stock's railed wells measured: a railed well stays whole | `6dfe1554` batch (2 commits) |
| [S-232 seat under levels](docs/pillars/P-7-engaging/slices/S-232-seat-under-levels/archive.md) | A seat may stand under another Level's rooms: seed 2034's 610 u stair to 94 u | `6dfe1554` batch (3 commits) |
| [S-231 pit gap](docs/pillars/P-2-traversable/slices/S-231-pit-gap/archive.md) | A lowered Level keeps the conflict pass's reroutes: seed 2016's pit closed | `4606bc31` batch (2 commits) |
| [S-230 grid contains](docs/pillars/P-9-engineering/slices/S-230-grid-contains/archive.md) | Grid containment by row spans: feature check 125 to 103 ms | `4606bc31` batch (2 commits) |
| [S-229 texture reach](docs/pillars/P-1-web-app/slices/S-229-texture-reach/archive.md) | Textures from Describe mode and the CLI, named in the readout | `4606bc31` batch (2 commits) |
| [S-228 corr 5 seam](docs/pillars/P-2-traversable/slices/S-228-corr5-seam/archive.md) | A split corridor's pieces meet exactly: seed 2003 closed | `4606bc31` batch (2 commits) |
| [S-227 near seats](docs/pillars/P-7-engaging/slices/S-227-near-seats/archive.md) | An intruder seated by near floors: seed 2023's 444 u stairs to 186 u | `4606bc31` batch (3 commits) |
| [S-226 shared levels](docs/pillars/P-7-engaging/slices/S-226-shared-levels/archive.md) | An intruder's unheld Levels climb its own storeys; near breaches first: seed 2027 241 to 55 u | `968bcd25` batch (3 commits) |
| [S-222 dense trees](docs/pillars/P-9-engineering/slices/S-222-dense-trees/archive.md) | Footprint check labels the ground by its runs: 0.55 to 0.38 s a call | `33bbeb0b` batch (2 commits) |
| [S-221 feature check](docs/pillars/P-9-engineering/slices/S-221-feature-check/archive.md) | Feature check reads corners only at diagonal necks: 224 to 126 ms | `33bbeb0b` batch (2 commits) |
| [S-220 last narrows](docs/pillars/P-6-iterative-feedback/slices/S-220-last-narrows/archive.md) | A bent ramp's jog and a Bridge's hall free two narrows; the rest say why | `33bbeb0b` batch (2 commits) |
| [S-216 big race wells](docs/pillars/P-2-traversable/slices/S-216-big-race-wells/archive.md) | Why big races' wells never open: the corridor height, not the flight | `3b1e7d2b` batch (2 commits) |
| [S-215 batched contains](docs/pillars/P-9-engineering/slices/S-215-batched-contains/archive.md) | One batched contains for a run's rooms: room pass 77 to 58 ms | `3b1e7d2b` batch (2 commits) |
| [S-214 unstacked cap](docs/pillars/P-7-engaging/slices/S-214-unstacked-cap/archive.md) | A District link's stair takes a route within the hall cap first: no cap refusals | `3b1e7d2b` batch (3 commits) |
| [S-213 narrow speed](docs/pillars/P-6-iterative-feedback/slices/S-213-narrow-speed/archive.md) | A narrow's slide search copies only what a try moves: worst 42 to 2 s | `3b1e7d2b` batch (2 commits) |
| [S-212 room faces](docs/pillars/P-9-engineering/slices/S-212-room-faces/archive.md) | Room faces from centroids sorted once: room pass 97 to 80 ms | `da24eab6` batch (2 commits) |
| [S-211 tree tests](docs/pillars/P-9-engineering/slices/S-211-tree-tests/archive.md) | Footprint check labels the ground once: 0.73 to 0.49 s a call | `da24eab6` batch (2 commits) |
| [S-210 water by type](docs/pillars/P-2-traversable/slices/S-210-water-by-type/archive.md) | EQTZ water by its type: 119 of 119 server boxes | `da24eab6` batch (2 commits) |
| [S-209 far doors](docs/pillars/P-6-iterative-feedback/slices/S-209-far-doors/archive.md) | Narrows slide a far door part way: clamped 10 to 4 | `da24eab6` batch (2 commits) |
| [S-208 judge hall cap](docs/pillars/P-7-engaging/slices/S-208-judge-hall-cap/archive.md) | The breach judge sees the hall cap: seed 2002 keeps 3+3 links | `da24eab6` batch (2 commits) |
| [S-207 U hall doors](docs/pillars/P-6-iterative-feedback/slices/S-207-u-hall-doors/archive.md) | Narrows slide a U or Z hall whole: clamped 12 to 10 | `00cbfaa3` batch (2 commits) |
| [S-206 EQTZ water](docs/pillars/P-2-traversable/slices/S-206-eqtz-water/archive.md) | EQTZ water matches the server's maps: 119 of 119 boxes | `00cbfaa3` batch (2 commits) |
| [S-205 tree cost 3](docs/pillars/P-9-engineering/slices/S-205-tree-cost-3/archive.md) | A finding: row spans don't pay for dense trees | `00cbfaa3` batch (1 commit) |
| [S-204 outline speed 4](docs/pillars/P-9-engineering/slices/S-204-outline-speed-4/archive.md) | Rough gate checks 0.70 to 0.59 s, identical | `00cbfaa3` batch (2 commits) |
| [S-203 breach stair bound](docs/pillars/P-7-engaging/slices/S-203-breach-stair-bound/archive.md) | Breach stairs laid within their bound as built first: over-bound 514 to 351 | `00cbfaa3` batch (2 commits) |
| [S-202 survey reach](docs/pillars/P-2-traversable/slices/S-202-survey-reach/archive.md) | stair_survey counts only reached stairs: 1236 to 847 | `00cbfaa3` batch (2 commits) |
| [S-201 reachable stairs](docs/pillars/P-2-traversable/slices/S-201-reachable-stairs/archive.md) | The well survey counts only stairs a player reaches: EQTZ stairs 77 to 29 | `41bfb667` batch (2 commits) |
| [S-200 survey roofs](docs/pillars/P-2-traversable/slices/S-200-survey-roofs/archive.md) | stair_survey judges each EQTZ stair by its roof: 1016 to 1236 stairs | `41bfb667` batch (2 commits) |
| [S-199 outdoor layouts](docs/pillars/P-9-engineering/slices/S-199-outdoor-layouts/archive.md) | A finding: outdoor lay-outs have no answer to reuse; P-9-63 stays open | `41bfb667` batch (2 commits) |
| [S-198 replay words](docs/pillars/P-6-iterative-feedback/slices/S-198-replay-words/archive.md) | Replay warnings read as plain words | `41bfb667` batch (2 commits) |
| [S-197 both doors](docs/pillars/P-6-iterative-feedback/slices/S-197-both-doors/archive.md) | Narrows slide a straight hall whole and each door in turn: clamped 25 to 12 | `41bfb667` batch (2 commits) |
| [S-196 reroute cost](docs/pillars/P-7-engaging/slices/S-196-reroute-cost/archive.md) | Rerouting plans routes to its pick; `well_drop` slowdown fixed: short zones 14.2 to 1.67 s a build, identical | `41bfb667` batch (3 commits) |
| [S-195 shaft config](docs/pillars/P-9-engineering/slices/S-195-shaft-config/archive.md) | Shaft tests alone 101 to 60 s | `749ff71e` batch (2 commits) |
| [S-194 roofed stairs](docs/pillars/P-2-traversable/slices/S-194-roofed-stairs/archive.md) | Stock stairs judged one by one by their roof | `749ff71e` batch (3 commits) |
| [S-193 safe wells](docs/pillars/P-2-traversable/slices/S-193-safe-wells/archive.md) | Open wells within a safe fall (9.5 u) | `749ff71e` batch (3 commits) |
| [S-192 moved loop note](docs/pillars/P-6-iterative-feedback/slices/S-192-moved-loop-note/archive.md) | A moved hill loop is a version warning | `749ff71e` batch (2 commits) |
| [S-191 door slide](docs/pillars/P-6-iterative-feedback/slices/S-191-door-slide/archive.md) | Narrows slide a door back onto its wall: clamped 42 to 25 | `749ff71e` batch (2 commits) |
| [S-190 wide seat cost](docs/pillars/P-7-engaging/slices/S-190-wide-seat-cost/archive.md) | Zones short of a breach 3.81 to 1.47 s a build, identical | `749ff71e` batch (2 commits) |
| [S-189 narrow clash](docs/pillars/P-6-iterative-feedback/slices/S-189-narrow-clash/archive.md) | A narrow slides a door clear of another hall | `d4904798` batch (2 commits) |
| [S-188 tree cost 2](docs/pillars/P-9-engineering/slices/S-188-tree-cost-2/archive.md) | Dense trees' coverage 1.69 to 1.49 s, identical | `d4904798` batch (2 commits) |
| [S-187 breach leftovers 4](docs/pillars/P-7-engaging/slices/S-187-breach-leftovers-4/archive.md) | Intrusion pairs with no breach 35 to 26 | `d4904798` batch (3 commits) |
| [S-186 outline speed 3](docs/pillars/P-9-engineering/slices/S-186-outline-speed-3/archive.md) | Outline checks 0.83 to 0.70 s, identical | `d4904798` batch (2 commits) |
| [S-185 text zones](docs/pillars/P-2-traversable/slices/S-185-text-zones/archive.md) | The EQTZ zones read: 53 of 53 | `d4904798` batch (3 commits) |
| [S-184 loop replay](docs/pillars/P-6-iterative-feedback/slices/S-184-loop-replay/archive.md) | A hill loop survives a replan | `d4904798` batch (3 commits) |
| [S-183 shaft sweep](docs/pillars/P-9-engineering/slices/S-183-shaft-sweep/archive.md) | Shaft tests alone 139 to 106 s | `b33cb97f` batch (2 commits) |
| [S-182 flat steps](docs/pillars/P-2-traversable/slices/S-182-flat-steps/archive.md) | The stair survey finishes on thenest | `b33cb97f` batch (2 commits) |
| [S-181 resize note](docs/pillars/P-6-iterative-feedback/slices/S-181-resize-note/archive.md) | A resize a hair under the ask reads as full | `b33cb97f` batch (2 commits) |
| [S-180 hill loops](docs/pillars/P-6-iterative-feedback/slices/S-180-hill-loops/archive.md) | More loops under a hill: refusals 5 to 0 | `b33cb97f` batch (2 commits) |
| [S-179 seat speed 2](docs/pillars/P-9-engineering/slices/S-179-seat-speed-2/archive.md) | Seating intruders 165 to 51 ms a build, identical | `b33cb97f` batch (2 commits) |
| [S-178 built wells](docs/pillars/P-2-traversable/slices/S-178-built-wells/archive.md) | Stair wells walled, railed or open at stock's share | `b33cb97f` batch (2 commits) |
| [S-177 open wells](docs/pillars/P-2-traversable/slices/S-177-open-wells/archive.md) | Stock stair wells: 66% walled, 9% railed, 26% open | `08ba3824` batch (2 commits) |
| [S-176 tree cost](docs/pillars/P-9-engineering/slices/S-176-tree-cost/archive.md) | Dense trees' coverage 2.24 to 1.69 s, identical | `08ba3824` batch (2 commits) |
| [S-175 outdoor room edits](docs/pillars/P-6-iterative-feedback/slices/S-175-outdoor-room-edits/archive.md) | Room edits under a hill: refusals 94 to 71, each named | `08ba3824` batch (2 commits) |
| [S-174 District hulls](docs/pillars/P-4-true-layout/slices/S-174-district-hulls/archive.md) | District regions apart and labels off the legend (fixed by steps 31 and 67) | `08ba3824` batch (1 commit) |
| [S-173 theme doors](docs/pillars/P-3-rof2-eqemu/slices/S-173-theme-doors/archive.md) | Wide doorways take a door of their own theme | `08ba3824` batch (2 commits) |
| [S-172 separate speed](docs/pillars/P-9-engineering/slices/S-172-separate-speed/archive.md) | Separating rooms 73 to 14 ms a build, identical | `08ba3824` batch (2 commits) |
| [S-171 door width](docs/pillars/P-3-rof2-eqemu/slices/S-171-door-width/archive.md) | No door scaled past 4x its model: widest 660 to 330 | `2f9e8aea` batch (2 commits) |
| [S-170 failed trace](docs/pillars/P-4-true-layout/slices/S-170-failed-trace/archive.md) | A failed trace keeps its layers (fixed by step 45) | `2f9e8aea` batch (1 commit) |
| [S-169 Threshold door](docs/pillars/P-7-engaging/slices/S-169-threshold-door/archive.md) | Halls and Threshold doors moved for a breach: 41 to 35 | `2f9e8aea` batch (2 commits) |
| [S-168 room layout speed](docs/pillars/P-9-engineering/slices/S-168-room-layout-speed/archive.md) | Room layouts' wall bands and paths faster, identical | `2f9e8aea` batch (2 commits) |
| [S-167 lone cuts](docs/pillars/P-5-look-and-feel/slices/S-167-lone-cuts/archive.md) | A Prop that cuts floor moves, not drops: 4 of 4 | `2f9e8aea` batch (2 commits) |
| [S-166 real cuts](docs/pillars/P-5-look-and-feel/slices/S-166-real-cuts/archive.md) | No real cut by a stacked or Group Prop in 1362 builds | `751c3811` batch (2 commits) |
| [S-165 add room reach](docs/pillars/P-6-iterative-feedback/slices/S-165-add-room-reach/archive.md) | Rooms added by Z and ramped halls: refused 9 to 7 of 36 | `751c3811` batch (2 commits) |
| [S-164 stacked Districts](docs/pillars/P-4-true-layout/slices/S-164-stacked-districts/archive.md) | An upper District keeps its stacked room's edge | `751c3811` batch (2 commits) |
| [S-163 outline speed 2](docs/pillars/P-9-engineering/slices/S-163-outline-speed-2/archive.md) | The rough gate's outline checks 0.83 to 0.61 s | `751c3811` batch (2 commits) |
| [S-162 seat speed](docs/pillars/P-9-engineering/slices/S-162-seat-speed/archive.md) | Seating intruders 5.0 to 1.9 s | `751c3811` batch (2 commits) |
| [S-161 District sync](docs/pillars/P-6-iterative-feedback/slices/S-161-district-sync/archive.md) | District and depth records after room edits proven | `095e9248` batch (2 commits) |
| [S-160 depth numbers](docs/pillars/P-4-true-layout/slices/S-160-depth-numbers/archive.md) | Depth numbers keep apart: overlaps 806 to 0 | `095e9248` batch (2 commits) |
| [S-159 conflicts speed](docs/pillars/P-9-engineering/slices/S-159-conflicts-speed/archive.md) | The rough gate's corridor conflicts 0.66 to 0.09 s | `095e9248` batch (2 commits) |
| [S-158 spiral speed](docs/pillars/P-9-engineering/slices/S-158-spiral-speed/archive.md) | Spiral clearance checks vectorised: 11.4 to 2.7 s | `095e9248` batch (2 commits) |
| [S-156 far end](docs/pillars/P-5-look-and-feel/slices/S-156-far-end/archive.md) | A far end away from the doors toward the entrance | `d3cb5b54` batch (2 commits) |
| [S-155 room labels](docs/pillars/P-4-true-layout/slices/S-155-room-labels/archive.md) | A room's labels stack apart: overlaps 97444 to 806 | `d3cb5b54` batch (2 commits) |
| [S-157 walk surface speed](docs/pillars/P-9-engineering/slices/S-157-walk-surface-speed/archive.md) | The rough gate's walk surface 1.56 to 0.74 s | `d3cb5b54` batch (2 commits) |
| [S-154 judge cost](docs/pillars/P-9-engineering/slices/S-154-judge-cost/archive.md) | Stair plans cached per draw: layouts about twice as fast, identical | `d3cb5b54` batch (2 commits) |
| [S-153 continuity speed](docs/pillars/P-9-engineering/slices/S-153-continuity-speed/archive.md) | The rough gate's corridor continuity 1.39 to 0.93 s | `a5b57c39` batch (2 commits) |
| [S-152 labels apart](docs/pillars/P-4-true-layout/slices/S-152-labels-apart/archive.md) | District labels keep off every other map label | `a5b57c39` batch (3 commits) |
| [S-151 entrance door](docs/pillars/P-5-look-and-feel/slices/S-151-entrance-door/archive.md) | A POI faces the door toward the entrance | `a5b57c39` batch (2 commits) |
| [S-150 breach walls](docs/pillars/P-7-engaging/slices/S-150-breach-walls/archive.md) | Detour breaches out of other walls: no-breach pairs 66 to 41 | `a5b57c39` batch (3 commits) |
| [S-149 breach leftovers](docs/pillars/P-7-engaging/slices/S-149-breach-leftovers/archive.md) | Breaches judged against the passes after: no-breach pairs 93 to 66 | `943f9eea` batch (4 commits) |
| [S-148 POI way in](docs/pillars/P-5-look-and-feel/slices/S-148-poi-way-in/archive.md) | A POI faces the door nearest it | `943f9eea` batch (2 commits) |
| [S-147 timing flake](docs/pillars/P-9-engineering/slices/S-147-timing-flake/archive.md) | The Y7 texture cost test measures CPU time, not load | `943f9eea` batch (2 commits) |
| [S-146 breach bound](docs/pillars/P-7-engaging/slices/S-146-breach-bound/archive.md) | One breach bound: no-breach pairs 110 to 93 | `3cd69202` batch (2 commits) |
| [S-145 odd room decor](docs/pillars/P-5-look-and-feel/slices/S-145-odd-room-decor/archive.md) | Light sets mirror in octagons; an altar on a walkway is dressed | `3cd69202` batch (3 commits) |
| [S-144 shaft test split](docs/pillars/P-9-engineering/slices/S-144-shaft-test-split/archive.md) | The shaft sweep's longest piece 577 to 178 s | `3cd69202` batch (2 commits) |
| [S-142 seat heights](docs/pillars/P-7-engaging/slices/S-142-seat-heights/archive.md) | Intruders re-seated on floor heights: no-breach pairs 153 to 111 | `4f5448a0` batch (2 commits) |
| [S-141 site band split](docs/pillars/P-9-engineering/slices/S-141-site-band-split/archive.md) | The band test no longer holds the run (1078 to 72 s) | `4f5448a0` batch (2 commits) |
| [S-143 stairwell band](docs/pillars/P-2-traversable/slices/S-143-stairwell-band/archive.md) | A water column judged at its own band | `4f5448a0` batch (2 commits) |
| [S-136 column count](docs/pillars/P-2-traversable/slices/S-136-column-count/archive.md) | Water columns 77 to 78; the rest lost to plan changes | `4f5448a0` batch (5 commits) |
| [S-138 outline speed](docs/pillars/P-9-engineering/slices/S-138-outline-speed/archive.md) | Outline checks 4.92 to 1.79 s, verdicts identical | `b4342a7c` batch (2 commits) |
| [S-137 hand-count down](docs/pillars/P-2-traversable/slices/S-137-handcount-down/archive.md) | A hand-count stair's full headroom walked down, asked by the gate | `b4342a7c` batch (4 commits) |
| [S-135 shared builds](docs/pillars/P-9-engineering/slices/S-135-shared-builds/archive.md) | Repeated test builds measured at 2.6 %; a build log and the reuse rule | `b4342a7c` batch (4 commits) |
| [S-133 race-less seats](docs/pillars/P-7-engaging/slices/S-133-raceless-seats/archive.md) | Race-less intruders seated: pairs with no breach 242 to 153 | `b4342a7c` batch (5 commits) |
| [S-134 level groups](docs/pillars/P-2-traversable/slices/S-134-level-groups/archive.md) | Level groups enter over a stair first; the entrance's group sinks (358 of 566) | `12ebdf8e` batch (3 commits) |
| [S-132 adjacency speed](docs/pillars/P-9-engineering/slices/S-132-adjacency-speed/archive.md) | Rough gate 15.2 to 9.5 s over five 30-room seeds, verdicts identical | `12ebdf8e` batch (3 commits) |
| [S-131 stair share](docs/pillars/P-2-traversable/slices/S-131-stair-share/archive.md) | Spirals near stock's 7 %; the gate asks a planned stair for full headroom both ways | `12ebdf8e` batch (4 commits) |
| [S-130 gate failures](docs/pillars/P-2-traversable/slices/S-130-gate-failures/archive.md) | A stacked stairwell keeps off its own legs and rooms; four failing builds pass | `12ebdf8e` batch (3 commits) |
| [S-120 breach marks](docs/pillars/P-7-engaging/slices/S-120-breach-marks/archive.md) | One hall bound for seating and breaches, seated on final sizes: pairs with no breach 272 to 241; Threshold returns marked as both | `cbbec24e` batch |
| [S-129 city words](docs/pillars/P-1-web-app/slices/S-129-city-words/archive.md) | "a city in the forest" plans a city | `cbbec24e` batch (2 commits) |
| [S-128 level partners](docs/pillars/P-2-traversable/slices/S-128-level-partners/archive.md) | `level` partners keep their sink together (352 of 566) | `cbbec24e` batch (2 commits) |
| [S-127 gate speed](docs/pillars/P-9-engineering/slices/S-127-gate-speed/archive.md) | Corridor continuity about seven times faster; trees a little cheaper; output identical | `cbbec24e` batch (4 commits) |
| [S-118 stair towers](docs/pillars/P-2-traversable/slices/S-118-stair-towers/archive.md) | Long climbs are stair towers turning at each landing; the user: "stair towers look great" | `352436d0` batch (12 commits) |
| [S-124 stacked sinks](docs/pillars/P-2-traversable/slices/S-124-stacked-sinks/archive.md) | Graph builds keep a room's sink about as often as classic ones; P-2-4's residuals pinned | `352436d0` batch (5 commits) |
| [S-123 prompt words](docs/pillars/P-1-web-app/slices/S-123-prompt-words/archive.md) | "a crypt in the jungle" plans an outdoor dungeon; hub, loop and kin choose the layout | `352436d0` batch (4 commits) |
| [S-122 build speed](docs/pillars/P-9-engineering/slices/S-122-build-speed/archive.md) | Trees' coverage and placement cheaper; the rough seam test halved; output identical | `352436d0` batch (3 commits) |
| [S-121 cut moves](docs/pillars/P-5-look-and-feel/slices/S-121-cut-moves/archive.md) | Stacked and Group Props move before they drop; a moving reroll judged on the room's floor | `352436d0` batch (3 commits) |
| [S-119 stock bands](docs/pillars/P-5-look-and-feel/slices/S-119-stock-bands/archive.md) | Decor bands and catalogue fields read with the corrected survey; city lights down | `352436d0` batch (2 commits) |
| [S-116 elevation bias](docs/pillars/P-2-traversable/slices/S-116-elevation-bias/archive.md) | A room's sink or raise survives elevation (276 of 589); a real three-layer stair pinned | `2fb6152e` batch (4 commits) |
| [S-115 landscape words](docs/pillars/P-1-web-app/slices/S-115-landscape-words/archive.md) | "a hilly plain" plans a wilderness; no dungeon or city prompt moved | `2fb6152e` batch (2 commits) |
| [S-113 draw speed](docs/pillars/P-9-engineering/slices/S-113-draw-speed/archive.md) | Trees' coverage, placement and GLB node cheaper; rough rooms 50 to 45 ms; output identical | `2fb6152e` batch (3 commits) |
| [S-111 altars and refusal](docs/pillars/P-7-engaging/slices/S-111-altars-refusal/archive.md) | A shrine plinth's altar POI on the dais top; the Tunnel-bar refusal pinned | `2fb6152e` batch (3 commits) |
| [S-96 cheaper trees](docs/pillars/P-9-engineering/slices/S-96-cheaper-trees/archive.md) | Dense trees add 1.25 s at huge (was 1.66); the tree timing tests compare alternating CPU-time pairs, steady under load | `8f3e9e2a` batch (5 commits) |
| [S-108 record bearing](docs/pillars/P-2-traversable/slices/S-108-record-bearing/archive.md) | The layout record names bearing doors; the grade cap's oracle reads them | `8f3e9e2a` batch (2 commits) |
| [S-107 deep scarps](docs/pillars/P-7-engaging/slices/S-107-deep-scarps/archive.md) | A scarp host's long plan moves across before refusal; refusals 1 to 0 of 1716 | `8f3e9e2a` batch (2 commits) |
| [S-104 hill words](docs/pillars/P-1-web-app/slices/S-104-hill-words/archive.md) | "hill" with a dungeon word or a race plans an outdoor dungeon; no corpus plan moved | `8f3e9e2a` batch (2 commits) |
| [S-103 cut faces](docs/pillars/P-2-traversable/slices/S-103-cut-faces/archive.md) | Floor faces cut at a low ceiling's edge; the dais check on reached floor; no floor inside a solid; 320/320 | `8f3e9e2a` batch (8 commits) |
| [S-101 tunnel bar](docs/pillars/P-7-engaging/slices/S-101-tunnel-bar/archive.md) | No outdoor plan's Tunnel stands past the bar (2 to 0 of 1711; one refused, one a Mouth) | `a205053b` batch (3 commits) |
| [S-97 gate readings](docs/pillars/P-2-traversable/slices/S-97-gate-readings/archive.md) | The walled-off check joins a diagonal neck a body fits; headroom by area left open (per-face rules fail real floor) | `a205053b` batch (4 commits) |
| [S-95 steady tests](docs/pillars/P-9-engineering/slices/S-95-steady-tests/archive.md) | Bridge count 13.4 to 4.4 s; thorough failures fixed at their cause (five outline faults); the trees timing stays open | `8d5d5847` batch (3 commits) |
| [S-94 approach and tunnel](docs/pillars/P-7-engaging/slices/S-94-approach-tunnel/archive.md) | Tunnels keep off stairwells (3 to 0 of 600); the approach band bounded by the planner's rules, every Apron inside | `8d5d5847` batch (4 commits) |
| [S-92 room view speed](docs/pillars/P-5-look-and-feel/slices/S-92-room-view-speed/archive.md) | Room view warm at server start (open 1.9 to 0.14 s, reroll at once 2.1 to 0.34 s); the map writer passes its spec | `8d5d5847` batch (3 commits) |
| [S-91 gate residuals](docs/pillars/P-2-traversable/slices/S-91-gate-residuals/archive.md) | Four residual seeds traced (all pass), a Throat pinhole fixed (160/160), the drop seam gap retired | `8d5d5847` batch (3 commits) |
| [S-88 speed and tidy](docs/pillars/P-9-engineering/slices/S-88-speed-tidy/archive.md) | Rough rooms draw in 51 ms (105 after step 79, 35 before); one region reader; two slow tests split | `6755bb7b` batch (3 commits) |
| [S-87 spec readers and warm](docs/pillars/P-5-look-and-feel/slices/S-87-spec-readers-warm/archive.md) | Generator readers take the spec; the room view's first open back to about 2.2 s | `6755bb7b` batch (3 commits) |
| [S-83 headroom and seams](docs/pillars/P-2-traversable/slices/S-83-headroom-seams/archive.md) | The gate checks headroom over every standable face and joins no seam through a wall; 120 of 120 and 160 temple and stacked verdicts unchanged | `6755bb7b` batch (7 commits) |
| [S-81 split sweeps](docs/pillars/P-9-engineering/slices/S-81-split-sweeps/archive.md) | The longest test 184.6 s to 24.2 s; `site_survey` finds stock dungeons' water and zone lines | `c4e06901` batch (3 commits) |
| [S-76 decor readers](docs/pillars/P-5-look-and-feel/slices/S-76-decor-readers/archive.md) | Survey readers of generated zones take the spec; `decor_stage`'s drops checked against the build | `c4e06901` batch (3 commits) |
| [S-75 rule gaps](docs/pillars/P-7-engaging/slices/S-75-rule-gaps/archive.md) | A linear rule set the linear prompt words pick; the placement crash and `draw-sites` found already fixed | `c4e06901` batch (2 commits) |
| [S-74 grade cap](docs/pillars/P-2-traversable/slices/S-74-grade-cap/archive.md) | The grade cap's oracle reads bearing doors (0 of 1440 over); conflicts measured on the built path | `e1e05dd6` batch (4 commits) |
| [S-71 stair records](docs/pillars/P-2-traversable/slices/S-71-stair-records/archive.md) | The Sidecar names each stair's shape, flights and landings; the map labels them | `e1e05dd6` batch (2 commits) |
| [S-69 first reroll](docs/pillars/P-5-look-and-feel/slices/S-69-first-reroll/archive.md) | The staged chain starts from a spec; the room view warms its floor, a first reroll 2.2 s to 0.35 s | `e1e05dd6` batch (3 commits) |
| [S-68 speed and flakes](docs/pillars/P-9-engineering/slices/S-68-speed-flakes/archive.md) | Outdoor Draws back to their pre-landing time (600 Draws 1336 s, p99 12.4 s); the zone list reads in place; the version test waits on events | `e1e05dd6` batch (4 commits) |
| [S-65 reroll speed](docs/pillars/P-5-look-and-feel/slices/S-65-reroll-speed/archive.md) | A room view reroll's cut check 4.8-6.9 s to 0.5-0.6 s, the same verdict | `8a267e0` batch (2 commits) |
| [S-64 test hygiene](docs/pillars/P-9-engineering/slices/S-64-test-hygiene/archive.md) | PFS entries read in place (20 MB `.eqg` 0.3-0.7 s, was up to 9.7 s); `test_versions` order-free; the outdoor no-size rule pinned | `8a267e0` batch (3 commits) |
| [S-56 generate speed](docs/pillars/P-9-engineering/slices/S-56-generate-speed/archive.md) | Map writing 8.23 s to 2.88 s over four decor-off builds (wilderness 52% to 23% of generate), every TER reader on whole columns, outdoor dungeons' gate reuses the cut check's Prop verdict | `edd1093` (6 commits) |
| [S-49 decor check cost](docs/pillars/P-9-engineering/slices/S-49-decor-cost/archive.md) | The gate reuses the decor cut check's floor and Prop verdict (38 decor builds 218.8 s to 200.8 s, byte-identical); `decor_stage` settles rooms | `99be5ea` (4 commits) |
| [S-52 terrain read and doc tidy](docs/pillars/P-9-engineering/slices/S-52-tidy/archive.md) | A parsed TER is read as whole arrays (the walk gate's terrain read 0.76 s to 0.006 s on a giant outdoor dungeon), ZG-Req-33 written, stale test comments fixed | `3d7152e` (5 commits) |
| [S-40 three Levels and the cross move](docs/pillars/P-7-engaging/slices/S-40-levels/archive.md) | Dramatic outdoor dungeons reach three Levels (a hanging part moved down a Level), and a scarp host's layout moves across the approach to meet the face | `260be65` (6 commits) |
| [S-37 entrance follow-ups](docs/pillars/P-7-engaging/slices/S-37-entrance-followups/archive.md) | The Tunnel retry in bounded time (nearer tries first, missed Envelope draws rejected early: 78 to 9 s), a scarp host's Mouth laid out short of its move so giant scarp hosts take cliff openings | `89d9c44` (10 commits) |
| [S-36 area follow-ups](docs/pillars/P-7-engaging/slices/S-36-area-followups/archive.md) | The scarp at the hill's reach, giant and dragon faces tall enough for a cliff opening (none under 0.48 of its width), a Tunnel past the bar retrying the next layout, an unpinned generate redrawing a stranded area | `50f223c` (16 commits) |
| [S-41 web follow-ups](docs/pillars/P-1-web-app/slices/S-41-web-followups/archive.md) | The banner keyed on the source and dismissable, the Controls beside the view with lists from the server and an Element select, plain District names, "bare" plans no decor, and links that fill the Controls and generate | `077a1be` (8 commits) |
| [project-docs](docs/pillars/P-9-engineering/slices/S-project-docs/tasks.md) | The docs by pillar: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), nine pillars, [`OPEN.md`](OPEN.md); every step spec a slice under its pillar; this one-page roadmap; [`docs/acceptance/`](docs/acceptance/README.md) per slice; [`AGENTS.md`](AGENTS.md) and [`docs/LESSONS.md`](docs/LESSONS.md); `task_status.py --check`, [`scripts/heavy.py`](scripts/heavy.py), [`scripts/check_links.py`](scripts/check_links.py); no `.kiro/` | branch `agent/docs-3` (the lead merges) |
| [S-419 painted lava](docs/pillars/P-5-look-and-feel/slices/S-419-painted-lava/archive.md) | Lava painted in the pack's liquid style, playing a loop in the `.eqg` and the preview | `ebbca1bc` (3 commits) |
| [S-421 painted liquids](docs/pillars/P-5-look-and-feel/slices/S-421-painted-liquids/archive.md) | Every open liquid painted as a loop with a pool and a falling form, drawn by a zone's type and theme | `1e3a36e1` (2 commits) |
| [S-437 one look list](docs/pillars/P-9-engineering/slices/S-437-one-look-list/archive.md) | One running list of looks in place of a file per step; decisions written as problem and approach | `e4c97913` (3 commits) |
| [S-492 test runs that mean something](docs/pillars/P-9-engineering/slices/S-492-honest-runs/archive.md) | One command runs a test tier and logs it with its commit, the whole suite runs on GitHub every night, and a red run means a fault: a full run here has no failure, where the 42 to 2026-12-24 all had one | `6f48fe38` (9 merges) |
| [S-505 rock rooms](docs/pillars/P-5-look-and-feel/slices/S-505-rock-rooms/archive.md) | Rooms of raw rock read as caves: hewn shapes, tunnel mouths open to the roof, mounds for platforms, no boulders, roofs that come down; every pinned seed builds; the ice keep passes the third blind look | `da86ae49` (6 merges) |
| [S-506 the third look's faults](docs/pillars/P-5-look-and-feel/slices/S-506-third-look/archive.md) | Level heads at tunnel mouths, heaps and pillars in collapsed galleries, no straw on step fronts; the tomb, warren and lava forge pass the fourth blind look | `f57117b3` (2 merges) |
| [S-507 the fourth look's faults](docs/pillars/P-5-look-and-feel/slices/S-507-fourth-look/archive.md) | Large rock rooms stand on their own rock and keep no block; tunnel mouths are no taller than they need; the fifth blind look does not count, for want of planted faults | `00e1c3e5` (2 merges) |
| [S-508 the fifth look's faults](docs/pillars/P-5-look-and-feel/slices/S-508-fifth-look/archive.md) | Rock pictures twice as large in the mine and the cave, whole round a pillar; no large empty room there; both roof corners cut along a raw rock tunnel; the mine and the cave pass the sixth blind look, so all twelve themes have | `de6888bc` (4 merges) |
| [S-426 dais rooms](docs/pillars/P-5-look-and-feel/slices/S-426-dais-halls/archive.md) | A dais room is drawn large and tall; a stage runs wall to wall; a throne stands where its room leads, with fires, banners and a runner; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `2c6d2831` |
| [S-427 sunken aisle](docs/pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/archive.md) | A sunken walkway between raised sides that reach their walls; a drawn dais room gets its dais; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `6d2136e5` |
| [S-488 rough walls](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/archive.md) | A mine's gallery walls bend every 8 u and cut their corners; leaning walls were dropped; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `f5fcc1f9` |
| [S-493 roofs match walls](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/archive.md) | Rock rooms have rock roofs, laid floors and roofs lie flat, and a rock roof's picture keeps its size; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `90130e22` |
| [S-494 stone that meets its edges](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/archive.md) | Every doorway in a laid wall has its frame, pits and pools have sides in the room's stone, a carved panel shows its whole carving, rock runs on round a pillar, and no strip of another stone lies in a doorway; GitHub's whole run on `3a83dff5`, 9826 passed, 0 failed | `d809f976` |
| [S-496 theme materials](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/archive.md) | The mine, the warren, the war city and the corrupted sanctum have walls, floors and roofs of their own; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `82b8a046` |
| [S-497 picked shapes](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/archive.md) | Boulders, blocks, platforms, pillars and rails in picked shapes; cut stone round drops and on step fronts; frames along long passages; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `0ab3ad7d` |
| [S-498 blind look](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/archive.md) | One command, one page for the judges and a score, with real dungeons judged beside ours; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `5ba914a5` |
| [S-499 opens in both](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/archive.md) | A script walks one dungeon of every theme in Godot; three levels are ready for the client, and that walk is left out for now; tag `batch-0b2708f4`, whose one failure was a stale ROADMAP table, mended in `f1c5e6f2` | `a835c10f` |
| [S-500 misfits](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/archive.md) | No lone peak, painted earth or misplaced frame; floors, rock and liquids that fit; stone frames cut from their wall; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `f184023c` |
| [S-502 doorways and halls](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/archive.md) | Rock doorways lose their square corners and lead into darker passages; no large hall stands bare and nothing stands before a door; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `8ea87ec4` |
| [S-504 dungeon light](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/archive.md) | A dungeon's file holds the light the page shows; lamps have half the colour; a level opens without markers; GitHub's whole run on `94df46f3`, 9831 passed, 0 failed | `b07763cd` |
