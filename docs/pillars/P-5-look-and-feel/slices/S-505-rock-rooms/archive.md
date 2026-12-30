# Archive — S-505 Bare rock that reads as a cave (roadmap step 505)

## What landed

| Tasks | What landed | Merges |
|---|---|---|
| 1 | A room that wears rock, earth or ice is shaped as hewn, never as a mason's box | on master by `d7a9573e` |
| 2, 3, 4, 9 | Tunnel mouths in the picked shape (80 of 107 in three dungeons), and the nine faults they brought | `efbb94b2`, `2857bb56` |
| 5, 6, 7 | Mounds for platforms (48 over twelve themes, 15 left out), no boulders in raw rock | `0fecb3a2` |
| 10 | Hewn roofs come down over part of every room: `ceil_spread` 0.191 to 0.244 | `584189ec` |
| 11 | The gate refuses 0 of 280 first draws (5 before) | the merge of `da86ae49` |
| 8 | [The third blind look](../../../../acceptance/RESULTS-2026-12-29-blind.md): the ice keep passes, seven of twelve do | — |

## Decisions

1. Opening (2026-12-27): the plan had been to bring leaning walls back. Measured against ten real dungeons, that is not what sets ours apart, so mouths, floor cuts, box rooms and boulders come first.
2. Task 1: only the room's shape, floor and roof go by `hewn` (`wall_styles.geometry_style`); its corridors and transitions still go by the finish it drew.
3. The mouth is **d with the room's light** (picked 2026-12-27 from eight): open to the roof, one side flared, the room's rock and light 6 to 8 u in. In the trial it was the nearest to the real ones, at about 5% more triangles. Where there is no wall for the flare, the same without it.
4. Pits, pools and cracks stay straight-sided (2026-12-29): a player has to get out of them, and the classic game's water is cut the same way. A platform in bare rock is a swell of the floor, or nothing where that can't stand; no boulders there, as none show in the real ones.
5. Task 4: `mouth.plan_mouth` says a cave mouth's shape (`geometry.room_mouths` gives it as a `RockMouth`); code that
   wants a passage reaching the door's plane meets it only where no mouth is taken. The long flare is held near 6 u
   by the outline's door collar; `outline.py` is unchanged.
6. Task 7: a mound is a platform Feature with no `steps_side`: its `plan` is the flat top, and its slope and foot follow from the top, the height and the walls (`shapes/mound.py`). A pillar may rise out of its slope; a block, a cut, a pool or a doorway there, or floor shut off behind it, and the room has no platform.
7. Task 9: a passage whose two doors stand on one line of wall takes no mouth (`passage.mouths` is keyed by that
   line). A mouth's room wall reads the width of each wall piece's picture from `ctx.plane_runs`' sixth value.
8. Task 10: a hewn roof's fall is set by `wall_styles.HEWN_ROOF_LEVELS` and `HEWN_ROOF_SCALE_H` (the shares of a
   room's points that stay up and that hang full). A 15 u room can fall only 0.2 of its height (2 H of headroom).
9. Task 11: what stands behind a wall is not read from a passage's route alone: a Bridge's shaft and a stair's well are
   wider (`mouth._Wall.behind`). Floors moved after the conflicts pass can change a stair's route (`_part_stair_doors`).

## Follow-ups

## Notes

- Task 1: a hewn room's roof can be level (every point of a facet room on a wall or a Throat), on master too: 10 of 270 hewn and rough rock rooms in a 36-zone sample. Not changed here.
