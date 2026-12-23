# Archive — S-105 Door fit

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Door choice by shape: Pick the door least stretched from its own shape | `a16060b9` |
| 2 | Acceptance section: Acceptance file for door fit | `5506078a` |
| 3 | The look: dropped 2026-12-21: by the owner's decision D-6 (docs/REARCHITECTURE.md): the look judged the stock door picked by size, which builds no longer use since step 465 | — |

## Decisions

1. **Door fit is step 105**. Opened from open items whose files no step in flight owns.
2. **The door choice lives in `generators/doors.py`, not `generators/sqlexport.py`** (task 1). `sqlexport` only calls
   `doors.pick`; task 1 widened its Owns to `doors._best` and the new `doors.stretch`, plus `tests/test_door_models.py`,
   `tests/test_sqlexport.py` (corr_1 widened 30 to 70 so its no-theme door stays two leaves) and the with-install
   `temple_locks` golden in `tests/test_layout_engine.py` (its troll doors: `KATDOOR301A` at 100 for `KATDOOR303A`
   at 38; only the `.mod`, its texture and the ZON's model table differ).
3. **Rank by `stretch` = |ln scale| + ln(door height / doorway height)** (task 1): how far the door is from its model's
   own size, plus its sunk share. The door still spans the width and stands floor to lintel with the excess sunk
   (`MAX_SINK` unchanged); ties as before (one leaf, stock's most used, key). The fallback order (theme, `BBDOOR1`, any
   theme) is unchanged, so a themeless zone still takes `BBDOOR1` wherever it fits.
4. **Measured over the 12 themes and 11 races** (task 1): the largest `size` falls from 824 (wizard_lair giant
   `POMDOOR204`) to 660 (lava_forge giant `SOLDOOR1`; the theme has no door wider than 10) and the fortress giant's
   66 x 55 doorway from `KNDOOR102` at 660 to `CDDOOR102` at 330; height ratio from 1.03-1.20 to 1.03-1.27 (fortress
   at one race takes a slightly taller door for a closer scale; still under `MAX_SINK`'s 1.33). The doorway's own
   5:6 shape leaves 1.19-1.20 at every race for 8 of 12 themes (every square door): with square doorways
   (height = width) 7 of 12 would stand at 1.00 at every race, fortress, mine_delve and sunken_ruin at most 1.06,
   ice_keep 1.20 and temple 1.32 at one race each, with the largest `size` still 660.

## Follow-ups

- Doors stand 1.19-1.20 times their doorways' height at every race for 8 of 12 themes, from the doorway's 5:6 shape
  ([P-5-55](../../../P-5-look-and-feel/OPEN.md#p-5-55)); square doorways (`semantics.CORRIDOR_HEIGHT_H` = 3.0) would
  bring 7 themes to 1.00 at every race and 3 more to at most 1.06 (decision 4). A layout call, not an export one.
- lava_forge has no door wider than 10 (`SOLDOOR1`, `VUDOOR`, `DOOR1`), so its giant doorway still takes `size` 660;
  surveying a wider door for it (or letting a giant's doorway take another theme's wider door) would scale less.
