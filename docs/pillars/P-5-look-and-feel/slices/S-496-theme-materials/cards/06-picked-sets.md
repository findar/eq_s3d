# 6 — The picked sets, in the pack

Index entry: [`tasks.md`](../tasks.md) task 6. The art pipeline's session releases the pictures onto a branch the lead makes; [task 3](03-picks.md) goes on from that branch.

## Goal
The picked sets of [task 2](02-pick.md) are in `packs/painted_all/`, under the names each theme's zone asks for.

## Done when
- [x] Every picture of the four picked sets is in the pack, with its lines in `ledger.json` and `SOURCE.md`, and, where a zone has another name for the same picture, in `pack.toml`.
- [x] Each picture is made by a recipe in the art pipeline, painted by its ComfyUI, with its seed and words in the ledger: a candidate from a trial script is made again there first. Where the recipe's picture isn't the one that was picked, the lead sees it before it is released.
- [x] Each fingerprint in the ledger is taken from the brief of the final theme file, in [`candidates/picked/`](../candidates/picked) (`stage.py brief candidates/picked/<theme>.toml`): its colours and words are part of the fingerprint, and task 3 puts those files in the project as they are.
- [x] The iron city's door casing, `craft_door_iron_wall`, is painted in the plates' own iron, and the shrine's door frame, `corrupted_sanctum_doorframe_wall`, in the shrine wall's own stone. Both are picked ([decision 7](../archive.md#decisions)): the pack takes those two pictures as they were shown. (What [step 500 task 11](../../S-500-misfits/tasks.md) cuts from a wall is another frame, the one across a passage, `doorway_<set>_wall`: nobody paints that.)

## Pitfalls
- Nothing asks for these names until task 3's rows are in, so the pack's own checks may call them unused on this branch, and `test_a_committed_packs_panel_is_carved_where_its_brief_says` (`tests/test_pack_textures.py`, since step 500 task 14) fails for the sanctum's panel. That is why it isn't merged alone.
- `release` empties the folder it writes to, `SOURCE.md` and `spare/` with it: release to a folder of its own and copy over.

## Result
✔ `b062a2f0` · check_pack good, wheel 27.1 MB; quick: once with task 3
