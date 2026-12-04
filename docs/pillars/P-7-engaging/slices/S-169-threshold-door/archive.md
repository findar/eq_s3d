# Archive — S-169 Threshold door

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A pair still without a breach gets one last try: a hub at the degree cap moves one of its District's halls to another room, an own-link clash moves its link's door to another wall; pairs with no breach 41 to 35, none worse, 11 changed builds pass the gate | `9be5b209` |
| 1 | A pair with no breach left makes room for one as a builder would: a room at the degree cap hangs a District hall from another room (or gives up a spare loop), or the pair's own link moves its door to another wall: pairs with no breach 41 to 35 of 2354, none made worse, 11 changed builds pass the gate | `9be5b209` |

## Decisions

1. **Threshold door is step 169** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A builder makes room for a breach** (task 1, `9be5b209`): a pair still with no breach after the
   tiers and a detour takes `_last_breach`, judged as any breach. A room at the degree cap frees a door
   (`_room_for_breach`): a spare loop inside its District, else one of its District's halls hung from
   another room (nearest rejoining edge, from a room under the cap, no longer than the District's
   longest hall, in grade, unblocked; throats stay); else one of the pair's own links (mostly its
   Threshold) moves its door to another wall on a flat U-route within the pair's bound. An undone round
   puts back the doors it moved. 41 -> 35 of 2354 (raced 34 -> 28, race-less 7 -> 7), none worse; 11
   builds change, all pass the gate; zones with a pair short of a breach 1.53 -> 1.56 s a build, others
   unchanged.
3. **The card's loop swap never fires** (task 1): all 9 rooms at the cap were graph hubs on tree halls
   only (two Thresholds and two District halls), so no loop to give up; re-hanging a tree hall is what a
   builder does there, and fixed 2 of the 9 (graph moderate 16 seeds 2006, 2037). The other 7's hubs
   have no other hall within their District's longest.

## Follow-ups

- 35 of 2354 intrusion pairs still have no breach: 18 out of reach, 7 hosts at the degree cap whose
  halls can't be hung elsewhere within the District's longest hall (raced graph moderate and dramatic
  16 seeds 2004 (two pairs each) and 2007, moderate 16 seed 2020; 5 of them also clash with a bridge), 3 every candidate clashes with its own
  link and a bridge (raced graph dramatic 16 seed 2019; race-less graph moderate and dramatic 16 seed
  2016), 2 own-link clashes whose link can't move (raced graph dramatic 24 seed 2032: a stair; race-less
  classic dramatic 16 seed 2022: no wall clears), 2 lost to another pair's breach laid first (race-less
  graph dramatic 12 seed 2011, dramatic 24 seed 2018), 2 past grade, 1 a room in the way.
- Raced graph dramatic 16 seed 2032 gave up a second breach of pair 0-1 (3 -> 2 links) for its other
  pair's re-judged round; neither pair lost its first.
