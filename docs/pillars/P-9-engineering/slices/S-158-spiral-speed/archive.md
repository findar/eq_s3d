# Archive — S-158 Spiral speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `spiral_clears` builds its wedges once and tests every point in one numpy pass: 11.4 to 2.7 s over 12 profiled builds, step 120's sweep 270 to 230 s, 1440 of 1440 layouts identical | `52e578c8` |

## Decisions

1. **Spiral speed is step 158** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **`spiral_clears` tests every point at once, with the same sums** (task 1, `52e578c8`): the wedges are built once
   (`spiral_lid`'s knots now come from a shared `_lid_knots`), and the floor and lid at every mark are numpy
   lookups (`searchsorted`, a bisect fallback where the angles are out of order) with `spiral_lid`'s sums
   elementwise. 24-room dramatic about 2.0 -> 1.7 s a build (`spiral_clears` 11.4 -> 2.7 s over 12 profiled
   builds); step 120's sweep 270 -> 230 s wall, 1.79 -> 1.53 s a zone, 1440 of 1440 specs identical; old and new
   agreed on 101405 calls at 5 heights.
3. **Widened past Owns: `spiral_lid`** (task 1): its knot sums moved, unchanged, into `_lid_knots` so
   `spiral_clears` reads the same knots without running `spiral_steps` twice; `spiral_lid`'s `lid` is as it was.
   No test added: no output changes, and the sweep's identical specs are the check.

## Follow-ups

- A stacked build's layout time is now led by `layout._seat_intruder` (about 5 s of 12 profiled 24-room dramatic
  builds, its own loops), then `room_layouts._path`/`_by_wall` and `layout._separate_rooms`.
