# Archive — S-208 Judge hall cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The breach judge counts a link whose planned route runs past the hall cap as no link and takes the pair's next breach; a Draw short of a link only such a breach would give is refused in the breach pass: `link_over_cap` refusals 5 to 3, links 6489 to 6491, breaches 4135 to 4137, no-breach pairs 25; only raced graph moderate 16 seed 2002 changes (2+2 to 3+3, passing the gate) | `9de42db1` |

## Decisions

1. **Judge hall cap is step 208** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A link past the hall cap counts as none in the breach judge** (task 1): `_judged_links`
   measures each link between two Districts on its planned route (`_links_over_cap`, stacked
   builds) and leaves out one past `_hall_cap`, so a breach that reroutes a Threshold's stair
   past it gains nothing and the pass takes the pair's next. Where only such a breach would give
   a pair a link it is short of, the breach pass refuses the Draw itself (`link_over_cap`), as
   the corridors did: counting alone left seed 2006 with no breach and dramatic 12 seed 2033 at
   2 links. Step 120's sweep: `link_over_cap` refusals 5 -> 3, links 6489 -> 6491, breaches
   4135 -> 4137, pairs with no breach 25 -> 25; only seed 2002 changes (2+2 on its third Draw
   -> 3+3 on its first), and it passes the gate.

## Follow-ups

- The changed zone (raced graph moderate 16 seed 2002) is unchecked in 3D.
- 3 Draws are still refused for `link_over_cap` (now in the breach pass, where a pair's only
  breach would take a link past the cap); the judge measures the planned route on stacked
  builds only, so a link past the cap on one Level of an unstacked build is still caught at
  the corridors.
