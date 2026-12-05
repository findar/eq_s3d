# Archive — S-226 Shared levels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Once the links stand, an intruder's Levels that no flat link holds level with another District climb its own storeys (`_own_storeys`, undone where a corridor would cross a room); the breach pass tries breaches between near floors first: link climb p90 48.6 to 44.7, over 250 u 69 to 45, links 6499 to 6500, breaches 4145 to 4146, no-breach pairs 23; seed 2027's breach 241 to 55 u; 191 zones changed, each through the gate | `7ada01a3`, `d0fb637b` |

## Decisions

1. **Shared levels is step 226** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **An intruder's Level holds only where a link holds it** (task 1, P-7-94). Once the links stand
   (after the crossing, conflict and topology passes), `_own_storeys` keeps an intruder's Level at its
   height only where one of its rooms on it links to another District's room on that Level; its other
   Levels climb its own storey (`_near_storeys`' size) from the nearest held one, each Level moved
   whole, only nearer, and only where no room loses the Slab to another District's room it overlaps in
   plan. Every link that changes is a stair. The crossing and conflict passes ran on the old floors,
   so a District's move stands only where no corridor of its moved rooms then has a room in its way and
   neither pass would change the graph (`_links_sound`; raced graph dramatic 24 seed 2022 failed the
   gate without it). This widens task 1's Owns by one call in `generate`, where
   the Thresholds are recounted: before the seats the held Levels can't be known.
   - Tried first: the same rule in `_near_storeys`, holding a Level by the links the partition kept.
     The seats then move the Threshold and breaches to other Levels (raced graph dramatic 12 seed 2005),
     so breaches fell 4145 -> 4129, no-breach pairs 23 -> 25.
3. **A breach between near floors comes first** (task 1, P-7-95). Within each of the breach pass's
   passes (a stair within its bound first, step 203) a pair's candidates go by the intruder's storeys
   they climb (`_breach_climb`), then tier and span as before.
   - Step 120's sweep, master -> after: links 6499 -> 6500, breaches 4145 -> 4146, no-breach pairs
     23 -> 23; link rise median 3.7 -> 3.6, p90 48.6 -> 44.7, max 610.1 -> 610.1, links over 250 u
     69 -> 45; 191 zones change, all 191 through the gate. Seed 2027's breach 241 u -> 55 u.

## Follow-ups

- A seat keeps an intruder whose only breaches are stairs many storeys tall: raced graph moderate 24 seed
  2023 (444 u and 440 u) and seed 2034 (610 u) have no other candidate within the breach bound, since the
  warren sits in plan under a giant hall on Level 0 while its floors are under the giants' lowest Level.
  The seat (`_seat_intruder`, which counts a stair of any length as reach) would have to prefer a place by
  near floors; the breach pass's order can't reach them.
- The 191 changed zones are unchecked in 3D; seed 2027 (raced graph dramatic 16) is the one to look at.
