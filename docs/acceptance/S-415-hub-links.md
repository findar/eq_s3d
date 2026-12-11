# Step 415: Every hub hall a hub

[Step 415](../pillars/P-5-look-and-feel/slices/S-415-hub-links/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-415-Req-1](../pillars/P-5-look-and-feel/slices/S-415-hub-links/requirements.md#s-415-req-1)
([P-5-324](../pillars/P-5-look-and-feel/OPEN.md#p-5-324)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-415-hub-links/cards/03-look.md)).

## What changed

Since [step 411](S-411-hub-hall.md), a zone built for a race grows its great hall as a hub: the
biggest room, with three or more ways out. But in about one zone in fifteen it went wrong. The
rule that adds the hall's ways sometimes never got its turn, so the hall kept one door. Or
another room came out bigger than the hall: a big cave with two doors, or a plain side room.

Now the hall's ways are always added first. And the room with the most ways out is drawn the
biggest: every other room is kept clearly smaller than it.

Zones with no race are not changed at all.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 415.1 A lizardman temple's great hall (seed 7)

Go to **room_6**, the great hall (the temple's deep end). Before this step a big cave on the
way, with only two doors, was drawn bigger than it. Now room_6 is the biggest room, with three
doors, and no cave is drawn bigger.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=lizardman&layout=graph&verticality=moderate&room_count=12&seed=7&generate=1&focus=room_6)

- [ ] **[MUST]** On the Map, is room_6 clearly the biggest room?
- [ ] **[MUST]** Does room_6 have three doors, each to a different room?
- [ ] **[MUST]** Can you walk from the entrance to room_6, and out through each of its doors?
- [ ] **[SHOULD]** Does it feel like the place the temple is built round?

## 415.2 A kobold warren's great hall (seed 36)

Go to **room_4**, the great hall (the den). Before this step it had three doors, but a side
burrow, room_1, was drawn bigger than it. Now room_4 is the biggest room, and room_1 is about
three quarters of its size.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&layout=graph&verticality=moderate&room_count=12&seed=36&generate=1&focus=room_4)

- [ ] **[MUST]** On the Map, is room_4 the biggest room, bigger than room_1?
- [ ] **[MUST]** Does room_4 have three doors, each to a different room?
- [ ] **[MUST]** Can you walk from the entrance to room_4, and out through each of its doors?
- [ ] **[SHOULD]** Do the other big burrows still look big, not shrunk to closets?

## Known, not this step

- In about one zone in sixty the hall still has two doors: the layout drops one of its links
  where two passages would clash. That is the conflict pass, [step 414](../pillars/P-5-look-and-feel/slices/S-414-pair-moves/tasks.md).
- In about one zone in a hundred and thirty another room still ends up as big as the hall, or
  bigger, after the floors are rounded to whole tiles (a hall with a stair rounds to the
  nearest tile).

<details>
<summary>Reference</summary>

- The change: `first = true` on `deep_hub` and `deep_hub_large` in
  [`rules/topology/classic_eq.toml`](../../rules/topology/classic_eq.toml) and on `deep_hub` in
  [`rules/topology/warren.toml`](../../rules/topology/warren.toml): the driver draws a stage's
  `first` rules before the rest ([`docs/TOPOLOGY_RULES.md`](../TOPOLOGY_RULES.md)).
  `embed.crown_hall` in [`generators/topology/embed.py`](../../generators/topology/embed.py)
  gives the most-linked huge room the biggest drawn footprint and keeps every other room to
  `HALL_LEAD` (0.64) of its floor.
- Look zones (moderate, 12 rooms, home theme): lizardman 7, great hall room_6 156.0 x 154.6 u,
  3 links, the next room 0.49 of its floor (before: the cave room_10, 2 links, 24110 against
  the deep end's 21918 u²); kobold 36, great hall room_4 112.4 x 112.4 u, 3 links, the next
  0.75 (before: room_4 84.3 x 112.4, room_1 112.4 x 112.4).
- Seeds 1-160, nine races: the hall with 3+ links and the biggest room 1344 of 1440 zones
  before, 1416 after; the per-race numbers are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-415-hub-links/archive.md).

</details>
