# Archive — S-120 Breach marks

## What landed

| Tasks | What landed | Commits |
|---|---|---|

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

## Follow-ups

- 265 of 2356 intrusion pairs have no breach on master (222 with task 1's reverted rule; the split below is the branch's): 162 never had a candidate within the breach bound,
  grade and room clearance (mostly the bound; race-less intruders are never seated, `_seat_intruders` runs only in a
  raced zone), and 60 lost theirs to a clash with a tree edge or with their own Threshold.
- A seat can count a host-intruder pair on a sliver of shared wall that `label_rooms` then reshapes away (prompt seed
  2024: 116.5 u -> 297 u against a 158 u bound); seating after the room types are drawn would hold it.
