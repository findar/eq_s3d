# Step 426: Dais rooms read important

[Step 426](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-426-Req-1](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/requirements.md#s-426-req-1) and
[S-426-Req-2](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/requirements.md#s-426-req-2)
([P-5-338](../pillars/P-5-look-and-feel/OPEN.md#p-5-338),
[P-5-339](../pillars/P-5-look-and-feel/OPEN.md#p-5-339)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/03-look.md)).

## What changed

You said a room with a dais should be a big, tall room, since a dais means the room matters.
Before, the dais was picked after the room's size, so a dais could land in a small, low room.
Now the dais is picked first, and a room that gets one is drawn big and tall for its race. The
great hall is still the biggest room.

A dais can now also be a stage: it fills one whole end of the room, from wall to wall, with its
steps running all the way across the front, like a stage in a playhouse.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 426.1 A goblin storeroom with a dais is one of the big rooms (seed 3)

Go to **room_6**, a long storeroom with a dais near its north wall. Walk through a few of the
other rooms first, then come back. This room should feel like one of the zone's important rooms:
bigger and much taller than the plain rooms round it, with the dais standing out in it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1&focus=room_6)

- [ ] **[MUST]** Does room_6 read as one of the bigger, taller rooms of the zone, not a side room?
- [ ] **[MUST]** Does the dais look like it belongs to an important room, and not squeezed in?
- [ ] **[SHOULD]** Does the great hall (room_4, the throne room) still feel like the biggest room?

## 426.2 A sarnak throne room's stage runs wall to wall (seed 1)

Go to **room_5**, the throne room and great hall. Its south end is a stage: a raised floor from
the west wall to the east wall, with its steps running the whole way across the front, and the
throne on it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_5)

- [ ] **[MUST]** Does the south end read like a stage in a playhouse, facing the room?
- [ ] **[MUST]** Does the stage meet both side walls cleanly, with no gap and nothing poking through?
- [ ] **[MUST]** Do the steps across its front look like one wide flight, not a narrow stair?
- [ ] **[SHOULD]** Does the throne on the stage look like the room's focus from the doors?

## Known, not this step

- In a temple or a tomb (the lizardman's and the froglok's homes) most rooms are a shrine or a
  ritual chamber, and each of those always has a dais, so there the dais rooms are many and not
  all of them stand out.
- A stage needs a straight end of floor with no door in it or beside it; a round or wandering
  room, or a great hall with doors on every side, keeps an ordinary dais.

<details>
<summary>Reference</summary>

- The change: `layout_engine.GraphEngine._dais_rooms` draws each room a dais room before its
  size, on a stream seeded from the room stream's state, at `room_layouts.dais_odds` (the mean
  over the recipes its kind may take of each one's likeliest dais line) times the Features
  control's chance scale; `topology.embed.dais_size` draws a dais
  room at the large class's footprint (or its own, if bigger) and the huge class's height;
  `room_layouts.place` then takes a dais line in a dais room at its chance over those odds,
  and in no other room. A stage is `room_layouts._stage` (a recipe line's `stage` odds), its
  steps across its front `geometry.step_plans(..., across=spans_walls(...))`.
- Look zones (moderate, 12 rooms): goblin 3 room_6, a storeroom, 140.5 x 56.2 u and 30.6 u
  tall, 1.67 times the zone's median room's floor and 1.56 times its height, a 5.1 u dais with
  its steps on its east side (on master the same room stood 15.3 u tall, 0.89 of the median,
  with no dais); sarnak 1 room_5, the
  throne room, a stage 200 u across and 48 u deep, 11.4 u high, five steps on its north front.
- The numbers over seeds 1-160, per race, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/archive.md).

</details>
