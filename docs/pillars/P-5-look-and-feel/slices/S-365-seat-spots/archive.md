# Archive — S-365 Seat spots

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Seats, thrones and braziers: A seat keeps off every light; a boss's throne stands behind or beside it; A boss's flanking lights are its room's floor lights | `d53669c4`, `f047f818` |
| 2 | Acceptance section | `5ff2c785`, `6fd441cb` |
| 3 | The look: dropped 2026-12-21: replaced by open items P-5-377 and P-5-266 | — |

## Decisions

1. **Seat spots is step 365**. Opened from open items whose files no step in flight owns.
2. **A boss's flanking floor lights are its room's floor lights** (the lead's call, 2026-12-09, on the user's look at
   349.3: "too many braziers in room4"; no weight changed). Fortress seed 2's room_4 stood 4 braziers on master: its
   boss's flanking pair (chance 0.6) and two from `types.throne`'s brazier `rows` line (chance 0.7), re-rolled up by
   step 355's per-line streams after 377 had read 2 braziers and 1 torch. With a boss's flanking floor lights up
   (its Dressing, placed first), a recipe's floor light line (`rows`, `corners`, `centre`) places none and drops as
   `flanked` (`_Placer._flanked`); wall lights are untouched. Rooms with 4+ braziers over fortress, temple and tomb
   seeds 1-40: 15 to 6; floor lights per room 1.145 to 1.040; dungeon light share 0.244-0.256 at four salts.
3. **A seat keeps `SEAT_LIGHT_GAP` (1.5 u) off a light, read plan to plan** (task 1): a floor seat (stool, chair,
   bench, throne, couch) against every light on the floor, a wall or the ceiling, both ways round, against the Props
   placed so far (`_Placer._by_a_light`). A candle on a table (`raised`) is the table's and doesn't count.
4. **A boss's `behind` seat stands behind or beside the boss, never out in front** (task 1): first only spots within
   `BEHIND_SPREAD` (100°) of straight behind it seen from its way in, or, where the boss stands at a wall (nearer it
   than a seat's ring reach), spots no further out from that wall than the boss plus half the seat's span and
   `WALL_GAP`; the same for a smaller seat (P-5-206); only then anywhere round it, as before. Over fortress, temple and
   tomb seeds 1-40 no boss needed the smaller seat or the fallback.

## Follow-ups

- **The room tools' move** (`move_spots`) doesn't keep a seat off a light: a user can move a stool under a torch.
