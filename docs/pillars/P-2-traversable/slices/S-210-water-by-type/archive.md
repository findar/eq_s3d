# Archive — S-210 Water by type

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An EQTZ area is water by its type as the server reads it (`DatArea.region_name`: a known name prefix first, else type 7 lava, 0 a zone line, any other water): the server's water boxes read as water 105 to 119 of 119; elddar and steppes gain water in `stair_survey`, no stair or shaft moves | `17d9bdc0` |

## Decisions

1. **Water by type is step 210** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An EQTZ area is named by the kind the server reads it as** (task 1, `DatArea.region_name`). zone-utilities'
   `awater` (`BuildAndWriteEQG4`) takes the kind from a known three-letter name prefix (`AWT`, `ALV`, `AVW`,
   `APK`, `ATP`, `ASL`, `APV`, case and all); otherwise from the area's type: 7 lava, 0 a zone line, any other
   water; a name under three letters is no area. `DatArea` keeps the type, and `EqtzZone.regions` gives an area
   without a known prefix the one its type means (`AWT_pondbottom`, `ALV_lava`, `ATP_AFG_arelis`), since a
   `ZonRegion`'s kind is its name prefix. So `stair_survey`'s `AWT` filter and `water_shafts` read it unchanged:
   the slice's Owns there went unused.
3. **Water by type moves 14 areas into water and 1 into lava** (task 1): atiiki 6, direwind 2 (and its `lava`),
   elddar 1, mesa 2, southro 1 (`Spectre Lake`), steppes 2. Against the server's `.wtr` over 248 matched boxes,
   the kind agrees for 230 before, 246 after; water 105 / 119 before, 119 / 119 after. In the survey's zones
   only elddar and steppes move: from no water to water, no shaft (every one of these boxes is wider than deep).

## Follow-ups

- **oldfieldofbone's two `APV` areas are zone lines on the server.** Its `.wtr` gives `APV_crypt` and `APV_temple`
  type 3 (a zone line) where `awater`'s current source reads `APV` as a general area (8): the server's map was
  likely written by another `awater` build. Neither is water; left as `APV`.
