# Archive — S-146 Breach bound

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The breach pass reads the bound the seat counted (`_fix_breach_bounds`), and a breach round stands only if no pair loses a link: pairs with no breach 110 to 93 of 2354, 144 changed builds pass the gate | `e747e7de` |

## Decisions

1. **Breach bound is step 146** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The breach bound is fixed where the seats leave it** (task 1, `e747e7de`): `_fix_breach_bounds` measures each
   Threshold pair's bound on the rooms and edges as the last seat counted them, and the breach pass, its rounds and the
   returns read that one bound; the crossing and conflict passes no longer shrink it.
3. **A breach round stands only where no pair loses a link** (task 1, `e747e7de`): with the bound fixed alone, pairs
   with no breach rose 110 -> 129 (a later round's longer breaches clashed with a pair's kept links and the conflict
   pass dropped those), so a round that leaves any pair with fewer links is undone and its breaches stay tried. This
   edits the breach rounds in `_generate_once`, a caller of `_breach_bound`. Pairs with no breach 110 -> 93 of 2354
   at master `7950b30d` (raced 53 -> 51, race-less 57 -> 42; 18 fixed, 1 worse); 144 builds change, all pass the gate.

## Follow-ups

- 93 of 2354 intrusion pairs still have no breach. The 1 made worse (race-less graph dramatic 12 seed 2011) had found
  its stair breach only because a conflict swap grew master's bound past the seat's (129 -> 158 u).
