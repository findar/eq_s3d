# Archive — S-508 What the fifth blind look proved (roadmap step 508)

## What landed

| Tasks | What landed | Merges |
|---|---|---|
| 1 | A look at one or two themes builds two more dungeons for its planted faults, and `draw` stops when it has none | `b450995d` |
| 2, 3 | The mine's and the cave's rock pictures are 48 u, twice their old size; a rock pillar's runs round it whole; no gravel on a step front | `40455876` |
| 4 | No room of the mine's or the cave's own rock over 4,000 u2 stands empty | `3aa3a186` |
| 5 | Both roof corners are cut along every raw rock tunnel, closed at every body size | `de6888bc` |
| 6 | [The sixth blind look](../../../../acceptance/RESULTS-2026-12-31-blind.md): the mine and the cave pass | — |

## Decisions

1. Opening (2026-12-30): the rule for a pass stays as it is, so a look without planted faults passes nobody, the mine included.
2. Opening: square tunnels in rock were to be the next step if a look marked them again ([step 507](../S-507-fourth-look/requirements.md#not-in-this-step)); one did.
3. Task 1: a look at one or two themes also needs `build` (it makes two unjudged themes in `output/blind/<run>/planted/` for the planted faults), so build and draw such a look with the same `--themes`.
4. Task 2: the owner picked 48 u for a raw rock picture, twice today's, and only for the mine and the cave, so that the ten themes that passed keep the look they were judged on. At 48 u it has 5.3 texels a unit; the walls of permafrost and the Warrens have 6.1, Blackburrow's 5.1.
5. Task 5: the owner picked a tunnel with both roof corners cut (five faces round where there were three), like the doorways cut in rock, over one cut corner, a low arch, walls that lean in and uneven corners.
6. Task 2: the size is the texture sheet's `raw_rock` (the sets `cave` and `mine_delve`, race and wear words aside), a least size read by `builder.raw_rock_repeat`; it goes with the set, so another theme's breach dug in the cave set is large too.
7. Task 3: a rock pillar's picture is never cut; what its shape draws out past `pillar.rock_give` (21% of the face area, at most 1.69 to 1) is not mended by moving the picture's places, only by more faces or another shape. The lead takes that as it is.
8. Task 3: `lying.floors` names `warren_floor` and `mine_delve_floor`; a front over either wears its set's roof picture. The ends of mounds and heaps, where a wall cuts them, still wear the floor's: they stand in the wall (3 of 2,290 plumb ones counted do not stand on a wall line).
9. Tasks 2 and 3 together: at 48 u one picture closes round a thin column only when it is drawn smaller, up to 4.4 times at a kobold column's waist (2,774 columns, 356 zones). The owner saw it beside a cut picture and chose it, so `ROCK_PILLAR_BOUNDS` in `tests/test_wall_texel.py` is 0.45 to 5 for rock columns only; brick pillars and walls keep their bounds.
10. Task 4, problem: the marked room is a passage 48 u wide, so no circle over 60 u fits and the lower bound alone left it empty.
11. Task 4, approach: in the mine's and the cave's own rock only, a room over 4,000 u2 that holds nothing takes columns or a swell at its sides; other themes keep 6,000.
12. Task 5: the section is laid in front of the square corner, in `passage/corners.py`, and takes nothing away. A frame keeps a square slot; a cave mouth keeps its shape and the cut runs out at its back, since cutting it put rock in the doorway it replaced.
13. Task 5: what hangs on a raw passage's wall hangs under the cut (`corners.cut_depth`, read into the corridor's context), and a short steep fold of the roof edge where a cut runs out stays square, since cut it showed its back.
14. Task 5: a mitre that reaches past its own short piece turns it over. The cut takes no run-out station inside that reach and lays both sides of such a piece; sizes from kobold to dragon are swept, as the constants scale with the size.

## Follow-ups

- [P-5-428](../../OPEN.md#p-5-428): a tunnel's mouth under a tall roof is a plain rectangle where it can't flare; the sixth look marked one.

## Notes

- Task 5: a sweep of 180 zones from kobold to dragon leaves 10 hairline cracks where the cut is on, 7 of them in one giant mine; the gate counts them and passes.
