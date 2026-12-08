# 1 — Tighten the three

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-352-Req-1](../requirements.md#s-352-req-1). (1) Ground blend: count only the edges whose mismatch is not at a corner where three layers meet, and assert none (or name the exact cases). (2) Library textures: make the wrap check seed-free (judge the art's own joint rows) or fix the wrap, so no tolerance widens. (3) Room corpus: bring it back under 5.0 MB by trimming what each recording keeps (the entryway's context once, not per room), keeping every check that reads it.

## Done when
- [x] Each test's bar before its loosening, at the loosening, and now (in the commit); the three files in full; the quick tier; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 345, 337 and 346 archives; never loosen another check to pass these.

## Result
✔ 159c83cf · quick ✔ 5133 passed; gate ✔ 815 passed; full ✔ 7333 passed (lead batch `2db70742`)
