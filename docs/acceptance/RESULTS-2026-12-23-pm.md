# Acceptance looks, results of the afternoon of 23 December 2026

The page looks in [SITTING.md](SITTING.md) part A, judged in a cloud session for the lead, at master `262913a`, and 459.3 at `2331520` once its fix landed.
Pictures are in [results-2026-12-23-pm/](results-2026-12-23-pm/). The morning's run is
[RESULTS-2026-12-23.md](RESULTS-2026-12-23.md).

Nothing here ticks a look: the lead confirms each answer, then ticks and prunes [LOOKS.md](LOOKS.md) as the
[README](README.md#how-to-write-a-look) says.

## How these were judged

- Every zone was built through the server's own `/api/generate` (FastAPI's test client) with the body
  `scripts/warm_looks.py` makes from the look's link. All 17 builds passed the walk check on the first attempt.
  The viewer on the Pages site loads in the cloud browser but never builds a zone (no 3D there).
- Rooms, halls and Levels were read from each build's spec (`plan_to_spec` at the link's settings; its room
  centres match the build's `zone.json` exactly). Floor areas come from the room outlines.
- Roofs and headroom were measured with ray casts on a 3 u grid in each room. Pictures are headless renders
  of each build's GLB, textured, with no props; the maps are each build's `map.svg`, redrawn so the outlined words
  read as the page draws them.
- The rule editor (417.3) was used in the Pages site itself. Its build with the changed rule was made from a
  copy of the repository with the same one-line change, because the cloud browser's viewer can't build. The
  rule was set back to 0.3 and saved again; the browser's "Your edits" shows 0 files.
- "Pass" means every MUST holds. A SHOULD that needs a moving eye or the game is left open and said so.

## Totals

| | Tests | Pass | Fail | Needs the lead |
|---|---|---|---|---|
| Page looks walked | 15 | 10 | 4 | 1 (224.1) |
| Steps | 11 | 6 | 4 | 1 |

If the lead takes these answers: 455, 406, 62, 417, 378 and 126 pass and leave the list; 459, 401, the panel bond
and 54 fail and leave it as fixes. That is 10 of the 25 waiting steps, leaving 15, or 14 with step 347 answered.

## Failures

1. **459.3 A mine delve's galleries bend (seed 4, master `2331520`):** the shapes are as the look says. corr_2
   (room_4 to room_9) runs west, turns 45 degrees into a 28 u slanted run, and turns back, with no square corner;
   corr_17 (room_3 toward room_6) zigzags about 20 degrees each way. But neither reads as a gallery dug along the
   ore: the walls are flat planes meeting at sharp edges, corr_2's floor is laid stone tiles in a herringbone and
   corr_17's is a laid brick or plank floor. From inside, corr_2 reads as a paved passage with its corners cut off
   (the third MUST).
2. **401.1 An ogre warren's great halls (seed 1):** room_10 stands out (38,111 u², 1.6 times the next room), but
   room_4 (23,953 u²) is only a quarter bigger than room_7 (19,354 u²) and room_2 (18,716 u²), and in the top
   view it reads about room_7's size. It is not "clearly bigger than the rooms after it". The rest holds: the
   smallest rooms are about 4,850 u², the lowest roof is 23 u (2.6 ogres), and the walk check passes.
3. **PB.3 A wizard's lair's panels (seed 1, recipe pictures):** the panel's right side (x 187.5 of 256 on
   `wizard_lair_panel_wall`) lines up with an upright joint in the course over it (x about 186.7). Its left side,
   and both sides against the course under it, fall mid-brick.
4. **54.1 A temple in three states (seed 11):** the surfaces step down in the right order (wall picture value and
   saturation: as built 0.58 and 0.21, abandoned 0.52 and 0.15, ruined 0.46 and 0.12), but the lights don't. The
   abandoned District's lights (level 0.15 to 0.29, mean 0.21) are as dim as the ruined one's (0.14 to 0.27, mean
   0.22); its shrine is dimmer than the ruined shrine (0.19 against 0.26). So by its light the abandoned District
   doesn't sit between the other two, and the ruined one isn't the darkest.

## Every look

| Look | Result | Note | Pictures |
|---|---|---|---|
| 459.3 A mine delve's galleries bend (seed 4) | fail | See failure 1. corr_26 keeps its square corners, as the look says. | [corr_2 inside](results-2026-12-23-pm/459.3-corr2-eye.jpg), [corr_2 from above](results-2026-12-23-pm/459.3-corr2-top.jpg), [corr_17 from above](results-2026-12-23-pm/459.3-corr17-top.jpg) |
| 455.1 A tomb is one long way down (seeds 3 and 4) | pass | Seed 3: one way, room_0 to the vault room_29, 13 rooms, stepping down Level 0 to -4; the vault is on the lowest Level. Seed 4: one way to the vault on Level -2, the lowest, but 7 rooms of it run level on Level -1, so it feels less like going deeper (the SHOULD). Side rooms are mostly one- or two-room crypts; each seed has one longer branch (seed 3: room_2, room_6, room_12; seed 4: room_4, room_9, room_7, room_14). Two loops in each. | [seed 3](results-2026-12-23-pm/455.1-tomb-seed3-map.jpg), [seed 4](results-2026-12-23-pm/455.1-tomb-seed4-map.jpg) |
| 455.3 A fortress has a courtyard with wings (seeds 3 and 5) | pass | Gatehouse room_0 straight into room_1 (156 by 156 by 60, the biggest room). Seed 3 walks round room_1, room_3, room_6, room_4 and back, as the look says. At seed 5 that loop isn't there (room_6 hangs off room_4 only); one that is: room_1, room_4, room_10, room_15, room_1. The throne room_29 is at the far end and above the courtyard: two Levels at seed 3, one at seed 5 (the look says "several"). | [seed 3](results-2026-12-23-pm/455.3-fortress-seed3-map.jpg), [seed 5](results-2026-12-23-pm/455.3-fortress-seed5-map.jpg) |
| 406.3 A gnoll warren's uneven roofs (seed 1) | pass | Every room's roof varies: 26% to 49% of each roof sits below 0.85 of its peak (room_2 26%, room_8 29%, room_10 29%; on 23 December room_2 was 9% and room_8 1%). Headroom is at least 6 u (one gnoll) at the room edges and the walk check passes. The stalactites SHOULD wasn't checked: there are none at the default Decor. | [room_2](results-2026-12-23-pm/406.3-room2-roof.jpg) |
| 401.1 An ogre warren's great halls (seed 1) | fail | See failure 2. | [top](results-2026-12-23-pm/401.1-top.jpg) |
| PB.2 A tomb's panels (seed 3, recipe pictures) | pass | The panel runs x 102 to 187 of 256; the joints over it are at 69, 120, 171 and 223 and under it at 119 and 169, so each side is 16 to 18 px (a third of a stone) clear of a joint. SHOULD: the cut stones beside the panel are about a third of a stone wide, which reads narrow. Faint offset outlines of stones show across the whole picture (the second-outline shading fault found on 22 December). | [panel](results-2026-12-23-pm/PB.2-tomb-panel.jpg) |
| PB.3 A wizard's lair's panels (seed 1, recipe pictures) | fail | See failure 3. | [panel](results-2026-12-23-pm/PB.3-wizard-lair-panel.jpg) |
| 62.1 A tomb next to a sunken ruin (seed 4) | pass | corr_5 joins room_5 (the tomb's vault, hue 145, level 0.44) to room_6 (flooded gallery, hue 180, level 0.29). Tomb room_0 to room_5 are all hue 145 and the sunken ruin room_6 to room_11 all hue 180. The tomb's green is pale (saturation 0.40) and reads cold. Whether the sunken ruin (levels 0.25 to 0.42) is light enough to walk is for the lead's eye. | |
| 54.1 A temple in three states (seed 11) | fail | See failure 4. | |
| 417.3 Change the storeroom dais and build with it | pass | Save reads "Saving…", then a green "Saved ✓", then greys out; the line under the file name turns into a green bar, "✓ Saved rooms/layouts.toml at 07:54:52 PM. Every dungeon build reads this file." Before: storerooms room_4, room_6, room_11, the dais in room_4. With chance 1: six storerooms, daises in room_1, room_4, room_5 and room_7, none in room_6 or room_11, as the look says. Set back to 0.3 and saved: the save shows again and the build is the one-dais build. The far-end SHOULD wasn't seen by eye. | [saved](results-2026-12-23-pm/417.3-saved.jpg) |
| 378.1 The busy map from 375.1 (seed 2003) | pass | Every room is filled with its District's key colour; with Gates and pacing on, the role words are white on unmarked rooms; the key has no role rows; with Districts off the rooms go grey, and the page drops the key's District rows (they are tagged with that layer). The three Districts are easy to tell apart. Every word reads; three sit outside their rooms: room_6's id and "hub" under it beside the breach line, room_23's "deadend room_23" under it, and room_0's "+default" runs up to the drop's "10 u". | [all words](results-2026-12-23-pm/378.1-map-all-words.jpg), [Districts off](results-2026-12-23-pm/378.1-districts-off.jpg) |
| 126.1 A spiral that goes round three times (seed 5) | pass | corr_9, room_10 up to room_8, is labelled "spiral", 78 u, 39 risers; unchanged from 23 December's measures (2.7 turns, 15 to 17 u headroom, closed turns). The walk check passes. | |
| 126.2 A tower whose flights start a step apart (seed 11) | pass | corr_8, room_10 up to room_8: "stair tower", 96.9 u, 10 flights; unchanged from 23 December. | |
| 126.3 Room over your head walking down (seed 11) | pass | corr_6, room_2 down to room_1, 78 u; unchanged from 23 December (15.0 to 16.9 u at every tread). | |
| 224.1 Outdoor ground up close and far away (seed 224) | needs the lead | Up close the pack ground draws as sharp pixel squares: the build's GLB gives its textures a nearest-pixel sampler with mipmaps far off (`magFilter` 9728, `minFilter` 9987), and the render shows crisp squares. Whether far ground shimmers as you move, and the two SHOULDs, need a moving eye. | [close](results-2026-12-23-pm/224.1-close.jpg) |

## Things to fix in LOOKS.md

- 455.3: at seed 5 the named loop (room_1, room_3, room_6, room_4) isn't there; room_1, room_4, room_10, room_15
  is. The throne is one Level over the courtyard at seed 5 and two at seed 3, not "several".
- 455, 406, 401 and 378 still carry "Hold off" or "ready" notes from before their fixes merged.

## Step 347: suggested answers, for the lead to confirm

These are suggestions drawn from [REARCHITECTURE.md](../REARCHITECTURE.md) and the
[review](../pillars/P-9-engineering/slices/S-347-design-review/design.md), not answers.

| Test | Suggestion | Why |
|---|---|---|
| 347.1 Stop the clashes in shared lists | Later | The acceptance README's union merge is already in `.gitattributes`; the goldens split is small but serves no current priority. |
| 347.2 Split the walk check | No | REARCHITECTURE's "Not in this plan" leaves `analyzer/traverse.py` whole. |
| 347.2 Split the mesh builder | No (already planned) | It is phase 5. |
| 347.2 Split the room layout | No (already planned) | It is phase 6. |
| 347.3 One list for every control | Later | Phase 7 makes one request object for the server and the CLI; a control table fits after it. |
| 347.4 One place for each kind of thing | Later | The plan rules out a registry for room shells; revisit placed layers after phase 5. |
| 347.5 Untangle the imports | No (already planned) | Phase 1's part map and import checker, and phase 8, do this. |
| 347.5 Name the build's stages | No (already planned) | Phase 3 runs the build as stages and phase 7 moves the orchestration out of the server. |
| 347.6 Fix the docs in the close | Yes | [P-9-79](../pillars/P-9-engineering/OPEN.md#p-9-79) is parked; it is a small docs change. |
| 347.6 Make the test cuts a step | Yes | [P-9-80](../pillars/P-9-engineering/OPEN.md#p-9-80) is parked; the quick tier has grown since, and the cuts touch tests only. |
