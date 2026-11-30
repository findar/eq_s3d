# 1 — Measure stock's entrance gap

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
Numbers for [S-42-Req-1](../requirements.md#s-42-req-1). In the stock outdoor zones whose landscape holds a dungeon's way in
(start from the zones step 35 measured for the outdoor-dungeon Sizes, and any Classic-PoP zone with a cave mouth, cliff
opening or ruin entrance into its own dungeon), measure for each way in: the distance to the zone's walkable edge on its
approach side (and to the Rim's foot), and the walk from where the player arrives (each zone-in point, and the zone's safe
point where it is outdoors) to the way in, straight-line and over walkable ground. Record p10/p50/p90 in a `styles/`
block, as `scripts/stair_survey.py` records `vertical`, and propose the target gap and Spawn distance in the commit body.

## Done when
- [ ] `python scripts/entrance_gap_survey.py` prints per-zone rows and the quantiles, and writes the `styles/` block; the
      zones measured, the way ins found, and how each was identified are in the commit body.
- [ ] Where zone-in points come from (the client's files, or the local EQEmu server's `zone_points` and `zone` tables in
      `F:\emu\server`) is stated, and the script runs without the server where it can.
- [ ] `tests/test_entrance_gap_survey.py` covers the measuring on a synthetic zone; quick tier passes.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); `F:\everquest_rof2` is read-only (never write there).
- A way in is the player-facing opening, not the zoneline into the dungeon zone itself; say how the two are told apart.

## Result
✔ 08e222f · 3411 passed
