# Archive — S-185 Text zones

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `core/zon.py` reads the `EQTZ` header and `core/terrain_dat.py` its `.dat` terrain and `.tog` groups in the server's frame; both stair surveys load them: 0 to 53 zones read, the well shares unchanged (170 dungeons, 820 turning stairs) | `c5e2f6dc` |

## Decisions

1. **Text zones is step 185** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The EQTZ zones read in the server's frame** (task 1, `core/zon.py` `ZonText`, `core/terrain_dat.py`). The
   text ZON only names the grid; the terrain and every object are in `<name>.dat` and its `.tog` groups, placed
   as EQEmu's `Map::LoadV2` places them (x from latitude). All 53 read to the last byte; cryptofshade, pellucid,
   zhisza, thalassius and feerrott2 match the server's own `maps/base/*.map` to 1e-4 u, object for object.
3. **An EQTZ zone is indoor by its underground floor** (task 1, `stair_survey.UNDERGROUND`): the share of its
   models' floor 8 u or more under the terrain over it, at least `INDOOR` (0.5). The ceiling share can't judge
   a terrain zone (elddar's trees 0.97, cryptofshade 0.02); underground, cryptofshade is 0.97. 17 of 53 pass.
4. **Stock's well shares stand** (task 1): the EQTZ zones add 17 dungeons and 36 turning stairs to the well
   survey (`.eqg` 128 dungeons, 667 stairs), and no wells; ungated, all 53 hold 107 such stairs, none with a
   well edge. `styles/dungeon.json` `stair_wells` keeps 0.66 / 0.09 / 0.26.
5. **`stair_survey`'s default zones are unchanged** (task 1): `--eqg cryptofshade` loads it (7 stairs, no
   switchback or spiral); its default `EQG_ZONES` and the profile it feeds were not re-run.

## Follow-ups

- **The underground test lets outdoor zones in.** Models sunk into the terrain read as underground: northro's
  buttes (0.78), valdeholm's hillside houses (0.53), shardslanding, southro. They add stairs but no wells; a
  per-stair test (a solid roof over the treads) would judge an EQTZ zone's stairs one by one.
- **The EQTZ terrain's quad flags beyond the hole (0x02, 0x04, 0x80) aren't known.** Seven zones flag nearly
  every quad 0x02 (northro, elddar, theater); the server's maps keep those quads, and so do we.
- **The EQTZ water areas aren't checked against the server.** `EqtzZone.regions` centres an area as
  zone-utilities does, with its scale left out; no `.wtr` was compared.
- **`stair_survey`'s defaults and the profile built from it don't take the EQTZ zones yet.**
