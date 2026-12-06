# Archive — S-301 Door sill

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door sill is step 301** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A door sill where a built corridor's floor grid jumps** (task 1, `5aff93b4`): `geometry.MeshBuilder._lay_door_sills`
   cuts the corridor's floor across the opening `DOOR_SILL_DEPTH` (8 u) out from the wall plane at every door in
   `sill_ends` (its floor is its built room's material on another room's grid, lines off by more than 0.01 u) and gives
   the strip `sill_material` (the room's built wall, else the corridor's, else the set's dressed `<set>_wall`,
   registered by `register_sill` when no room has it), laid on the room's grid. Raced graph 12 and 16 (2001-2010) and
   dungeon 1-10: 153 of 153 jumping doors have a sill (119 flat, 30 stair, 4 bridge; all to-doors); 725 other doors
   unchanged; `floor_seams` classes and walk gate identical in 30 of 30. Goldens moved by the split faces alone
   (`aa7d63c5`: 12 `.eqg`, 3 geometry hashes; old hashes with the sill switched off).
3. **Stock survey** (task 1, scratch, 23 `.s3d` built dungeons and cities, read only): a same-texture floor grid jumps
   bare on a door line far more often than a strip lies there (unrest 317 threshold jumps, frozenshadow 468, velketor
   410, cazicthule 281, tiled floors among them); trim strips between floors are few and 2-14 u deep (vexthal
   `vtrailtrim01` 5-11 u, hohonora `hohtrim08` 6.5-7 u). Hence 8 u.

## Follow-ups

- **The sill's depth and material are a call to check in 3D**: 8 u (the stock trims' depth, not the card's "about a
  tile", 28 u) in the room's built wall, else the corridor's, else the floor set's dressed wall. Not looked at in 3D or
  the client.
- **Stock mostly lets the grid jump bare at a door**: the survey found far more bare same-texture grid jumps on door
  lines than trim strips (decision 3). If the sill reads as too busy, the stock answer is to leave the jump.
