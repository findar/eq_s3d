# P-5 EverQuest look and feel — open items

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

IDs are `P-5-<k>`. The columns are explained in [P-1's `OPEN.md`](../P-1-web-app/OPEN.md). Roll-up: [`OPEN.md`](../../../OPEN.md).

## Requirements not served

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-5-1"></a>P-5-1 | Procedural normal maps and the preview's normal-map half ([ZG-Req-16](../../umbrella/requirements.md#requirement-16-procedural-normal-maps), [ZG-Req-17](../../umbrella/requirements.md#requirement-17-textured-preview)): nothing calls `Material.add_normal` | umbrella requirements; [umbrella decision 24](../../umbrella/design.md#decisions-made-in-this-revision) ([step 4](slices/S-4-interesting-textures/tasks.md)) | parked (user chose the classic look) | code: [`core/ter.py`](../../../core/ter.py) 122, no caller |
| <a id="p-5-2"></a>P-5-2 | The per-zone conformance report ([ZG-Req-15](../../umbrella/requirements.md#requirement-15-era-fidelity-and-measured-conformance); a planned `analyzer/conformance.py`; [Property 38](../../umbrella/design.md#property-38-conformance-is-measured-and-in-range)): never built; only textures are graded | umbrella design | open | code: no such module |
| <a id="p-5-3"></a>P-5-3 | Wilderness ground, water and tree textures (and their normal maps) | [step 4 archive](slices/S-4-interesting-textures/archive.md) (deferred) | open | record |

## Geometry and surfaces

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-5-4"></a>P-5-4 | Stairs come in two shapes (straight, Switchback) and all look alike: wanted spiral, N-landing, multi-level stair halls, and a form and finish by wall style and Purpose (a cave's smooth ramp, a fortress's dressed steps, a ruin's broken ones); stairs and Bridges stay square in caves | the user, 2026-11-22, in [ROADMAP "Known issues"](../P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes); steps [8](slices/S-8-room-walls/archive.md) and [9](../P-7-engaging/slices/S-9-room-layouts/archive.md) archives | open | code: [`generators/geometry.py`](../../../generators/geometry.py) 61 `StairPlan` |
| <a id="p-5-5"></a>P-5-5 | Lava rooms: the lava region is a box over 76% of the room up to at least 16 u, no surface, no pit; wanted a pool or channels below the floor with a source (seep, crack, sluice); also [`ai/expand.py`](../../../ai/expand.py) `_add_regions` | the user, 2026-11-22, in [ROADMAP "Known issues"](../P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes) | open | code: [`generators/semantics.py`](../../../generators/semantics.py) ~1011 |
| <a id="p-5-7"></a>P-5-7 | Classic-layout caves keep box walls (no per-room finish on classic) | [step 21 archive](slices/S-21-cave/archive.md) | open | record |
| <a id="p-5-8"></a>P-5-8 | Built (non-rough) corridors, stairs and Bridges stay axis-aligned | [ROADMAP "Still open from M1"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session); [umbrella decision 42](../../umbrella/design.md#decisions-made-in-this-revision) | open | code |
| <a id="p-5-9"></a>P-5-9 | Warrens don't answer Winding (byte-identical at 2 vs 1) and wind little (11 of 47); Z corridors only cut a diagonal; straight ones under ~80 u don't wind; U routes never wind | steps [25](slices/S-25-winding-routes/archive.md) and [26](slices/S-26-winding-control/archive.md) archives | open | record |
| <a id="p-5-10"></a>P-5-10 | Seam lines at the hewn doorway would let 109 of 127 framed cave corridors wind (61 today) | [step 26 archive](slices/S-26-winding-control/archive.md) | open | record |
| <a id="p-5-11"></a>P-5-11 | No water in an outdoor cave's flooded galleries (outdoor dungeons keep only the host landscape's regions) | [step 21 archive](slices/S-21-cave/archive.md) | open | record |
| <a id="p-5-12"></a>P-5-12 | The water is a flat colour in the preview | [step 24 archive](slices/S-24-flooded-rooms/archive.md) | open | record |
| <a id="p-5-13"></a>P-5-13 | Wilderness: the shoreline sits below the water level on some seeds ([`generators/wilderness/synth.py`](../../../generators/wilderness/synth.py)); the 150 u Design_Matrix cells and the 160 u fine cells drift apart (size half fixed in [step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 6, `a21413f`: Sizes are drawn in built units; positions still drift, matrix cell i centres at (i+0.5)·150 vs the terrain's (i+0.5)·160, so the terrain isn't centred on (0, 0); a 160 u matrix cell closes it and moves every World's bytes) | [old roadmap](../P-9-engineering/history/ROADMAP-2026-11-28.md) | open | record |
| <a id="p-5-14"></a>P-5-14 | Only one biome (plains); clustering for swamps, snow, hills, deserts and forests is recorded for when they come | [step 13 archive](../P-7-engaging/slices/S-13-site-sockets/archive.md); [`styles/biomes.json`](../../../styles/biomes.json) | open | code |
| <a id="p-5-39"></a>P-5-39 | Turning the lava patch on also changes the area round it: at seed 1, medium, a lava wilderness builds 623 trees and 12 Sites against the plain one's 625 and 10, so the Sites and trees near the patch change too. Check whether lava should change only its own cells and their margin | [step 35 archive](../P-7-engaging/slices/S-35-outdoor-area/archive.md#follow-ups) (task 8's cases l and p) | open | record |
| <a id="p-5-40"></a>P-5-40 | Stock's water shafts (37 in 9 zones, step 38's survey) aren't checked in 3D or in the client; qcat's and kedge's that join no floor may be region quirks, not shafts | [step 38 archive](../P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) | open | record |
| <a id="p-5-41"></a>P-5-41 | A Feature shorter than its room (a plinth, a short pillar, a boulder) has no top seen from above: `geometry._add_solid` builds a non-walkable top as a downward-facing lid (normal (0, 0, -1), clockwise from above) so that "nothing else reads as floor", and the viewer and the RoF2 client cull it, leaving a hole. Seen in the viewer and in the client. Fix the look without making those tops floor to the walk gate, the room context or decor (see [P-2-3](../P-2-traversable/OPEN.md#p-2-3)) | the user, 2026-11-29: "in certain rooms when we have a shortened pillar which appears to be used for some kind of dais, it doesn't always have a top texture causing issues" | open | code: [`generators/geometry.py`](../../../generators/geometry.py) `_add_solid` |
| <a id="p-5-15"></a>P-5-15 | Style profiles are thin for cities (6 zones; cave 8) | [ROADMAP "Known issues"](../P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes) (it says 3–4 zones, now out of date) | open | code: [`styles/city.json`](../../../styles/city.json) |

## Caves

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-5-16"></a>P-5-16 | Cave corridors are dark; no decor or light in any winding tunnel | steps [22](../P-7-engaging/slices/S-22-district-looks/archive.md) and [23](slices/S-23-winding-tunnels/archive.md) archives | open | record |
| <a id="p-5-17"></a>P-5-17 | Sparse cave Districts (three of six rooms bare; crystals outside the grotto) | [step 22 archive](../P-7-engaging/slices/S-22-district-looks/archive.md) | open | record |
| <a id="p-5-18"></a>P-5-18 | A cave District can draw mostly `hewn` (seed 971456024: 1 rough, 5 hewn) against 80–85% rough measured | [step 22 archive](../P-7-engaging/slices/S-22-district-looks/archive.md) | open | record |
| <a id="p-5-19"></a>P-5-19 | VSPBLOCK301 (a square cut slab) tagged rock; retagging it moves decor bytes in other themes, so it waits for a step allowed to | [step 21 archive](slices/S-21-cave/archive.md) | open | code: [`rules/decor/catalogue.json`](../../../rules/decor/catalogue.json) has `kind: rock` |

## Decor

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-5-20"></a>P-5-20 | Assemblies placed whole: pieces stock always places together, as Groups with stock's offsets | [step 11 archive](slices/S-11-room-decor/archive.md) | open | record |
| <a id="p-5-21"></a>P-5-21 | Wall Props sit into the wall on some outdoor-dungeon seeds (3, 4) and at corners; floor models along a wall assume a +X front | [step 11 archive](slices/S-11-room-decor/archive.md) | open | record |
| <a id="p-5-22"></a>P-5-22 | GENMETCRATE700 at twice stock size (the scale limit) | [step 11 archive](slices/S-11-room-decor/archive.md) | open | record |
| <a id="p-5-23"></a>P-5-23 | City decor near its band tops; city seed 53 under the per-room hard edge | steps [11](slices/S-11-room-decor/archive.md) and [12](../P-8-world/slices/S-12-world-sockets/archive.md) archives | open | record |
| <a id="p-5-24"></a>P-5-24 | Later-era `.eqg` models (38,583 `.mod` names) and generated Props where the catalogue has nothing | [step 11 archive](slices/S-11-room-decor/archive.md) | open | record |
| <a id="p-5-25"></a>P-5-25 | The decor survey reads a zone's tallest room as open sky (city seed 11 drops its climax) | [step 27 archive](../P-7-engaging/slices/S-27-random-placement/archive.md) | open | record |
| <a id="p-5-26"></a>P-5-26 | Stair and Bridge corridors get no decor (no RoomContext for treads and decks) | [step 12 archive](../P-8-world/slices/S-12-world-sockets/archive.md) | open | code: [`generators/room_context.py`](../../../generators/room_context.py) 711 |
| <a id="p-5-27"></a>P-5-27 | Decor's dais fallback reads looser than the gate near walls | [step 26 archive](slices/S-26-winding-control/archive.md) | open | record |
| <a id="p-5-29"></a>P-5-29 | [`scripts/decor_room.py`](../../../scripts/decor_room.py) ignores Districts; the room view route takes one zone-wide `decor_layers` | [step 22 archive](../P-7-engaging/slices/S-22-district-looks/archive.md) | open | code |
| <a id="p-5-30"></a>P-5-30 | Sites aren't in the room view | [step 15 archive](slices/S-15-decor-rules/archive.md); carried in the [step 16 archive](../P-6-iterative-feedback/slices/S-16-partial-rebuild/archive.md#follow-ups) | open | record |
| <a id="p-5-31"></a>P-5-31 | The room view's first call in a fresh server is slow (re-measured 2026-11-17: 1.9–2.4 s plus 1.6 s import) | [step 15 archive](slices/S-15-decor-rules/archive.md) | parked (reopen if it recurs) | record |
| <a id="p-5-32"></a>P-5-32 | Boulders read as short pillars; a sunken court and rock columns wider at the foot | [step 9 archive](../P-7-engaging/slices/S-9-room-layouts/archive.md) | parked (not asked for) | record |
| <a id="p-5-38"></a>P-5-38 | Decor cuts into a room floor: a cave classic dramatic 21-room build at seed 1866540615 fails the gate alone in a fresh process (decor footprint_cut 68 u²), and `--pair` seed 1985365888 (ice_keep room_11, see [P-2-6](../P-2-traversable/OPEN.md#p-2-6)) the same way. Moved from P-2-5: decor generation's problem, not cave generation's (the user, 2026-11-27: "decor cutting into floor is a decor generation problem, not a cave generation one so it's work that needs to be done when we refine the decor generation steps in teh future"). Off while decor defaults to none ([step 34](slices/S-34-decor-off/tasks.md)); for the decor refinement step | steps [30](../P-7-engaging/slices/S-30-hall-length/archive.md), [31](../P-7-engaging/slices/S-31-district-races/archive.md) archives | parked | record |

## Looks not taken

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-5-33"></a>P-5-33 | The water's edge at a doorway (if it reads as a sheet hanging in the opening, carry the water into the corridor's run-out) | [step 24 archive](slices/S-24-flooded-rooms/archive.md) | waiting | — |
| <a id="p-5-34"></a>P-5-34 | [Step 25](slices/S-25-winding-routes/tasks.md) task 5's fixes: the boss off the wall (case g), the dais top (case h) | [step 25 archive](slices/S-25-winding-routes/archive.md) | waiting | — |
| <a id="p-5-35"></a>P-5-35 | [Step 26](slices/S-26-winding-control/tasks.md) task 10: the dropped Bridges, the dais decor, a stalactite over s644918873 room_12's south door | [step 26 archive](slices/S-26-winding-control/archive.md) | waiting | — |
| <a id="p-5-36"></a>P-5-36 | [Step 29](slices/S-29-cave-clumps/tasks.md) (cave clumps): nothing looked at in 3D | [ROADMAP "Pick up here"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session), carried from step 29 | waiting | — |
| <a id="p-5-37"></a>P-5-37 | [Step 21](slices/S-21-cave/tasks.md) (caves): acceptance pass skipped at the user's word | [ROADMAP Done table](../P-9-engineering/history/ROADMAP-2026-11-28.md#done) | waiting | — |
| <a id="p-5-42"></a>P-5-42 | A Prop that cuts floor is dropped, never moved or redrawn, so a room can come out with fewer Props than it drew (what's left of [P-5-38](#p-5-38) after step 39 task 7) | [step 39 archive](../P-2-traversable/slices/S-39-walk-surface/archive.md#follow-ups) | open | code: [`generators/builder.py`](../../../generators/builder.py) |
| <a id="p-5-43"></a>P-5-43 | `stage.py decor_stage` settles rooms but doesn't apply the build's cut drops (`drop_cutting_props`) or its per-room decor seeds, so a staged room can keep a Prop the build drops (what's left of [P-5-28](#p-5-28)) | [step 49 archive](../P-9-engineering/slices/S-49-decor-cost/archive.md#follow-ups) | open | code: [`scripts/stage.py`](../../../scripts/stage.py) |
| <a id="p-5-44"></a>P-5-44 | The page's room list (`web/src/roomview.ts`) lists rooms only, not Sites, though the room view route serves a Site (`site<n>`) | [step 57 archive](slices/S-57-room-tools/archive.md#follow-ups) | open | code: [`web/src/roomview.ts`](../../../web/src/roomview.ts) |
| <a id="p-5-45"></a>P-5-45 | A reroll in the room view (a `decor_seed`), and `decor_room.py` off "as built", don't run the floor-cut check, so either can show a Prop a build would leave out | [step 57 archive](slices/S-57-room-tools/archive.md#follow-ups) | open | code: [`server/app.py`](../../../server/app.py), [`scripts/decor_room.py`](../../../scripts/decor_room.py) |
| <a id="p-5-46"></a>P-5-46 | The room view route (`_redrawn`) and `decor_room.py` (`_built_room`) each redraw a room's GLB and report; `room_view.decorate_room` could take the build's cut drops and a Site's standing Structures itself | [step 57 archive](slices/S-57-room-tools/archive.md#follow-ups) | open | code: [`generators/decor/room_view.py`](../../../generators/decor/room_view.py) |
| <a id="p-5-48"></a>P-5-48 | A water column's lower doorway is a vertical water face the player walks into: not looked at in 3D or the client | [step 38 archive](../P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) | open | record |
| <a id="p-5-49"></a>P-5-49 | A reader that builds a walk surface without the spec sees a short Feature top as floor (`scripts/room_feature_survey.py` now counts it as raised floor: rough 0.261 to 0.292, hewn temple 0.098 to 0.163, inside their bands); new callers on generated zones should pass `spec=` | [step 43 archive](slices/S-43-feature-tops/archive.md#follow-ups) | open | code: [`analyzer/traverse.py`](../../../analyzer/traverse.py) |
| <a id="p-5-50"></a>P-5-50 | The staged chain test (`test_room_tools`) starts from seed 2, which no longer cuts a Prop, so it no longer shows the chain dropping one; a seed-only chain can't take the pinned spec | [step 65 archive](slices/S-65-reroll-speed/archive.md#follow-ups) | open | code: [`scripts/stage.py`](../../../scripts/stage.py) |
| <a id="p-5-51"></a>P-5-51 | A build's first room-view reroll still pays its one-time loads (stock models, the floor and its blocks), about 6.7 s; warming the floor when the build is opened would move it off the first click | [step 65 archive](slices/S-65-reroll-speed/archive.md#follow-ups) | open | code: [`analyzer/footprints.py`](../../../analyzer/footprints.py) |

## Fixed (dropped from the list)

| Item | Fixed by |
|---|---|
| <a id="p-5-47"></a>P-5-47: A room view reroll takes 4 to 9 s on a 5-room zone (step 57: 0.2 s): each pass of the cut check is one whole-zone `footprints.check_room_props` (about 2.8 s; `floor_samples` over the reached floor is the largest share). Keep the reached floor's samples with the shell, or judge only the floor near the room | `98a2bf84` ([step 65](slices/S-65-reroll-speed/tasks.md) task 1: a reroll 4.8-6.9 s to 0.5-0.6 s; filed from the [step 59 archive](slices/S-59-room-view/archive.md#follow-ups)) |
| <a id="p-5-28"></a>P-5-28: [`scripts/stage.py`](../../../scripts/stage.py) `decor_stage` uses the build's `BareCap` (since `f79d404`, which switched it over) but still doesn't `settle_room`, so its positions differ from a build's | `09a1d54` ([step 49](../P-9-engineering/slices/S-49-decor-cost/tasks.md) task 2: `decor_stage` settles each room; the cut drops and seeds are [P-5-43](#p-5-43)) |
| <a id="p-5-6"></a>P-5-6: every wilderness gets an interior lava patch whatever its theme | `cb15198` ([step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 2: the lava patch is drawn only when the plan's element is lava or its Purpose is `lava_forge`, `matrix.wants_lava`) |
| GLB preview shows base colours, not textures ([umbrella Known Limitation 4](../../umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them), diffuse half) | [step 3](slices/S-3-placeholder-textures/tasks.md) (merge `7201ae3`, step 3 task 4: the textured GLB) |
| Race scale values are relative placeholders (`RACE_SCALE`; [umbrella Known Limitation 3](../../umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them)) | `e5c3601` ([step 7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) task 17: rooms sized from the race's body height H) |
| Outdoor terrain is just ground: no cliffs, boulders or vegetation | [step 1](slices/S-1-wilderness/tasks.md) (cliffs, water, lava), [step 2](slices/S-2-wilderness-trees/tasks.md) (trees; merge `b2913d2`, step 2 task 12: acceptance and timing), [step 10](../P-7-engaging/slices/S-10-wilderness-pois/tasks.md) (Sites) |
| Water and mixed zones: outdoor + water; a cave mouth in a hillside | [step 1](slices/S-1-wilderness/tasks.md) (water plane, `AWT`); [step 5](../P-7-engaging/slices/S-5-outdoor-dungeon/tasks.md) (outdoor dungeon) |
| Cave ceilings drop with the cave size shift | [step 22](../P-7-engaging/slices/S-22-district-looks/tasks.md) ([umbrella decision 41](../../umbrella/design.md#decisions-made-in-this-revision), part A3: footprints shrink, not heights) |
| A cave District in another theme's zone gets no cave decor; after a built District it gets built walls | [step 22](../P-7-engaging/slices/S-22-district-looks/tasks.md) (District looks) |
| Warm light, wall torches and treasure dressing in cave builds | [step 22](../P-7-engaging/slices/S-22-district-looks/tasks.md) ([umbrella decision 41](../../umbrella/design.md#decisions-made-in-this-revision), part A2) |
| A flooded room's water is a square in its middle | [step 24](slices/S-24-flooded-rooms/tasks.md) |
| Wind the whole route, not each leg; cave rooms twice as far apart | [step 25](slices/S-25-winding-routes/tasks.md) (rooms 4 corridor widths apart) |
| A windiness scalar | [step 26](slices/S-26-winding-control/tasks.md) |
| Rooms opening straight into each other (stock 0.30 of edges) | [step 29](slices/S-29-cave-clumps/tasks.md) |
| Corridor lights: no corridor RoomContexts | `c498ef0` ([step 12](../P-8-world/slices/S-12-world-sockets/tasks.md) task 14: corridor RoomContexts, so decor lights corridors) |
| The tomb layer does nothing outside a tomb | [step 15 decision 5](slices/S-15-decor-rules/archive.md#decisions) (struck through in its archive) |
| Natural geometry style ([M5](../../umbrella/design.md#delivery-plan) `natural.py`) | superseded by [step 8](slices/S-8-room-walls/tasks.md)'s `rough` style ([umbrella decision 28](../../umbrella/design.md#decisions-made-in-this-revision)) |
| Light-density stat reads 0 in profiles | not a bug (stock zones are lit by placed light models); kept as a note in this pillar's DESIGN |
