# Archive — S-179 Seat speed 2

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_seat_intruder` works its seat grid in x and y parts and packs its clash tests (`_seat_hits`): 165 to 51 ms a 24-room dramatic build, step 120's sweep 166.9 to 145.8 s, 1440 of 1440 layouts identical | `77f8f109` |

## Decisions

1. **Seat speed 2 is step 179** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The seat grid is worked in x and y parts, and its clash tests are packed bit ANDs** (task 1, `77f8f109`). Every
   gap and clash test splits into a per-column x part and a per-row y part; places where too few intruder rooms have
   both gaps within the bound are passed over before their spans are built (a span is at least its larger gap). A
   float matmul for the clash tests was exact but OpenBLAS threads made it slower than the old code, so the pairs are
   packed eight to a byte (`_seat_hits`). `_seat_intruder` 165 -> 51 ms a 24-room dramatic build, unprofiled; 1440 of
   1440 specs identical.

## Follow-ups

- What is left in `_seat_intruder` after task 1 (24-room dramatic, unprofiled, about 51 ms a build): the span sums on
  the kept places (about 12 ms), the clash tests (10 ms) and the exact checks of the picks (`exact` 7 ms,
  `_seat_clear` 8 ms, pure Python). Not worth another step on its own.
