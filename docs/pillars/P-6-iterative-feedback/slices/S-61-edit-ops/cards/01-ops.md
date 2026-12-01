# 1 — Three edit ops

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-61-Req-1](../requirements.md#s-61-req-1) and [S-61-Req-2](../requirements.md#s-61-req-2). Implement each op on
the edit path step 18 built (and step 50 kept through a rebuild): verticality replans the layout from the version's
request at its seeds (in `server/app.py`'s `_edited_request` and `_build_edit`); a region edit changes the spec's
regions. Each lands in history, undoes and redoes. `set_topology` stays "not yet supported" (archive decision 2).

## Done when
- [ ] A test per op (`set_verticality`, `add_region`, `remove_region`): applied, the build differs only where the op
      says (spec diff; a replan's request diff), undo restores the version's bytes, a bad argument is refused with its
      reason and nothing changes: `python -m pytest tests/test_edits_ops.py tests/test_edits.py -q`.
- [ ] Quick tier; `-m gate` alone; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 50's rebuild keeps edits ([step 50](../../S-50-edit-followups/tasks.md)); a new op must survive a `rooms_seed` rebuild.

## Result
✔ a03c28e, 46bf990 · quick ✔ 3509, gate ✔ 750; full: lead batch
