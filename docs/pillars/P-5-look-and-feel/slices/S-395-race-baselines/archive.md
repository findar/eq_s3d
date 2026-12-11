# Archive — S-395 Race baselines

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Thurgadin, Najena, Permafrost and Sol B measured with step 394's scripts; step 394's design gains "Profile values": every race's fields 1-3 and 5-10 from a named baseline, dwarf and dark elf by both H, and where Permafrost's and Sol B's giants differ from Kael's | `5c689aaa`, `fc2b6182` |

## Decisions

1. **Race baselines is step 395** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Profile values by fixed rules** (task 1): finish peak = round(10 × (g − 0.11) / 0.81) from the median room's wall on the grid; shapes = class share × 10 to 0.5; build height = stock, raised to 3 H (394.Q1); ceiling domed at a quarter of rooms domed, varied at spread 0.4. Kobold borrows the four warren zones, troll Oggok in H, orc the midpoint of goblin and Thurgadin read at 6 u.
3. **Giant zones read at 12 u and 6 u too** (task 1): at 21 u Permafrost and Sol B are one room each (86 % and 92 % passage); the giant row stays Kael's at 22 u (394.Q5). Dark elf finish set to 8 by judgement: Najena's octagon rooms read 0.47 on the grid but 0.87 on the grid or its diagonals.

## Follow-ups

- Kael read at 12 u gives finish 8 (0.73 on the grid) against 6 from its 8 rooms at 22 u: pick which the giant's finish takes (task 1).
- A cave giant (Permafrost, Sol B: finish 4-5, roofs about 3-4 giant H, sloping floors) is not a profile row; add one if giants should build caves as well as Kael's halls (task 1).
- Najena's chamfered (octagon) rooms: dark elves are the one race with 45-degree walls well above random, so the hewn corner cut may suit a dark elf wall style (task 1).
- Sol B's east half is a kobold-sized maze, a possible kobold source beside the warrens (task 1).
