# Archive — S-88 Speed and tidy

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The finger shave 69.7 to 15.5 ms a room: a rough room draws in 50.9 ms (105.1 on master, 35.4 before step 79), outlines identical on 578 rooms | `dbdeb9ee` |
| 2 | `stair_survey` reads regions through `site_survey.regions_of` (identical over 47 zones); the stacked-corridor test split per build (longest 3.9 s); the bridge count stops at 12 (13.4 s) | `7207df6e` |

## Decisions

1. **Speed and tidy is step 88** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The shave is sped up, not skipped** (task 1): no cheaper test of which rooms can hold a finger was added, since
   any new skip could miss a finger the shave cuts today. The shave reads the same samples in the same floats: the
   raster a row at a time, the opening by runs along each row instead of two distance transforms, the finger length
   settled from a piece's box where it can. Outlines identical over rough seeds 1-20 (578 of 578 rooms).
3. **The Bridge third stops at its third** (task 2): `test_a_third_of_the_sweep_grows_a_bridge` needs every plan's
   answer only when fewer than a third grow one, so it reads the plans until 12 have, the kinds that grew the most a
   second of planning first (12 in the first 21). Its 36 plans can't be split per case and keep the one count. The
   stacked-corridor test is one test per build (32), as step 81 split its sweeps; both stay `slow`.

## Follow-ups

- The shave still costs about 8 ms a rough room (the coarse look and, for about a third of rooms, the fine one, split
  about evenly between the rasters and their openings): a room draws in about 30 ms against 22.5 ms before step 79
  (task 1). A cheaper sound test of which rooms can hold a finger would take the rest.
- `test_a_third_of_the_sweep_grows_a_bridge` is 13.1-13.4 s, close to the 15 s line (task 2): most of a plan's time is
  dressing its rooms (wall outlines and room features), which the count doesn't need.
