# 2 — Rule editor page

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-417-Req-1](../requirements.md#s-417-req-1). A page that lists the rule files, shows a file as a form built from its schema (drop-downs for every closed list, numbers with their ranges, add and remove lines), checks on every change through the check route, saves, and builds a zone with the edited file in the existing viewer.

## Done when
- [x] `cd web; npx vite build` passes; the page loads `rules/rooms/layouts.toml`, an unknown type can't be picked, a bad number shows the loader's message, and a save round-trips byte for byte when nothing changed.
- [x] Quick tier green.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- LESSONS: movement keys suppressed while typing in a field.

## Result
✔ 7b669264 · quick ✔ 5456 passed; gate and full: lead batch
