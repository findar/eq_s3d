# Archive — S-314 Breach entry

## What landed

| Tasks | What landed | Commits |
|---|---|---|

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

## Follow-ups
