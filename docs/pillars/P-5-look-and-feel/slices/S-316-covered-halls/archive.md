# Archive — S-316 Covered halls

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Covered halls is step 316** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A covered District's halls wear its cover where their floor is its floor** (task 1, `8192b264`):
   `covered.hall_covers` gives a corridor or stair the whole-floor cover of a room it meets when the corridor's floor
   at that door is the room's floor material, and `MeshBuilder._cover_hall` relabels that floor's up-facing faces in
   the corridor, run and stair alike, on the grid they were laid on. A rock link keeps its rock, so the change to
   another District's natural ground stays at the room's door (a seam with its cause). Seeds 2001-2040, mine_delve,
   temple sequential: 0 of 8 laid corridors and 0 of 2 stairs covered before, 8 of 8 and 2 of 2 after. No goldens moved.

## Follow-ups
