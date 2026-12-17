# Archive — S-42 Entrance gap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stock's entrance gap and Spawn walk measured (`scripts/entrance_gap_survey.py`, `entrance_gap` in `styles/outdoor.json`): gap p50 352 u, walk p50 708 u over 86 outdoor-dungeon ways in | `08e222f0` |
| 2 | The hill moves back by whole cells until the gap holds in front of the way in (`ENTRANCE_GAP`, `gap_cells`); the default hill's zone 1800 u (was 1200); the Spawn stands about `SPAWN_WALK` out on the approach | `cb44a471` |
| 3 | Gate, bands and time: the outdoor corpus re-recorded at the 1800 u host zone; bands 0% fail; generate max 30.9 s | `467178d6`, `a97c9bfb` |
| 4 | Acceptance file for step 42 | `5f4f0714` |
| 5 | Look passed 2026-12-17; the cave mouth's ceiling and the flat cliff edge filed as [P-5-388](../../../P-5-look-and-feel/OPEN.md#p-5-388) and [P-5-389](../../../P-5-look-and-feel/OPEN.md#p-5-389) | `a4223f26` |

## Decisions

1. **Entrance gap is step 42** (2026-11-29: entrances generate too close to the zone's edges, a poor player experience that wants a reasonable gap; opened the same day). Measure stock's gap and walk first, then
   grow the area to it; the Spawn moves to the approach's far end.
2. **Targets: gap 352 u, Spawn walk 708 u** (task 1, `entrance_gap` in `styles/outdoor.json`): the p50s of stock's 86
   faced outdoor-dungeon ways in, from the way in to the walked edge straight out, and from the safe point or zone-in to
   the way in. Wilderness and zoneline ways in run far longer (p50 1816 u, 1820 u); the dungeon group is the like-for-like.
3. **The hill moves back by whole cells, to the cap** (task 2): a backed approach shifts the hill away from its
   approach edge by whole built cells, all the way to what the back mountain allows, once the base shift falls short
   of the gap. A fractional shift turned 35 cliff openings into Mouths. `host_zone_size` adds two cells until the gap
   holds; the default hill's zone is 1800 u (was 1200). The gap rows are reserved, so no cliff band or lava sits in front.
4. **An unbacked approach stays centred** (task 2): with no mountain behind, moving the hill pushes it into the exit
   opposite, so it keeps the old placement and the old gap.

## Follow-ups

- An unbacked approach (no mountain behind the hill) keeps the old gap; none of the 450 measured builds had one.
- Human Small and Medium hosts both get the 1800 u zone, so those Sizes no longer differ in zone size.
- The look (42.3): the cave mouth roofs its way in with the dungeon's ceiling material though it is carved into earth, so it reads mixed. Filed as [P-5-388](../../../P-5-look-and-feel/OPEN.md#p-5-388).
- The look (42.3): the cliff the way in is cut into reads as one flat edge, not a cliff. Filed as [P-5-389](../../../P-5-look-and-feel/OPEN.md#p-5-389).
