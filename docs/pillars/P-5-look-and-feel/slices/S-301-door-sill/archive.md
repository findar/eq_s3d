# Archive — S-301 Door sill

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Where a built corridor's floor runs on another room's grid at a door, an 8 u sill of the room's (or corridor's, or the set's) built wall material lies flush across the opening on the room's grid, cutting the corridor's walls and ceiling on its line and ending on an existing floor line, only in the straight stretch out of the door (fixed after the batch run found an open edge): 151 of 153 such doors (2 within 4 u of a bend stay bare), 725 others unchanged; seams and the walk gate unchanged over 30 builds; stock survey: the jump is mostly bare, trim strips in a few zones (accepted by the lead, for the user's look) | `5aff93b4`, `aa7d63c5`, `48e14649`, `7648314f`, `d4b5adb9` |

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

4. **The sill's cut opens no edge** (task 1, `48e14649`; the batch's full run on `e8d2d27f`): the first cut split only
   the floor, so a Seam 0.04 u past the sill's line left a sliver whose edges had one face (gate: "open seam at the
   seam", classic_eq temple 10 rooms, attempt seed 242886303). The cut now splits the corridor's walls and ceiling
   on the line too, ends on a corner line within 1 u (`SILL_SNAP`), and stays in the straight run out of the door
   (a run under `SILL_MIN`, 4 u, takes none: 2 of 153 jumping doors). Every one-faced edge left is a piece of one
   the build had without sills. Room recordings moved with the split walls (`7648314f`).

## Follow-ups

- **The sill's depth and material are a call to check in 3D**: 8 u (the stock trims' depth, not the card's "about a
  tile", 28 u) in the room's built wall, else the corridor's, else the floor set's dressed wall. Not looked at in 3D or
  the client.
- **Two jumping doors take no sill** (raced16/s2010 corr_13, dungeon 7 corr_10): a bend or jog leg within 4 u of
  the door leaves no straight run for one; the grid still jumps there on the bare door line.
- **Stock mostly lets the grid jump bare at a door**: the survey found far more bare same-texture grid jumps on door
  lines than trim strips (decision 3). If the sill reads as too busy, the stock answer is to leave the jump.
