# Archive — S-203 Breach stair bound

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The breach pass tries every tier first with only stairs whose built route fits the bound (`_stair_over`), a longer stair only where nothing else gives the pair its link: over-bound breach stairs 514 to 351, breaches 4135 and links 6489 unchanged, pairs with no breach 26 to 25 of 2354, 230 changed builds each passing the gate | `cae13158` |

## Decisions

1. **Breach stair bound is step 203** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A breach stair is bounded as built where the pair keeps its links** (task 1): of 604
   breach stairs over step 120's 1440 zones, 514 ran past their pair's bound as built (median
   1.7 times, up to 10.7: a 752 u goblin stair on a 70 u bound). The breach pass now tries every
   tier first with only the stairs whose route fits the bound (`_stair_over`, step 187's), then
   the longer stairs only where none gives the pair its link. Stair breaches 604 -> 448, over
   their bound 514 -> 351; breaches 4135 and links 6489 unchanged; pairs with no breach 26 -> 25;
   230 zones change, all pass the gate; build time unchanged (short zones 1.71 -> 1.67 s,
   dramatic 24 1.04 -> 0.94 s). Fewer links: raced graph dramatic 16 seed 2035 pair 1-2 3 -> 2
   (pair 0-1's second, now in bound, takes the room 1-2's stair needed), raced graph moderate 16
   seed 2002 3+3 -> 2+2 (its first Draw's Threshold stair is rerouted past the hall cap round a
   new breach, `link_over_cap`, and the next Draw builds). More: raced graph moderate 12 seed
   2012 1 -> 3, race-less graph moderate 16 seed 2032 0-2 2 -> 3.
3. **No longer bound for a breach stair** (task 1): the 351 left are the pair's only way to its
   link. The Districts' own stairs run as long (Threshold stairs as built median 49 H, breach
   stairs 44 H; 2x the Districts' longest built hall would still refuse 231 of 604), so a longer
   bound would only name what the breach pass already lays. Tried and dropped: the judge
   refusing a link rerouted past the hall cap (fixed seed 2002, but seed 2006 then kept a Draw
   with a pair at 1 link: 26 short); the longer stairs shortest built first (over bound 352,
   9 more zones changed for 2 % less length).

## Follow-ups

- 351 breach stairs still run past their bound as built (goblin breach stairs median 60 H,
  p90 125 H): each is its pair's only breach the judge keeps. Shortening them is the stair
  routes' work (a U-route round two rooms stacked in plan), not the bound's.
- The breach judge (`_judged_links`) doesn't see the hall cap: a breach can reroute a
  Threshold's stair past it and the Draw is refused at the corridors (raced graph moderate 16
  seed 2002). Refusing such a breach in the judge cost another zone its breach (seed 2006).
- The changed breaches are unchecked in 3D.
