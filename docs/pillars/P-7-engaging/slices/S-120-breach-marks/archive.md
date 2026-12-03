# Archive — S-120 Breach marks

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Seating and breaches read one bound from the Districts' own halls, seats are counted on the rooms' final sizes, and a clash keeps an intrusion's last breach; rough walls keep within an opening's jambs; pairs with no breach 272 to 241 of 2354, 1437 of 1440 zones pass the gate (3 fail on master too) | `dced18d7`, `d38be2eb`, `78b6c5bd` |
| 2 | A Threshold that is also a return is marked as both on the map and map view (8 of 14 raced returns) | `93be15e2` |

## Decisions

1. **Breach marks is step 120** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A clash keeps an intrusion's last breach** (task 1, `52fcdf65`): `_resolve_crossings` puts the breaches just added
   first, and a clash dropped the first loop edge of its pair. `_resolve_conflicts` now drops the other loop edge when the
   first is a link of a Threshold pair with two links or fewer (`_sole_breach`). Task 1's Owns widened to that one rule in
   `_resolve_conflicts`. Pairs with no breach 265 -> 222 of 2356 (1440 zones), none made worse.
3. **The map draws a Threshold return as both** (task 2, `93be15e2`): `mapview.link_kinds` gives each link its kinds; a
   Threshold return is a Threshold line with a dashed return line over it. The EQ map file has no link labels, so
   `eqmap.py` is unchanged.

- **Task 1 reverted in batch 118-124** (the lead): keeping a clash's last breach let classic 16 seed 2097 keep a
  401.5 u goblin breach (67.6 H; the goblin test's median 63.1 > 60). Two bounds were tried and dropped: a breach no
  longer than its Threshold (1198 pairs with no breach) and the Districts' own halls in `_add_breaches` only (337,
  seating still reaching for the old bound). Master's 265 stands; the fix needs seating and the breach bound read alike.
4. **Seating and breaches read one hall bound, seated on the rooms' final sizes** (task 1, reopened). `_breach_bound`
   reads only the halls inside the two Districts (sized by the smaller race), never their links, so neither the
   Threshold nor a laid breach raises it; seating, breaches, `_drop_far_breaches` and returns all read it.
   `_seat_intruders` runs after the room types and `_separate_rooms` (a giant dead end shrinking opened gaps past the
   bound: classic flat 12 seed 2019, 67 u at the seat, 224 u after), and a seat that moved separates the rooms again
   (its `_separate_districts` knows no storeys). Decision 2's kept breach is back. Pairs with no breach 272 -> 241 of
   2354 at master `2b2ec505` (1440 zones); classic 16 seed 2097's goblin median holds.
5. **A rough corridor's walls come in no further than a frame's or breach's jambs across it** (task 1; Owns widened by
   the lead to `generators/geometry.py`'s opening: `add_corridor` and `_add_rough_leg`). The jambs leave the clear
   width; a rough wall bending in past them narrowed raced graph flat 24 seed 2006's Threshold to 11.9 u for 12 u.

## Follow-ups

- 241 of 2354 intrusion pairs have no breach after task 1 (272 on master `2b2ec505`): race-less intruders are never seated
  (`_seat_intruders` runs only in a raced zone), and the hall bound gives fewer second breaches (pairs with two 1620 ->
  1472).
- Three sweep builds fail the gate on master and on the branch alike, at one attempt: raced graph dramatic 16 seed 2035,
  race-less graph moderate 16 seed 2022 and race-less graph moderate 24 seed 2035 (`corridor_continuity`).
