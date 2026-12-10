# 1 — Survey and propose

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-394-Req-1](../requirements.md#s-394-req-1). Measure the stock race homes in [`design.md`](../design.md) "Zones" over its attributes: room outlines from the meshes (floor faces grouped into rooms, as step 390 and the wall-style surveys did), their shape class (incl. compound shapes), symmetry, corner angles, aspect, size spread, ceiling height in the race's H and its profile, span between supports, door count and placement, and cut features (by count where the mesh shows them, else from maps or a look, saying which). Then fill `design.md` "Measures" (by race, with how each was got) and "Proposal": the race build profile's fields, values per race from the survey, what each changes in the generator, size and risk, and open questions for the user. Compare with what our generator draws for the same race today.

## Done when
- [x] `design.md` holds the measures by race (and ours for comparison), the proposal and the open questions; `python scripts/check_links.py` clean.
- [x] quick tier (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); `core/wld.py` reads `.s3d`; never write to `F:\everquest_rof2`; scratch under `F:\Dev Projects\eq_s3d-scratch\s394\`.
- [`docs/RESEARCH.md`](../../../../../RESEARCH.md); step 390's [design](../../../../P-7-engaging/slices/S-390-layout-review/design.md) and its scripts; the wall-style survey notes in [`rules/walls/rough.toml`](../../../../../../rules/walls/rough.toml).

## Result
✔ (this commit) · quick ✔ 5238 passed; gate and full: lead batch; batch 443b160f gate ✔ 855 passed, full ✔ 7470 passed (1 golden recaptured in 8f89960a)
