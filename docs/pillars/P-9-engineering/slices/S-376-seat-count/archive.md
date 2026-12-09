# Archive — S-376 Seat count

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A seat counts a pit by its square (`_pit_fit`, a numpy screen, exact near a test's line), the pit drawn once whole: raced drawn seeds 14.6 to 11.7 s, every spec identical | `486e9f4b` |

## Decisions

1. **Seat count is step 376** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Task 1 widened to the pit draw in `generators/geometry.py`** (`stair_layout`, `_layout_stair`, `_layout_pit`, `_pit_angles`, `_pit_shape`, new `_pit_fit`, `_pit_screen`, `_pit_passes`), as step 362's was. The square a seat compares is fixed by which shaft and lap count first pass the draw's tests (slope, clearance, section rise), so it can't be had from `layout.py` without them: `_pit_fit` finds that pick with a numpy screen, drawn exactly only within a band of a test's line, and a count's layout (`bounds=True`) is the square alone. `layout.py` changes only its two calls.
3. **The screen only screens.** numpy's `sin` is not promised to round as `math.sin`, so a value within `PIT_SCREEN_Z` (1e-7 u), `PIT_SCREEN_SLOPE` (1e-5) or a face under `PIT_SCREEN_FACE` (1e-2 u²) of a line goes to the exact draw; 11 160 `_pit_shape` inputs came out identical to HEAD.

## Follow-ups

1. A raced plan's seat count is now mostly layout logic, not pits (drawn seed of 2001: 2.5 s, `_seat_on_floors` 2.1 s profiled, of it `_judged_reach` 1.1 s and the Switchbacks' `_layout_stair` ~0.7 s). The next lever is fewer re-plans of the same routes across the 13 `reach()` counts, not the draw.
