# 3 — Docs, preview and the clearance test follow the claim

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-440-Req-3](../requirements.md#s-440-req-3). `docs/TOPOLOGY_RULES.md` "Wing layers" describes the `[wing]` table and the claim; the rule editor's graph preview and `scripts/topology_rules.py` run the claim after growing, so a theme's drawn graph shows its wing tags; `test_corridor_clearance`'s unraced fortress case moves to the first seed from 173 whose clash really moves a pair through a corridor (not one `_reroute_stair` clears).

## Done when
- [x] A preview test shows a temple's drawn graph with its crypt tags; the clearance case's new seed and its proof in the test comment; `python scripts/check_links.py` clean; quick tier under `scripts/heavy.py`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Don't touch the claim itself (task 2) or the sizes (task 1).

## Result
✔ 0fe7e1fb, eacb48ef · quick ✔ 5949 passed; gate and full: lead batch `d69a8b60` ✔ (gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone)
