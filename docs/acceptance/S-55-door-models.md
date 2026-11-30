# Step 55: Door models

[Step 55](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It fixes
[P-3-11](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-11), for
[S-55-Req-1](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/requirements.md#s-55-req-1).

## What changed

A locked door in an export used to be the same plain wooden door every time, whatever the
dungeon. Now each door is a real door from a classic zone that matches the dungeon's theme: a
tomb gets Unrest's door, a sunken ruin a sea door, a city a pair of tall castle doors. The door
is sized to fill its doorway from one side to the other and from the floor to the top. Some
doors come as a pair that meet in the middle.

## How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Click the test's **Link to test** to build the zone, as in
   [How to run a test](README.md#how-to-run-a-test). Each one is a dungeon with two locked doors.
2. In the side panel's **Export** row, leave the target at **arena** and press
   **Export to arena**. The files land in the build's `export/arena/` folder.
3. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): move the
   stock files aside once, copy the new ones in, and apply `arena.sql` to the `peq` database.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`. Use the build's **Map** to find the doors: each one sits where a
   locked hall meets a room.

Look at each door from both sides, then try to walk through it. You have no key, so it should
stay shut. To see it swing, type `#gm on` and click it: a GM may open a locked door. Type
`#gm off` after.

## 55.1 A tomb's door

A tomb gets a single door from Unrest. It should fill its doorway: no gap at either side, and
its top level with the top of the doorway.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=tomb&locks=2&seed=55&generate=1)

- [ ] **[MUST]** Do you see a door in each locked doorway (not an empty hole, and not floating
      in the room)?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap a
      player could squeeze through?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it
      and no part sticking up into the wall?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Does it look like a door you'd expect in a tomb or crypt?

## 55.2 A city's pair of doors

A city gets a pair of tall doors from Katta Castellum that meet in the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=war_city&locks=2&seed=55&generate=1)

- [ ] **[MUST]** Are there two doors in each locked doorway, one hanging from each side?
- [ ] **[MUST]** Do the two meet in the middle, with no gap between them?
- [ ] **[MUST]** Do they stand flat in the same line, not one in front of the other?
- [ ] **[MUST]** Is their top level with the top of the doorway?
- [ ] **[SHOULD]** With `#gm on`, click each one. Does each swing on its own side's hinge,
      without passing through the other or the wall?

## 55.3 A sunken ruin's sea door

A sunken ruin gets a door from the Abysmal Sea. This model is stored turned sideways, so this
test checks it gets turned back to fit the doorway.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=sunken_ruin&locks=2&seed=55&generate=1)

- [ ] **[MUST]** Does the door stand across the doorway (not along the hall, end-on to you)?
- [ ] **[MUST]** Does it fill the doorway side to side and floor to top?
- [ ] **[SHOULD]** With `#gm on`, click it. Does it swing open on its hinge?

## Known, not this step

- Keys are placeholders: each door's key item is a made-up number the SQL's header names, so no
  player can open them yet ([S-17 Export](S-17-export.md)).
- The doors open one at a time: a pair isn't linked, so opening one leaf leaves the other shut.
- Which way a door swings was never checked in the client
  ([S-17 Export](S-17-export.md)).

<details>
<summary>Reference</summary>

The door models are the stock door catalogue, `rules/doors/catalogue.json`, made by
`scripts/door_survey.py` from the local server's `peq` database (its `doors` rows) and the client
files ([step 55 task 1](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/cards/01-catalogue.md)).
Which door a doorway takes is `generators/doors.py` `pick` ([task 2](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/cards/02-snap.md)):
of the theme's doors, the one whose height comes closest to the doorway's once it spans the
doorway's width (one leaf or two). The door's top meets the doorway's top; what is taller goes
below the floor, at most a quarter of the door.

| Test | Theme | Doorway (w x h) | Model | Leaves | `size` | Door height / doorway height |
|---|---|---|---|---|---|---|
| 55.1 | tomb | 18 x 15 | `OBJ_UNDOOR2` (Unrest) | 1 | 151 | 1.20 |
| 55.2 | war_city | 18 x 15 | `OBJ_KATDOOR303A` (Katta Castellum) | 2 | 28 | 1.06 |
| 55.3 | sunken_ruin | 18 x 15 | `OBJ_SCADOOR801` (Abysmal Sea; stored turned a quarter) | 1 | 129 | 1.03 |

To see the rows the SQL wrote, in the `peq` database:

```sql
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size, opentype, keyitem
FROM doors WHERE zone='arena' AND version=0 ORDER BY doorid;
```

</details>
