# 2 — A long climb rests at landings

Index entry: [`tasks.md`](../tasks.md) task 2. [S-38-Req-1](../requirements.md#s-38-req-1), [S-38-Req-4](../requirements.md#s-38-req-4).

## Goal
A stair climbs in flights no taller than stock's p90 rise per flight (task 1), with a landing between each, however big
the climb: an N-landing stair, the switchback lanes alternating as today's two-flight stair does.

## Finding
- `StairPlan` is two flights with one landing (`generators/geometry.py` ~61); step 32 case g's stair breach `corr_16`
  climbed 111.5 H in one flight pair; dragon stairs are the tallest ([P-7-17](../../../../P-7-engaging/OPEN.md#p-7-17)).

## Done when
- [ ] `stair_plan` splits the rise into the fewest flights each at most the task 1 target, with a landing (at least a
      player's length) between each; corridor routing (straight, Z, L) and flush openings unchanged.
- [ ] Measured over dungeon, outdoor dungeon and city at human, giant, dragon x 12 and 30 rooms, seeds 1-20: the
      tallest flight before/after (table in the commit body); every stair still passes the walk gate.
- [ ] Byte changes only for stairs whose climb needs more than two flights; goldens recaptured and reviewed.
- [ ] Quick tier; `-m gate` and the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- A ramp must be subdivided ([LESSONS](../../../../../../docs/LESSONS.md), "A ramp must be SUBDIVIDED"); a landing is a
  flat the agent's 3 u step test must reach from both flights.

## Result
✔ f94086e8 · 4803 passed (full, alone, on f94086e8; hygiene 21 and test_versions 25 green in the worktree)
