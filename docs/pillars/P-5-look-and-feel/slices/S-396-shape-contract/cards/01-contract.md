# 1 — Contract and property test

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-396-Req-1](../requirements.md#s-396-req-1). Write `outline_contract.check(outline, box, doors, body_h) -> list of breaches`, reusing what the gate and the outline tests already compute (`analyzer.traverse.check_outline`, the lip and sliver checks of steps 383-388, `FILL_FLOOR`), not a second copy of them. Then a Hypothesis test drawing shape, complex, Box size (in H, within the layout's bands), race height and 1-4 doors on any sides, through `WallStyle.draw`. Today's failures are not loosened or skipped: each distinct one is pinned as an `xfail(strict=True)` example naming a follow-up in the archive, so a fix turns it green.

## Done when
- [x] The contract names each rule and its number (u or H); the test's runtime in the quick tier under 30 s at the quick profile; each failure found pinned as a strict xfail with an archive follow-up; the counts per shape and complex (draws, breaches by rule) in the commit.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The Outline vocabulary (Box, Core, Throat, Cell) in `generators/outline.py`'s docstring; steps 383-388's archives for the lip and notch cases.

## Result
✔ 9c438fe0 · quick ✔ 5243 passed, 13 xfailed; gate and full: lead batch; batch 443b160f gate ✔ 855 passed, full ✔ 7470 passed (1 golden recaptured in 8f89960a)
