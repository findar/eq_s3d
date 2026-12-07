# Step 314: Breach entry

[Step 314](../pillars/P-5-look-and-feel/slices/S-314-breach-entry/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-314-Req-1](../pillars/P-5-look-and-feel/slices/S-314-breach-entry/requirements.md#s-314-req-1) and
[S-314-Req-2](../pillars/P-5-look-and-feel/slices/S-314-breach-entry/requirements.md#s-314-req-2). It
comes from your look at [281.1](S-281-covered-floors.md#2811-goblins-dug-into-a-fortress): the goblin
doorway "looks too clean", and "if the goblins are intruding, the transition should only be at the
entryway". Waiting on your look ([task 4](../pillars/P-5-look-and-feel/slices/S-314-breach-entry/cards/04-look.md)).

## What changed

When goblins dig into a giant fortress, their tunnel is now theirs from end to end. Before, the
tunnel had the fortress's stone most of the way and only turned into goblin rock near the goblins'
room, as if the giants had cut it. Now it is goblin rock all the way. The only change of floor is the
strip of dirt at the fortress door they broke through.

The hole they broke through now looks broken, not cut. Its sides are jagged rock in uneven layers,
and broken rock hangs from the top in uneven chunks. You can still walk through it without ducking.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 314.1 The goblin tunnel

The zone of [281.1](S-281-covered-floors.md#2811-goblins-dug-into-a-fortress). Walk the tunnel from
the fortress room **room_2** to the goblin room **room_7**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Are the tunnel's floor, walls and ceiling goblin rock the whole way, with no
      fortress stone in it?
- [ ] **[MUST]** Is the only change of floor at the fortress door (room_2), where the dirt spills
      onto the fortress tiles?
- [ ] **[SHOULD]** Does the tunnel look dug by the goblins, not like a giant passage the goblins
      cut into later?

## 314.2 The broken hole

Stand in **room_2** and look at the hole the goblins broke through. Then walk through it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Are the sides of the hole jagged and uneven, not two straight edges?
- [ ] **[MUST]** Is the top of the hole ragged, with rock hanging down unevenly?
- [ ] **[MUST]** Can you walk through the hole without getting stuck or ducking?
- [ ] **[MUST]** Is the fortress room's wall around the hole still flat, with no rock sticking out
      into the room?
- [ ] **[SHOULD]** Does the hole look broken through, not like a door someone cut on purpose?
- [ ] **[SHOULD]** Inside the tunnel, does the narrow spot (the breach line) look broken the same way?

## Known, not this step

- Loose rubble on the floor by the hole (props) is not part of this step.
- The dirt strip at the door is [step 281](S-281-covered-floors.md). How dirt fades away from a door
  in a ruin is [step 319](S-319-ruin-debris-fade.md).

<details>
<summary>Reference</summary>

Seed 2002 (fortress:giant, warren:goblin intrusion, graph moderate 12): corr_0 runs from room_2 (the
host) to room_7. It has the breach form and the floor `warren_rock_floor`.

Task 1 (`deddfbb8`): `transitions.draw_transitions` gives a breach corridor its intruder room's floor,
wall and ceiling. Seeds 2001-2010, 18 breaches: all 18 ran the host's `fortress_rock_floor` to the
intruder's door before; all 18 run the intruder's set from the host's door after.

Task 2 (`ac94f4f3`, `ff33e88f`): `geometry._add_opening` (breach branch) and `_add_breach_rim`, with
`breach_courses`, `breach_head`, `breach_rim_end` and `breach_drop`. The rim stops 0.05-0.6 u short of
the room's wall plane. Hanging rock keeps the walk gate's head plus 0.5 u. Stock shows broken walls as
debris props (889 `debris`-tagged pieces: GKNDEBRIS, TXDEBRIS, YXTDEBRIS, TGRUIN, WAKERUIN).

Seeds 2001-2010, 14 host doors:

| | Before | After |
|---|---|---|
| Doors with even jambs | 14 | 0 (3-6 extra jamb positions) |
| Doors with an even head | 14 | 2 |
| Door width | 17.5-17.9 | 13.4-15.8 (each at least its line's width before) |
| Door head | 14.5-15.1 | 12.5-13.4 (the gate's least is 12) |
| Line width | 12.6-14.0 | 13.1-14.7 |
| Line head | 14.0-14.9 | 13.4-14.1 |

</details>
