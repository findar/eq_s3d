# Archive — S-423 Own door model

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Our own door model (`door_model.py`, 52 triangles, the theme's wood), one per doorway shape (`OBJ_EQSDOOR_<n>`), packed in the `.eqg` and named by every door row; no stock door imported; SQL header says `#reload doors` | `5d43958d` |
| 2 | Acceptance file, test 423.1 | `35ca32d6` |

## Decisions

1. **Own door model is step 423** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A doors row names the packed `.mod` upper-cased, without `.mod`; the `OBJ_` is the file's own** (task 1): PEQ's stock arena rows name `OBJ_ARENADOORRT` for `arena.eqg`'s `obj_arenadoorrt.mod`. Stock packs door models without listing them in the ZON (bazaar, anguish, guildhallsml, thundercrest), so the build no longer lists them either.
3. **One model per doorway shape** (task 1): `size` scales all three axes, so the model is the leaf's height over width to the hundredth, rounded up (`OBJ_EQSDOOR_<n>`); a race's corridors share one shape (`OBJ_EQSDOOR_084`). Two leaves past 1.5 times as wide as tall. No doorway is left open any more.
4. **Owns widened to the builder's goldens** (task 1): `tests/test_layout_engine.py` (temple_locks, outdoor_dungeon) recaptured, the build packing our door with or without an install.

## Follow-ups

- The export's `INSTALL.txt` (`generators/export.py` `install_text`) and the step 420 acceptance file tell the user `#reload zone`, which reloads zone headers, not doors; it should say `#reload doors` (or restart the zone). The 420.2 look's server log shows the arena zone booted with "No doors loaded" and never reloaded them: likely why no door showed, more than the model. Fixed by the lead on master (`INSTALL.txt`, GUIDE, the 420 acceptance file now say `#reload doors`).
- The stock door picker (`generators/doors.py` `pick`, `doors_for`, `rules/doors/catalogue.json`) is no longer used by the build or the SQL; retire it or keep it for analysis. ([P-3-34](../../OPEN.md#p-3-34))
- `test_locks_do_not_touch_geometry` fails at seed 1835 (dungeon, 11 rooms, 1 lock) on master before this step: a lock changes the TER ([P-7-180](../../../P-7-engaging/OPEN.md#p-7-180)).
