# 1 — Build the rail

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-322-Req-1](../requirements.md#s-322-req-1). Read how stock builds rails and balustrades (read only: posts, spacing, top rail size, whether the gaps carry an invisible collision face). Then build a well's rail as a thick top rail on posts with gaps between them, and keep a body from walking or falling through (gaps under a body's width, or an invisible face across them, as stock does).

## Done when
- [x] The stock survey (zones, post spacing, rail size) in the commit; every railed well over the step 225 builds has posts and a top rail; the walk gate still can't cross a rail (a test); the geometry and stair tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 225's archive.

## Result
✔ f3bf926c · quick ✔ 4934 passed; slow tests of the files importing geometry, builder, eqg: 749 passed, 2 failed (tomb and gated byte goldens, the same bytes on the base `dfb7f92d`: not this step); record_rooms and record_worlds --check clean; gate and full ✔ 7166 passed (lead batch `c6a48746`)
