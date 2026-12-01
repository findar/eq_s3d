# 1 — Panel state and tooltips

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-63-Req-1](../requirements.md#s-63-req-1) to [S-63-Req-3](../requirements.md#s-63-req-3). Give the page one way a
Controls value reaches its state and the panel (a script setting `.value` with no event included: say how in the
commit), fix the Decor tooltip, check every slider and select for WASD with focus, and show the plan's rule set.

## Done when
- [x] A test sets a value by script with no event and finds the panel showing it before any Generate; a test finds no
      camera move from WASD with the Hall length slider focused; the readout test finds the rule set.
- [x] `cd web; npx vite build` clean; looked at on the session's own port, or "not looked at" in the Result; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Leave ports 8000, 5173, 8010 and 5180 alone; `web/src/api.ts` belongs to step 67.

## Result
✔ c32e525 · quick ✔ 3587 passed; gate and full: lead batch; build clean; page not looked at as a whole (it hangs in the hidden pane, master too), panel code checked in a browser on a harness page
