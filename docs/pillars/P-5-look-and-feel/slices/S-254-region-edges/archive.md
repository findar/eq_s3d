# Archive — S-254 Region edges

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A cliff or lava region's edge swaps ground with the plains beside it within 1.5 quads by seeded smooth noise, each region keeping its quad count and staying whole (`generators/wilderness/synth.py`): straight edge runs 100 % to 24-64 %; the gate ignores a cut-off piece under one player footprint (9 u², `CUT_MIN_AREA`), one verdict flipped (seed 1059 dense's 1-sample hut corner); the altar case built on purpose | `cc98aa5b`, `2e428174`, `2a074822`, `446a1016` |

## Decisions

1. **Region edges is step 254** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The edge wanders in `generators/wilderness/synth.py`** (task 1): `_fine_source` gives each fine cell the matrix cell it paints its kind and base height from; a cliff or lava region trades the quads within 1.5 of its plains edge, ranked by signed distance plus smooth noise (4-quad features, gain 2), keeping each component's quad count and one piece. Frozen cells, the perimeter ring and Spawn's cell never move; a wander that strands ground reverts.
3. **The outdoor dungeon's scarp stays a grid block** (task 1): it is frozen (its face carries the cliff opening), so only non-frozen regions wander; an outdoor dungeon's lava patch does.
4. **Owns widened to the golden files** (task 1): the wilderness entries of `tests/test_site_builds.py`, `tests/test_layout_engine.py` and `tests/test_material_names.py` recaptured.
5. **Owns widened to `generators/sites/` (placement) and `tests/test_site_placement.py`** (task 1, the lead): the altar test judges a pinned stand-in instead of a 15 % draw over seeds 1-20.
6. **A cut-off piece under one player footprint is not a cut** (task 1, the lead; Owns widened to `analyzer/footprints.py`'s cut-piece judgment and `tests/test_gate_footprints.py`): `CUT_MIN_AREA` = (2 x `PLAYER_HALF_WIDTH`)^2 = 9 u^2, the player's clearance square, after decor's `WALLED_OFF`. Seed 1059 dense's hut left a 1-sample island in its inside corner; the whole gate run flipped only that verdict.

7. **The corpus recorders choose a covering seed** (fix-forward of the batch full run; Owns widened to `scripts/record_worlds.py`, `scripts/record_rooms.py` and their corpus tests): the wander re-drew pinned seeds' points and Sites, so the corpora lost a point over the hill (outdoor_river) and the ruin and watchtower (wilderness_farmstead), at unchanged rates (no generator regression: seeds 1-300, river-edged outdoor dungeons with a point over the hill 101 -> 88, plain ones 40 -> 40; wilderness ruins 24 -> 22, watchtowers 22 -> 22; human wildernesses over 1-800, ruins 70 -> 63, watchtowers 39 -> 46). A recipe with `covers` (and `most_sites`, a size cap) takes the first seed from its own that holds those cases: outdoor_river 1 -> 9, wilderness_farmstead 185 -> 282 (farmstead, watchtower), wilderness_sites 116 -> 118 (ruin).

## Follow-ups

1. A scarp host's cliff (frozen, carrying the cliff opening) still runs along the grid; wandering its back and ends needs the entrance planning re-checked.
2. Any height change re-draws a wilderness's ground jitter, trees and Sites zone-wide (step 248 seeds the jitter from a CRC of the heights; tree and Site placement index the eligible quads), so a local terrain edit moves far-off objects too.
