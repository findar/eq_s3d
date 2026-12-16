# Archive — S-374 Natural mouth

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A wide Mouth with a flare is an irregular cave arch: leaning sides, a dropped roof with lips, a rock brow and jambs folded into the notch; the flare's back half stays square | f1655770, 808c6a86, af1567c4 |
| 2 | Acceptance file `docs/acceptance/S-374-natural-mouth.md` and its README row | 571002d2 |

## Decisions

1. **Natural mouth is step 374**. Opened from open items whose files no step in flight owns.

2. **Only a Mouth with a flare goes natural** (hill mouth or cliff opening; `outdoor_dungeon._rim` returns None for the one-cell Mouth and one with no flare, which keep the square cut). With `_rim` returning None every build is byte-identical to master.
3. **Shape ranges live in the `RIM_*` constants** (lift, lean, across, drop, lip, brow, jamb, wobble), seeded per Entrance (`rim:<room>:<axis>:<outward>:<cross>:<portal>`), so the shape is stable per build and varies per zone.
4. **The flare's first half stays square (`RIM_SQUARE = 0.5`)**: it holds the flare at a median 39 faces (max 161) instead of 211, low poly; nobody sees the inner half against the throat.
5. **Face strips use `_zip_unfolded`**, which checks each triangle's turn and steps the other chain when the next one would fold; plain `_zip` folded on the steep brow and showed a back face from the side.
6. **Goldens recaptured** (outdoor_dungeon in test_layout_engine with and without an install; site builds od 3 and od 1001 dense): the TER alone changes.

## Follow-ups

- The notch's top edge is still the straight terrain row above the cut; a ragged top edge would finish the look ([P-5-238](../../OPEN.md#p-5-238)).
- The jambs and the terrain cells beside the cut are still big planes at res 40 ([P-5-238](../../OPEN.md#p-5-238)).
- (Void: the look passed 2026-12-15.) No full look in the live 3D viewer: only software renders (flat shaded) and one partial in-browser view into the notch.
- Faces near the way in were not compared with stock's (stock p10/p50/p90 within one width: 6/72/476; ours not measured, the heavy lock was busy) ([P-5-239](../../OPEN.md#p-5-239)).
