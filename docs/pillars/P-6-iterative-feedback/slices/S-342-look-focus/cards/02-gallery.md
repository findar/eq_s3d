# 2 — Feature gallery

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-342-Req-2](../requirements.md#s-342-req-2). `scripts/feature_gallery.py <kind> --theme <t> --seeds 1-40 --max 12` runs the real pipeline (reusing shared builds where a build already exists in `output/`), finds the rooms that carry the feature (spec regions and Features: `fissure`, `basin`, `slime`, `pit`, `sunken`, `island`, `breach`, water columns, hidden walls), cuts each room with its doorways out of its build's GLB, and writes a gallery manifest; a `?gallery=<name>` page mode shows them in a grid, each tile labelled with its seed and room and linking to the full build focused on it (task 1's key).

## Done when
- [x] A gallery of lava fissures over lava_forge seeds 1-40 and of basins over temple seeds 1-40 made and opened with the built-in browser (screenshots in the commit body); the script's test on a small build; the server route's test; the frontend builds.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 first (the focus key the tiles link to).

## Result
✔ 7f044bad, dd1d089e · quick ✔ 5078 passed; gate ✔ 815 passed; full ✔ 7312 passed + 11 re-run alone (lead batch `df5af516`)
