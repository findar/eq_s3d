# Step 84: Zone row and doors

[Step 84](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It checks
[P-3-4](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-4) and [P-3-11](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-11), for
[S-84-Req-1](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/requirements.md#s-84-req-1) and
[S-84-Req-2](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/requirements.md#s-84-req-2).

## What changed

Nothing new in the game. Two earlier steps already did this work:
[step 47](S-47-zone-row.md) gives an export the sky and fog of real zones of its kind, and
[step 55](S-55-door-models.md) puts a real door from a matching classic zone in each locked
doorway. This step added tests for both. These two tests look at the kinds those steps did not:
an outdoor dungeon's sky and fog, and a fortress's doors.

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

## 84.1 An outdoor dungeon's sky and fog

An outdoor dungeon is a fort or ruin out in the open, like Crushbone or Mistmoore. It should be
outdoors, with a sky, but with a dark, dusky fog closer in than open land's.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&seed=84&generate=1)

- [ ] **[MUST]** Is there a sky overhead?
- [ ] **[MUST]** Is the fog dark and a little purple, like Mistmoore's, not pale grey like the
      Arena's?
- [ ] **[MUST]** Do the far walls of the fort fade into the fog, closer than open land would?
- [ ] **[SHOULD]** Try to summon a mount (a horse), which only works outdoors. Does it work?

## 84.2 A fortress's doors

A fortress gets a single door from a classic fort. Each one should fill its locked doorway.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&locks=2&seed=84&generate=1)

Use the build's **Map** to find the doors: each one sits where a locked hall meets a room.

- [ ] **[MUST]** Do you see a door in each locked doorway (not an empty hole, and not floating
      in the room)?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap a
      player could squeeze through?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Does it look like a door you'd expect in a castle or keep?

## Known, not this step

- Doors are about a fifth taller than their doorways for most themes. The extra part is hidden
  under the floor, so the door looks right from above it
  ([S-84 archive](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md), decision 3).
- Keys are placeholders, so no player can open the doors yet ([S-17 Export](S-17-export.md)).
- Which way a door swings was never checked in the client ([S-17 Export](S-17-export.md)).

<details>
<summary>Reference</summary>

The zone row values come from `styles/zone_row.json` ([step 47](S-47-zone-row.md)); the doors
from `rules/doors/catalogue.json` and `generators/doors.py` `pick` ([step 55](S-55-door-models.md)).

| Test | What the SQL sets | Value |
|---|---|---|
| 84.1 | zone row, outdoor dungeon (8 stock zones: Crushbone, Mistmoore, Unrest, Karnor, ...) | `time_type` 5, `sky` 0, `castoutdoor` 1, clip 50-1350, fog 55, 25, 60 at 10-1150 |
| 84.2 | two doors, fortress, doorways 18 x 15 | `OBJ_KNDOOR102` (Karnor's Castle, Kurn's Tower), 1 leaf each, `size` 180, door height / doorway height 1.20 |

To see what the SQL set, in the `peq` database:

```sql
SELECT time_type, sky, castoutdoor, minclip, maxclip, fog_red, fog_green, fog_blue,
       fog_minclip, fog_maxclip FROM zone WHERE short_name='arena' AND version=0;
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size FROM doors
WHERE zone='arena' AND version=0 ORDER BY doorid;
```

</details>
