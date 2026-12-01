# 1 — Quick cut check

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-65-Req-1](../requirements.md#s-65-req-1). Keep the reached floor's samples with the shell (or judge only the floor
near the room) so a reroll's cut check costs only the room's Props.

## Done when
- [ ] Step 59's reroll test and every cut-check test pass unchanged; over 20 decor builds the build's drops are
      identical (a test over a few); reroll time before and after in the commit, under 1 s on room_4.
- [ ] Quick tier; `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` passes; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
