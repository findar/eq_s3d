# Archive — S-346 Entryways

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Entryways is step 346** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock entryways (task 1).** In 24 of 28 Classic to Velious zones the player lands in a passage, and 3 gave no reading. Z and L are 19 of the 34 passages counting turns of 60 deg or more, about evenly split. Sizes go by H: length p25/p50 20/31 H, width 2.9/3.6 H. The zone-in end is a dead end in 30 of 34, and the player lands 23% along it. The [design](design.md#what-stock-does) has the full table.
3. **The generated entryway (for task 2)** is drawn Z or L half and half. It is 20 to 45 H long, at the race's corridor width and height, and level. It runs out of a free wall of the entrance room to a dead end with an end wall, with the safe point 15% of its length from that end. It is a `CorridorSpec` that names no `to_room` and carries a new `entry` field, built last from its own salted rng, and never a room or a pacing edge. `corridor_route` can't make an L from two rooms (`exit_axis_x` is symmetric), so the L takes its second exit axis from that field. The [design](design.md#how-the-layout-should-place-one) has the outline.
4. **The survey's first room** is floor at least twice the passage's width where the player lands, 40 u at the least and 80 u at the most. A fixed 40 u called Permafrost's and Chardok's 40 u entry halls rooms.

## Follow-ups

1. Four zones gave no entryway reading: Kaesora (its zone-in temple floor is too small a walkable piece to snap to), Kedge Keep (swum, not walked), Permafrost (its 40 u halls lead to no floor 80 u wide) and the Qeynos catacombs (a sewer passage that meets no room). Read them another way, or by eye.
2. Straight entryways: stock has 7 to 9 of 34, mostly short stubs (Befallen, Upper Guk). Offer straight as a third shape if the Z and L ones look too uniform.
3. Entryway headroom: stock's p50 is 3.1 H, and our corridor is 2.5 H.
4. Stair entryways: 8 of 34 stock passages climb 12 u or more (caves, Kael, Chardok). Ours are level.
5. A door or gate on the passage, as 7 of 34 stock ones have (the EQEmu `doors` table).
