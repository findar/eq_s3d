# Archive — S-201 Reachable stairs

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Reachable stairs is step 201** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A roofed EQTZ stair counts only where a player reaches it** (task 1, `stair_well_survey.Reach`): its walk (floors
   joined by a shared edge, or a free edge over or under another floor within the 3 u step-up) holds a floor under open
   sky. No drops, no safe point. EQTZ stairs kept 77 -> 29 (valdeholm 2 -> 0, 51 of its 225 reached), zones 26 -> 20;
   the well shares unchanged.

## Follow-ups
- **The dropped EQTZ stairs weren't looked at in 3D.** Spot checks read valdeholm's slabs 40-446 u under the terrain,
  elddar's and toxxulia's bookshelves 4-5 u over a house floor, shardslanding's tables 330-500 u down; two elddar house
  interiors (floors 154-182 u over 150 u ground) are joined to no outside floor and may be sealed or need a step over 3 u.
- **The reach takes no drop and reads the sky at a floor face's middle only**: a stair reached only by falling, or
  under a terrain hole narrower than the floor face below it, is left out.
