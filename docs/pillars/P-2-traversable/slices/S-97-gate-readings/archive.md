# Archive — S-97 Gate readings

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The walled-off reading joins two diagonal free cells when the corner between them clears a body; step 91's s313486578 pocket (6.1 u neck) joins, a 3.5 u neck stays walled off; 160/160 before and after, every verdict and standable count the same | `fe957442` |
| 2 | Not landed: two per-face headroom rules failed real floor beside plinths (144/160, 153/160); P-2-28 stays open for cutting faces | — |

## Decisions

1. **Gate readings is step 97** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A diagonal neck joins through the corner between its cells** (task 1): two diagonal neighbours of
   `check_features`' free-cell grid join when the corner they share passes the same clear test as a cell (a body's
   radius from every wall, inside the outline, outside every solid); the dais and were-the-solids-gone readings join
   the same way. A neck under a body's width has no clear point and stays shut. Step 91's s313486578 room_10 (6.1 u
   neck) is a fixture (`tests/fixtures/walled_off_neck.json`). Step 91's four settings, seeds 1-40: 160/160 before
   and after, every verdict the same.
3. **Task 2 not landed: no per-face reading can drop only the covered part** (task 2). Judged over each face's area
   (samples 1 u apart) against task 1's reading, same builds, seeds 1-40: dungeon, cave and outdoor dungeon 120/120
   both ways. Dropping a face more than half low: the 160 temple and stacked builds go 160/160 -> 144/160. Dropping
   one more than half low whose clear part is under a body's footprint (12.6 u2): 160/160 -> 153/160 (temple 12
   dramatic seeds 1, 9, 15, 29, 34, 39, 40). Every failure is real floor beside a plinth: "dais 0 can't be walked
   onto" where a dais top face is 56-77% under the plinth standing on it, and "POI altar can't be reached" where the
   altar's spot is the clear tip of a floor face 57% under the plinth (temple 12 seed 1 room_5, face 2266, 8.6 u2
   clear). A player there stands across several faces, so a per-face verdict loses floor either way; the step 83
   reading (centroid and corners) is kept. Judging just the covered part needs the floor face cut where the ceiling
   ends, in `build_walk_surface` (Follow-ups), outside the task's `Owns` and over its size.

## Follow-ups

- Headroom per floor face ([P-2-28](../../OPEN.md#p-2-28)) stays open: cut a standable face partly under a low
  ceiling where the ceiling ends (`build_walk_surface`, appending the clear pieces as standable faces and dropping the
  covered ones), so only the covered part drops. Decision 3 has the measurements; a step of its own (it changes the
  walk surface's faces, which the M1-P4 equivalence property and the face counts read).
- `check_features`' dais check probes the dais plan's centre, which lies under the plinth on the dais in the temple
  12 dramatic builds (seeds 9, 34, 39, 40): it passes only because the covered dais-top face counts whole. Probe
  any reached point of the dais top instead.
