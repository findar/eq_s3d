# Archive — S-106 Decor data

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | VSPBLOCK301 retagged; models draw at stock's median scale (GENMETCRATE700 0.5 to 0.25); a chamber lays fewer tables and crates | `f032ae1f`, `be8a5683`, `d1f8c8c4` |
| 2 | Open sky read only where the zone has none over it (climax read covered, seeds 1-20: city 1 to 20, temple 3 to 20, dungeon 8 to 20) | `c8766c85` |
| 3 | Acceptance: [step 106](../../../../acceptance/S-106-decor-data.md) | `6dd2d1fc` |

## Decisions

1. **Decor data is step 106** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The retag lives in `rules/decor/tags.toml`, not `catalogue.json`** (task 1; widens its Owns). `tags.toml` is where a reviewed tag goes: it wins over the auto-tagger's proposal and survives a re-tag, which rewrites `catalogue.json`. VSPBLOCK301 is `kind = "brick"` (debris, as rock).
3. **Models draw at stock's median scale** (task 1). The limit was `generators/decor/placement.py` `size_of`, holding stock's p50 to 0.5-2; it is gone, so a model draws at the scale `prop_catalogue.HUGE` already judges its size at. 608 placeable models had a p50 outside 0.5-2 (145 under, 463 over). It moves nearly every decorated build (280 of 300); the TOMB golden is recaptured. `test_a_round_model_leaves_no_pocket_by_a_wall` keeps GKROCKS401 at scale 2, where its case was found.
4. **A built zone has no sky lid** (task 2). `scripts/decor_survey.py` `Surfaces` reads a lid only for a stock mesh (`floors_up` False): the client draws a built zone's sky, so its top ceiling is a room's. A share-of-floor test can't tell them apart: a built zone's top ceiling covers 0.04-0.73 of its floor (city, temple, dungeon seeds 1-20), stock lids within reach 0.15-0.99, stock dungeons' top chambers under 0.07.
5. **A chamber lays fewer tables and crates** (task 1, a fix after the lead's batch; widens its Owns to `rules/decor/rooms.toml`). The dungeon band sweep failed on furniture (median 0.167 of .09-.15). Neither the retag nor the scale moved furniture (152 of 939 Props over seeds 0-40 before task 1, 153 of 940 after: 16 %); the median had sat on the band's top (0.153 over 0-40 but 11) and so had containers' (0.114 of .03-.11), and task 1's re-draw with seed 11 back tipped it. `[weights.kinds.chamber]` (furniture 0.09, container 0.64, debris 1.44): the chamber's laid table and crate stack were the source. Medians after: furniture 0.111, containers 0.100, light 0.438, debris 0.294, per room 4.00; the same on master `763d1c28` with it.

## Follow-ups

- **The auto-tagger reads BLOCK as rock** (task 1): CABLOCK103, CABLOCK105, CHOPBLOCK200 (a chopping block), ERUBLOCK and MIRBLOCK701 are placeable and tagged rock. `scripts/prop_catalogue.py`'s name pattern and a re-tag; only VSPBLOCK301 was fixed.
- **`open_ground` was screened at the limited scale** (task 1): `prop_catalogue.py screen` reads `size_of(...).scale`, so the catalogue's `open_ground` for models whose p50 is outside 0.5-2 was judged at the old size. Re-run the screen.
- **Bigger Props and the gate** (task 1): models with a stock p50 over 2 now draw bigger (NIHCHAIN803 at 24, FGROCKS304 at 6). The decor gate and band sweeps (`test_decor_bands`, the gate tier) are the lead's batch; not measured here.
- **Stock dungeons' tallest chamber still reads as sky** (task 2): the stock lid is still the zone's top ceilings, so a stock dungeon's tallest chamber (under 7 % of its floor) reads open. Needs a stock lid test other than floor share. `scripts/wall_survey.py` (line 253) reads a built zone's top the same way.
- **A wall Prop at a cut floor edge leaves its room** (seen with task 1's fix, from step 103): on master `763d1c28` dungeon seed 11's WALLTORCHARMSTUB200 (292.8, -54.0, 115.4), in its climax, no longer maps to a room's floor node in `decor_survey.measure_zone`, so the seed read 4 Props in 5 rooms (0.80, under the hard edge 0.9). The fix's draw gives it 6 (1.20); the survey's read of a Prop by a floor cut at a low ceiling's edge is not changed.
- **Not looked at in 3D** (tasks 1-3).
