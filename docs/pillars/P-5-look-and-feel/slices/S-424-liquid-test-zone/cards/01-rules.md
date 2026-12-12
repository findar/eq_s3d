# 1 — Liquids as rules

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-424-Req-1](../requirements.md#s-424-req-1), as [design.md](../design.md#liquid-rules-task-1) lays out: move every `Liquid` spec, the zone picker's tables and the approved list into `rules/liquids/liquids.toml`, with a schema in `rule_schema.py`.

## Done when
- [ ] `pytest tests/ -k "liquid or rule_schema or recipes"` passes; a test builds every spec from the file and compares it with the old Python spec (kept in the test as the reference), and every painted frame is byte-identical; a bad entry (a missing ramp, an unknown region) fails naming the entry.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 421's session owns these files until it closes; start only after it does.

## Result
