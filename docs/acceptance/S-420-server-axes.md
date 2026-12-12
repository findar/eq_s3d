# Step 420: Server axes

[Step 420](../pillars/P-3-rof2-eqemu/slices/S-420-server-axes/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It meets
[S-420-Req-1](../pillars/P-3-rof2-eqemu/slices/S-420-server-axes/requirements.md#s-420-req-1).

## What changed

The server reads a zone's east-west and north-south the other way round from the zone's own
ground. The export wrote them the same way, so `#zone arena` dropped you outside the map, and
doors would have stood in the wrong spot. Now the export swaps them. You should arrive in the
entryway, the short passage at the way in, and a locked door should stand in its doorway.

## How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Get the export: test 420.1 has one ready. For test 420.2, click its **Link to test** to
   build the zone, as in [How to run a test](README.md#how-to-run-a-test), then in the side
   panel's **Export** row leave the target at **arena** and press **Export to arena**.
2. Follow the export's `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)):
   copy the files in and apply `arena.sql` to the `peq` database.
3. Restart the server, or type `#reload zone arena` and `#reload doors` in game.
4. In game, type `#zone arena`.

## 420.1 You arrive in the entryway

The lava forge from your test on 2026-12-11. Before this step you landed outside the map. Now
you should stand inside the zone, in the short passage at the way in, facing into the dungeon
or along the passage.

- Open the export folder
  `F:\Dev Projects\eq_s3d-scratch\lava420\lava420_1797052672_0e5dff\v1\export\arena` and install
  it (steps 2 to 4). It is the CLI build `lava420` (lava forge, 12 rooms, seed 5).

Checks:

- [ ] **[MUST]** After `#zone arena`, are you inside the zone, not falling and not outside the
  walls?
- [ ] **[MUST]** Are you in the entryway, the passage at the way in, with the first room a
  short walk ahead?
- [ ] **[SHOULD]** Does the in-game map (`m`) show you in the entryway too?

## 420.2 A locked door stands in its doorway

The same forge with two locks, so the export writes two locked doors. Each door should fill its
doorway, flat across it, not standing sideways in the corridor or out in a room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&locks=2&seed=5&generate=1)

Checks:

- [ ] **[MUST]** Does each locked door stand in a doorway, closing it from side to side?
- [ ] **[MUST]** Does it lie flat across the doorway, not turned along the corridor?
- [ ] **[SHOULD]** Does it reach from the floor to the top of the doorway?

## Known, not this step

- `scripts/ladder_test_zone.py` prints its `#goto` spots in the build's x and y; swap them
  (x and y) by hand until its follow-up in [archive.md](../pillars/P-3-rof2-eqemu/slices/S-420-server-axes/archive.md#follow-ups) lands.
- The [GUIDE's](../GUIDE.md) `#loc` row still says the server's x and y are the build's, with
  no swap: the same follow-up list.

<details>
<summary>Reference</summary>

The proof (commit `58d6ee15`): each stock EQG zone's server map
(`F:\emu\server\maps\base\<z>.map`) spans its terrain's (`ter_*.ter`) y range on x.

| Zone | Server map x | Server map y | Terrain x | Terrain y |
|---|---|---|---|---|
| freeportarena | -526..637 | -261..556 | -261..556 | -526..637 |
| brellsarena | -340..348 | -441..353 | -441..353 | -340..348 |
| arena2 | -1109..1146 | -1184..1209 | -1184..1209 | -1109..1146 |
| bazaar | -1419..1487 | -430..1692 | -430..1692 | -1419..1487 |
| guildhall | -146..129 | -163..94 | -163..94 | -146..129 |

- Export rule (`generators/sqlexport.py`, `to_server`): server (x, y) = build (y, x); door
  heading = (512 - build heading) % 512, pinned against EQEmu's
  `CalculateHeadingAngleBetweenPositions` (heading 0 faces server +y, 128 faces server +x).
- 420.1's build: `python main.py generate lava420 --zone-type dungeon --dungeon-theme lava_forge
  --rooms 12 --seed 5`, exported with `python main.py export <build>/v1 --shortname arena`.
  Build safe point (28.978, -102.086, 5); `arena.sql` writes `safe_x=-102.086, safe_y=28.978,
  safe_z=5.000`. No locks, so no doors.
- 420.2's plan (`plan_to_spec`, same seed and settings with `locks=2`) writes two
  `OBJ_SOLTEMPDOOR101` rows, server (154.1, -286.1, -174.1) heading 128 and
  (176.9, -451.2, -6.8) heading 256. The page's build should match; if the page draws a
  different plan, its own `arena.sql` is the reference.
- The in-game map files (`maps/arena*.txt`) were already right: stock and ours are (-y, -x)
  of the terrain (bazaar, guildhall; our lava420 `arena.txt` x -569..120, y -146..548 against
  its terrain x -548..146, y -120..569).

</details>
