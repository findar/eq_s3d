# Step 105: Door fit

[Step 105](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It fixes
[P-3-14](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-14), for
[S-105-Req-1](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/requirements.md#s-105-req-1).

## What changed

Each locked doorway now gets the stock door closest to its own size, not just its shape. Before,
a giant's huge doorway could get a small door blown up six and a half times, so its boards and
nails looked giant and blurry. Now it gets the biggest door its theme has, blown up much less.
Doors are still a little taller than their doorways, with the extra part under the floor
([P-5-55](../pillars/P-5-look-and-feel/OPEN.md#p-5-55)).

## How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Click the test's **Link to test** to build the zone, as in
   [How to run a test](README.md#how-to-run-a-test).
2. In the side panel's **Export** row, leave the target at **arena** and press
   **Export to arena**. The files land in the build's `export/arena/` folder.
3. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): move the
   stock files aside once, copy the new ones in, and apply `arena.sql` to the `peq` database.
   Keep the dump of the Arena's `zone` and `doors` rows from the first time: it is the undo.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`.

Use the build's **Map** to find the doors: each one sits where a locked hall meets a room.

## 105.1 A giant's door

A fortress built for giants. Its locked doorways are huge, and each should hold one big door
from Chardok, not a small door stretched to fit.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&dungeon_race=giant&locks=2&seed=105&generate=1)

- [ ] **[MUST]** Do you see a door in each locked doorway (not an empty hole, and not floating
      in the room)?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap a
      player could squeeze through?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Up close, do the door's boards and bands look sharp enough, not smeared like a
      tiny picture blown up?
- [ ] **[SHOULD]** Does it look like a door a giant's fort would have?

## 105.2 A human's door

The same fortress for people. Its doorways are a person's size, and each should hold the same
Chardok door at about its own size.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&locks=2&seed=105&generate=1)

- [ ] **[MUST]** Do you see a door in each locked doorway?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Does the door look about the size of a stock door in a classic zone (a
      player comes up to a bit over half its height)?

## Known, not this step

- Doors are about a fifth taller than their doorways for most themes, because the doorways are
  wider than they are tall and stock doors are square. The extra part is under the floor
  ([P-5-55](../pillars/P-5-look-and-feel/OPEN.md#p-5-55),
  [S-84 archive](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md), decision 3).
- A lava forge has only small doors, so a giant's lava forge still blows one up six and a half
  times ([S-105 archive](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/archive.md),
  follow-ups).
- Keys are placeholders, so no player can open the doors yet ([S-17 Export](S-17-export.md)).

<details>
<summary>Reference</summary>

The doors come from `rules/doors/catalogue.json` and `generators/doors.py` `pick`, which now ranks
by `stretch`: the log of the door's scale either way plus the log of its height over the
doorway's ([S-105 archive](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/archive.md)).

| Test | Doorways | Door before (step 55) | Door now |
|---|---|---|---|
| 105.1 | two, 66 x 55 | `OBJ_KNDOOR102` (10 wide), 1 leaf, `size` 660, height ratio 1.20 | `OBJ_CDDOOR102` (20 wide, Chardok), 1 leaf, `size` 330, height ratio 1.20 |
| 105.2 | two, 18 x 15 | `OBJ_KNDOOR102`, 1 leaf, `size` 180, height ratio 1.20 | `OBJ_CDDOOR102`, 1 leaf, `size` 90, height ratio 1.20 |

To see what the SQL set, in the `peq` database:

```sql
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size FROM doors
WHERE zone='arena' AND version=0 ORDER BY doorid;
```

</details>
