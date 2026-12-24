# P-8 World — open items

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

IDs are `P-8-<k>`. The columns are explained in [P-1's `OPEN.md`](../P-1-web-app/OPEN.md). Roll-up: [`OPEN.md`](../../../OPEN.md).

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-8-1"></a>P-8-1 | Multi-zone worlds and zone lines between zones | [ROADMAP "Pick up here", "Later candidates"](../P-9-engineering/history/ROADMAP-2026-11-28.md#-pick-up-here-next-session); [step 12 archive](slices/S-12-world-sockets/archive.md) | parked (someday): since 2026-12-24, until a whole dungeon has been walked in the client ([P-3-1](../P-3-rof2-eqemu/OPEN.md#p-3-1)) and one zone line works ([P-8-9](#p-8-9)); the design review comes after both | — |
| <a id="p-8-2"></a>P-8-2 | The `door` Socket kind is reserved and nothing makes one | [step 12 archive](slices/S-12-world-sockets/archive.md) ([umbrella decision 32](../../umbrella/design.md#decisions-made-in-this-revision)) | parked (someday) | code: [`generators/world.py`](../../../generators/world.py) `KINDS` |
| <a id="p-8-3"></a>P-8-3 | An exact Mouth Socket chosen by the World, and more than one dungeon in a World | [step 12 archive](slices/S-12-world-sockets/archive.md) (its design question 1) | parked (someday) | record |
| <a id="p-8-6"></a>P-8-6 | The 3D view can't show the hidden shell (left out of the GLB); a toggle that draws it would let a look check where the walls stand (step 326) | [step 326 archive](slices/S-326-zone-walls-build/archive.md#follow-ups) | parked (someday) | code: [`generators/export.py`](../../../generators/export.py) |
| <a id="p-8-7"></a>P-8-7 | A zone line's road runs on 120 u past its wall; the S-324 design asks for 200 u or more (a wider gap ring, or the wall further in) (step 326) | [step 326 archive](slices/S-326-zone-walls-build/archive.md#follow-ups) | parked (someday) | code: [`generators/wilderness/bowl.py`](../../../generators/wilderness/bowl.py) |
| <a id="p-8-8"></a>P-8-8 | The walls must stand on the ground's grid lines (the walk gate parts welds only along an edge a wall crosses); a wall at any angle needs the ground cut, or the weld test run per crossing (step 326) | [step 326 archive](slices/S-326-zone-walls-build/archive.md#follow-ups) | parked (someday) | code: [`analyzer/traverse.py`](../../../analyzer/traverse.py) |
| <a id="p-8-9"></a>P-8-9 | A zone line's EQEmu `zone_points` row (where it sends the player) is still not written (step 326), so the dungeon entryway's zone line box (step 346) sends the player nowhere; it needs a row with a default target and one check on the local EQEmu server. Opened for Priority 4 (2026-12-18) | [step 326 archive](slices/S-326-zone-walls-build/archive.md#follow-ups) | open | code: [`generators/sqlexport.py`](../../../generators/sqlexport.py) |
| <a id="p-8-10"></a>P-8-10 | A fence up a climbable slope (the S-324 design's item 4, Butcherblock) is not built (step 326) | [step 326 archive](slices/S-326-zone-walls-build/archive.md#follow-ups) | parked (someday) | code: [`generators/wilderness/bowl.py`](../../../generators/wilderness/bowl.py) |

## Fixed (dropped from the list)

| Item | Fixed by |
|---|---|
| <a id="p-8-5"></a>P-8-5: Client check of a hidden wall: a test zone with one wall in `Boundary.fx` and one in `Alpha` over a clear texture, walked into on the local EQEmu server (does it block, draw nothing, need a lid and floor); it is step 326's task 5 (step 324) | closed 2026-12-23 ([step 326](slices/S-326-zone-walls-build/tasks.md) task 5: the wall's look in the game, 326.1, passed on the owner's word that the export works in the client as expected; the two materials were not compared, so the shell keeps `Boundary.fx`, its lid and its floor; filed from the [step 324 archive](slices/S-324-zone-line-walls/archive.md#follow-ups)) |
| <a id="p-8-4"></a>P-8-4: `tunnel_doors`, `sidecar_block`, `_host_grid` and `_hill` call `landscape_for` instead of reading the World | `1f859da` ([step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md) task 3: they read the area's World, `area_world` in [`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py); byte-identical) |
| A build whose spec `world_of` can't remake fails | [step 12](slices/S-12-world-sockets/tasks.md) task 20 (`world_of` reads the spec's own Landform; struck through in its archive) |
