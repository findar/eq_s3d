# Archive — S-160 Depth numbers

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A depth number takes the nearest clear spot inside its room, or joins its room's label block; the frame property says inside its room: depth-number overlaps 806 to 0, room labels over other labels 622 to 0 | `68193298` |

## Decisions

1. **Depth numbers is step 160** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A depth number moves inside its room, else joins its room's label block** (task 1). Placed before the District
   and room labels, smallest room first: the room's centre when clear, else the nearest clear spot whose middle is
   inside its own room; a room too small for that (6 to 8 px rooms in 30-room maps) has it join its label block,
   between the role and id and the tags, never dropped. The frame property now says: at the centre on the plain
   schematic, inside its own room on the layered map, or centred just under its room id when joined.

## Follow-ups

- District labels off their region rose 418 to 432 of 1308 over the scan (the moved depth numbers take spots they
  used), and 108 more race tags drop (9459 to 9351 shown); not yet looked at in the browser.
- About 1 depth number in 9 (97 of 840 in a 40-build sample) joins its room's label block, set off with a leader line
  when far; not yet looked at in the browser.
