# Step 242: Ladder model

[Step 242](../pillars/P-2-traversable/slices/S-242-ladder-model/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It builds the ladder that
[step 240](../pillars/P-2-traversable/slices/S-240-ladders/design.md) designed, for
[S-242-Req-1](../pillars/P-2-traversable/slices/S-242-ladder-model/requirements.md#s-242-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-242-ladder-model/cards/03-look.md)).

## What changed

EverQuest often uses a ladder to get you up to a ledge or through a hole in the floor above. Step 240 found that the
game does not climb a ladder by its shape. It climbs it because of the ladder's **name**: a model whose name starts
`OBJ_LADDER`. Newer ladders also carry a see-through board over their rungs, so you slide up a flat face instead of
catching on each rung.

This step makes our own ladder: two rails and rungs, our own wood, the name the game looks for, and the see-through
board (or not, to compare). Nothing in the generator places ladders yet. A small test zone puts eleven of them in one
room so you can try them in the real game. What you find decides how the generator builds ladders
([P-2-100](../pillars/P-2-traversable/OPEN.md#p-2-100), [P-2-101](../pillars/P-2-traversable/OPEN.md#p-2-101)).

## How to test

These tests are in the RoF2 **test** client on the local EQEmu server, not on the web page. Setting the server up is in
[the server guide](../GUIDE.md). You need the server running and a GM account
([the guide, part 3](../GUIDE.md#3-point-a-client-at-it)). Work only in the test client, `F:\emu\rof2_client`, never
in `F:\everquest_rof2`.

1. **Make the zone.** In the repo, run `python scripts/ladder_test_zone.py`. It writes four files into
   `output\ladder_test\arena\`: `arena.eqg` (the zone), `arena.sql` (the server rows), `arena.zone.json` (notes) and
   `INSTALL.txt` (these steps, and the spots below).
2. **The client.** In `F:\emu\rof2_client`, move these out to a safe folder (skip any that aren't there):
   `arena.eqg`, `arena.zon`, `arena.s3d`, `arena_obj.s3d`, `arena_EnvironmentEmitters.txt`. Keep `arena_chr.s3d` and
   `arena_chr.txt`. Then copy the new `arena.eqg` in.
3. **The server's maps.** In `F:\emu\server`, move these out to a safe folder: `maps\base\arena.map`,
   `maps\nav\arena.nav`, `maps\water\arena.wtr`. If you did steps 2 and 3 for an earlier export, they are already out.
4. **The server's rows.** Back up the `arena` zone row and its doors rows (the top of `arena.sql` says which). Then
   run the script with the database user and name from the server's `eqemu_config.json`:
   `mysql -u <user> -p <database> < arena.sql`. It sets the safe point, a dungeon's sky and fog, and removes arena's
   doors.
5. **Go in.** Restart the server, or type `#reload zone arena` in game. Then `#zone arena`. You arrive in the middle of
   a stone room. Turn GM speed off (`#gmspeed off`) and don't fly.
6. **Each ladder** has a number on a sign beside it. To reach one, type its **foot** `#goto` from the list below, walk
   into the ladder and hold forward. The **top** `#goto` puts you on the floor above, to try climbing down.
7. **To undo:** move the stock files back and restore the rows from your backup.

The room: the north side has a stone **ledge** 20 u high (west half) and 40 u high (east half), with ladders against
its face. The south side has two wooden **lofts**, 20 u and 40 u up, each with square **hatches**: holes in the loft
floor with a ladder standing up through them. A fall from the 40 u ledge or loft may hurt: climb down, or use a
`#goto`.

| Sign | What | Foot `#goto` | Top `#goto` |
|---|---|---|---|
| 1 | ledge 20 u, upright, board | `#goto 15 89.6 5` | `#goto 15 100 25` |
| 2 | ledge 20 u, upright, no board | `#goto 35 89.6 5` | `#goto 35 100 25` |
| 3 | ledge 20 u, leaning, board | `#goto 55 85.3 5` | `#goto 55 100 25` |
| 4 | ledge 20 u, leaning, no board | `#goto 75 85.3 5` | `#goto 75 100 25` |
| 5 | ledge 40 u, upright, board | `#goto 120 89.6 5` | `#goto 120 100 45` |
| 6 | ledge 40 u, leaning, board | `#goto 145 81.1 5` | `#goto 145 100 45` |
| 7 | ledge 40 u, upright, no board | `#goto 170 89.6 5` | `#goto 170 100 45` |
| 8 | hatch 20 u, upright, board | `#goto 25 17.4 5` | `#goto 25 7 25` |
| 9 | hatch 20 u, upright, no board | `#goto 65 17.4 5` | `#goto 65 7 25` |
| 10 | hatch 40 u, upright, board | `#goto 135 17.4 5` | `#goto 135 7 45` |
| 11 | hatch 40 u, upright, no board | `#goto 170 17.4 5` | `#goto 170 7 45` |

## 242.1 The zone loads

The new zone loads in place of the arena, with its ladders standing where they should.

- Open: the test client, `#zone arena` (steps 1 to 5 above).

- [ ] **[MUST]** Does the client's `Logs\dbg.txt` say `Loaded arena.EQG.`, and do you arrive standing on a stone floor
      (not falling)?
- [ ] **[MUST]** Do you see eleven wooden ladders, each with a numbered sign beside it?
- [ ] **[MUST]** Do you see the rungs plainly, with no grey or white board over them on the ladders with a board (1,
      3, 5, 6, 8 and 10)?
- [ ] **[SHOULD]** Do the ladders look like wood, about as wide as you are?

## 242.2 A ladder with the board climbs

The main question: does the game climb our ladder because of its name? Try ladder 1 first.

- Open: the test client, ladder 1 (`#goto 15 89.6 5`), then 5, 8 and 10.

- [ ] **[MUST]** At ladder 1, walk into it and hold forward. Do you climb up it (the climbing pose, moving up), not
      just stand stuck against it?
- [ ] **[MUST]** At the top, do you get off onto the ledge by holding forward?
- [ ] **[MUST]** At the top, how far above the ledge's floor are you when the climb ends? Say: about level, a little
      above (a step), or well above (you drop onto it). Or do you stop below the edge and can't get off?
- [ ] **[MUST]** Do ladders 5 (40 u ledge), 8 (20 u hatch) and 10 (40 u hatch) climb the same way?
- [ ] **[MUST]** At a hatch (8 or 10), do you come up through the hole and step off onto the loft?
- [ ] **[SHOULD]** From the top `#goto`, walk back to the ladder. Can you climb down it?

## 242.3 A ladder without the board

The same ladders with no see-through board, to learn whether the board matters.

- Open: the test client, ladders 2, 7, 9 and 11.

- [ ] **[MUST]** Does ladder 2 climb, as ladder 1 did?
- [ ] **[MUST]** Do ladders 7, 9 and 11 climb?
- [ ] **[SHOULD]** Does climbing feel the same as with the board, or do you catch or stutter on the rungs?

## 242.4 A leaning ladder

Old zones lean many ladders against a ledge. Ladders 3, 4 and 6 lean 12 degrees, their tops against the ledge.

- Open: the test client, ladders 3, 4 and 6.

- [ ] **[MUST]** Does each lean toward the ledge, its top touching the edge (not leaning sideways or away)?
- [ ] **[MUST]** Does ladder 3 climb?
- [ ] **[MUST]** Do ladders 4 (no board) and 6 (40 u) climb?
- [ ] **[SHOULD]** At the top, do you get off onto the ledge as easily as from an upright ladder?

## Known, not this step

- The generator doesn't place ladders in its zones yet, and the walk check doesn't know them
  ([P-2-100](../pillars/P-2-traversable/OPEN.md#p-2-100)).
- The server's NPCs can't use a ladder: nothing writes a path link for one
  ([step 240's design](../pillars/P-2-traversable/slices/S-240-ladders/design.md#what-the-eqemu-server-makes-of-it)).
- The zone has no server maps, so NPCs here would have no line of sight ([P-3-6](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)).

<details>
<summary>Reference</summary>

- Made by `python scripts/ladder_test_zone.py` ([`scripts/ladder_test_zone.py`](../../scripts/ladder_test_zone.py));
  the model is [`generators/ladder.py`](../../generators/ladder.py). Options: `--shortname <zone>` (default `arena`),
  `--seed N` (the textures only; default 242).
- Room 200 x 120 u, floor 0, ceiling 70. Ledge face at y 95 (20 u for x 0-100, 40 u for x 100-200). Lofts from the
  south wall to y 30, 2 u thick, tops at 20 (x 0-95) and 40 (x 105-200); hatches 7 x 8 u (y 12-20), each ladder
  against the hole's south edge. Safe point (100, 62, 5).
- Model: `obj_ladder_human_<length in tenths>[_bare].mod`, ZON name upper case (`OBJ_LADDER_HUMAN_0201.MOD`, as stock's
  `OBJ_LADDER_D.MOD`), instance `<stem><nn>`. 3.5 u wide, 0.7 u deep, rails 0.35 u, rungs 0.25 u every 1.75 u, the top
  rung at the top; every face solid. Board: a 0.3 u box over the rung face, `Alpha_MaxCB1.fx` over an all-clear 8 x 8
  texture. Wood: our Site timber texture.
- Lengths: upright 20.1 and 40.1 u (top 0.1 u over the upper floor, stock's median); leaning 12 degrees 20.55 and
  41.0 u. The lean is the ZON's roll (-0.209 rad), read as `analyzer.footprints._rotation` reads it; a sideways lean
  in the client means the client reads the tilt fields another way.
- Backs stand 0.05 u off the face they reach. `#goto` spots are 5 u in front of the foot and 5 u past the face on the
  upper floor, 5 u up.
- The ZON is version 1 ([LESSONS](../LESSONS.md), "File formats"). The archive passes the Format_Checker as `arena`
  before the SQL is written.

</details>
