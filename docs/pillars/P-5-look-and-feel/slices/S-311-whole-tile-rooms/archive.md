# Archive — S-311 Whole tile rooms

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Built rooms sized in whole tiles of their floor (`_size_built_rooms`, `covered.laid_tile`/`whole_tiles`); a breach bound never under its pair's room gap; seat grid a sixth of a bound; pinned tests and goldens moved | `f64a9d33` `d65cad8f` `aeb6e28e` `2a27dd08` `2cde9b8a` |
| lead | The map oracle reads the walk surface's cut pieces; two pins moved by this step (dug ramp seed 3, cave ramp seam seed 3001); a lava floor's corners kept exact (10 of 63 mine builds had an open seam, now 0), and `mine_delve_ogre_rough` re-recorded | `2f80bb4c`, `e7dfc906`, `3155e70a` |

## Decisions

1. **Whole tile rooms is step 311** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock sizes a laid room in whole tiles** (task 1, `f64a9d33`): over the floor|wall feet of 25 `.s3d`
   dungeons, in the laid-tile ones (guktop, gukbottom, najena, akanon) opposite walls pair 903 both on a whole
   tile, 203 one, 235 neither: where one wall meets a whole tile the other does 82% of the time. Caves sit at
   chance. So the fix is the layout's, not `covered.py`'s.
3. **A built room is whole tiles of its floor across and deep** (task 1, `f64a9d33`):
   `LayoutGenerator._size_built_rooms` rounds each side to the nearest whole count of `covered.laid_tile`
   inside the race's bands, right after the band fit and before the rooms are placed, on the floor
   `_floors_to_be` reads by realizing the semantics on a copy; a pass after the real realize catches a floor
   that came out otherwise (none in the sweep). Raced graph 12 and 16, seeds 2001-2010: 36 of 36 bands whole
   tiles (was 36 of 37; 12/s2006 room_6's north band 37.9 u). Sizing after placement instead dropped the only
   breach of 12/s2002 and 12/s2010.
4. **Task 1's Owns widened into the layout's breach and seat code** (the lead, 2026-12-07: option 2, "Losing a
   breach is a regression"): whole tile rooms left two intrusion pairs with their Threshold alone over raced
   graph moderate 16 and 24, seeds 2001-2035 (none before), so `_breach_bound` and `SEAT_STEP` changed too.
5. **A breach bound is never under its pair's room gap** (task 1, `aeb6e28e`): 16/s2007's sanctum rooms grew
   48 to 56.2 u, its halls shortened, and its bound fell from 72.1 u to 64.7 u, under the 67 u gap the giants'
   rooms keep from it, so no seat could put it in reach. `_breach_bound` takes the longest hall as at least
   `_room_gap` of the pair. 24/s2004's cause was the sanctum's plan-stage seat sitting across the warren's one
   breach line; the seats on the floors found no place that kept every pair's reach.
6. **The seat grid is a sixth of a bound** (task 1, `aeb6e28e`; a third before): with the bound floor alone
   raced 16 read 180 links and 21 pairs short of three (181 and 20 before). With both, raced moderate seeds
   2001-2035: 16 rooms 181 links, 20 short, 0 Threshold-only (before 181, 20, 0); 24 rooms 194, 4, 0 (before
   191, 7, 0). Layout time over those 70 builds 438 s to 447 s.
7. **Pinned tests whose scenario moved took the seed that shows it** (task 1, the lead's rule): a return pair
   classic 24 seed 2892 to 2936; the hang 16 seed 2016 to 2021; the pool clamp lava forge seed 1 room_4 to seed
   4 room_1; the Level brought down with its pits at one room kobold 16 seed 2016 to 2004 (on 2016 the conflict
   pass would now drop corr_0, so `_links_sound` keeps the Level up). The longer stair (16/s2006) still happens
   there: the pair now has 3 links, its stair room_1-room_11 273.2 u within 332.0 u. The race-less climb count
   (seeds 2000-2009) went 7 to 5, every seed keeping its three links.
8. **Two pinned cases have no seed left** (task 1): the hall-cap judge (step 208) judges no link past the cap on
   any raced graph moderate 16 seed 2000-2059, moderate 24 or dramatic 16 seed 2000-2029, nor did it on 16/s2002
   before; its test moved to 16/s2023 (longest stair breaches, 3+3 links, no refusal), as 2002's fortress-warren
   pair now builds 2. The door move (step 169) shows on no 24-room seed 2000-2259 nor 16-room 2000-2099 (1 of 24's
   2000-2059 before, 2030, which now gets its breach without it); its case is dropped from the test.
9. **Past the layout files** (task 1, `2cde9b8a`): the Theme Tomb golden recaptured (all five rooms resized to
   28.1 u tiles); the outdoor fortress shrink is needed by no seed of 0-59 now (37 was), by 199 alone of 0-299, so
   its found-not-pinned window is 150-209; 13 room recordings re-recorded.

## Follow-ups

- **A later pair's plan-stage seat can cost an earlier pair its reach** (24/s2004 before `aeb6e28e`): the
  plan-stage seats don't weigh what a move costs the other pairs (only the floors' stacked seat does,
  `dearer`). The finer grid hides it in the sweep; it isn't fixed.
- **A user's resize breaks whole tiles**: `generators/resize.py` and `generators/edits.py` scale a built room
  by a share, so its bands' far wall can miss whole tiles again.
- **An open seam in raced 16/s2002 room_11** (a mine forge with a lava pool, natural floor): its floor and rock
  wall foot meet 0.01 u apart in z near the corr_0 door, so the outline check reads an open seam (geometry's;
  every room and corridor is still reached).
- **The door move (step 169) has no test**: no searched build uses it since step 311, so it needs a case built
  to order (a pair whose every candidate meets its own link).
- **A few climbs grew** (raced moderate seeds 2001-2035): 24/s2023's links climb 440 u and 447 u (182-186 u
  before) and 16/s2006's Threshold 332 u (86 u before), while 16/s2007 and 24/s2006 lost theirs (335 u, 338-342 u
  before). Links over 100 u: 16 rooms 19 to 20, 24 rooms 14 to 10.
- **A repeated slab breaks reachable-only** (lead, batch `c6a48746`): `test_properties_mapgeom::test_reachable_only`
  fails on a slab world with one slab repeated four times, once the test's source changes (new Hypothesis examples);
  it fails on `37ab8d82` too.
