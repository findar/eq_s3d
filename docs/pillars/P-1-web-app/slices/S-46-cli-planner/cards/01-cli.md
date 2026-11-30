# 1 — CLI flags for every control

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-46-Req-1](../requirements.md#s-46-req-1). Drive the flags from the same list the page's Controls come from (step 41
serves the lists from the server), so a new control can't miss the CLI again. Keep `--theme` working as today's alias
or say in the commit body why it changes.

## Done when
- [x] A test lists the Controls keys and finds a CLI flag for each; a CLI build and a page build with the same values
      give the same spec.
- [x] Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- `main.py` is a cross-branch hotspot ([AGENTS.md](../../../../../../AGENTS.md), "Parallel agents"): keep the edit small.

## Result
✔ 9057610, 16863cb · 4721 passed (full)
