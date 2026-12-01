# 1 — Four edit ops

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-61-Req-1](../requirements.md#s-61-req-1) and [S-61-Req-2](../requirements.md#s-61-req-2). Implement each op on
the edit path step 18 built (and step 50 kept through a rebuild): verticality and topology replan the layout from the
version's seeds; a region edit changes the spec's regions. Each lands in history, undoes and redoes.

## Done when
- [ ] A test per op: applied, the build differs only where the op says (spec diff), undo restores the version's bytes,
      a bad argument is refused with its reason and nothing changes.
- [ ] Quick tier; `-m gate` alone; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 50's rebuild keeps edits ([step 50](../../S-50-edit-followups/tasks.md)); a new op must survive a `rooms_seed` rebuild.

## Result
