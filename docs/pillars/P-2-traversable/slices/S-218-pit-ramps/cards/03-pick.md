# 3 — Pick by race

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-218-Req-1](../requirements.md#s-218-req-1). Choose a pit ramp for a digging race's climbs as `design.md` says, and a built stair for the rest.

## Done when
- [x] Step 120's sweep: climbs built as pit ramps per race; every changed zone through the gate; seed 2033's goblin climbs are pit ramps; the stair tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Run after task 2. Step 217 changes District heights in generators/layout.py at the same time; touch only the climb's kind.

## Result
✔ 2a83591b · sweep 540 zones: pits gnoll 78 %, goblin 83 %, kobold 89 %, ogre 84 %, troll 88 % of dug climbs; 219/220 pit zones gate (the 1 also fails on master); seed 2033's 4 goblin climbs are pits · quick ✔ 4302 passed; gate and full: lead batch; full ✔ 6082 passed (lead batch `33bbeb0b`)
