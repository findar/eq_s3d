# Archive — S-47 Zone row

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stock's zone rows measured by zone type from the local PEQ database into `styles/zone_row.json` (`scripts/zone_row_survey.py`) | `ef73d09d` |
| 2 | The exported SQL sets the zone row from the build's zone type: `ztype`, `time_type`, sky, outdoor casting, levitate, clip planes, fog density and the five fog sets (`sqlexport.zone_row_values`) | `0e0aee23` |
| 3 | Acceptance: step 47's looks (the section left the look list on 2026-12-23) | `82551c2c` |
| 4 | The looks: 47.1 and 47.2 passed 2026-12-23 on the owner's word that the export works in the client; not walked check by check | — |

## Decisions

1. **Zone row is step 47**. Opened from open items whose files no step in flight owns.
2. **Stock's indoor/outdoor flag is `time_type`, not `ztype`** (task 1, `ef73d09`). PEQ keeps `ztype` at 255 (EQEmu: "usually FF"); `time_type` carries umbrella decision 19's list (0 indoor dungeon, 1 outdoor, 2 outdoor city, 3 dungeon city, 5 outdoor dungeon). The export writes both, plus sky, clips, density and all five fog sets, from `styles/zone_row.json`.

## Follow-ups

- [S-17 acceptance](../S-17-export/tasks.md) X.2 still says the zone row keeps its fog, clip planes and sky and that `UPDATE zone` sets only the safe point and `underworld`; since task 2 it also sets the zone type's row values ([P-3-13](../../OPEN.md#p-3-13), fixed).
