# Archive — S-119 Stock bands

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Finding 1's bands re-derived with step 110's survey (dungeon per room 3.60-7.04, city 4.32-12.78); the city's light and furniture weights lowered so its sweep sits inside (light .45 to .41); the catalogue's observed fields re-read (under 761 models, types 465, mount 79), `near` ties by name | `1d5e2b5d`, `6f266871` |

## Decisions

1. **Stock bands is step 119** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The bands are finding 1's, re-read** (task 1): the same 30 zones, p25-p75 by zone type and the min-max hard edge, now rounded to 0.01. Dungeons per room 3.60-7.04 (hard 0.89-13.74), cities 4.32-12.78 (2.19-18.20); city light .24-.44; the rest within 0.01 of finding 1 (commit `1d5e2b5d` has every band).
3. **The city's lights come down, not the band** (task 1; widens its Owns to `rules/decor/rooms.toml` and `tests/test_decor_rules.py`): lit corridors held the Normal city sweep at light .453 over the new top .44. City light weight 1.1 -> 0.95 and furniture 2.25 -> 2.0, so the room recipe keeps furniture under 36%; sweep medians light .41, furniture .31, 6.75 Props a room. `test_decor_rules`' recipe check quotes the bands and moves with them.
4. **The catalogue's `near` breaks ties by name** (task 1): ties came out in string-hash order, so every `--write` moved it.

## Follow-ups

- **The auto-tagger's proposed `suits` read the old zone types** (task 1): with the re-read `types`, `prop_catalogue.auto_tags` proposes different `suits` on 335 models (`mount` on 14); the stored tags were kept. Re-tagging, and reviewing what it moves, is its own step.
- **Not looked at in 3D** (task 1): the city's fewer lights and furniture.
