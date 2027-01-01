# Looks waiting on you

The one running list of looks: every look still waiting on you, and nothing else. A look is here
only for how something reads (shape, texture, light, does it look hand-made) or for a question no
test can answer (the RoF2 client, a design choice). A fact a test can prove gets a test instead.

This list is pruned all the time. A look leaves once it passes, or once later work replaces or
supersedes it: a later step that redoes the same thing, or a failure that became an open item or
a fix with its own look. The looks that left are in git history. How a look is written, and how
to run one, is in the [README](README.md#how-to-write-a-look).

Highest value first: graph layout, then rooms, then surfaces, then decor. Each test keeps its
number (427.4 is step 427's fourth test). Answer each check with yes or no.

The last sitting was on 2026-12-31: [its answers](RESULTS-2026-12-31.md).

- [Step 509: A furnished warren](#step-509-a-furnished-warren)

## Decor

### Step 509: A furnished warren

[Step 509](../../ROADMAP.md) · [P-5 Look and feel](../pillars/P-5-look-and-feel/PLAN.md) ·
[requirements](../pillars/P-5-look-and-feel/slices/S-509-furnished-warren/requirements.md) ·
[task 6](../pillars/P-5-look-and-feel/slices/S-509-furnished-warren/cards/06-look.md)

#### What changed

A warren's rooms now hold the painted pieces made for it. There are beds, tables, stools,
baskets, cages, totems, hides, sacks and a chief's seat. Before, most of these were plain
stand-in shapes or were not there at all.

#### How to test

See [How to run a test](README.md#how-to-run-a-test). Each link starts you in one room. A big
warren may take a little while to load.

#### 509.1 A room someone lives in

What it's for: to see if the room looks like someone lives there. Look for a table with stumps
to sit on, and bones and rocks on the floor.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=warren&decor=normal&seed=7&generate=1&focus=room_1)
- [ ] [MUST] Does it look like a place where something lives?
- [ ] [SHOULD] Are the pieces the right size for each other?

#### 509.2 A room full of stores

What it's for: to see if the stores look put there by someone. Look for crates and barrels
along the walls.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=warren&decor=normal&dungeon_race=goblin&seed=2&generate=1&focus=room_5)
- [ ] [MUST] Do the crates and barrels look stored, not scattered by chance?
- [ ] [SHOULD] Is the room full enough?

#### 509.3 The chief's seat

What it's for: to see if the chief's room feels like the most important one. Look for the seat up
high, two fires beside it and a mat leading to it.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=warren&decor=normal&dungeon_race=goblin&seed=5&generate=1&focus=room_11)
- [ ] [MUST] Does the seat and what is round it look like a chief's place?
- [ ] [SHOULD] Does the mat on the floor look right here?

#### Known, not this step

- The mat stops where the ground rises to the seat.
- Some stumps to sit on are as tall as the table.
- The rocks are grey in a brown cave, and the webs are very white.

<details>
<summary>Reference</summary>

Seeds 1 to 20, 12 rooms, Normal: about 6 to 7 pieces a room, all 20 warren kinds placed, no
walk fails.

</details>
