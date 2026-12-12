# 1 — Rule schemas and routes

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-417-Req-1](../requirements.md#s-417-req-1). Export one schema per rule family (fields, types, and the allowed values read from the loaders' own constants, never a copied list) and add routes to list the rule files, read one, check an edited one with its own loader, and save it (writes only inside `rules/`, through a path check like `_safe_segment`). Start with `rules/rooms/layouts.toml` (step 372 may rename it `features.toml`, so take the file list from the loaders, not hard-coded names), then the families whose loaders already list allowed values.

## Done when
- [x] `python -m pytest tests/test_rule_schema.py -q` passes: every allowed list in a schema equals its loader's constant; every shipped rule file checks clean; a file with a misspelled key or unknown type is refused with the loader's own message; a save outside `rules/` is refused.
- [x] Quick tier green.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- LESSONS: `fullmatch`, not `match`, for path segments; the server binds to loopback only (P-9-Req-5).

## Result
✔ 74478d0c, aa830aca · quick ✔ 5456 passed; gate and full: lead batch
