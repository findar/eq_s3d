# Archive — S-254 Region edges

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Region edges is step 254** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The edge wanders in `generators/wilderness/synth.py`** (task 1): `_fine_source` gives each fine cell the matrix cell it paints its kind and base height from; a cliff or lava region trades the quads within 1.5 of its plains edge, ranked by signed distance plus smooth noise (4-quad features, gain 2), keeping each component's quad count and one piece. Frozen cells, the perimeter ring and Spawn's cell never move; a wander that strands ground reverts.
3. **The outdoor dungeon's scarp stays a grid block** (task 1): it is frozen (its face carries the cliff opening), so only non-frozen regions wander; an outdoor dungeon's lava patch does.
5. **Owns widened to `generators/sites/` (placement) and `tests/test_site_placement.py`** (task 1, the lead): the altar test judges a pinned stand-in instead of a 15 % draw over seeds 1-20.
4. **Owns widened to the golden files** (task 1): the wilderness entries of `tests/test_site_builds.py`, `tests/test_layout_engine.py` and `tests/test_material_names.py` recaptured.

## Follow-ups

1. A scarp host's cliff (frozen, carrying the cliff opening) still runs along the grid; wandering its back and ends needs the entrance planning re-checked.
2. Any height change re-draws a wilderness's ground jitter, trees and Sites zone-wide (step 248 seeds the jitter from a CRC of the heights; tree and Site placement index the eligible quads), so a local terrain edit moves far-off objects too.
3. Seed 1059 dense fails the gate's first try (`test_site_bands::test_gate_first_try_rate_holds`, dense 79/80): hut `site_0240` at (1510, -2953) "cuts off" playable cell (168,72), a single 2 u gate pixel in the hut's own inside corner, 1.51 and 1.55 u from its two walls while its four neighbours fall 0.0-0.03 u inside the player's 1.5 u half-width. The free ground there is joined to the hut's floor; the raster can't see it. Waiting on the lead (the gate is off-limits).
