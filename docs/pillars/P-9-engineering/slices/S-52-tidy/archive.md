# Archive — S-52 Terrain read and doc tidy

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Terrain read and doc tidy is step 52** (the user, 2026-11-30: "continue on, let's aim to get as much done as possible"). Opened from open items whose files no step in flight owns.
2. **A parsed TER's `vertices` and `polygons` are a `RecordList`** (task 1): a list view over the file's record array that builds the Vertex/Polygon list on first element read, iteration or edit and is that list from then on; array readers use `TerFile.column(name, stop)`, which reads the records while the list is unbuilt. Written TERs (built in Python) keep plain lists.

## Follow-ups

- **The Props' check still builds the TER's objects** (task 1): `analyzer/footprints.collidable_triangles` (`shell.mesh`) iterates `ter.vertices` / `ter.polygons`, so a gate with Props builds the Vertex/Polygon list once (~0.25 s on a giant 30-room outdoor dungeon) and its arrays from it; reading `TerFile.column` there, as `build_walk_surface` now does, removes it. Other per-object readers of a parsed TER: `generators/eqmap.py`, `generators/outdoor_dungeon.py` (the grid class near line 1484), `generators/vegetation/placement.py`, `analyzer/style_builder.py`, `analyzer/extractor.py`.
- **ZG-Req-33 links still point at the introduction** (task 2) in the integration files `OPEN.md`, `docs/pillars/P-5-look-and-feel/PLAN.md` and `docs/pillars/P-9-engineering/OPEN.md` (for the close); the anchor is `umbrella/requirements.md#requirement-33-the-cave-purpose`. `docs/ARCHITECTURE.md` still says, under its pillar table, that ZG-Req-33's text was never written (its link now points at the requirement; the sentence was outside the widening).
