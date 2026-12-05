# Archive — S-225 Part open wells

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A partly open well: an open well whose fall would pass `SAFE_FALL` stays open over the floor pairs within it and rails the rest, where that is most of its opening; troll, ogre and sarnak wells open 25.0-27.1 % (stock 26 %, were 0 %); giant and dragon unchanged | `cdb291b5`, `a4567dff` |
| 2 | Acceptance file `docs/acceptance/S-225-part-open-wells.md` | (task 2 commit) |

## Decisions

1. **Part open wells is step 225** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A partly open well opens only over the floor pairs within `SAFE_FALL` and rails the rest, and is laid only where
   that is most of its opening** (task 1, `_part_open`, `StairLayout.rail_over`): it then reads open as stock's
   wells are read (the class most of the edge takes). Where the safe stretches are under half the opening (giant and
   dragon wells, about a fifth), the well is walled or railed at stock's 66:9 as step 193 laid it, rather than a
   part-open well that reads railed: that keeps walled and railed at stock's shares, where railing every such well
   would have pushed a giant's railed share from 12 % to 35 %.
3. **The survey skips pits** (task 1, outside the card's Owns: `scripts/well_drop_survey.py`): since step 218 a pit
   ramp's layout reads as a turning stair and crashed the survey on master; a pit now reads `pit` (no well), and
   each race prints its walled, railed and open shares.

## Follow-ups

- **A railed well never opens its safe stretches.** A well drawn railed (or closed to railed past `SAFE_FALL`) rails
  every floor pair; it could open the pairs within `SAFE_FALL` as a partly open well does. Not measured against
  stock's railed wells (highkeep). Not checked in 3D.
- **Partly open wells not checked in 3D** (troll, ogre, sarnak): the rail over the deep pairs and the open stretches
  as built ([acceptance](../../../../acceptance/S-225-part-open-wells.md)).
