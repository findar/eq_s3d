# Step 416: Unraced clashes moved, not dropped

[Step 416](../pillars/P-5-look-and-feel/slices/S-416-unraced-clashes/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-416-Req-1](../pillars/P-5-look-and-feel/slices/S-416-unraced-clashes/requirements.md#s-416-req-1)
([P-5-333](../pillars/P-5-look-and-feel/OPEN.md#p-5-333)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-416-unraced-clashes/cards/03-look.md)).

## What changed

[Step 413](S-413-hub-corridors.md) and [step 414](S-414-pair-moves.md) let two passages that
would run into each other move out of each other's way, but only in zones with a race. In a zone
with no race, one of the two passages was still left out.

Now every zone does it. First a passage slides its doors along the walls, or a stair takes
another way up or down. Only when nothing like that works does a passage go out and round, in a
U shape. Two rooms that face each other keep their straight passage: its doors may slide, but
both slide together, so it stays straight.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 416.1 A cave keeps its stair from room_1 to room_5 (seed 6)

Go to **room_1**. Before this step the stair from room_1 down to **room_5** was left out, because
it ran into another passage. Now the passage from room_1 to **room_4** slides its doors along the
walls, and the stair to room_5 goes another way, out of room_1's west wall and round. Every
passage the plan asked for is built. The passage from room_1 to **room_0**, whose rooms face
each other, is still straight.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&layout=graph&verticality=moderate&room_count=12&seed=6&generate=1&focus=room_1)

- [ ] **[MUST]** Does room_1 have a stair down to room_5, and a passage to room_4?
- [ ] **[MUST]** Can you walk down the stair to room_5 and back, and to room_4 and back?
- [ ] **[MUST]** Does every passage and stair leave by its own door, with none running through another or through a wall?
- [ ] **[MUST]** Is the passage from room_1 to room_0 one straight run?
- [ ] **[SHOULD]** Do the stair to room_5 and the passage to room_4, with its doors off the middle of the walls, look like cave tunnels and not stray loops?

## 416.2 A temple keeps its stair from room_6 to room_4 (seed 39)

Go to **room_4**. Before this step the stair from **room_6** to room_4 was left out, because it
ran into the passage from **room_5** to room_4. Now the stair goes another way, out of room_6's
south wall and round, and the passage from room_5 to room_4 slides both its doors the same way,
so it stays straight. Every passage the plan asked for is built.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&layout=graph&verticality=moderate&room_count=12&seed=39&generate=1&focus=room_4)

- [ ] **[MUST]** Is there a stair from room_6 to room_4, and a passage from room_5 to room_4?
- [ ] **[MUST]** Can you climb from room_6 to room_4 and back, and walk from room_5 to room_4 and back?
- [ ] **[MUST]** Is the passage from room_5 to room_4 one straight run, its two doors facing each other?
- [ ] **[MUST]** Do the stair and the passage each have their own door, with neither running through the other?
- [ ] **[SHOULD]** Does the stair round room_6 look like a temple stair, not a stray loop?

## Known, not this step

- Some clashes still leave a passage out: mostly a stair with no other clear way, or a passage
  that would have to cross another to reach its room
  ([P-5-334](../pillars/P-5-look-and-feel/OPEN.md#p-5-334)).
- A passage left out by the crossing pass (before the clash pass) is not changed by this step.

<details>
<summary>Reference</summary>

- The change: `LayoutGenerator._resolve_conflicts` in
  [`generators/layout.py`](../../generators/layout.py) now runs the moves in every zone, in this
  order: one link's doors along its walls (`detour`), both links moved together (`move_pair`),
  a stair round the links in its way (`stair_through`), and only then the same with U-route
  detours. `ways_of` keeps a link that is one straight leg straight: its doors move only in line
  (`_shift_ways(..., inline=True)`) and it never takes a U-route. In a cave (bearing doors) no
  passage takes a U-route detour, and a door slides only as far as its throat allows
  (`embed.door_span`); a cave stair may still take another route.
- Look zones as the probe builds them (unraced, moderate, 12 rooms): cave 6, `corr_1`
  room_1-room_4 doors moved, `corr_3` room_1-room_5 stair on route 34 (side W; dropped on
  master), `corr_2` room_1-room_0 straight; temple 39,
  `corr_3` room_6-room_4 stair on route 5 (side S), `corr_0` room_5-room_4 doors moved in line,
  straight. Both at link fidelity 1.0 (cave 6 .923 and temple 39 .909 on master).
- The numbers over seeds 1-160, per race and theme, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-416-unraced-clashes/archive.md).

</details>
