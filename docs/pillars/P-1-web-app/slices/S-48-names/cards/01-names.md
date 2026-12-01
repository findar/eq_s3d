# 1 — One plain-word rule; labels apart

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-48-Req-1](../requirements.md#s-48-req-1) and [S-48-Req-2](../requirements.md#s-48-req-2). Keep the Python rule
(`mapview.plain_words`) as the one rule; the server sends the plain names with its lists (step 41 serves the Controls
lists), and the page drops `plainWords`. Labels: move a label that would overlap another, the way `_place_label` keeps
labels off the legend.

## Done when
- [ ] `grep` finds one plain-word rule; a test checks the page's lists route returns the same names the map prints.
- [ ] A scan of District builds (name seeds and sizes) finds no two label boxes overlapping; a test pins it.
- [ ] `cd web; npx vite build` clean; quick tier; the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The map only draws; it must not change the spec or the build. `tests/reference_mapview.py` (Property 14) is frozen.

## Result
✔ a765661, 37faebb · 4782 passed (full, alone); label scan 0 of 720 overlapping (30 of 288 before)
