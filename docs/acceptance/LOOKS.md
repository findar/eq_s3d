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

- [Step 509: The chief's seat](#step-509-the-chiefs-seat)
- [Step 511: the decorations page](#step-511-the-decorations-page)

## Decor

### Step 509: The chief's seat

[Step 509](../../ROADMAP.md) · [P-5 Look and feel](../pillars/P-5-look-and-feel/PLAN.md) ·
[requirements](../pillars/P-5-look-and-feel/slices/S-509-furnished-warren/requirements.md) ·
[task 9](../pillars/P-5-look-and-feel/slices/S-509-furnished-warren/cards/09-look.md)

#### What changed

The chief's chair stood on a block, and the block stood on a swell of the floor. It read as two
seats, one on the other. Now the block is gone and the chair stands on the swell. A mat made of
hides leads up to it.

#### How to test

See [How to run a test](README.md#how-to-run-a-test). The link starts you in the chief's room.

#### 509.4 The chief sits on a mound

What it's for: to see if the chair looks like a chief's place. You should see a chair of bones on
a low mound, a fire on each side, two banners, and a hide mat that stops at the foot of the mound.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=warren&decor=normal&dungeon_race=goblin&seed=9&generate=1&focus=room_11)
- [ ] [MUST] Does the chair look like it stands on the mound by itself?
- [ ] [MUST] Does the mound look like part of the floor?
- [ ] [SHOULD] Does the mat lead your eye to the chair?

#### Known, not this step

- In some rooms something stands in the way, and the mat starts farther off.

## The page and the map

### Step 511: the decorations page

[Step 511](../pillars/P-1-web-app/slices/S-511-decoration-gallery/tasks.md) ·
[P-1 Web app](../pillars/P-1-web-app/PLAN.md) ·
[requirements](../pillars/P-1-web-app/slices/S-511-decoration-gallery/requirements.md) ·
[look task](../pillars/P-1-web-app/slices/S-511-decoration-gallery/cards/02-look.md)

#### What changed

There is a new page that shows every decoration a dungeon can hold, in 3D. Before, you had to
build a dungeon and hunt for a room with the piece in it. Now you can judge a whole style at once.

#### How to test

See [How to run a test](README.md#how-to-run-a-test). These links open the decorations page, so
there is nothing to generate.

#### 511.1 Finding and judging a style

**What it's for:** seeing if you can find one style's pieces and tell if they look good together.
Pictures fill in as you scroll. The style names at the top jump to each style.

- [Link to test](https://findar.github.io/eq_s3d/decorations.html)

- [ ] **[MUST]** Can you get to the Warren pieces without hunting?
- [ ] **[MUST]** Can you see each piece well enough to say "keep it" or "redo it" from its card?
- [ ] **[SHOULD]** Does typing `wall` or `chair` in the box leave just what you meant?

#### 511.2 One piece, opened

**What it's for:** seeing if an opened piece looks like it does in a dungeon, and turns well.
Drag to turn it. Use the wheel, or pinch, to come closer. The grey figure is as tall as a person.

- [Link to test](https://findar.github.io/eq_s3d/decorations.html?piece=warren_totem_horned)

- [ ] **[MUST]** Does the fire move and glow like fire?
- [ ] **[MUST]** Does it turn and come closer the way you expect?
- [ ] **[SHOULD]** Does the grey figure help you judge the size?

#### Known, not this step

- Pieces marked "plain stand-in" are simple shapes a dungeon still uses for kinds that have no
  painted piece yet.
