# Step 401: Size mix and door places

[Step 401](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-401-Req-1](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/requirements.md#s-401-req-1)
and [S-401-Req-2](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/requirements.md#s-401-req-2).
It is the second build step of the race build profile
([P-5-274](../pillars/P-5-look-and-feel/OPEN.md#p-5-274); step 394's
[profile values](../pillars/P-5-look-and-feel/slices/S-394-race-homes/design.md#profile-values-step-395)),
after [step 397](S-397-race-height-finish.md)'s heights. Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/cards/03-look.md)).

## What changed

In the old race homes a few rooms are huge and most are small: Oggok has one great cavern
fifteen times the size of its usual room. Ours had rooms of about the same size everywhere. Now
a race's biggest rooms are great halls as big as a room may be, and its other rooms are smaller,
so the halls stand out. Ogres, trolls, lizardmen, goblins and frogloks get the smallest
everyday rooms; gnolls, kobolds, sarnaks and giants keep roomier ones.

Doors used to sit in the middle of their wall almost every time. Now a race's doors sit off
the middle as often as its old homes' do: goblins, gnolls, kobolds, frogloks and giants mostly
off the middle, ogres, trolls and lizardmen more often in it. A door still keeps a piece of wall
to the corner ([step 391](S-391-door-places.md)), and its hall still runs straight.

A dungeon with no race is built as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 401.1 An ogre warren's great halls (seed 1)

Walk the ogre warren. Its two great halls, **room_3** (the warren) and **room_8** (the throne
room), should feel far bigger than the rest: most of its rooms are small.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_3)

- [ ] **[MUST]** Do room_3 and room_8 stand out as great halls, much bigger than the others?
- [ ] **[MUST]** Are most of the other rooms small, without any feeling too tight for an ogre?
- [ ] **[MUST]** Can you walk every room and every hall, up and down every ramp and stair?
- [ ] **[SHOULD]** Do the halls between rooms still look a sensible length next to the big rooms?

## 401.2 A goblin warren's doors (seed 1)

Walk the goblin warren. Look at where each door sits on its wall: most should be off to one
side, not in the middle, and none jammed into a corner.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Do most doors sit off their wall's middle?
- [ ] **[MUST]** Does every door keep some wall between it and the room's corner?
- [ ] **[MUST]** Does each hall run straight from door to door where the two rooms face each
  other?
- [ ] **[SHOULD]** Do room_3 and room_8 stand out as the big rooms here too?

## Known, not this step

- Stock's great halls are bigger than a room may be here: Oggok's is 50 bodies across, ours stop
  at 26 (the room band). Built floors are also laid in whole tiles, which rounds a small race's
  smallest rooms up. So our size mix sits near 3 to 5 where stock's runs 4 to 19.
- A giant's doors read off the middle about 1 in 4 of the time, not stock's 1 in 6: the reading
  counts openings that are no door of ours.
- Humans keep their doors in the middle: a dungeon with no race is not always built by humans
  (as for the walls in [step 397](S-397-race-height-finish.md)).

<details>
<summary>Reference</summary>

- The change: `SIZE_MIX`, `SIZE_MIX_DEPTH`, `class_side`, `class_spread`, `DOOR_CENTRED` and
  `DOOR_MIDDLE` in [`generators/semantics.py`](../../generators/semantics.py); the size draw in
  [`generators/topology/embed.py`](../../generators/topology/embed.py) `room_size`; the door
  draw in [`generators/layout.py`](../../generators/layout.py) `_race_door_across`
  (`DOOR_OFF_MIDDLE`, 0.25 of the wall's half; `corner_margin` and half a corridor from each
  end; one place for both ends, read off a hash of the two rooms' ids and footprints). The
  layout engine's size draw ([`generators/layout.py`](../../generators/layout.py)) is unchanged:
  the mix is the graph layout's, the default.
- Seed 1 as built: the ogre warren's room_3 and room_8 are 21 x 25 H, its other rooms 8.5 to 17
  H a side, 16 of its 25 doors in their wall's middle; the goblin warren's room_3 and room_8 are
  23 H square, its others 9 to 23 H, 6 of its 25 doors in the middle.
- A raced zone's huge room is drawn at the footprint band's top (26 H long, the short side 26 H
  over the root of its drawn aspect); the classes under it run from the band's floor (8 H) so a
  medium room is the race's mix under the hall in area, no deeper than 9.2 H; they draw with no
  upward tail. The class sides in H, tiny to huge: giant 8.0, 9.7, 12.8, 17.9, 26; gnoll and
  kobold 8.0, 9.3, 12.3, 17.3, 26; sarnak 8.0, 9.0, 11.6, 16.6, 26; froglok 8.0, 8.2, 9.4,
  13.3, 26; goblin, troll, ogre and lizardman 8.0, 8.1, 9.3, 13.2, 26.
- The measures are step 394's, on the built mesh, over seeds 1-20, moderate, 12 rooms, each
  race's home theme: the task 1 commit holds the before and after tables against stock.

</details>
