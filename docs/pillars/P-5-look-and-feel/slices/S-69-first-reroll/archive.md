# Archive — S-69 First reroll

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `scripts/stage.py` `world`, `attach` and `rooms` take `--spec FILE`; the staged chain test starts from the pinned cutting spec and shows the cut drop again | `1f14ce60` |
| 2 | Opening a build's room view warms its floor in a background thread: the first reroll 2.2 s to 0.34-0.38 s, same verdict | `5153e53f` |
| 1 | `stage.py --spec`: the staged chain test stages the pinned cutting spec and drops the build's cut Prop | `1f14ce60` |
| 2 | The room view warms its build's floor on open: first reroll 2.2 s to 0.34-0.38 s, same verdict | `5153e53f` |

## Decisions

1. **First reroll is step 69** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **`stage.py --spec` stages a saved spec** (task 1): `world`, `attach` and `rooms` take the same spec file in place of a seed and a plan; the spec takes the stage's name, and a spec not made on the given World is refused.
3. **The room view warms its floor on open** (task 2): one background thread per kept build makes the cut check and judges the build's own Props on its walk surface; a reroll joins it rather than making the floor alongside.

## Follow-ups

- The floor warm shares the CPU with the open's own draw: the first open of a build went from about 2.3 s to 2.7-3.0 s on the pinned outdoor dungeon. Starting the warm after the draw would keep the open's time, with the floor ready about 2 s later.
- A build's first room-view open still pays its stock-model loads (about 2.3 s with a warm disk, 7.5 s cold on the pinned outdoor dungeon).
