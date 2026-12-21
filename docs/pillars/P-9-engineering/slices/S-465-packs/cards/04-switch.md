# 4 — Builds take Props from packs and doors from the generator

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-465-Req-4](../requirements.md#s-465-req-4) and [S-465-Req-5](../requirements.md#s-465-req-5), as [the plan's step 5](../../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs) lists it, with the stock doors' part of step 6: a doorway takes the generated door.

## Done when
- [x] The corpus is re-recorded once, in a `Behaviour:` commit that says which builds changed and why; builds with no Props and no doors are the same bytes. The without-install twins go.
- [x] The whole corpus and the quick tier pass with `EQ_PATH` unset, and no decor test skips.
- [x] A test: a decorated dungeon's glTF holds its Props as meshes, and the count left out is 0.
- [x] The walk gate passes on 40 decorated zones over the zone types, first try as often as before the switch (the numbers go in the commit message).
- [x] The page draws a decorated room and a decorated zone with no install, and the Pages build carries the fixture pack.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `rules/decor/sets.toml` names EverQuest cultures: rewrite it for the sets the packs declare. A race or theme with no set of its own takes neutral.
- A saved zone with stock Props must still open and export from its files; say what rebuilding one does.
- Never re-record to hide a difference that isn't the switch: list the changed entries by kind first.
- Low priority processes and `-n 6` while other runs are going.

## Result
✔ ec6ed7f1 · 5857 passed; gate and full: lead batch
