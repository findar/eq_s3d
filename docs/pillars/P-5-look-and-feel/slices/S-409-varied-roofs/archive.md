# Archive — S-409 Varied roofs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Varied ceilings in Box rooms and low rooms: Varied races panel their Box rooms' roofs; Varied roofs fall in flat panels in Outline rooms too; bays dropped; Varied roof panels fall in whole units, 0.8 of them; goldens re-recorded; Batch 60d39736 gate and full green | `94926a27`, `d60cc787`, `2082d167`, `4ed585a6` |
| 2 | Acceptance section: Acceptance file for varied roofs | `33d6a534` |
| 3 | The look: dropped 2026-12-21: replaced by step 418 | — |

## Decisions

1. **Varied roofs is step 409**. Opened from open items whose files no step in flight owns.
2. **A varied race's roof falls in flat panels, Box and Outline rooms alike** (task 1; the lead's ruling, replacing step 406's sloped fall for these races). A ring by the walls keeps the room's top, so walls, doors, lintels and mouths stand as before: in a Box room (`geometry.box_roof`) a border `BOX_ROOF_BORDER_H` (1.5 H) round a grid of `BOX_ROOF_PANEL_H` (2.5 H) panels; in an Outline room (`geometry.outline_roof`) its Cells, the ring a Cell on a wall or on the Box's planes or with a corner in a Throat within 1.5 H of those planes. `ROOF_PANEL_FALL` (0.8) of the other panels fall, by `ROOF_PANEL_DEPTH` (0.75-1.0) of the most the head room (`MIN_HEAD_H` over the panel's highest floor) lets them and at most `_race_roof`'s fall, floored to whole `ROOF_PANEL_STEP` (1 u) so no sliver step forms; `ROOF_FALL_SHARE` (0.4) caps the floor under them so the median head room stays the room's height. Upright steps in the ceiling material join them; an Outline step's sides split at every ceiling height met at that corner, so the roof stays closed to the gate. Panels within `ROOF_FEATURE_H` (2 H) of a Feature, and rooms a Bridge slots, stay flat. Drawn at the build (the Features known), from `Random("<seed>:<room>:panels")`; `wall_styles` draws a varied room no sloped fall.
3. **No bays: a roof never rises over its room's top** (the lead's ruling). Built and measured: a bay's faces over the room's Box read as open seams to the walk gate, which reads only the faces inside each room's Box (`traverse._room_mesh_faces`; walk gnoll 0/20, froglok 0/20, sarnak 3/20), and they added about .01 of spread. Not worth widening the gate; the code is gone.
4. **Owns widened** (task 1): `generators/wall_styles.py` (`_draw_rooms`: a varied room's Outline draws no sloped fall) and, in `generators/geometry.py`, the Outline room's ceiling (`outline_roof`, `_add_panel_steps`, the ceiling loop in `add_outline_room`) besides the Box room's. `outline.py` and `semantics.py` untouched. Flat and domed races and un-raced zones build byte-identical meshes (140/140, seeds 1-20).

## Follow-ups

1. **Froglok's roofs read 0.35, unchanged and under 0.4 (stock 0.51).** Its rooms 3 H or more read 0.39, but a third of its rooms are under 3 H (0.25): a roof falls only to two bodies over the floor, so a 2.5 H room varies by 0.2 of its height at most. Reaching 0.4 needs a low room to vary another way: taller froglok rooms (its height centre 3.3 H is stock's median, so a call), or a roof that rises over the room's top, which the walk gate would have to read (decision 3). ([P-5-320](../../OPEN.md#p-5-320))
2. **Varied races read less domed than stock** (gnoll .08 -> .00, froglok .20 -> .05, sarnak .08 -> .00; stock .09/.17/.16): the panels drop the middle and the ring by the walls stays high. Not a requirement of a varied race; letting a panel by the ring fall too would bring some back, at the cost of the walls' tops. ([P-5-321](../../OPEN.md#p-5-321))
3. **A deep panel in a tall room hangs far down** (sarnak seed 1 room_2: 6.3 H of 8.4 H; room_8: 6.4 H of 9.3 H). Measured right (sarnak's stock spread is 0.69), but the look may read it as a pillar stopping short of the floor (acceptance 409.2); a cap on the fall over the room's height would trade spread for it. ([P-5-322](../../OPEN.md#p-5-322))
4. **Triangles rise 11-12 %** with the steps (median gnoll 15776 -> 17543, froglok 8789 -> 9731, sarnak 10826 -> 12074). ([P-5-323](../../OPEN.md#p-5-323))
