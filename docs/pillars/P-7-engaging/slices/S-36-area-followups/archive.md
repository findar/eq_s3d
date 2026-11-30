# Archive — S-36 Area follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The scarp's face builds at the hill's reach on every approach (`SCARP_REACH`; matrix rows in built-cell units), the flank in front cut to the level ground; a Tunnel past the bar (the flank plus two cells, 380 u) tries the plan's next layout before it stands | `5b65e39`, `d957ba1`, `1d819a0` |
| 2 | A giant's or dragon's scarp face stands as tall as its cliff opening needs (giant 209 u, dragon 201 u) with the hill behind rising to it as a cuesta's back (`_scarp_back`, `SCARP_BACK_GRADE`); no cliff opening is planned under 0.48 of its width, any race | `0a1c0c9` |
| 3 | An unpinned generate whose area strands ground draws a fresh seed (`StrandedAreaError` retried) | `d1e5cae` |
| 4 | Gate, bands and time at the base's or better; a ruin wall's fallen block lies against its low end (no 2 u pocket on a slope) | `2113cfd`, `97fff8e` |
| 5 | [Acceptance section](../../../../acceptance/S-36-area-followups.md), rewritten 2026-11-29 as one-click cases | `8852977`, `f6ccee5` |
| 6 | The user's look: "36 passes" (2026-11-29) | — |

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
5. **The scarp's face is the race's** (task 2, `Landform.face`, `outdoor_dungeon.scarp_face`): the Rock_Cover over
   the race's widest cliff opening at 0.48 of its width, plus 16 u (giant 209 u, dragon 201 u; human and ogre keep
   the crown's ~110 u). The hill behind rises to it as a cuesta's back (`SCARP_BACK_GRADE` 0.4); a cliff opening is
   never planned under 0.48 of its width (narrower, then a Mouth).
6. **Every race's capped cliff opening stands at least 0.48 of its width** (the lead, 2026-11-29, on task 4's
   byte list). Decision 5's floor moves the heights a cliff opening tries for every race, not only giant and
   dragon: human scarp hosts whose face caps the opening change too (seed 7 at 5 rooms 0.40 -> 0.48). This is
   S-36-Req-2 working; task 2's "human hosts keep their bytes" held only for its 12-room sample.
7. **A ruin wall's fallen block lies against its low end** (the lead, 2026-11-29; task 4,
   `generators/sites/models.py` `_ruin_wall`). 0.5 u out from the low piece, on ground sloping ~0.15, the
   block's top and the two Footprints closed a 2 u pixel the gate read as cut off (giant 30 seed 7's
   `site_0055`, pinned; 6 of 960 lone walls). Step 36's taller face only redrew that zone's Sites onto it.
   The block now starts at the piece's end (8.2 u, was 8.7): every ruin wall's model bytes change.

## Follow-ups

- [P-7-45](../../OPEN.md#p-7-45): a giant's scarp host at 12 rooms gets Mouths (seeds 1, 3, 7, 15; task 2): its layout's top Level sits ~120 u
  under the foot and the shortest Tunnel to the face (116-195 u) can't climb that at `MAX_GRADE` without digging.
  The dungeon's move toward the way in could prefer the farther move that gives a cliff opening.
- [P-9-21](../../../P-9-engineering/OPEN.md#p-9-21): a Tunnel past the bar can take long to plan (task 4): giant 30, unpinned job rng 10 (seed 139951793), 80.6 s
  of planning before its 22 s build (base 6.2 s; worst attempt 102.8 s against the 120 s budget). Decision 4's
  retry lays out the later tries of a wide layout one by one; cap them, or order them by expected run.
