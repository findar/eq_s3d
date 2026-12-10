# 1 — Measure the baselines

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-395-Req-1](../requirements.md#s-395-req-1). Run step 394's scripts (`F:\Dev Projects\eq_s3d-scratch\s394\race_homes.py`, `summarize.py`, `tables.py`) over Thurgadin A and B, Najena, Permafrost and Sol B (each a `.s3d` in `F:\everquest_rof2`, read-only). Then write a "Profile values" section in [step 394's design](../../S-394-race-homes/design.md): one row per race (ours and the four new: dwarf, dark elf, orc, human builder) with fields 1-3 and 5-10, each value's source (a zone, a borrowed race, or between two races), dwarf and dark elf by both H; and say where Permafrost's and Sol B's giants differ from Kael's.

## Done when
- [x] The "Profile values" table in step 394's design, every value sourced; Thurgadin, Najena, Permafrost and Sol B measures added to its Measures tables; `python scripts/check_links.py` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 394's design "How it was measured" and its weak rows; never write to `F:\everquest_rof2`.

## Result
✔ 5c689aaa · quick ✔ 5241 passed; gate and full: lead batch; batch 443b160f gate ✔ 855 passed, full ✔ 7470 passed (1 golden recaptured in 8f89960a)
