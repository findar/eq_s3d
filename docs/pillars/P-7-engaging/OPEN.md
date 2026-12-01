# P-7 Engaging every time — open items

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

IDs are `P-7-<k>`. The columns are explained in [P-1's `OPEN.md`](../P-1-web-app/OPEN.md). Roll-up: [`OPEN.md`](../../../OPEN.md).

## Requirements and the user's calls

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-7-1"></a>P-7-1 | [P-7-Req-2](PLAN.md#p-7-req-2), topology control (linear, branching, looped; the words "maze" and "linear"): never built | [ZG-Req-22](../../umbrella/requirements.md#requirement-22-topology-control); [umbrella decision 10](../../umbrella/design.md#decisions-made-in-this-revision) | waiting (still wanted, given Graph rule sets?) | code: no `topology` on `ZonePlan` |
| <a id="p-7-2"></a>P-7-2 | Districts on by default for 8+ rooms? | [step 20 archive](slices/S-20-districts/archive.md) ([umbrella decision 39](../../umbrella/design.md#decisions-made-in-this-revision), part A1) | waiting | — |
| <a id="p-7-5"></a>P-7-5 | One-way walls (the `layout-oneway-connections` follow-on): drops landed in [step 31](slices/S-31-district-races/tasks.md); one-way passages realised by doors did not | umbrella design, [Scope of open task files](../../umbrella/design.md#scope-of-open-task-files) | open | code |

## Districts and races

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-7-7"></a>P-7-7 | Dramatic Levels and `_resolve_conflicts` can leave an intrusion with no breach (prompt seeds 2023, 2024; seed 2024 still joins the goblins by its Threshold alone after step 32: nearest pair 221 u, bound 158 u) | [step 31 archive](slices/S-31-district-races/archive.md); [step 32 archive](slices/S-32-races-followups/archive.md#follow-ups) | open | record |
| <a id="p-7-8"></a>P-7-8 | Drops into the goblins are short (7–13 u) | [ROADMAP "Pick up here"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session), carried from [step 31](slices/S-31-district-races/tasks.md) | open | record |
| <a id="p-7-9"></a>P-7-9 | Classic zones' breaches have no `breach` form and no rough break | [step 31 archive](slices/S-31-district-races/archive.md) | open | record |
| <a id="p-7-10"></a>P-7-10 | A third District gets breached too (`breach_hosts` takes every non-Threshold cross link); those zones already run over stock's decor band | [step 31 archive](slices/S-31-district-races/archive.md) | open | record |
| <a id="p-7-11"></a>P-7-11 | Similar light across some Threshold pairs (tomb and sunken_ruin both cool blue) | [step 20 archive](slices/S-20-districts/archive.md) | open | record |
| <a id="p-7-12"></a>P-7-12 | A repeated Purpose alternates as built / abandoned / as built; `ruined` never appears | [step 20 archive](slices/S-20-districts/archive.md) | open | record |
| <a id="p-7-13"></a>P-7-13 | A second cave District gets no crystal grotto boss; a crystal grotto can stand as a dead end (seed 1840275513) | [step 22 archive](slices/S-22-district-looks/archive.md) | open | record |
| <a id="p-7-14"></a>P-7-14 | `layout.rooms.<id>.district` reads 0 in districted zones (`rooms[*].district` is right) | [step 22 archive](slices/S-22-district-looks/archive.md) | open | record |

## Layout and scale

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-7-15"></a>P-7-15 | A low stacking room type (crawlway, cellar, gallery): stock stacks low rooms ~28 u apart; our Levels are ~135 u | steps [7](slices/S-7-dungeon-verticality/archive.md), [8](../P-5-look-and-feel/slices/S-8-room-walls/archive.md) and [9](slices/S-9-room-layouts/archive.md) archives | open | record |
| <a id="p-7-16"></a>P-7-16 | Cities share dungeon geometry at stock scale; they need their own sizing or layout (streets, plazas) and room types (tavern, home, shop) | steps [7](slices/S-7-dungeon-verticality/archive.md) and [11](../P-5-look-and-feel/slices/S-11-room-decor/archive.md) archives | open | record |
| <a id="p-7-17"></a>P-7-17 | A dragon's stairs are very long (2 u risers over ~250 u Levels) | [step 7 archive](slices/S-7-dungeon-verticality/archive.md) | open | record |
| <a id="p-7-18"></a>P-7-18 | Dramatic is only somewhat more than Moderate (2.70 vs 2.33 Levels at 12 rooms) | [step 7 archive](slices/S-7-dungeon-verticality/archive.md) | open | record |
| <a id="p-7-21"></a>P-7-21 | Height bands overlap at the top (a human's tallest hall over a dragon's lowest room) | [step 7 archive](slices/S-7-dungeon-verticality/archive.md) | parked (footprints still separate) | record |
| <a id="p-7-22"></a>P-7-22 | Rule-format gaps: no wildcard kind in matches; `reattach` can't pick a side; edge-only rules spend no stage budget; sizes on kept nodes ignored | [step 6 archive](slices/S-6-graph-layout/archive.md) | open | code: no wildcard in [`generators/topology/ruleset.py`](../../../generators/topology/ruleset.py) |
| <a id="p-7-23"></a>P-7-23 | Warren bands rest on one stock zone (blackburrow) | [step 6 archive](slices/S-6-graph-layout/archive.md) | open | record |
| <a id="p-7-24"></a>P-7-24 | Outdoor loop corridors lost to bigger rooms (fidelity 0.925 → 0.905) | [step 27 archive](slices/S-27-random-placement/archive.md) | open | record |
| <a id="p-7-25"></a>P-7-25 | Fit `dungeon_keep_clear` to the rooms so big halls under a hill leave ground for Sites | [step 27 archive](slices/S-27-random-placement/archive.md) | open | record |
| <a id="p-7-26"></a>P-7-26 | The fortress's bigger median room (17.7 H, a 156 u storeroom); an outdoor dungeon's lost stair | [ROADMAP "Pick up here"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session), carried from [step 27](slices/S-27-random-placement/tasks.md) | open | record |
| <a id="p-7-27"></a>P-7-27 | Caves: built stairs 135 → 143 over 41 seeds; cave Graph flat quality fails 3.8% → 5.0%; the entrance clump at seed 731402518 nearly in a row | [ROADMAP "Pick up here"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session), carried from [step 29](../P-5-look-and-feel/slices/S-29-cave-clumps/tasks.md) | open | record |
| <a id="p-7-28"></a>P-7-28 | Outdoor halls stop at ~1.6× and don't shorten below 1 | [step 30 archive](slices/S-30-hall-length/archive.md) | parked (the hill caps it) | record |
| <a id="p-7-38"></a>P-7-38 | Vertical travel: a stair is two flights with one landing between them ([`generators/geometry.py`](../../../generators/geometry.py)), so a big climb is one very long flight (step 32 case g's stair breach `corr_16`, 111.5 H; dragon stairs, [P-7-17](#p-7-17)). Wanted: rests (landings) at intervals on long climbs; other stair and ramp types (switchbacks, spirals, ledged or winding ramps; shapes in [P-5-4](../P-5-look-and-feel/OPEN.md#p-5-4)); water columns (a flooded shaft swum up or down) as a way between Levels | the user, 2026-11-28, at the step 32 look: "stairs look fine but we still have the existing issue where our stairs only have 1 intermediary floor so they can give extremely long paths which don't feel great.  we should have an open item for addressing different ways for vertical travel including more rest, different stair or ramp types, as well as considering water columns" | open | — |

## Outdoor area and ways in

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-7-41"></a>P-7-41 | The other stock ways in aren't built: sinkholes, ravines, ruin stairs and wells (the outdoor dungeon builds a Mouth and a cliff opening, [P-7-4](#p-7-4)). Sinkholes and ravines need ground the host hill doesn't have; a well's shaft can't be walked, so the stock survey sees none | [step 35 archive](slices/S-35-outdoor-area/archive.md#follow-ups) (task 1); the user, 2026-11-22, in [ROADMAP "Known issues"](../P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes) | open | code: [`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py) `KIND_MOUTH`, `KIND_CLIFF` only |
| <a id="p-7-42"></a>P-7-42 | Steps 5 and 10's surveys (`outdoor_dungeon_survey.py`, `site_survey.py`) take a zone's main ground as its largest walk network by area, which in some zones is a flat sheet under the map (steamfont z −232, fieldofbone z −279); step 35's survey picks by face count. Step 10's Site densities may be off (not checked) | [step 35 archive](slices/S-35-outdoor-area/archive.md#follow-ups) (task 1) | open | record |
| <a id="p-7-43"></a>P-7-43 | No zone with a District race drew a drop return at the default drop chance (630 zones searched): returns are rare once intruders are seated | [step 32 archive](slices/S-32-races-followups/archive.md#follow-ups) | open | record |
| <a id="p-7-44"></a>P-7-44 | Stair breaches are held to zones with a District race only to keep race-less zones byte-identical; race-less dramatic Graph intrusions would gain them the same way (a named change) | [step 32 archive](slices/S-32-races-followups/archive.md#follow-ups) | open | record |
| <a id="p-7-47"></a>P-7-47 | Dramatic human 12 seed 1 takes a Mouth where it took a 308 u cliff opening before step 40: its three-Level layout moves only 152 u toward the flank on a small hill, leaving the wall 547 u from the face, past the 380 u bar (the layout's reach, not the cross move) | [step 40 archive](slices/S-40-levels/archive.md#follow-ups) | open | code |
| <a id="p-7-48"></a>P-7-48 | An outdoor dungeon's way in sits close to the zone's edge: the portal is 340 u from the terrain grid's edge on every W-facing case of steps 36, 37 and 40 and 460-620 u on the E ones (the rim takes part of that), and the Spawn is 80 u out from the portal, so there is almost no approach. Measure stock (the walk from a zone-in or zone edge to a dungeon entrance) and set a minimum gap that the area grows to | the user, 2026-11-29: "when we generate entrances they are closer to the edges of zone, this doesn't make for a good player experience.  we should consider what a reasonable gap might be" | in flight ([step 42](slices/S-42-entrance-gap/tasks.md)) | record |

## Sites

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-7-29"></a>P-7-29 | Site weights against a stock kind survey (farmsteads 13% vs ~27%, ruins 11% vs ~1%) | [step 13 archive](slices/S-13-site-sockets/archive.md) | open | record |
| <a id="p-7-30"></a>P-7-30 | Outdoor-dungeon points favour small recipes (farmsteads fit on 1 of 39 seeds) | [step 13 archive](slices/S-13-site-sockets/archive.md) | open | record |
| <a id="p-7-31"></a>P-7-31 | Dense gathers less than Normal | [step 13 archive](slices/S-13-site-sockets/archive.md) ([step 13 decision 11](slices/S-13-site-sockets/archive.md#decisions)) | open | record |
| <a id="p-7-32"></a>P-7-32 | A farmstead often loses its barn (5 of 20 seeds at Normal); the survey splits a farmstead in two on seeds 1001 and 1004 | steps [10](slices/S-10-wilderness-pois/archive.md) and [13](slices/S-13-site-sockets/archive.md) archives | open | record |
| <a id="p-7-33"></a>P-7-33 | `altar_stone` is built but no recipe places it | [step 10 archive](slices/S-10-wilderness-pois/archive.md) | open | code: only `[structures.altar_stone]` in [`rules/sites/sites.toml`](../../../rules/sites/sites.toml) |

## Looks not taken

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-7-34"></a>P-7-34 | [Step 19](slices/S-19-quality/tasks.md): the quality banner has not been looked at by the user | [step 19 archive](slices/S-19-quality/archive.md) | waiting | — |
| <a id="p-7-35"></a>P-7-35 | [Step 20](slices/S-20-districts/tasks.md): the palette and light change across a Threshold in 3D | [step 20 archive](slices/S-20-districts/archive.md) | waiting | — |
| <a id="p-7-36"></a>P-7-36 | [Step 22](slices/S-22-district-looks/tasks.md) (District looks): nothing looked at in 3D | [ROADMAP "Pick up here"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session), carried from step 22 | waiting | — |
| <a id="p-7-37"></a>P-7-37 | [Step 27](slices/S-27-random-placement/tasks.md) tasks 9–13: angled openings, long straight tunnels aimed at a room centre, held lines through frames | [step 27 archive](slices/S-27-random-placement/archive.md) | waiting | — |
| <a id="p-7-49"></a>P-7-49 | An unbacked approach (no mountain behind the hill) keeps the old entrance gap; none of the 450 measured builds had one | [step 42 archive](slices/S-42-entrance-gap/archive.md#follow-ups) | open | code: [`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py) |
| <a id="p-7-50"></a>P-7-50 | Human Small and Medium outdoor-dungeon hosts both get the 1800 u zone since step 42, so those Sizes no longer differ in zone size | [step 42 archive](slices/S-42-entrance-gap/archive.md#follow-ups) | open | code: [`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py) `host_zone_size` |
| <a id="p-7-51"></a>P-7-51 | `scripts/topology_rules.py draw-sites` ignores `instead`: its schematic always draws a line's own Structure, never its stand-in | [step 53 archive](slices/S-53-sites/archive.md#follow-ups) | open | code: [`scripts/topology_rules.py`](../../../scripts/topology_rules.py) |
| <a id="p-7-52"></a>P-7-52 | No shipped rule set grows a line of rooms, so the linear prompt words ("linear", "straightforward", "one path") change nothing; a `rules/topology/linear.toml` with its own band test would close ZG-Req-22.6 | [step 58 archive](../P-1-web-app/slices/S-58-prompt-words/archive.md#follow-ups) | open | code: [`rules/topology/`](../../../rules/topology), [`ai/rule_planner.py`](../../../ai/rule_planner.py) `_TOPOLOGY_SETS` |
| <a id="p-7-53"></a>P-7-53 | Outdoor dungeon, dragon, 30 rooms, moderate, seeds 15 and 17 crash in `outdoor_dungeon.py`'s placement retry (`math.floor` of infinity), on master before step 38 (found by step 38) | [step 38 archive](../P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups) | open | code: [`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py) |
| <a id="p-7-54"></a>P-7-54 | The rooms' Kept_Clear can take an outdoor dungeon's only farmstead point: seed 29's lies under the approach, which the World can't know before the rooms attach (38 of 39 seeds fit one, a wilderness 39) | [step 60 archive](slices/S-60-site-weights/archive.md#follow-ups) | open | code: [`generators/sites/points.py`](../../../generators/sites/points.py) |
| <a id="p-7-55"></a>P-7-55 | Past the huge Size every Size gets the host's square zone, so a human 12 host's huge zone (3000 by 3300 u) outgrows a human 30 host's (2700 u) | [step 66 archive](slices/S-66-outdoor-fixes/archive.md#follow-ups) | open | code: [`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py) |

## Fixed (dropped from the list)

| Item | Fixed by |
|---|---|
| <a id="p-7-19"></a>P-7-19: Outdoor dungeons rarely reach three Levels (Dramatic 5/8/12 rooms: 0/1/2 of 30 after step 35 task 4). Not the hill: `GraphEngine._descending` takes the first one-way graph and sets every room above the entrance to Level 0; it should prefer or grow graphs that reach three Levels at Dramatic | `45403af` ([step 40](slices/S-40-levels/tasks.md) task 1: Dramatic outdoor dungeons reach three Levels, 30 of 30 seeds at every size and race; filed from [step 7 archive](slices/S-7-dungeon-verticality/archive.md)) |
| <a id="p-7-46"></a>P-7-46: Giant 30 seed 3 keeps a Mouth on its scarp host: its Tunnel's line misses the face (the flank there falls ~105 to 70 u over 400 u); a cliff opening would need the layout moved across the approach, not back | `0716d58` ([step 40](slices/S-40-levels/tasks.md) task 2: a scarp host's layout moves across to meet the face; giant 30 seed 3 takes a cliff opening; filed from [step 37 archive](slices/S-37-entrance-followups/archive.md#follow-ups)) |
| <a id="p-7-45"></a>P-7-45: A giant's scarp host at 12 rooms gets Mouths, not cliff openings (seeds 1, 3, 7, 15): its top Level sits ~120 u under the foot and the shortest Tunnel to the face can't climb that at `MAX_GRADE`; the move toward the way in could prefer the farther move that gives a cliff opening | `b5e510b` ([step 37](slices/S-37-entrance-followups/tasks.md) task 2: a scarp host's Mouth is laid out short of its move, so giant 12 seeds 1, 3, 7 and 15 take cliff openings); filed from the [step 36 archive](slices/S-36-area-followups/archive.md#follow-ups) |
| <a id="p-7-39"></a>P-7-39: Giant and dragon cliff openings are squat: 200–300 u wide, 65–86 u tall, height over width ~0.3 against stock's p10 0.48. The scarp's ~110 u face caps them; a scarp scaled to the race's Mouth would let them stand taller | `0a1c0c9` ([step 36](slices/S-36-area-followups/tasks.md) task 2: a giant's or dragon's scarp stands as tall as its cliff opening needs; none under 0.48 of its width) |
| <a id="p-7-40"></a>P-7-40: Cliff-opening Tunnels on big hills stay long (dragon 12 seed 1 492 u, dragon 30 seed 15 1081 u, giant 30 seed 15 1124 u; the bar is the flank + 2 cells, 380 u): the scarp sits 150–320 u past the host footprint and a round footprint stops side rooms short of its edge. The fix is in the area's scarp placement (or a footprint the layout can fill), not the dungeon | `5b65e39` ([step 36](slices/S-36-area-followups/tasks.md) task 1: the face at the hill's reach; a Tunnel past the 380 u bar tries the next layout (`1d819a0`)) |
| <a id="p-7-6"></a>P-7-6: breach pairs at 2+ links fell from 82% to 68% | `1edd2f4` ([step 32](slices/S-32-races-followups/tasks.md) task 1: an intruder is seated against its host; pairs at 2+ links 68.2% to 91.7%) |
| <a id="p-7-3"></a>P-7-3: wilderness size (every wilderness 2400 u square, outdoor dungeons 1200 u; wanted a Size range from stock, random when unset, maybe non-square) | [step 35](slices/S-35-outdoor-area/tasks.md) task 6: `57633f7` (a wilderness's extent from the plan's Size), `daa479a` (stock's aspect), `7e8a733` (an outdoor dungeon's zone from its Size), `a21413f` (the bands hold the built extent) |
| <a id="p-7-4"></a>P-7-4: the way into an outdoor dungeon is a one-cell Tunnel; wanted a wide flaring Mouth and other kinds | [step 35](slices/S-35-outdoor-area/tasks.md) tasks 5 and 12: `77fe9b7` and `bdf8aa2` (a wide Mouth flaring in width and height), `0740a11` (a scarp and a cliff opening in it). The other kinds are [P-7-41](#p-7-41) |
| <a id="p-7-20"></a>P-7-20: giant and dragon outdoor dungeons drop rooms | `e214593` ([step 35](slices/S-35-outdoor-area/tasks.md) task 4: the host hill sized to the dungeon it holds; giant 5/20 → 20/20, dragon 10/20 → 20/20 seeds keep every room) |
| Sites spread at random where stock plains cluster them; outdoor dungeons got Sites on only some seeds | [step 13](slices/S-13-site-sockets/tasks.md) (its tasks 3 to 7 and 11) |
| `outdoor_dungeon.keep_clear_shapes` duplicates `stages.entrance_keep_clear` | `570ff4f` ([step 13](slices/S-13-site-sockets/tasks.md) task 7: the outdoor dungeon keeps its rooms clear, not its whole hill) |
| Verticality for outdoor dungeons ([step 5](slices/S-5-outdoor-dungeon/tasks.md)) | [step 7](slices/S-7-dungeon-verticality/tasks.md) (merge `1f5a74a`, step 7 task 7: outdoor dungeons go down through Levels) |
| Outdoor dungeons are one Level and ignore Verticality ([step 5 archive](slices/S-5-outdoor-dungeon/archive.md#follow-ups)) | [step 7](slices/S-7-dungeon-verticality/tasks.md) task 7: outdoor dungeons honour Verticality and go down into the hill (`tests/test_outdoor_levels.py`) |
| Big-race outdoor dungeons never plan ([step 5 archive](slices/S-5-outdoor-dungeon/archive.md#follow-ups)) | ogres by `e5c3601` ([step 7](slices/S-7-dungeon-verticality/tasks.md) task 17: rooms sized for their race); giants and dragons now plan with rooms dropped ([P-7-20](#p-7-20)) |
| Stacked rooms; room shapes; room kinds don't show ([step 6](slices/S-6-graph-layout/tasks.md)) | steps [7](slices/S-7-dungeon-verticality/tasks.md) and [8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md) |
| The district look (steps [6](slices/S-6-graph-layout/tasks.md), [8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md)) | [step 22](slices/S-22-district-looks/tasks.md) |
| A Hall length control; randomly positioned, connected rooms ([step 26](../P-5-look-and-feel/slices/S-26-winding-control/tasks.md)) | steps [30](slices/S-30-hall-length/tasks.md) and [27](slices/S-27-random-placement/tasks.md) |
| Per-district hall length, a race per District, intruders, drops ([step 30](slices/S-30-hall-length/tasks.md)) | [step 31](slices/S-31-district-races/tasks.md) |
| Same seed, different build when another zone was built first in the process ([step 31](slices/S-31-district-races/tasks.md)) | `6781622` ([step 32](slices/S-32-races-followups/tasks.md) task 2: the stock model cache is keyed by actor, not mesh) |
| Outdoor "rooms" only set terrain bounds ([ROADMAP "Design work captured"](../P-9-engineering/history/ROADMAP-2026-11-28.md#design-work-captured-not-yet-built), "Outdoor rooms as real places") | superseded by wilderness Sites ([step 10](slices/S-10-wilderness-pois/tasks.md)) |
