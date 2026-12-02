# P-6 Iterative feedback — open items

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

IDs are `P-6-<k>`. The columns are explained in [P-1's `OPEN.md`](../P-1-web-app/OPEN.md). Roll-up: [`OPEN.md`](../../../OPEN.md).

| ID | Item | Source | Status | Checked |
|---|---|---|---|---|
| <a id="p-6-1"></a>P-6-1 | `add_room`, `remove_room`, `add_region`, `remove_region`, `set_verticality` and `set_topology` answer "not yet supported" | [step 18 archive](slices/S-18-edits/archive.md) ([umbrella decision 37](../../umbrella/design.md#decisions-made-in-this-revision), part A3) | open | code: [`generators/edits.py`](../../../generators/edits.py) 53 |
| <a id="p-6-2"></a>P-6-2 | A `rooms_seed` rebuild of an edited version drops its purpose and lock edits | [step 18 archive](slices/S-18-edits/archive.md) ([step 18 decision 10](slices/S-18-edits/archive.md#decisions)) | open | record |
| <a id="p-6-3"></a>P-6-3 | The edit tint is a disc on classic and city rooms; corridors aren't tinted | [step 18 archive](slices/S-18-edits/archive.md) | open | record |
| <a id="p-6-4"></a>P-6-4 | Not looked at in person: decor, lights, regions, lock points and city POIs after a resize; the tint; "the boss room" resolving to room_0 on a classic dungeon (not reproduced on 16 builds) | [step 18 archive](slices/S-18-edits/archive.md) | waiting | — |
| <a id="p-6-5"></a>P-6-5 | An edit removing rooms from a districted zone could leave a District's `room_ids` stale (latent until `remove_room` lands) | [step 20 archive](../P-7-engaging/slices/S-20-districts/archive.md) | open | record |
| <a id="p-6-6"></a>P-6-6 | A contents seed: reroll a room's Structure and Clutter Features while keeping its layout (the decor seed covers Props only) | steps [9](../P-7-engaging/slices/S-9-room-layouts/archive.md), [11](../P-5-look-and-feel/slices/S-11-room-decor/archive.md) and [12](../P-8-world/slices/S-12-world-sockets/archive.md) archives | open | record |
| <a id="p-6-7"></a>P-6-7 | Users editing rule recipes from the page or a prompt | [step 6 archive](../P-7-engaging/slices/S-6-graph-layout/archive.md) | open | — |
| <a id="p-6-8"></a>P-6-8 | **The authoring hand-off.** The [project README](../../../README.md) promises the output is "a starting point for a manual authoring pass", but nothing supports that pass. There is no export to an editing tool, no guide to what the sidecar's advisory data (pacing roles, Gates, POIs, hints) means or how to act on it, and no way to bring hand edits back as a new version. Door models ([P-3-11](../P-3-rof2-eqemu/OPEN.md#p-3-11)) and user docs ([P-9-1](../P-9-engineering/OPEN.md#p-9-1)) touch it but don't cover it | gap 2026-11-27 | open | code: no editor export in [`generators/export.py`](../../../generators/export.py) |
| <a id="p-6-9"></a>P-6-9 | `set_topology` still answers "not yet supported": it needs a topology field on the plan and a loop control in the layout (the rest of P-6-1, beside `add_room` and `remove_room`) | [step 61 archive](slices/S-61-edit-ops/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-10"></a>P-6-10 | Small zones often have no room for a new loop (5-room graph dungeons, seeds 1-6: none): `more loops` then builds the same zone with a `topology_unchanged` warning, as a new version | [step 73 archive](slices/S-73-rebuild-edits/archive.md#follow-ups) | open | code: [`generators/layout.py`](../../../generators/layout.py) |
| <a id="p-6-11"></a>P-6-11 | An outdoor dungeon refuses `set_topology`: its layout runs in `generators/outdoor_dungeon.py`, which doesn't pass the plan's topology | [step 73 archive](slices/S-73-rebuild-edits/archive.md#follow-ups) | open | code: [`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py) |
| <a id="p-6-12"></a>P-6-12 | When `remove_room` lands, a District's `entrance_room`, `climax_room` and `threshold_corridor` can name what is gone (`_sync_districts` rebuilds `room_ids` only), and `add_room` must set the new room's `district` | [step 80 archive](slices/S-80-edit-tint/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-13"></a>P-6-13 | `add_room` makes only straight, flat halls, so a crowded or stacked anchor is refused (8 of 36 room-specific adds in step 85's sweep) | [step 85 archive](slices/S-85-room-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-14"></a>P-6-14 | Outdoor dungeons and wildernesses refuse `add_room` and `remove_room` | [step 85 archive](slices/S-85-room-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-15"></a>P-6-15 | After `remove_room` the other rooms' `graph_depth` stays as it was, and a hall's `drop_return` label may outlive its drop (advisory only) | [step 85 archive](slices/S-85-room-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-16"></a>P-6-16 | The saved `graph_depth` disagrees with the halls on 10 of 30 unedited zones, so `add_room` gives a new room its anchor's depth plus one from a stale base | [step 93 archive](slices/S-93-outdoor-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-17"></a>P-6-17 | Rooms under a hill can't be resized | [step 93 archive](slices/S-93-outdoor-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-18"></a>P-6-18 | Asking for more loops on a 5-room hill is refused on 4 of 6 seeds | [step 93 archive](slices/S-93-outdoor-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |
| <a id="p-6-19"></a>P-6-19 | `more loops` adds a loop only within one floor; a loop between floors would need a second stair, and is what a 5-room hill needs (refused on 4 of 6 seeds) | [step 99 archive](slices/S-99-hill-edits/archive.md#follow-ups) | open | code: [`generators/edits.py`](../../../generators/edits.py) |

## Fixed (dropped from the list)

| Item | Fixed by |
|---|---|
| The rest of M4 on the versions: edits, undo and redo ([step 16 archive](slices/S-16-partial-rebuild/archive.md#follow-ups)) | [step 18](slices/S-18-edits/tasks.md) (Sessions became versions with parent links) |
| `edit_outside_bands` waits on quality bands | `7466fef` ([step 19](../P-7-engaging/slices/S-19-quality/tasks.md): the quality gate in the pipeline) |
| The rest of [M4](../../umbrella/design.md#delivery-plan) (Sessions, chat edits, undo and redo) | [step 18](slices/S-18-edits/tasks.md) ([umbrella decision 37](../../umbrella/design.md#decisions-made-in-this-revision)) |
| [M4](../../umbrella/design.md#delivery-plan)'s partial rebuild ([step 12](../P-8-world/slices/S-12-world-sockets/tasks.md) "out of this step") | [step 16](slices/S-16-partial-rebuild/tasks.md) ([umbrella decision 35](../../umbrella/design.md#decisions-made-in-this-revision)) |
| A single-room decor view ([step 13](../P-7-engaging/slices/S-13-site-sockets/tasks.md) backlog) | [step 15](../P-5-look-and-feel/slices/S-15-decor-rules/tasks.md) (room view) |
