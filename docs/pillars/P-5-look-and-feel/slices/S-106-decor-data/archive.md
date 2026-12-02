# Archive — S-106 Decor data

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Decor data is step 106** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The retag lives in `rules/decor/tags.toml`, not `catalogue.json`** (task 1; widens its Owns). `tags.toml` is where a reviewed tag goes: it wins over the auto-tagger's proposal and survives a re-tag, which rewrites `catalogue.json`. VSPBLOCK301 is `kind = "brick"` (debris, as rock).
3. **Models draw at stock's median scale** (task 1). The limit was `generators/decor/placement.py` `size_of`, holding stock's p50 to 0.5-2; it is gone, so a model draws at the scale `prop_catalogue.HUGE` already judges its size at. 608 placeable models had a p50 outside 0.5-2 (145 under, 463 over). It moves nearly every decorated build (280 of 300); the TOMB golden is recaptured. `test_a_round_model_leaves_no_pocket_by_a_wall` keeps GKROCKS401 at scale 2, where its case was found.
4. **A built zone has no sky lid** (task 2). `scripts/decor_survey.py` `Surfaces` reads a lid only for a stock mesh (`floors_up` False): the client draws a built zone's sky, so its top ceiling is a room's. A share-of-floor test can't tell them apart: a built zone's top ceiling covers 0.04-0.73 of its floor (city, temple, dungeon seeds 1-20), stock lids within reach 0.15-0.99, stock dungeons' top chambers under 0.07.

## Follow-ups

- **The auto-tagger reads BLOCK as rock** (task 1): CABLOCK103, CABLOCK105, CHOPBLOCK200 (a chopping block), ERUBLOCK and MIRBLOCK701 are placeable and tagged rock. `scripts/prop_catalogue.py`'s name pattern and a re-tag; only VSPBLOCK301 was fixed.
- **`open_ground` was screened at the limited scale** (task 1): `prop_catalogue.py screen` reads `size_of(...).scale`, so the catalogue's `open_ground` for models whose p50 is outside 0.5-2 was judged at the old size. Re-run the screen.
- **Bigger Props and the gate** (task 1): models with a stock p50 over 2 now draw bigger (NIHCHAIN803 at 24, FGROCKS304 at 6). The decor gate and band sweeps (`test_decor_bands`, the gate tier) are the lead's batch; not measured here.
- **Stock dungeons' tallest chamber still reads as sky** (task 2): the stock lid is still the zone's top ceilings, so a stock dungeon's tallest chamber (under 7 % of its floor) reads open. Needs a stock lid test other than floor share. `scripts/wall_survey.py` (line 253) reads a built zone's top the same way.
- **Not looked at in 3D** (tasks 1-3).
