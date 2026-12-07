# Archive — S-323 Spring curve

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A spring's fall curls over its lip downstream into the stream's line, no gap (20 of 20 springs kept) | `75092ded`, `60fdba36` |
| 2 | Acceptance: [step 323](../../../../acceptance/S-323-spring-curve.md) | `ea7167c8` |

## Decisions

1. **Spring curve is step 323** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The spring curls downstream** (task 1, `generators/shafts.py` `spring_source`). The lip stays in the corridor's
   wall over the channel's head (4.5 u out, half the channel, 4.5 u along for a 9 u channel); its water runs over it
   downstream and rounds 2.25 u (half the lip's run) over its downstream end, then falls straight to the water line
   in the channel. The source's frame is turned a quarter (`Source.along_x` the cross axis) and its back at the head
   drawn as stone (`Source.back`), since nothing stands behind it there. A curl over the cross edge that then bent
   along the stream was not taken: it needs a twisted sheet, and the lip's end is where the water already leaves.

3. **No spring is lost to the bigger curve** (task 1, sweep). Step 139's 160 plans (dungeon and cave, 30 rooms, seeds
   1-40, moderate and dramatic) through the gate, base c62bfaae and branch: 52 columns, 20 streams, 20 springs both
   times, 0 dropped for headroom; round 1.125 -> 2.25 u, fall 13.375 -> 12.25 u, headroom 14.875 -> 13.75 u (need 6 u),
   the same for all 20 (9 u channels); gate reports identical. No shrink-to-fit added: none is short.

## Follow-ups
