# Archive — S-36 Area follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Area follow-ups before the dungeon layer** (the lead, 2026-11-28, on the user's "pick next steps" and working
   order). P-7-41 (sinkholes, ravines, ruin stairs, wells) is left out: it needs new ground kinds, a step of its own.
2. **The scarp's face never builds past the hill's reach** (task 1, `matrix._place_scarp`, `SCARP_REACH`). Synth
   lays matrix cell k at `origin + k * built_cell_size` (160 u), not `k * 150`, so rows picked in matrix units built a
   cell or more too far out on an east or north approach. The face still walks out from the footprint's edge to where
   the flank runs out, but stops at the first built edge at or past `radius + flank`; flank left in front of it is cut
   to the level ground (relief 0). West and south hosts keep their bytes. Over the bar after it, not the scarp's
   placement: seed 15 at giant and dragon 30 (the round footprint stops the layout 944-993 u inside its edge) and
   giant 12 seed 17 (a Mouth, no scarp).
3. **Task 1 widened to the dungeon's move** (the lead, 2026-11-29: the three residues are in the dungeon's move
   toward the way in). Task 1 also owns `outdoor_dungeon.py` (`toward_approach`, the Entrance's Tunnel choice) and,
   only if the move needs it, `layout_engine.py`. The area still never reshapes for the dungeon.
4. **A Tunnel past the bar tries the next layout** (task 1, `plan_dungeon`, `tunnel_run`). A layout much wider
   across than deep stops where its side rooms meet the round footprint (the footprint, not the scarp face, is the
   limit). A full-room try over the bar is held while later tries (facings, then sizes) are laid out; the first under
   it wins, else the shortest. Plans already under the bar are unchanged; the host footprint is not resized.

## Follow-ups
