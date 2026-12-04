# Archive — S-206 EQTZ water

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `EqtzZone.regions` is the server's `.wtr` box mirrored across x = y (its turn about z reversed, its scale applied): water agrees in 119 of 119 boxes (was 93), moving in buriedsea, commonlands, icefall, lopingplains, moors, oldcommons, suncrest and toxxulia; no survey figure moves | `54f21864` |

## Decisions

1. **EQTZ water is step 206** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **EQTZ water is the server's `.wtr` box mirrored across x = y** (task 1, `EqtzZone.regions`). zone-utilities'
   `awater` writes each area unchanged (centre, turns in degrees, scale, half-extents; `OrientedBoundingBox` is
   `T * S * R`), in a frame with x and y swapped against the server's own terrain map; only 1 of 248 boxes agrees
   unmirrored. Mirrored, the lakes sit in the terrain's basins (commonlands' lake over ground at -43 under a top
   at -41; unmirrored, off the tiles), and the turn about z changes sign: over the 26 turned water boxes the terrain
   lies under the water's top at 0.32 of the points with the old `+rz`, 0.43 with `-rz`. The scale multiplies
   the extents (every stock area is scale 1). Over the 51 zones with a version 2 `.wtr`, 248 matched boxes: points inside agree both ways for 181 before, 244 after; water (type 1)
   93 / 119 before, 119 / 119 after. The 4 left are icefall's `ASL` ice, turned about x and y, which `ZonRegion`
   can't hold.
3. **The water moves in buriedsea, commonlands, icefall, lopingplains, moors, oldcommons, suncrest and
   toxxulia** (task 1): their turned water boxes. Centres and extents don't move, so no survey figure does
   (`stair_survey.water_shafts` reads only those); none was re-run. Turned zone lines and other areas also move in
   arthicrex, barren, commonlands, direwind, hillsofshade, icefall, innothuleb, lopingplains, mesa, mistythicket,
   moors, northro, oldcommons, olddranik, oldfieldofbone, oldkithicor, pellucid, precipiceofwar, southro,
   steamfontmts, sunderock and toxxulia.

## Follow-ups

- **The server's EQTZ water is mirrored against its own map.** Its `maps/water/*.wtr` boxes sit at (y, x) of where
  the terrain's lakes are, so on the local server a mob in commonlands' lake reads dry and one on the hill at its
  mirror reads wet. Not checked in the test client; the fix is upstream (zone-utilities' `eqg_v4_loader` area
  location, or `awater`), not in our files.
- **Water named without `AWT` is missed.** The server's `.wtr` marks 13 areas water by their type flag (atiiki's
  `pondbottom`, `river01`...; direwind `water_a`/`water_b`; elddar `pond`; mesa `RiverVolume`, `PoolAVolume`;
  steppes `River1`, `LakeArea`), but `stair_survey` takes `AWT` names only and `DatArea` drops the type.
- **One `.wtr` box has no area here and one sits 4.9 u lower.** shardslanding's `.wtr` has a zone line at
  (501.8, -152.7, -310) no area of the stock `.dat` makes (the server's map may be from another client build);
  steamfontmts' `ATP_3_Dragonscale` is the server's at z 70.0, ours 74.9: the ground under its spot is read
  differently there (every other box agrees to 0.01 u). Neither is water. nektulos's `.wtr` is version 1 (the
  `.s3d` zone) and oldfieldofboneb has none.
