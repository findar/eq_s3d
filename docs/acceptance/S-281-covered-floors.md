# Step 281: Covered floors

[Step 281](../pillars/P-5-look-and-feel/slices/S-281-covered-floors/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It builds the covered floors that
[step 278's design](../pillars/P-5-look-and-feel/slices/S-278-material-kinds/design.md) chose, for
[S-281-Req-1](../pillars/P-5-look-and-feel/slices/S-281-covered-floors/requirements.md#s-281-req-1)
(open items [P-5-136](../pillars/P-5-look-and-feel/OPEN.md#p-5-136),
[P-5-137](../pillars/P-5-look-and-feel/OPEN.md#p-5-137),
[P-5-138](../pillars/P-5-look-and-feel/OPEN.md#p-5-138) and
[P-5-139](../pillars/P-5-look-and-feel/OPEN.md#p-5-139)).
Waiting on your look ([task 5](../pillars/P-5-look-and-feel/slices/S-281-covered-floors/cards/05-look.md)).

## What changed

A tile floor never fades into dirt. Before this step, where a cave dug into a tiled room, the tile
just stopped at the doorway, as if nothing had happened.

Now, where something put dirt or rock on a laid floor, the floor shows it. Where goblins dug a tunnel
into a fortress room, the tiles right inside that door have dirt drifted over them. Where a temple is
in ruins and a rough tunnel opens into it, the tiles at that door have broken rock over them. An
abandoned temple next to a mine may have dirt crept over all of its floors. The dirty tiles are whole
tiles, and the line where they stop is a clean line, never a blur.

Also, the mountain rim round a wilderness now uses the rock picture, not a brick one.

Later steps added to this: a collapsed gallery's boulders lie on patches of broken rock, a band is
two rows (heavier at the door) on small tiles and one row on big ones, and a recipe-texture build
draws covered floors too ([step 284](../pillars/P-5-look-and-feel/slices/S-284-cover-causes/tasks.md),
[step 285](../pillars/P-5-look-and-feel/slices/S-285-covered-modes/tasks.md),
[step 288](../pillars/P-5-look-and-feel/slices/S-288-band-depth/tasks.md)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. Use the Map to
find the rooms named in each test.

## 281.1 Goblins dug into a fortress

A fortress with a goblin warren dug into it. Each goblin tunnel that breaks into a fortress room has a
band of dirty tiles just inside its door (here, the tunnel into `room_2`, from the west).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Walk through a goblin tunnel into a fortress room. Just inside the door, are the
      tiles dirty, with dirt drifted over them?
- [ ] **[MUST]** Is the dirty band only a tile or two deep, and only about as wide as the door and a
      little more?
- [ ] **[MUST]** Where the dirty tiles stop, is it a clean line along the tiles, not a blur?
- [ ] **[MUST]** Go to a fortress room the goblins didn't dig into. Are its tiles clean everywhere?
- [ ] **[SHOULD]** Do the dirty tiles still look like the same tiles (their lines run on under the
      dirt)?
- [ ] **[SHOULD]** Does the floor walk the same as before: no bumps, holes or gaps at the band?

## 281.2 A ruined temple

A mine beside a ruined temple. Where a rough tunnel opens into a temple room (here `room_3`), the
tiles at that door have broken rock over them.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2005&generate=1)

- [ ] **[MUST]** At the door where the rough tunnel meets the temple, is there a band of tiles with
      rock and rubble over them?
- [ ] **[MUST]** Is the band only at that door, a tile or two deep?
- [ ] **[SHOULD]** Does the rubble look like rock on broken tiles, not like dirt?

## 281.3 An abandoned temple

A mine beside an abandoned temple. This time the dirt crept in everywhere: every tiled temple floor
has some dirt over it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Walk the temple rooms. Does each tiled floor have patches of dirt over it, the whole
      floor, not just at the doors?
- [ ] **[MUST]** Is it less dirt than at a goblin door (281.1): more tile than dirt?
- [ ] **[SHOULD]** Do the raised tops (a dais) stay clean?

## 281.4 The mountain rim

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=31337&generate=1)

- [ ] **[MUST]** Walk to the edge of the zone. Is the mountain rim rock, not brick?

## 281.5 A collapsed gallery

Added by [step 284](../pillars/P-5-look-and-feel/slices/S-284-cover-causes/tasks.md). A tomb with a
goblin warren dug into it. Where a tomb gallery's roof fell in (here `room_9`), each fallen boulder
has a patch of broken rock round it on the tiles.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=tomb:human,warren:goblin&seed=2004&generate=1)

- [ ] **[MUST]** In the collapsed gallery, does each boulder sit on a patch of tiles with rock and
      rubble over them?
- [ ] **[MUST]** Does each patch stop on a clean line along the tiles, not a blur?
- [ ] **[MUST]** Away from the boulders, are the gallery's tiles clean?
- [ ] **[SHOULD]** Can you walk round the boulders and over the patches with no bumps or gaps?

## Known, not this step

- The game itself hasn't been checked.

<details>
<summary>Reference</summary>

Build: `generators/covered.py` works out each room's covers from the spec; `generators/geometry.py`
`MeshBuilder._cover_floor` cuts the room's floor faces on the band's lines (the floor's tile grid,
its texel density: 28.1 u in a dungeon) and gives the pieces inside the covered material
`<floor>_covered_<ground>`; `generators/textures/library.py` `covered_rgb` draws it (the floor's
picture with `floor_ground_dirt` or `wall_rock` over it through a seeded noise mask: half the pixels
in a band, a quarter on an abandoned set's whole floor).

Measured on `plan_to_spec` for each link (the server's build can differ if its first Draw is
refused):

| Test | Seed | Covers |
|---|---|---|
| 281.1 | 2002 | breach band in `room_2` at `corr_0` (W door), 21 faces |
| 281.2 | 2005 | ruin band in `room_3` at `corr_9`, 44 faces |
| 281.3 | 2031 | whole floor in `room_5`, `room_7`, `room_8`, `room_9`, `room_10`, `room_11` |
| 281.5 | 2004 | collapse patches in `room_9`, one round each of its 3 boulders |

Breach sweep (fortress giants and warren goblins, intrusion, graph, moderate, 12 and 16 rooms, seeds
2001-2010): 34 breaches from a dug race into a built room, 34 bands, none elsewhere, the walk gate the
same with and without them.

</details>
