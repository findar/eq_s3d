# 1 — Tooltip, script values, keys in sliders

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-44-Req-1](../requirements.md#s-44-req-1) to [S-44-Req-3](../requirements.md#s-44-req-3). Read how the page reads its
controls before changing it: [P-1-6](../../../OPEN.md#p-1-6) may come from state kept apart from the DOM. Fix the cause
so every control reads one way. Check every form control for P-1-7, not only Hall length.

## Done when
- [x] The Decor tooltip names rooms and Sites; `grep` shows no other control text still saying "in the rooms".
- [x] A browser check (the in-app browser on the session's own port) sets each Controls value by script with no event
      and with one, presses Generate, and reads the request body: every value matches. Say how it was run in the commit body.
- [x] With focus on each slider, select and text field, W/A/S/D/Q/E/Space don't move the camera; checked in the browser.
- [x] `cd web; npx vite build` clean; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The user's servers (8000, 5173) and the lead's (8010, 5180) are not yours; use the session's own ports.

## Result
✔ 615cc9b · 3402 passed (quick; frontend builds) · values and keys checked in a headless Chrome on 5200, the in-app pane being hidden; not looked at by a person
