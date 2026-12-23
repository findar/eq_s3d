# 1 — Liquids as rules

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-424-Req-1](../requirements.md#s-424-req-1), as [design.md](../design.md#liquid-rules-task-1) lays out: move every `Liquid` spec and the approved list into `rules/liquids/liquids.toml`, with a schema in `rule_schema.py`. The zone picker's tables are not part of this task: since [step 478](../../../../P-9-engineering/slices/S-478-theme-flags/archive.md#decisions) (Decision 1) which liquid a theme's water and slime are is in the theme files (`rules/themes/<name>.toml`, `[liquids]`), and `generators/liquid_looks.py` builds `WATER_BY_THEME` and `SLIME_BY_THEME` from them. Where the design's `places` row says otherwise, this line holds.

## Done when
- [ ] `pytest tests/ -k "liquid or rule_schema or recipes"` passes; a test builds every spec from the file and compares it with the old Python spec (kept in the test as the reference), and every painted frame is byte-identical; a bad entry (a missing ramp, an unknown region) fails naming the entry.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 421's session owns these files until it closes; start only after it does.

## Result
