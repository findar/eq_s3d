# Archive — S-254 Region edges

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Region edges is step 254** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The edge wanders in `generators/wilderness/synth.py`** (task 1): `_fine_source` gives each fine cell the matrix cell it paints its kind and base height from; a cliff or lava region trades the quads within 1.5 of its plains edge, ranked by signed distance plus smooth noise (4-quad features, gain 2), keeping each component's quad count and one piece. Frozen cells, the perimeter ring and Spawn's cell never move; a wander that strands ground reverts.
3. **The outdoor dungeon's scarp stays a grid block** (task 1): it is frozen (its face carries the cliff opening), so only non-frozen regions wander; an outdoor dungeon's lava patch does.
4. **Owns widened to the golden files** (task 1): the wilderness entries of `tests/test_site_builds.py`, `tests/test_layout_engine.py` and `tests/test_material_names.py` recaptured.

## Follow-ups

1. A scarp host's cliff (frozen, carrying the cliff opening) still runs along the grid; wandering its back and ends needs the entrance planning re-checked.
2. Any height change re-draws a wilderness's ground jitter, trees and Sites zone-wide (step 248 seeds the jitter from a CRC of the heights; tree and Site placement index the eligible quads), so a local terrain edit moves far-off objects too.
3. That re-draw tips two tests that rest on draws (task 1, not fixed: no seed swaps): `test_site_placement::test_farmsteads_keep_their_barns_altars_stand_and_the_survey_reads_one_site` finds 0 altar stones in seeds 1-20 (6 shrines; before, 1 in 3; the altar is a 15 % stand-in), and `test_site_bands::test_gate_first_try_rate_holds` reads dense 79/80: seed 1059's lone hut `site_0240` at (1510, -2953), on flat ground 64 quads from any cliff, cuts off playable cell (168,72), a Site placement the gate rejects.
