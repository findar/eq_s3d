# Step 423: Own door model

[Step 423](../pillars/P-3-rof2-eqemu/slices/S-423-own-door-model/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It meets
[S-423-Req-1](../pillars/P-3-rof2-eqemu/slices/S-423-own-door-model/requirements.md#s-423-req-1)
and fixes [P-3-33](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-33).

## What changed

In [test 420.2](S-420-server-axes.md#4202-a-locked-door-stands-in-its-doorway) you saw no
doors. The zone used to borrow a door from another zone's files. Now the export makes its own
plain wooden door, made of boards with two bars across, and packs it inside the zone's own
file. Every locked door should now show up and close its doorway.

One more thing: a running zone only reads its doors when it starts. `#reload zone` does not
read them again. After you apply the SQL, type `#reload doors` (or restart the server).

## How to test

This test is in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account).

1. Install the export (test 423.1 has one ready): follow its `INSTALL.txt`
   ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): copy the files in and apply
   `arena.sql` to the `peq` database.
2. Restart the server, or in game type `#reload doors` (not just `#reload zone`).
3. In game, type `#zone arena`.

## 423.1 Each locked door is drawn in its doorway

The lava forge with two locks, so the export writes two locked doors. This asks
[420.2](S-420-server-axes.md#4202-a-locked-door-stands-in-its-doorway) again. Each door should
be a dark wooden board door that fills its doorway, flat across it, from the floor to the top.

- Open the export folder
  `F:\Dev Projects\eq_s3d-scratch\lavadoor423\lavadoor423_1797060897_2b5acd\v1\export\arena`
  and install it (steps 1 to 3). It is the CLI build `lavadoor423` (lava forge, 12 rooms,
  seed 5, 2 locks). The two doors are at `#goto 154 -286 -170` and `#goto 177 -451 -3`.

Checks:

- [ ] **[MUST]** Can you see a door at each of the two spots?
- [ ] **[MUST]** Does each door stand in a doorway, closing it from side to side?
- [ ] **[MUST]** Does it lie flat across the doorway, not turned along the corridor?
- [ ] **[SHOULD]** Does it reach from the floor to the top of the doorway?
- [ ] **[SHOULD]** Does it look like wooden boards, not a blank or checked box?
- [ ] **[SHOULD]** Clicking it says it is locked, and you can't walk through it?

## Known, not this step

- The export's `INSTALL.txt` still says `#reload zone arena`, which doesn't load doors; use
  `#reload doors`. It is a follow-up in
  [archive.md](../pillars/P-3-rof2-eqemu/slices/S-423-own-door-model/archive.md#follow-ups).
- Which way a door swings when it opens is not checked yet (step 17's open question).

<details>
<summary>Reference</summary>

- Build: `python main.py generate lavadoor423 --zone-type dungeon --dungeon-theme lava_forge
  --rooms 12 --seed 5 --locks 2 --output "F:/Dev Projects/eq_s3d-scratch/lavadoor423"`, then
  `python main.py export <build>/v1 --shortname arena`.
- `arena.eqg` holds `obj_eqsdoor_084.mod` (52 triangles, every face solid; leaf 10 wide,
  8.4 tall, 1 thick, hinge at the origin) and `eqs_door_lava_forge.dds`. The ZON doesn't list
  it, as stock doesn't list its door models (bazaar, anguish).
- `arena.sql` rows (server frame): `OBJ_EQSDOOR_084` size 180 at (154.109, -286.084,
  -172.752) heading 384, and at (176.933, -451.250, -5.395) heading 0. Doorways 18 wide,
  15 tall.
- Naming proof: PEQ's stock arena rows (`F:\emu\backups\arena-stock\db\doors_arena.sql`) name
  `OBJ_ARENADOORRT` / `OBJ_ARENADOORLT` / `OBP_TOWER`; stock `arena.eqg` holds
  `obj_arenadoorrt.mod`, `obj_arenadoorlt.mod`, `obp_tower.mod`. The row's name is the file
  name upper-cased without `.mod`.
- Why 420.2 showed nothing: the installed `arena.eqg` did hold `obj_soltempdoor101.mod`, but the
  server's arena log (`F:\emu\server\logs\zone\arena_version_0_inst_id_0_port_0_29140.log`)
  says "No doors loaded" at its 20:52 boot and never reloads doors after (only Zone Data and
  Zone Points at 23:22). EQEmu reloads doors on `#reload doors` (`ServerReload::Type::Doors`
  calls `Zone::ReloadStaticData`, which calls `LoadZoneDoors`).

</details>
