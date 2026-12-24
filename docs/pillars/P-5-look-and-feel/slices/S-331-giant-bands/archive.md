# Archive — S-331 Giant bands

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Bands and ceilings: A giant's band in half tiles, its ceiling at its scale | `b14bf9e9` |
| 2 | Acceptance section: Step 331 giant bands | `3a2aa8b6` |
| 3 | The look: dropped 2026-12-21: replaced by step 393, passed | — |

## Decisions

1. **Giant bands is step 331**. Opened from open items whose files no step in flight owns.
2. **A big tile's band is laid on its own grid of half tiles** (task 1, `covered.band_step`): a
   floor tile wider than `BAND_RANGE` is halved until a step fits (giant 74.5 u: 37.25 u; dragon
   72.0 u: 36.0 u), and the band is one row on that grid. The big-motif floors the race scale picks
   (`library.LARGE`) have a joint at their half tile (the fortress's stone pattern in quarters), so the band's hard edge runs along a joint.
   Tiles up to 40 u are unchanged. A wall off the half-tile grid (none in a built room, which is
   whole tiles across) takes the first halving with a line in range.
3. **A District's ceiling takes its race word where its race scales otherwise than the zone's**
   (task 1, `semantics._apply_race_ceiling`): `giant_dungeon_ceiling`, the shared rock's colour
   and shader; `builder.material_density` already reads the word, so builder.py needed no change.

## Follow-ups

1. **A hall between two giant rooms keeps the zone's ceiling** (task 1): `layout._match_corridors_to_rooms`
   gives a corridor its rooms' floor and wall under its digger's race (S-327), not the ceiling, so a
   giant-to-giant hall has giant walls and floor under goblin-scaled rock. Its ceiling would take
   `semantics.race_material` the same way; `generators/layout.py` is outside this step's Owns.
