# 1 — Hall length by theme

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-459-Req-1](../requirements.md#s-459-req-1). A theme's `themes.toml` entry takes `hall` (absent = 1), multiplied into the plan's Hall length for the graph run; set each theme's value so its median hall lands on the design's target ([design](../design.md#hall-length-by-theme)).

## Done when
- [ ] Step 390's graph measure (seeds 1-16, 30 rooms, moderate, as drawn) puts each listed theme's median hall within 1.5 H of its target, or at the separation floor where the target is below it (commit body: the table before and after).
- [ ] An unthemed zone's build is as before (its goldens don't move); a re-pinned themed golden names why in the commit.
- [ ] A test that a theme's `hall` reaches the run; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md): elevation is bounded by the run, so shorter halls carry less rise ("Bound elevation by the corridor run").
- `rules/` and `themes.toml` are being edited by other sessions: fetch origin before you start and before you merge.

## Result
✔ e0e9d3b8 · quick ✔ 6129 passed (the 11 failing are other sessions'); cave left at 1 (archive decision 4); gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
