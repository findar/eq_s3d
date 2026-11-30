# Step 47: The zone row

[Step 47](../pillars/P-3-rof2-eqemu/slices/S-47-zone-row/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It fixes
[P-3-4](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-4).

## What changed

An export takes over a real zone, like the Arena. Before this step, the zone kept the Arena's
outdoor sky, light and fog, even when the build was a dungeon. Now the export's SQL also sets
the zone's kind (indoor or outdoor), sky, fog and view distance. It copies them from real
zones of the same kind: a dungeon gets a dungeon's dark, close fog, and outdoor land gets an
open sky with pale, far fog.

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
   Keep the dump of the Arena's `zone` row from the first time: it is the undo.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`.

Look up and far ahead. If you can't tell, compare with a real zone of that kind: Befallen for a
dungeon, the Karanas for outdoor land.

## 47.1 A dungeon feels like a dungeon

A dungeon exported over the Arena should look indoors: dark, brownish fog that closes in, and
no day or night sky changes. Before this step it kept the Arena's grey outdoor fog.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&seed=47&generate=1)

- [ ] **[MUST]** Does the fog look dark and brownish, like Befallen's or Guk's, not grey or
      sky-coloured?
- [ ] **[MUST]** Does the far end of a long room or hall fade into the fog, closer than in the
      Arena before?
- [ ] **[SHOULD]** If you can see out anywhere (the way in, a gap overhead), is there **no**
      blue sky or clouds?
- [ ] **[SHOULD]** Try to summon a mount (a horse), which only works outdoors. Does the game
      say you can't do that here?

## 47.2 Outdoor land feels outdoors

Wilderness exported over the Arena should look outdoors: an open sky, and pale fog that sits
far away.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=47&generate=1)

- [ ] **[MUST]** Is there a sky overhead, with clouds?
- [ ] **[MUST]** Is the fog pale (white or light grey) and far off, so you can see across the
      land?
- [ ] **[SHOULD]** Can you summon a mount here?

## Known, not this step

- Only the sky, fog, view distance and the indoor/outdoor flags change. Rain and snow chances,
  the zone's names and its rules stay the Arena's.
- NPCs have no line of sight or pathing in a Takeover: the server has no map for it
  ([P-3-6](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)).

<details>
<summary>Reference</summary>

The values come from `styles/zone_row.json`, made by `scripts/zone_row_survey.py` from the
local server's `peq` database ([step 47 task 1](../pillars/P-3-rof2-eqemu/slices/S-47-zone-row/cards/01-measure.md)).
Per zone type: flags are the most common value among its stock zones, distances and colours
the median.

| Zone type | Stock zones | `time_type` | `sky` | `castoutdoor` | clip (near-far) | fog colour | fog (near-far) |
|---|---|---|---|---|---|---|---|
| dungeon | 23 (Befallen, Guk, Sebilis, Paw, ...) | 0 indoor dungeon | 0 | 0 | 50-1040 | 50, 40, 25 | 10-1040 |
| city | 17 (Neriak, Kaladim, Qeynos, Halas, ...) | 2 outdoor city | 0 | 1 | 50-1200 | 100, 120, 80 | 10-1200 |
| wilderness | 74 (the Karanas, Commonlands, ...) | 1 outdoor | 1 | 1 | 50-1700 | 200, 200, 200 | 80-1650 |
| outdoor dungeon | 8 (Crushbone, Mistmoore, Unrest, ...) | 5 outdoor dungeon | 0 | 1 | 50-1350 | 55, 25, 60 | 10-1150 |

`ztype` is 255 in every group, as stock has it. The Arena's own row before an export:
`time_type` 2, `sky` 1, clip 50-1800, fog 100, 100, 100 at 10-1800.

To see what the SQL set, in the `peq` database:

```sql
SELECT time_type, sky, castoutdoor, minclip, maxclip, fog_red, fog_green, fog_blue,
       fog_minclip, fog_maxclip FROM zone WHERE short_name='arena' AND version=0;
```

</details>
