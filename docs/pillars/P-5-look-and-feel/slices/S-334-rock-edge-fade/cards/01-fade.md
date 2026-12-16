# 1 — Fade the rock edge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-334-Req-1](../requirements.md#s-334-req-1). At seed 31337 find what draws the line in the user's screenshot: rock laid per quad (so its edge steps along the grid), the wall rule's hard cut (step 272, over 75°) applied to faces gentler than a wall, or no dirt-to-rock blend material. Then fade dirt (and grass) into rock with step 268's per-vertex blend wherever the face is under a wall, the edge wandering off the grid as step 248's jittered ground does; keep the hard cut only on true walls, along the crease. Natural to natural fades ([blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate)). Read how stock (the Karanas, Commonlands, Lavastorm; read only) runs grass and dirt up onto rock first.

## Done when
- [x] Seed 31337 and 224: the dirt-to-rock edge's length that is a hard cut before and after, and how much of it steps along the grid (in the commit); the slope at every remaining hard cut over 75°; the wilderness and ter tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 268, 272, 248 and 321 archives; the user's screenshot is described in the requirements.

## Result
✔ 8df67921, beb777d0 · quick ✔ 5040 passed; gate and full: lead batch; full ✔ 7333 passed (lead batch `2db70742`)
