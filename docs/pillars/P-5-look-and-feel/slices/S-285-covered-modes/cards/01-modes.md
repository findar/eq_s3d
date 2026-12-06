# 1 — Recipe and manifest

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-285-Req-1](../requirements.md#s-285-req-1). In recipe mode, paint a covered floor as its floor's recipe with its ground's recipe over it through the same seeded mask as the library's `covered`; in the manifest, list a covered floor with both its built and its ground picture (as step 272 lists a blend's two textures).

## Done when
- [ ] A recipe-mode build with a breach band: the covered picture is its floor's recipe with ground over it (a test), never plain noise; every covered manifest entry names both pictures (a test); the texture, manifest and covered floor tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 281's archive; step 272's manifest `blend` field.

## Result
