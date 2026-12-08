# Step 348: Hanging props

[Step 348](../pillars/P-5-look-and-feel/slices/S-348-hanging-props/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-348-Req-1](../pillars/P-5-look-and-feel/slices/S-348-hanging-props/requirements.md#s-348-req-1). It comes
from your look at [110.2](S-110-decor-scale.md#1102-a-big-stalactite-in-a-cave): "the crystal grotto has a gem
floating the wrong direction on the ceiling" and "and the stalagtite doesn't reach the ceiling". Waiting on your
look ([task 3](../pillars/P-5-look-and-feel/slices/S-348-hanging-props/cards/03-look.md)).

## What changed

**Crystals on the ceiling.** Some EverQuest models are made standing up, like a bunch of crystals on a flat rock
base. The real zones turn them upside down to hang them from a ceiling. We hung them the way they were made, so
the crystals pointed up and the rock base floated in the air under the ceiling. Now they hang upside down: the
base sits flat on the ceiling and the points hang down. Models that are made hanging, like most stalactites, hang
as before.

**Columns.** A few rock models are columns that run from the floor to the ceiling, like the pinched stone column
in the cave. We stood them at their usual size, so in a tall room they stopped short of the ceiling. Now each one
is made just tall enough to go into the ceiling over it. Where a room is far too tall or too low for it, it isn't
used there.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 348.1 Crystals hanging in a crystal grotto

A cave whose crystal grotto, **room_4**, hangs three bunches of crystals from its ceiling and has the tall pinched
stone column at its back. Go to room_4 and look up.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=29&generate=1)

- [ ] **[MUST]** Do the crystals on the ceiling hang points down, their rock base flat on the ceiling?
- [ ] **[MUST]** Is there no gap between the crystals' base and the ceiling?
- [ ] **[MUST]** Does the pinched stone column go all the way from the floor into the ceiling?
- [ ] **[SHOULD]** Do the crystals on the floor still stand points up, as before?

## 348.2 Your cave from 110.2

The cave of [110.2](S-110-decor-scale.md#1102-a-big-stalactite-in-a-cave). Its crystal grotto, **room_4** (the
one with the small round pool), changed: the room now draws its things a little differently, and the stone at the
boss's back is a thinner column. It has no crystals on its ceiling now; 348.1 shows those.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1)

- [ ] **[MUST]** Does each tall stone column in room_4 go all the way from the floor into the ceiling?
- [ ] **[SHOULD]** Walk the other rooms and look up. Does every stalactite or root hang from the ceiling, none
      floating under it or pointing up?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** An upside-down model is turned with the
  zone file's roll; the client is expected to read it as it reads a ladder's lean, but that wasn't checked in game.

## Reference

<details>
<summary>Measurements</summary>

Cave and fortress, seeds 1-40, Decor normal (built with `main.py generate`, as the page builds), every Prop's
top against the built ceiling straight over it:

| | before (master `31f5ca35`) | after |
|---|---|---|
| ceiling Props (cave / fortress) | 148 / 10 | 181 / 10 |
| in a crystal grotto | 43 | 66 |
| pointing up (a model stock turns over, hung as drawn) | 25 | 0 |
| a gap to the ceiling over 1 u | 0 | 0 (gap -0.35 to 0.29 u) |
| columns (catalogue `column`) | 65, all short: 1.4 to 11.5 u, p50 8.6 | 87, none short: 0.8 to 4.1 u into it |

Cave seed 17: POECRYST503 points up in room_4 before; WARRENSTALAG200 at the boss 11.4 u short. After, the room's
draws move (the column is bigger), the boss takes SLCSTALAG404 at scale 1.25, 1 u into the ceiling. Cave seed 29
room_4: WARRENSTALAG200 at scale 1.05 and three POECRYST503 turned over.

</details>
