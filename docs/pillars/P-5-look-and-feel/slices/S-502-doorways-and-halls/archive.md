# Archive — S-502 Doorways in rock, and halls with nothing in them

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `330772b2` | No large hall stands bare: a floor with a bare circle over 6.5 body heights in radius takes pillars |
| 9 | `e6ee527b`, `cac8aad3`, merged in `b07763cd` | Nothing stands right in front of a doorway (16 solids did in 576 rooms, now none); pillars in raw rock are uneven columns; more big rooms hold something (rooms with nothing in them at all: 37 in a hundred before, 26 after) |

## Decisions

1. Opening (2026-12-25): both faults were traced on the twelve dungeons that were judged, and each trace was checked by a second agent, which built them again. The checks moved numbers and found one new fault in the first patch (a pillar round a room's only lamp); the causes held.
2. The ceiling on rooms with a solid (the lead, 2026-12-25). [Step 9](../../../P-7-engaging/slices/S-9-room-layouts/requirements.md) allows at most 0.6 of a zone's rooms a free-standing solid, because Features stood in for furniture that didn't exist yet. It was our own number, not a measure of the real game, whose band is a floor. It goes on holding what the recipes place. A bare hall's pillars come on top, with a ceiling of 0.75 for all solids: the built fortress goes from 0.53 to 0.69, and the other eight plans stay at 0.56 or less.
3. The rule for halls rests on the judges, not on a measure of real dungeons (2026-12-25): theirs have as much wide bare floor by area as ours.
4. Picked by the owner, 2026-12-25: cut corners (a), as a small opening in rock has in The Hole.
5. The doorway cards were checked by a second agent, 2026-12-25, which built 47 other dungeons both ways: the cause and the cure hold. It corrected the shade for ice, a bridge's ends and the hidden panel, and named the hashes and recordings that move. Darkening costs no triangle, the cut corners 0.8%.
6. Task 1 (2026-12-25): on master, without step 502, nine room recordings it doesn't touch already differ from their files (`record_rooms.py --check`). A task that records them compares its own tree with master's, and records only what it moved.
7. 2026-12-26, for task 9: at most nine rooms in ten may have anything solid standing in them (`ALL_SOLID_CEILING`, three in four until now). It is our own number, not the game's, first set for task 1. What the recipes place keeps its ceiling of six in ten, and stock's share under it still holds. In the trial the mean went from 0.47 to 0.64 and the most in one dungeon was 0.88.

8. 2026-12-26 (task 9): over 576 rooms no solid stands ahead of a doorway and rooms with a solid go from 0.47 to 0.62; where the two rules leave no place (33 rooms) the room stays bare and says `dropped`, and a recipe's own solid with no clear place is left out.

## Follow-ups

## Notes
