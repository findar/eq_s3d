# Archive — S-193 Safe wells

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An open stair well is kept only where `well_drop` stays within `SAFE_FALL` 9.5 u (the client's free-landing limit), else walled or railed at stock's 66:9: human wells unchanged; troll, ogre, sarnak, giant and dragon wells close; 240/240 and 120/120 builds pass | `fc5cb5ac` |

## Decisions

1. **Safe wells is step 193** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A fall costs nothing up to `SAFE_FALL` 9.5 u, for every race** (task 1, `geometry.SAFE_FALL`). EQEmu applies the
   damage the client reports (`Client::Handle_OP_EnvDamage`); the client's rule, read from the Titanium and Mac-era
   programs (eq-p99-tools/eq-client `falls.rs`), charges nothing up to a 2.5 u a step landing whatever the load,
   reached after 9.5 u at 60 fps. RoF2's program is taken as Titanium's.
3. **An open well over `SAFE_FALL` is laid walled or railed** (task 1, `well_drop`, `closed_well_pick`, stock's 66:9
   between them): human wells (8 u at most) keep their shares; troll, ogre, sarnak, giant and dragon wells close.

## Follow-ups

- **The safe fall is read from Titanium, not RoF2.** A walk off a 9 u and a 12 u ledge in the local test client
  (`F:\emu\rof2_client`) would confirm it; not done.
- **Big races lose open wells.** Over the race set the open share is 2.5 % (stock 26 %); only kobold and human
  wells drop under 9.5 u. Not checked in 3D.
