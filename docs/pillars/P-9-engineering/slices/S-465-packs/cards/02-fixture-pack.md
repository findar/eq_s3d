# 2 — The fixture pack

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-465-Req-3](../requirements.md#s-465-req-3), as [the plan's step 4](../../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs) lists it: plain low-polygon models for every kind and Mount the recipes ask for, over at least two sets.

## Done when
- [x] `python scripts/check_pack.py <fixture pack>` passes, and fails a copy with its licence removed.
- [x] `python scripts/check_pack.py --recipes` reports no line of `rooms.toml` or `layers/` dropped for want of a model.
- [x] Running the script again writes the same bytes; a test holds that, and the pack's size on disk is in the commit message (keep it under 2 MB).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Sizes must be those of the real thing (a chair a person can sit on): placement and the gate are tuned to them. The stock catalogue's usual sizes by kind are the guide; copy no mesh or picture from it.
- The fixture pack is also what a user without a pack sees: simple, but the right shape and colour to be told apart.

## Result
✔ 4eb4b627 · quick 5919 passed; gate and full: lead batch
