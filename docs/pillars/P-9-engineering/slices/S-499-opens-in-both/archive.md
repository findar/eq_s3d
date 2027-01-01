# Archive — S-499 Opens in both

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `30bebf7a` (the last of six), merged in `5bf7b70a` | `scripts/godot_walk.py` builds one dungeon a theme and walks each in Godot |
| 2 | `fa5fabcc`, merged in `a835c10f` | Three levels for the RoF2 client, ready in `output/client3` with `LOAD.txt` |

Task 3, the walk in the client, is dropped for now on the owner's decision: what passes in the browser is trusted to work in the client.

The walk again at the close, on the release's code (run `release1`):

```text
theme              complaints  no picture  lights  on floor  rooms  long walk       seconds  result
fortress           0           0           17      yes       16/16  arrived, 457 m  11       ok
war_city           0           0           17      yes       16/16  arrived, 392 m  8        ok
warren             0           0           16      yes       16/16  arrived, 377 m  9        ok
temple             0           0           17      yes       16/16  arrived, 445 m  10       ok
tomb               0           0           17      yes       16/16  arrived, 669 m  11       ok
wizard_lair        0           0           17      yes       16/16  arrived, 472 m  9        ok
corrupted_sanctum  0           0           17      yes       16/16  arrived, 603 m  13       ok
mine_delve         0           0           17      yes       16/16  arrived, 679 m  12       ok
sunken_ruin        0           0           17      yes       16/16  arrived, 417 m  12       ok
lava_forge         0           0           17      yes       16/16  arrived, 475 m  11       ok
ice_keep           1           0           17      yes       16/16  arrived, 627 m  10       ok
cave               0           0           16      yes       16/16  arrived, 213 m  10       ok
ice_keep (seed 92934475), walked whole, so not a fault: WARNING: Navigation region synchronization had 2 edge error(s).
```

## Decisions

1. Opening (2026-12-25): in Godot every theme is walked, by a script; in the client three levels, by the owner. What can break in the client is a kind of thing in the file, not a theme, so three levels that hold every kind show as much as twelve.
2. Task 1 (2026-12-25): `godot/player.gd` steps 0.92 m, the walk check's 3 u (0.5 m failed every theme on its stairs), and rises less under a low roof. `check.gd`'s walking map is 0.15 m wide. Its "edge error(s)" warning does not fail a theme whose every room is reached and whose long walk arrives, being about the check's own map; every other warning does. A seed the build refuses is not a failed theme: up to three are tried.
3. Task 2 (2026-12-31): the three levels are a kobold tomb (`arena`, seed 7), a giant lava forge (`arena2`, seed 9) and a temple (`brellsarena`, seed 5). The export writes only locked doors, so the door that opens is made by a line of SQL for the look alone.

## Follow-ups

## Notes
