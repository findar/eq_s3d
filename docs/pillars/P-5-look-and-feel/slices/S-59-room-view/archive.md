# Archive — S-59 Room view follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Room view follow-ups is step 59** (the user, 2026-11-30: "Keep on going"). Opened from open items whose files no step in flight owns.
2. **A draw other than as built runs the build's cut check on the room alone** (task 1): `room_view.CutCheck` judges the room's new Props among the build's other `decor_` objects (its ZON), on the gate's walk surface made once per build; as built reads the sidecar's drops. A Prop of another room that the build dropped stays out of the judging.

## Follow-ups

- A room view reroll takes 4 to 9 s on a 5-room zone (step 57: 0.2 s): each pass of the cut check is one whole-zone `footprints.check_room_props` (about 2.8 s; `floor_samples` over the reached floor, the same every pass, is the largest share). Keep the reached floor's samples with the shell, or judge only the floor near the room, to make a reroll quick again.
