# 1 — Plain labels, hulls, layers without an outline

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-45-Req-1](../requirements.md#s-45-req-1) to [S-45-Req-3](../requirements.md#s-45-req-3). Use the one plain-word
naming the page uses (step 41 put it server-side; find it, don't copy it). Find the seeds that show P-4-2 from the
step 20 and 31 archives, or scan for them, and fix the hull's cause, not one seed.

## Done when
- [ ] A test builds a Districts case and finds the plain name, and no raw Purpose, in the map SVG.
- [ ] A scan of District builds (name the seeds and sizes) finds no label box inside the legend's box and no hull over
      another District's room; a test pins it.
- [ ] A test makes the outline trace fail and gets the other layers and an "outline missing" note.
- [ ] Quick tier; the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- `generators/mapview.py` only draws: it must not change the spec, the layout or the build.

## Result
