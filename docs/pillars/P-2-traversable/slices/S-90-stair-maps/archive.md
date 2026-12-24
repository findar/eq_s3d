# Archive — S-90 Stair maps

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The Map's legend has a `stair (by its shape)` row; the in-game map file labels each stair `Stair`, `Switchback`, `Spiral_stair` or `Water_column` in the band of its mid height (`eqmap.stair_marks`) | `69cab3b3` |
| 2 | Acceptance: step 90's looks (the section left the look list on 2026-12-23, its game check passed) | `277a54dd` |

## Decisions

1. **Stair maps is step 90** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A stair's client label names its shape, in the band of its mid height** (task 1). The eqmap writer is `generators/eqmap.py`: `build_map_file` writes one `P` per stair (`stair_marks`, from `builder.stair_shape`), text `Stair`, `Switchback`, `Spiral_stair` or `Water_column` (stock joins words with `_`), colour (0, 110, 140), size 1, at the stairwell's centre (else the carry leg's middle) 2 u above the stair's mid height, in the band holding that height, else the Main_Band. The legend row is `stair (by its shape)` on the `stairs` layer, only when a stair is drawn.
3. **The label position rule is copied, not shared** (task 1). `eqmap.stair_marks` repeats `mapview._stair_labels`' placement so the task stays inside its Owns (mapview: the legend only).

## Follow-ups

- `mapview._stair_labels` could take its points from `eqmap.stair_marks`, so the page's stair words and the client's labels come from one rule (task 1).
- A stair that crosses map layers is labelled on one layer only (its mid height's); the client shows it on that floor's layer, not both (task 1).
- The stair labels are not looked at in the browser viewer or the RoF2 client yet (task 3).
- The client's map window check (90.2) is held with the other game checks: [P-3-30](../../../P-3-rof2-eqemu/OPEN.md#p-3-30).
