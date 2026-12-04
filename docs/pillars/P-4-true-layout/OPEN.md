# P-4 True-layout artifacts — open items

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

IDs are `P-4-<k>`. The columns are explained in [P-1's `OPEN.md`](../P-1-web-app/OPEN.md). Roll-up: [`OPEN.md`](../../../OPEN.md).

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-4-4"></a>P-4-4 | A box build with an extra depth band: a 30-room moderate dungeon at seed 403 has 4 bands on 3 Levels (test `test_elevated_box_builds_have_one_band`; a layout problem older than [step 13](../P-7-engaging/slices/S-13-site-sockets/tasks.md)) | [step 13 archive](../P-7-engaging/slices/S-13-site-sockets/archive.md) | open | record |
| <a id="p-4-5"></a>P-4-5 | The in-client map window has never shown one of our `.txt` files | [umbrella decision 21](../../umbrella/design.md#decisions-made-in-this-revision), part c | waiting (on [P-3-1](../P-3-rof2-eqemu/OPEN.md#p-3-1)) | — |
| <a id="p-4-8"></a>P-4-8 | Small District regions crowded with room labels push their label just off the region (820 of 1308 labels in step 45's scan, median 22 px, at most 221 px); a smaller or two-line label could fit inside | [step 152 archive](slices/S-152-labels-apart/archive.md#follow-ups) | open | code: [`generators/mapview.py`](../../../generators/mapview.py) |
| <a id="p-4-11"></a>P-4-11 | Since step 155 about a third of room label blocks (3379 of 10160) sit up to 70 px from their room with a leader line, and 381 race tags drop: unchecked in the browser | [step 155 archive](slices/S-155-room-labels/archive.md#follow-ups) | open | code: [`generators/mapview.py`](../../../generators/mapview.py) |
| <a id="p-4-12"></a>P-4-12 | Since step 160 moved depth numbers take spots District labels and tags used: District labels off their region 418 to 432 of 1308, 108 more race tags drop, and about 1 depth number in 9 joins its room's label block (with a leader line when far); unchecked in the browser | [step 160 archive](slices/S-160-depth-numbers/archive.md#follow-ups) | open | code: [`generators/mapview.py`](../../../generators/mapview.py) |

## Fixed (dropped from the list)

| Item | Fixed by |
|---|---|
| <a id="p-4-2"></a>P-4-2: A wrapping District's hull overlaps its neighbour; a District label can sit under the legend | `44b63554` ([step 174](slices/S-174-district-hulls/tasks.md) steps 67 and 31; confirmed stale by step 174; filed from the steps [20](../P-7-engaging/slices/S-20-districts/archive.md), [31](../P-7-engaging/slices/S-31-district-races/archive.md) archives) |
| <a id="p-4-3"></a>P-4-3: A map whose outline trace fails gets no layers | `6c88f33f` ([step 170](slices/S-170-failed-trace/tasks.md) step 45; confirmed stale by step 170; filed from the [step 31 archive](../P-7-engaging/slices/S-31-district-races/archive.md)) |
| <a id="p-4-7"></a>P-4-7: Where two Districts' rooms stack on different Levels the shared spot goes to the lower District id, so the other District's region has a gap; the upper room would be the better owner, but `DistrictPiece` carries no heights | `616adf5d` ([step 164](slices/S-164-stacked-districts/tasks.md) task 1: upper owner, after step 78's `60c9536f`; filed from the [step 67 archive](slices/S-67-map-names/archive.md#follow-ups)) |
| <a id="p-4-10"></a>P-4-10: Depth numbers of neighbouring tiny rooms still meet each other (806 pairs over step 45's scan), stair labels (581) and drop heights (41): `tests/test_properties_mapview.py` pins each to its room's centre | `68193298` ([step 160](slices/S-160-depth-numbers/tasks.md) task 1: depth numbers apart; filed from the [step 155 archive](slices/S-155-room-labels/archive.md#follow-ups)) |
| <a id="p-4-9"></a>P-4-9: Room labels (depth, role, id, race tag, type, mixed tag) still overlap each other in small rooms, tens of thousands of pairs over step 45's scan; nothing keeps them apart | `6514d439` ([step 155](slices/S-155-room-labels/tasks.md) task 1: stack room labels; filed from the [step 152 archive](slices/S-152-labels-apart/archive.md#follow-ups)) |
| <a id="p-4-6"></a>P-4-6: Two District labels can sit on each other when their regions' tops line up; nothing keeps labels apart from each other | `a2eeceaf` ([step 152](slices/S-152-labels-apart/tasks.md) task 1: labels apart; District on District already 0 since step 48 `a7656613`; filed from the [step 45 archive](slices/S-45-map-labels/archive.md#follow-ups)) |
| <a id="p-4-1"></a>P-4-1: the map's "return" marks are inferred | `a8efa1e` ([step 32](../P-7-engaging/slices/S-32-races-followups/tasks.md) task 3: returns come from the layout's record, `CorridorSpec.drop_return`) |
| The map is a spec schematic, not the real walls ([umbrella Known Limitation 8](../../umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them)) | [step 1b](slices/S-1b-true-layout-artifacts/tasks.md) (closed by merge `a97231a`, step 1b task 11: the release task) |
| Map outline depends on face order (`test_canonical_outline`, steps [9](../P-7-engaging/slices/S-9-room-layouts/tasks.md) and [10](../P-7-engaging/slices/S-10-wilderness-pois/tasks.md)) | `0af5124` (the outline no longer depends on face order) |
| The page's Socket markers infer the map's world-to-pixel mapping from room labels ([step 12](../P-8-world/slices/S-12-world-sockets/tasks.md)) | `bd394c6` ([step 13](../P-7-engaging/slices/S-13-site-sockets/tasks.md) task 9: the map SVG carries its frame) |
