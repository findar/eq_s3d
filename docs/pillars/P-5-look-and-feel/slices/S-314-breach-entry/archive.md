# Archive — S-314 Breach entry

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A breach passage takes its intruder's floor and walls from the host's door (18 of 18 over raced seeds 2001-2010); the covered band only at the host's entry | `deddfbb8`, `ab1795a7` |
| 2 | A breach opening looks broken: jagged jambs on 14 of 14, a ragged head on 12, walkable width and headroom kept | `ac94f4f3`, `ff33e88f`, `860f0570` |
| 3 | Acceptance: [step 314](../../../../acceptance/S-314-breach-entry.md) | `d20c99a7` |

## Decisions

1. **Breach entry is step 314** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A breach passage wears its intruder's materials** (task 1, `deddfbb8`): `transitions.draw_transitions` gives each
   breach corridor its intruder room's floor, wall and ceiling before the looks are applied (the layout had given it
   its from-room's, usually the host's), so the rough look makes it the intruder's rock end to end and the only floor
   change is the host's covered band at its entry. Raced graph moderate 12, seeds 2001-2010: 18 of 18 breaches ran
   the host's `fortress_rock_floor` to the intruder's door before; 18 of 18 run the intruder's set from the host's
   door after (5 change from that set's rock to its room's floor at the intruder's own door).
3. **Task 1's Owns widened to `generators/transitions.py`** (task 1): the card names the corridor floor material in
   `geometry.py`, but the materials are chosen in `draw_transitions`; geometry only reads them.
4. **A breach opening is broken rock, not a cut** (task 2, `ac94f4f3`, `ff33e88f`): stock shows broken walls as
   debris props (889 `debris`-tagged pieces: GKNDEBRIS, TXDEBRIS, YXTDEBRIS, TGRUIN, WAKERUIN), so the opening is
   built as rock, not a clean cut: the breach line's jambs in uneven courses (`breach_courses`) with jagged inner
   faces, a ragged head of 3-5 hanging pieces (`breach_head`), and the same rim at the broken room's door
   (`_add_breach_rim`, the end `breach_rim_end` picks: the host for an intrusion, else the end nearer the line).
   Seeds 2001-2010, 14 host doors: 14 of 14 had even jambs and heads before; 0 of 14 even jambs after (3-6 extra jamb
   positions), 12 of 14 with a ragged head. Door width 17.5-17.9 before, 13.4-15.8 after (each at least its breach
   line's width before, so the walkable width through the passage holds); door head 14.5-15.1 before, 12.5-13.4
   after (the gate's least head is 12).
5. **The rim stops just short of the host's wall plane** (`BREACH_RIM_IN = (-0.6, -0.05)`, `ff33e88f`): standing
   0.6-1.6 u into the room put rock across a throat, a district-gate slit and a dais edge. The hanging rock's drop
   keeps the gate's headroom with a 0.5 u margin (`breach_drop`), and `transitions._doorways` counts the rim as a
   doorway, so its wall seams lie on a door line.
6. **Task 2's Owns widened to `generators/transitions.py`** (task 2): the rim's seams needed `_doorways` to know
   the rim.

## Follow-ups
