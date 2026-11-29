# S-25 Winding routes — acceptance

The manual 3D pass for [step 25](../pillars/P-5-look-and-feel/slices/S-25-winding-routes/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 25 — Winding routes

> Roadmap step 25 (`zone-generator-winding-routes`). Step 24 (flooded rooms) has no section of
> its own: its look was skipped at the user's word. A rough corridor now winds **door to door**
> where it can: one centreline (`path` on the corridor) leaves each doorway straight for 20 u,
> cuts each square bend as two 45° turns, wanders sideways on any run long enough, and spreads
> any rise over everything between the two straight run-outs. The mesh, the decor, the map and
> the gate all read that one line. A corridor keeps step 23's per-leg winding (or stays straight)
> when it is a stair or a bridge, holds a Transition line, takes a look with no tunnel (hewn), is
> too short to wind, or when its strip would come within a player's half-width (1.5 u) of a room
> or another corridor. With whole routes winding, **a cave's graph rooms stand closer again**:
> the cave run drops from 9 corridor widths to 4 (see X.5). Task 5 also fixed two faults the new
> layouts exposed (see X.6). Restart the Server on the merged code first (with `EQ_PATH` pointing
> at the RoF2 install) and check no stale-code banner shows.

Build each case in Controls (Size **medium**, Decor **Normal**, Decor rules **From theme**,
everything else at its default unless the row says otherwise). Every case was built through the
Server's `/api/generate` with the seed shown, on the merged code (`9f8cef7`), and the results
quoted below are what those builds gave. The "before" builds ran on the code from before the step
(`169e985`), on its own Server. Every case passed the gate on the first build. At `169e985` case
b does not build: the gate rejects it (room_7's treasure POI is not on reached floor), so it has
no "before".

| Case | Zone | Settings | Seed |
|---|---|---|---|
| a | Dungeon | Layout **Graph**, Rooms 12, Theme **Cave**, Verticality **Moderate** (step 23's case a) | 731402518 |
| b | Dungeon | Layout **Graph**, Rooms 12, Theme **Cave**, Verticality **Dramatic** (step 23's case b) | 23 |
| c | Dungeon | Layout **Graph**, Rooms 12, Theme **Warren**, Verticality **Moderate** (step 23's case c) | 731402518 |
| d | Dungeon | Layout **Graph**, Rooms 16, Theme **Fortress**, Walls **Built**, Verticality **Moderate** | 731402518 |
| e | Dungeon | Layout **Graph**, Rooms 16, Theme **Fortress**, Verticality **Moderate** | 731402518 |
| f | Dungeon | Layout **Classic**, Rooms 12, Theme **Cave**, Verticality **Moderate** | 731402518 |
| g | Dungeon | Layout **Graph**, Rooms 13, Theme **Cave**, Verticality **Flat** (task 5's boss POI) | 402962484 |
| h | Dungeon | Layout **Graph**, Rooms 28, Theme **Cave**, Verticality **Dramatic** (task 5's dais) | 1752055716 |

### X.1 — A cave's routes in 3D and on the map

- [ ] **[MUST] Which corridors wind door to door** — Case a: 13 corridors, 12 of them rough and
      plain (the stair `corr_10`, room_5 → room_8, 102 u up, is not). **8 have a path.** Five are
      Z corridors (`corr_0`, `corr_1`, `corr_2`, `corr_6`, `corr_7`): each leaves its doorway
      straight for 20 u, takes its jog as one diagonal between two 45° turns, and runs 20 u
      straight into the far doorway. Their runs are too short to wander, so that is all they do
      (`corr_0`, room_1 → room_4: 102 u door to door, against 109 u along its square route).
      Three are straight corridors that wander: `corr_8` (room_0 → room_3), `corr_9` (room_3 →
      room_7) and `corr_3` (room_6 → room_3) each make 3 turns and stray 4.5 to 10.0 u from the
      straight line (`corr_8`: 112 u, turns of up to 45°, 10.0 u off the line).
- [ ] **[MUST] Which keep their legs, and why** — Case a: `corr_5` (room_6 → room_10) and
      `corr_11` (room_9 → room_11) each hold a Transition line (a seam from hewn to rough), so they
      keep their legs and stay straight. `corr_4` (room_6 → room_9) joins two hewn rooms, and the
      hewn look has no tunnel. `corr_12` (room_11 → room_10) is straight and 96 u long: between its
      two run-outs only 56 u is left, too little to wander, so it gets no path and keeps step 23's
      winding leg (up to 19.8 u of wander). So 9 of the 12 rough corridors wind, 8 of them door to
      door. A route turned down for **clearance** is rarer: in case h, `corr_27` (room_12 →
      room_20, a 121 u Z) would pass 0.73 u from the stair `corr_24`'s box at room_12's doorway,
      under the 1.5 u half-width, so it keeps its square legs. In case e, `corr_12` (room_9 →
      room_12) would fold its strip at a turn and keeps its legs too.
- [ ] **[MUST] In 3D** — Case a: walk room_1 → `corr_0` → room_4. The jog should be one smooth
      diagonal, with no square corner, seam, step or gap at either turn, and the rough walls and
      ceiling should follow it. Both ends should meet their doorway square. Then walk room_0 →
      `corr_8` → room_3 → `corr_9` → room_7: three gentle bends each. Say whether the tunnels read
      as natural passages or as a Z with its corners clipped. Not looked at in the 3D viewer for
      this section.
- [ ] **[MUST] On the map** — Case a: the map's corridor lines follow each path, the Z
      corridors' diagonals included. `corr_8`'s line runs (10.4, 8.1) → (9.8, 28.1) →
      (9.6, 37.1) → (−1.2, 66.2) → (8.2, 87.1) → (8.0, 96.1) → (7.4, 116.1), opening to opening,
      with no square jog at its ends (step 23 drew one where the doorways were out of line). The
      EQ map files trace the tunnel walls: 1,097 lines on layer 0 (1,195 at `169e985`, where the
      tunnels were twice as long) and 93 on layer 1, as before. In the viewer, the map overlay and
      the 3D walls should agree. Not looked at in the 3D viewer for this section.
- [ ] **[SHOULD] The best and the worst** — Case g winds 14 of its 15 rough corridors door to
      door (the 15th, `corr_10`, holds a seam): 9 Z corridors with their diagonal and 5 straight
      ones that wander (up to 10.4 u off the line, `corr_14`). Case b winds only 3 of its 8 (see
      X.2).

### X.2 — Ramps, stairs and bridges

- [ ] **[MUST] A winding ramp** — Case a (Moderate): `corr_9` (room_3 → room_7) climbs 14.0 u.
      Its path is 104 u: flat for 20 u out of room_3, then the whole 14 u spread evenly over the
      next 64 u (grade 0.22) through its three turns, then flat for the last 20 u into room_7.
      `corr_3` (room_6 → room_3) drops 11.3 u over 66.5 u the same way (grade 0.17). Walk both up
      and down in 3D: the slope should feel even, with no lip at a turn and no step at either
      run-out. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] A Z corridor's rise moves off the jog** — At step 23 a Z corridor climbed on its
      short middle jog, which stayed straight. Now the rise runs over the whole path between the
      run-outs. Case b: `corr_0` (room_1 → room_0) drops 2.5 u over 75.3 u (its 115 u path:
      20 u flat, two 16.4 u turn pieces and a 42.5 u run, 20 u flat), `corr_5` (room_5 → room_4)
      3.0 u over 49.9 u. A steeper one is in the warren seed 13 build (Theme **Warren**, Rooms 20,
      **Moderate**): `corr_4` (room_1 → room_0) climbs 6.5 u along a 97 u path. Not looked at in
      the 3D viewer for this section.
- [ ] **[MUST] Stairs and bridges stay square** — Case b has three Levels: 0 (room_0 to
      room_5), −1 (room_6, room_7, room_8) and −2 (room_9, room_10, room_11). The stairs `corr_7`
      (room_3 → room_6), `corr_9` (room_8 → room_9) and `corr_10` (room_8 → room_10), each 102 u,
      and the bridges `corr_3` (room_2 → room_0, over room_8) and `corr_6` (room_0 → room_3, over
      room_6) have no path and no rough break: straight and square, built as before. In 3D, a
      winding tunnel next to a square stair should not look out of place. Not looked at in the 3D
      viewer for this section.
- [ ] **[SHOULD] Level −1's ramps are straight now** — Case b: `corr_4` (room_7 → room_6,
      15.2 u down) and `corr_8` (room_6 → room_8, 12.8 u down) are straight corridors of 76 u,
      too short to wind as a route or as a leg, so they are plain straight ramps. At step 23 the
      same seed spread its rooms further and both wound (`corr_4` over 166 u). `corr_11` (room_9 →
      room_11, 19.9 u up, 78 u) is the same on Level −2. Say whether straight ramps that short
      look wrong among winding tunnels.

### X.3 — A warren (few paths, no wander)

- [ ] **[MUST] How little a warren winds** — Case c: 12 rough corridors, and **3 get a path**
      (`corr_5`, `corr_7`, `corr_11`): Z corridors whose jog becomes a diagonal, with no wander.
      The other 9 are straight or Z corridors of 50 to 70 u, too short for a route line, and none
      winds per leg either. Over three more warren builds (seed 10 with 12 rooms, seed 13 with 20
      rooms, both Moderate, and seed 23 at Dramatic with 12) it is 3 of 10, 4 of 17 and 1 of 8.
      So 11 of the 47 rough corridors in the four builds get a path, all of them a Z's diagonal,
      and none wanders. A warren keeps the dungeon spacing (only the cave profile's run changed),
      and its corridors average 50 to 59 u door to door. Say whether the clipped jogs alone are
      enough for a warren.
- [ ] **[SHOULD] What else moved** — Case c against `169e985`: the same rooms. The mesh grows
      from 9,786 to 9,810 vertices (the three diagonals). Room_8's treasure moves 4.5 u off its
      wall (task 5's POI margin), and its decor is redrawn (106 Props in the zone before, 111
      now). In `corr_5` a torch moves 1.6 u, onto the diagonal's wall, and one brazier in room_4
      moves. Check in 3D that `corr_5`'s torch sits on the wall. Not looked at in the 3D viewer
      for this section.

### X.4 — A built fortress unchanged

- [ ] **[MUST] Built walls** — Case d against `169e985`: every one of the 209 files inside the
      `.eqg` is identical, zone name aside. No corridor is rough, so nothing has a path.
- [ ] **[SHOULD] The classic cave** — Case f: every one of the 67 files identical. The classic
      layout draws box walls, so it has no rough corridor.
- [ ] **[SHOULD] A fortress with some rough rooms** — Case e against `169e985`: the same 16
      rooms and 17 corridors, and the same POIs. One rough corridor gets a path: `corr_13`
      (room_9 → room_13, a Z between two rough rooms), its jog cut as a diagonal (mesh 19,419 →
      19,427 vertices). Its wall torch (NIHTORCH804) moves from (440.0, 177.3) to (436.1, 160.3),
      onto the diagonal: 5.7 u off the centreline, 11.1 u above the floor. This is **a Prop in a
      winding route**, which step 23 could not show (its X.6). Check in 3D that the torch sits on
      the diagonal's wall, not in the air or inside the rock. Room_5 (the hewn throne room, with a
      dais) has its decor redrawn by task 5's drop-edge fix: 6 Props out, 13 in, 116 in the zone
      against 109. The other rough corridors keep their legs: `corr_12`'s strip would fold,
      `corr_14` and `corr_16` are 43 and 42 u, and `corr_15` holds a Transition line. Not looked at
      in the 3D viewer for this section.

### X.5 — A cave's rooms closer again

- [ ] **[MUST] Same rooms, shorter tunnels** — Case a against `169e985`: the same 12 rooms (same
      Room_Type, width, depth and height) and the same 13 corridors between the same rooms. With
      the cave run at 4 widths instead of 9, the mean distance between the centres of rooms a
      corridor joins is 156 u (258 at `169e985`), the zone spans 624 × 575 u (984 × 914), and a
      plain corridor runs 105 u door to door on average (222), from 86 to 121 u. Step 23's X.5
      quoted 225 u, 920 × 843 u and 212 u for its build, measured its own way. Measured as here,
      the `169e985` build gives the figures in brackets, so the rooms now stand about 60 % as far
      apart as at step 23, and 105 u is close to the 102 u median measured for factor 4 (archive
      decision 4). In 3D, say whether the cave now feels like chambers joined by tunnels of stock
      length, or whether it has gone back to rooms too close together. Not looked at in the 3D
      viewer for this section.
- [ ] **[SHOULD] The room view of a tunnel** — Case a: open `corr_8` in the room view. Its box
      spans x −11.0 to 19.4 and y 7.9 to 116.4: 30 u across, room for the 18 u corridor and its
      10 u of wander. No Prop stands in it, and the zone has no decor lights (the cave decor layer
      has no wall lights).

### X.6 — Task 5's two fixes

- [ ] **[MUST] A boss off the outline walls** — Case g: room_4 is the rough crystal grotto with
      the boss. The boss POI stands at (239.0, 225.2), 2.98 u from the nearest outline wall line,
      more than a body's radius (2 u). Before the fix the free cell farthest from the doors was
      the tip of a sharp outline corner, and the boss's own Dressing shut the pocket it stood in.
      In 3D, walk to the boss: it should stand on open floor, not wedged in a corner. Not looked
      at in the 3D viewer for this section.
- [ ] **[MUST] Decor off a dais top's edge** — Case h: room_11 is a hewn crystal grotto with a
      dais 7.16 u high, steps on its N side, its top spanning x 629.4 to 677.5 and y 151.3 to
      184.8. The boss stands on the top at (653.5, 164.9). The top carries a VELIUMCRYSTALS202
      at (665.1, 167.5) and a CRYSTAL4 at (645.2, 166.9), 17.3 and 17.9 u in from the top's
      N edge (y 184.8) and at least 12.4 u from any other edge, with a stalactite (SLCSTALAG404) overhead.
      Before the fix two crystals stood on the top and the only way round them ran along the
      lip. In 3D, climb the steps and walk round the crystals to the boss: there should be room
      to pass without edging along the drop. Not looked at in the 3D viewer for this section.
