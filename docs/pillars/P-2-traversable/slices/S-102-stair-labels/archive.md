# Archive — S-102 Stair labels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | One stair finder for both maps (`eqmap.stair_marks`); a stair is labelled in every map layer it crosses (`eqmap.stair_layers`) | `9024c39c` |
| 2 | Acceptance: step 102's looks (the section left the look list on 2026-12-23) | `2494b9dd` |
| 3 | The looks: 102.1 passed 2026-12-07; 102.2 passed 2026-12-23 on the owner's word that the export works in the client; not walked check by check | — |

## Decisions

1. **Stair labels is step 102**. Opened from open items whose files no step in flight owns.
2. **`eqmap.stair_marks` is the one stair finder** (task 1). `mapview._stair_labels` draws from it (its `rooms_by_id` argument dropped); `StairMark` gains `z_lo`, `z_hi` (the corridor's two end heights) and `flights`, `landings` (`stair_shape`'s) for the page's tooltip.
3. **A stair is labelled in every band holding some height in `[z_lo, z_hi]`** (task 1, `eqmap.stair_layers`), each label 2 u over the middle of the run's part in that band; a stair inside one band keeps its one label at its mid height. The page's EQ export view draws all layers on one sheet, so a crossing stair's labels sit on top of each other there.

## Follow-ups

- No acceptance build has a stair crossing three layers (seeds 13 and 11: every stair crosses two); only `test_s102_a_tall_stair_is_labelled_on_every_layer` shows one (task 2) ([P-2-33](../../OPEN.md#p-2-33), fixed by step 116).
