# Archive — S-365 Seat spots

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Seat spots is step 365** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The braziers are step 377's, and this step changes no light count** (the lead's call). Step 377 cut room lights
   and step 355 trimmed furniture; this step works the seats only. Fortress seed 2's room_4 reads 4 braziers on
   master and here (2 at the boss's flanks, 2 from the throne type's `rows` line), where 377's acceptance file says 2
   braziers and 1 torch: 355's per-line chance streams re-rolled that line (follow-up).
3. **A seat keeps `SEAT_LIGHT_GAP` (1.5 u) off a light, read plan to plan** (task 1): a floor seat (stool, chair,
   bench, throne, couch) against every light on the floor, a wall or the ceiling, both ways round, against the Props
   placed so far (`_Placer._by_a_light`). A candle on a table (`raised`) is the table's and doesn't count.
4. **A boss's `behind` seat stands behind or beside the boss, never out in front** (task 1): first only spots within
   `BEHIND_SPREAD` (100°) of straight behind it seen from its way in, or, where the boss stands at a wall (nearer it
   than a seat's ring reach), spots no further out from that wall than the boss plus half the seat's span and
   `WALL_GAP`; the same for a smaller seat (P-5-206); only then anywhere round it, as before. Over fortress, temple and
   tomb seeds 1-40 no boss needed the smaller seat or the fallback.

## Follow-ups

- **Fortress seed 2's room_4 has 4 braziers** (2 boss flank at chance 0.6, 2 from `types.throne`'s brazier `rows`
  line at 0.7), against 377's 2 braziers and 1 torch: step 355's per-line streams re-rolled the rows line. A throne
  room's light lines (the boss's flank and the type's rows) aren't capped together.
- **The room tools' move** (`move_spots`) doesn't keep a seat off a light: a user can move a stool under a torch.
