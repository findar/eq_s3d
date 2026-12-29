# 7 — Mounds for platforms, no boulders

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-505-Req-3](../requirements.md#s-505-req-3), as picked in [task 6](06-pick-floor.md): in a room whose walls are raw rock, earth or ice, a platform is a **swell of the floor** with no edge and no steps, and there are **no boulders**. Pits, pools and cracks stay as they are.

## The mound
Read off the trial, branch `agent/s505floor` (`generators/floor_trial/steps.py`, setting `e`, never merged), and its sheet.

- The floor rises to the platform's height in five rings, with a flat top where what stood on the platform still stands. It wears the floor's own picture, its size kept on the slope.
- It never ends in an upright face, never reaches a doorway, and leaves no pocket or strip behind it. Where it can't stand whole (the trial's cave, `room_9`: a strip of floor walled off), the room has **no platform**.
- It is a shape like the others: decided when the room's features are laid out, built in `generators/shapes/`, laid by `generators/mesh/features.py`. What reads a platform's top, its steps or its plan (the walk gate, decor, points of interest, the map, covered floors) reads the mound's.

## The boulders
None in such a room. The other features of the room stay where they were: the draw is made as before and the boulder left out. A room whose walls are laid keeps its fallen rocks, if it can have any; say in the commit whether one can.

If a boulder can still be built anywhere, mend `_lace` in [`generators/shapes/boulder.py`](../../../../../../generators/shapes/boulder.py): of equal lacings it picks one by the last digit of a sum, so another Windows builds another boulder. A rotation must be better by `1e-9` to win ([step 492 task 2](../../../../P-9-engineering/slices/S-492-honest-runs/archive.md#decisions)). If none can, say so and leave the file: the lead decides about dead code.

## Done when
- [x] A test over the plans of the five bare rock themes at three seeds: no boulder in a room of raw rock, and no platform there with steps or an upright side; the rooms of laid stone in the temple and the war city are as on master.
- [x] A test over real builds: a mound's top is at the platform's height, every face of it is walkable (under the walk's own slope limit), it touches no wall with an upright end, and the same seed gives the same mound.
- [x] The walk gate and the checks for gaps pass over the twelve themes at three seeds. The commit says how many platforms became mounds and how many were left out, and why.
- [x] Nothing floats, sinks or hangs where a platform or a boulder was: decor, lights and points of interest.
- [x] Six mounds picked by a fixed rule, looked at one by one, and the three places of the sheet drawn again.
- [ ] The corpus, the room recordings and the pins re-recorded in the `Behaviour:` commit, which says which changed. No city or wilderness moves.
- [x] `python scripts/tier.py quick`, and the slow files that read what changed.

## Result

8e826f768 · quick 7225 passed and 1 failed, that one mended and passing after; slow files 107 passed; gate and full: lead batch. Open: `equiv.py` refuses `dungeon_winding` (lacks `dense_features`), so it is not re-recorded.
