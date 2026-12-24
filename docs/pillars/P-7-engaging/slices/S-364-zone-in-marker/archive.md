# Archive — S-364 Zone-in marker

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The zone-in marked at the safe point: a `Zone_in` label in the in-game map, a ring, dot, legend row and label on the Map (`eqmap.zone_in_mark`) | `764a9d8c`, `9a241e17` |
| 2 | Acceptance: step 364's looks (the section left the look list on 2026-12-23, its game check passed) | `8247a1ff` |

## Decisions

1. **Zone-in marker is step 364** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The zone-in as the maps mark it** (task 1): the spec's safe point where it has an entryway (`eqmap.zone_in_mark`, one finder for both maps). The in-game map gets a `P` `Zone_in`, black, size 3, 2 u over the entryway floor: stock RoF2 maps mark 241 zone lines `to_<Zone>`, 230 of them black and size 3, and a generated zone has no neighbour to name. The Map gets a green ring and dot on the Way in layer, a `zone in` legend row, and a `zone in` label placed last, clear of every label and the legend, by `_grid_spot` (step 353's search: 10 px, then 70 px with a leader, then anywhere).
3. **Placing the zone-in label last moves no label**; only the legend's new row does (15 of the 50 captured Maps: room and District labels under the legend step off its taller box). The in-game maps gain one line each and change nothing else.

## Follow-ups

1. A dungeon's zone line (the `zoneline` region at the entryway's dead end) is drawn on neither map; only the safe point is. Stock draws its zone lines as labels only, so this may be enough; look at it with the user.
- From the look (364.1): the entryway needn't always take the same turns ([P-7-155](../../OPEN.md#p-7-155)); the in-game check (364.3) is held as [P-3-30](../../../P-3-rof2-eqemu/OPEN.md#p-3-30).
