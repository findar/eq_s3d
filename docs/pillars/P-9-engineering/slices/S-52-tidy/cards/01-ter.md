# 1 — Terrain read with numpy

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-52-Req-1](../requirements.md#s-52-req-1). Read TER vertices, normals and faces as numpy arrays (`np.frombuffer` with
a structured dtype); keep any per-vertex accessor callers need as a thin view, and move `ter_surface` to the arrays.

## Done when
- [ ] Every stock `.ter` the existing round-trip tests read gives the same values as before (a test compares old and new
      on several stock zones under `EQ_PATH`).
- [ ] A giant 30-room outdoor-dungeon generate's terrain read time, before and after, in the commit message.
- [ ] Built `.eqg` bytes unchanged (all but the 4-byte write time) on two outdoor-dungeon builds; quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never reintroduce a per-vertex Python loop ([LESSONS](../../../../../LESSONS.md), "Performance").

## Result

✔ f830de89, 5bcfa0b6 · 4778 passed (full), 750 passed (gate)
