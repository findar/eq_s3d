# 6 — The picked sets, in the pack

Index entry: [`tasks.md`](../tasks.md) task 6. The art pipeline's session releases the pictures onto a branch the lead makes; [task 3](03-picks.md) goes on from that branch.

## Goal
The picked sets of [task 2](02-pick.md) are in `packs/painted_all/`, under the names each theme's zone asks for.

## Done when
- [ ] Every picture of the four picked sets is in the pack, with its lines in `ledger.json` and `SOURCE.md`, and, where a zone has another name for the same picture, in `pack.toml`.
- [ ] Each picture is made by a recipe in the art pipeline, painted by its ComfyUI, with its seed and words in the ledger: a candidate from a trial script is made again there first. Where the recipe's picture isn't the one that was picked, the lead sees it before it is released.
- [ ] Your report names the theme file each set was drawn with: task 3 writes its rows into the project.

## Pitfalls
- Nothing asks for these names until task 3's rows are in, so the pack's own checks may call them unused on this branch. That is why it isn't merged alone.
- `release` empties the folder it writes to, `SOURCE.md` and `spare/` with it: release to a folder of its own and copy over.

## Result
