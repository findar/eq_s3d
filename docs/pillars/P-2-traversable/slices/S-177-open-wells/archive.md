# Archive — S-177 Open wells

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `scripts/stair_well_survey.py` over 153 stock dungeons: 784 turning stairs, 35 with a well: 66% walled, 9% railed, 26% open, as `styles/dungeon.json` `stair_wells`; no geometry changed | `37083b8b` |

## Decisions

1. **Open wells is step 177** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock's wells: 66% walled, 9% railed, 26% open** (task 1, `scripts/stair_well_survey.py`, `styles/dungeon.json`
   `stair_wells`). 111 indoor `.eqg` dungeons (their placed models included) and the 42 `.s3d` ones: 784 switchback or
   spiral stairs, 35 with a well of 6 u or more: 23 walled, 3 railed, 9 open (`.eqg` 7/1/6, `.s3d` 16/2/3). A wall
   stands 6 u or more over the higher lane, a rail 1 u or more. Every open well but one is two lanes that abut with no
   divider (step 140's "go without"); the railed ones are a 4-4.5 u divider (highkeep, step 140's "not to full
   height"). Step 140's own stairs read walled again.
3. **A stair the walker can't climb isn't surveyed** (task 1): every riser within the gate's 3 u step-up
   (`AgentModel.max_step_up`), since stacked beams and shelves read as `stair_survey` treads (tutorialb).

## Follow-ups

- **Build open and railed wells at stock's share.** A Switchback or stair tower takes the 5 u divider (step 140)
  about two times in three; the rest go without (lanes abutting, ~26%) or take a low divider of 4-4.5 u over the
  upper lane (~9%). That changes `generators/geometry.py` (`stair_walls`, `DIVIDER_H`, the divider's height, now full)
  and the layout's choice in `stair_layout`; an open well needs the gate's fall check across the abutting lanes.
- **The open and railed wells are not looked at in 3D.** The nine open (mechanotus x3, riftseekers x3, karnor x2,
  kurn) and three railed (highkeep x2, riftseekers) are read from the mesh only; `styles/dungeon.json`
  `stair_wells.<eqg|s3d>.wells` gives each one's place.
- **`stair_survey.stairs` loops forever on a step that doesn't rise** (thenest): its upper tread's area-weighted
  height isn't above its lower one's, and the chain walk cycles until memory runs out. `stair_well_survey` drops such
  steps first; `stair_survey` itself (and its `--eqg` default zones) would need the same filter.
- **The `EQTZ` zones and their `.dat` terrain aren't read** (cryptofshade is a dungeon among them).
