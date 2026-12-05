# Archive — S-221 Feature check

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `check_features` reads the corner test only at diagonal necks (ndimage label plus a neck merge, a point mode of `_clear_at`): 221-226 to 126 ms over rough seeds 1-5, 290 verdicts identical over seeds 1-40 | `0c8db0dc` |

## Decisions

1. **Feature check is step 221** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **`check_features` reads the corner test only at diagonal necks** (task 1). `_label_free` labels 4-connected with
   `scipy.ndimage.label` (scan order) and joins only `_diagonal_necks`: a diagonal pair with a free cell beside both is
   joined through it already, so `corner` matters nowhere else. `check_features` asks the outline and the clear test only at
   those corners, through `_clear_at(over=False)` (a point mode, `_clear_points`, with the dense pass's windows and
   arithmetic), and skips the pocket readings when the doors' label is the only one. `_free_cells` is unchanged (a test
   reads it). The two new helpers sit beside `_label_free` and `_clear_at`, a small widening of Owns. Rough seeds 1-5,
   34 feature rooms, alone, best of 7: 221-226 to 126 ms (about 3.7 ms a room); labelling 33 to 10 ms, the corner grid's
   contains and clear test (about 67 ms) nearly gone. Seeds 1-40: 1200 rooms and 290 `check_features` verdicts identical;
   20000 random masks and 870 real labelings equal the old `_label_free`; the point mode equals the dense pass at 1.66 M points.

## Follow-ups

- `check_features`' largest cost is now the grid's `Outline.contains` (about 44 ms of 126 over rough seeds 1-5, a third),
  in `generators/outline.py`; a row-scanline test over the grid could cut it. Then the dense `_clear_at` on the grid
  (about 24 ms).
