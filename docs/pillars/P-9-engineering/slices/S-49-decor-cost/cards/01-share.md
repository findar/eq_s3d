# 1 — Share the floor between the cut check and the gate

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-49-Req-1](../requirements.md#s-49-req-1). Build the `shell_report` once per decor build and pass it to both
users. Same verdicts, same Props dropped.

## Done when
- [x] Decor builds byte-identical to master over the 37 decor builds step 39 timed (name them), and their total
      time measured before and after alone.
- [x] Gate verdicts unchanged; quick tier; `-m gate` and the full suite alone (`scripts/heavy.py`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- `generators/pipeline.py` is a cross-branch hotspot ([AGENTS.md](../../../../../../AGENTS.md), "Parallel agents"): keep it small.

## Result
✔ c4a23992, 51b7d91b · 4773 passed (full), 750 (gate)
