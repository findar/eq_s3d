# One sitting for the looks that wait

A plan to walk the [look list](LOOKS.md) in one go, written 23 December 2026 at master `4ceb36a`. It
adds no looks and changes none: every check, link and seed is in [LOOKS.md](LOOKS.md), and this
page only says which order to take them in and how to set each one up. When the look list
changes, this page is out of date; check the date above.

## Where the queue stands

- **26 steps wait** (26 sections of [LOOKS.md](LOOKS.md)). [Priority 3](../../GOALS.md#priority-3)
  opens no new look-and-feel step until fewer than 10 wait, so 17 have to clear.
- **The 30 looks a test proves are already retired** (`9ddbcb8`, merged in `3dfe67a`). That
  question needs no answer.
- **An answer either way clears a step.** A pass is ticked and pruned; a fail becomes a fix task
  or an open item and leaves the list too ([README](README.md#how-to-write-a-look), "Prune as you
  go").
- **Four "Hold off" notes are out of date.** 455.1 and 455.3, 406.3, 401.1 and 378.1 still say to
  hold off, but their fixes merged on 23 December (S-455 tasks 9 and 10, S-406 task 6, S-401
  task 5, S-378 task 5) and the Pages site deployed them (`f599642`). They are ready.
- **Two steps wait on fixes still to come:** 427.1 waits on
  [S-427 task 6](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) and 426.2 on
  [S-426 task 5](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/tasks.md). Leave those.
- **Since this page was written** (answers of 23 December): 79.2, 406.1 and PB.1 passed and left
  the list, step 79 with them, so 25 steps wait. 427.3's walkway passed in the browser. 459.3 and
  417.3 failed and wait on [S-459 task 10](../pillars/P-7-engaging/slices/S-459-hall-variety/tasks.md)
  and [S-417 task 6](../pillars/P-1-web-app/slices/S-417-rule-editor/tasks.md): skip A1 and A8.
- **Room ids may have moved.** 459.3, 62.1, 54.1, 79.2 and 417.3 were re-pointed on 22 December,
  before that night's layout fixes. If a room named in a check isn't where the look says, note
  the seed and skip that check rather than fail it; it is stale text, not a fault.

## The fewest steps that bring it under 10

1. **Part A, in any browser (12 steps).** No PC needed; a laptop is easier than a phone.
2. **Part B, step 347 (1 step).** Answers only.
3. **Part C, sessions C1 and C2 in the game (5 steps).** Two exports: seed 1 (with the seed 17
   cave for one SHOULD) and seed 11.

That clears 18 of 26 and leaves 8: the rest of part C (6 steps) and the two in part D.

## Part A: in the browser, on the Pages site

Open each step's links from [LOOKS.md](LOOKS.md). Highest value first.

| # | Step | Tests | What it's for |
|---|---|---|---|
| A1 | [459: Halls that vary](LOOKS.md#step-459-halls-that-vary) | 459.3 | A mine's long galleries (mine delve, seed 4) |
| A2 | [455: Each theme its own layout](LOOKS.md#step-455-each-theme-its-own-layout) | 455.1, 455.3 | A tomb as one way down (seeds 3, 4); a fortress you walk round (seeds 3, 5) |
| A3 | [406: Door width and ceiling](LOOKS.md#step-406-door-width-and-ceiling) | 406.3 | Gnoll uneven roofs (warren, seed 1) |
| A4 | [401: Size mix and door places](LOOKS.md#step-401-size-mix-and-door-places) | 401.1 | An ogre warren's great halls (seed 1) |
| A5 | [Panel bond](LOOKS.md#panel-bond-carved-panels-break-the-walls-joints) | PB.2, PB.3 | Panels breaking the brick joints (tomb, wizard's lair) |
| A6 | [62: District looks](LOOKS.md#step-62-district-looks) | 62.1 | Light colour across a District line |
| A7 | [54: District purposes](LOOKS.md#step-54-district-purposes) | 54.1 | A temple in three states |
| A8 | [417: Rule editor](LOOKS.md#step-417-rule-editor) | 417.3 | Change the storeroom dais on the rules page and build with it |
| A9 | [378: District fill](LOOKS.md#step-378-district-fill) | 378.1 | The busy map's colours and words |
| A10 | [126: Stair follow-ups](LOOKS.md#step-126-stair-follow-ups) | 126.1, 126.2, 126.3 | Walk a spiral and a stair tower (filed under the client, but it's the page) |
| A12 | [224: Sharp pixels](LOOKS.md#step-224-sharp-pixels) | 224.1 | Grass crisp up close, calm far off (filed under the client, but it's the page) |

For A8, set the chance back to 0.3 and Save at the end, as the look says, so the rules page keeps
the shipped value.

## Part B: answers only

| # | Step | What to do |
|---|---|---|
| B1 | [347: Design review](LOOKS.md#step-347-design-review) | Read "Proposals, ranked" in the review and answer yes, no or later to each. Proposals 3 and 4 (split the mesh builder and the room layout) are phases 5 and 6 of [REARCHITECTURE.md](../REARCHITECTURE.md#phase-5-split-meshbuilder), so "already planned" is a fair answer there. |

## Part C: in the game, on the local EQEmu server

**Once, before C1:** the server, the RoF2 test client and a GM account, as in
[GUIDE.md](../GUIDE.md) parts 1 to 3. No export has been loaded in the client yet
([P-3-1](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-1)), so C1 is also the first proof that one loads.

**Each export:** open the look's link on your local server (swap `https://findar.github.io/eq_s3d/`
for `http://localhost:5180/`, keep the rest), wait for the build, then press **Export to arena**
in the side panel. Follow the `INSTALL.txt` in the build's `export/arena/` folder
([GUIDE.md part 4](../GUIDE.md#4-load-a-generated-zone)): move the stock files aside and dump the
`zone` and `doors` rows the first time (that dump is the undo), copy the new files in, apply
`arena.sql`, then `#reload zone arena`, `#reload doors` and `#zone arena`. For the next export,
only copy, apply and reload.

Most yield first:

| # | Build (from the look's link) | Steps cleared | Where to stand and what to check |
|---|---|---|---|
| C1 | Graph dungeon, 12 rooms, moderate, seed 1 | [369](LOOKS.md#step-369-entry-turns) 369.4, [364](LOOKS.md#step-364-zone-in-marker) 364.3, [363](LOOKS.md#step-363-entry-light) 363.4 (first half), and [346](LOOKS.md#step-346-entryways)'s optional L | You land at the passage's dead end: is it lit (363.4)? Open the map window for the `Zone_in` label (364.3). Walk round the cut corner to `room_0` (369.4). |
| C1b | Cave, seed 17, `decor=normal` (363.4's second link) | 363.4 (its SHOULD) | Go to `room_4`, the crystal grotto: do the crystals show their colours? |
| C2 | Dungeon, 30 rooms, seed 11 | [102](LOOKS.md#step-102-stair-labels) 102.2, [90](LOOKS.md#step-90-stair-maps) 90.2 | Copy the `maps\arena*.txt` files too. Open the map window (EQ button, Map) and step through its three layers for the stair labels. |
| C3 | Graph dungeon, 12 rooms, seed 9 | [346](LOOKS.md#step-346-entryways) 346.4 | Zone in, walk the Z passage to `room_0`, walk back to the dead end. |
| C4 | Graph dungeon, 12 rooms, hidden walls many, seed 20 | [340](LOOKS.md#step-340-hidden-wall-ends) 340.4 | `room_5` into `corr_10`'s wall and back; `room_3`'s end; `corr_4` both ways. GM speed off. |
| C5 | Outdoor dungeon, small, seed 84 | [84](LOOKS.md#step-84-zone-row-and-doors) 84.1 | Look up and into the distance: sky, dark purple fog. Try a mount. |
| C6 | Dungeon, seed 47; then wilderness, small, seed 47 | [47](LOOKS.md#step-47-the-zone-row) 47.1, 47.2 | Fog colour and distance in each; try a mount in each. |
| C7 | Wilderness, small, seed 31337, N zone line, E vista; then the same with the other wall look | [326](LOOKS.md#step-326-zone-walls-build) 326.1 | Walk east into the invisible wall, north to the zone line. The second build is a local, uncommitted one-line change (`HIDDEN_SHADER` to `Alpha_MaxCB1.fx`, in 326's Reference); undo it after. |
| C8 | `python scripts/ladder_test_zone.py` (its own arena files, not the Export button) | [242](LOOKS.md#step-242-ladder-model) 242.1 to 242.4 | The eleven ladders, by the `#goto` table in the look. GM speed off, don't fly. |

When you finish, put arena's stock files and rows back from the dump.

## Part D: wait

| Step | Waits on |
|---|---|
| [427: Sunken aisle](LOOKS.md#step-427-sunken-aisle-and-bare-dais-rooms) (427.1, 427.3) | 427.1 on [S-427 task 6](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md). 427.3's walkway passed on the page; its throne is a local-server look, and the step clears only with 427.1. |
| [426: Dais rooms](LOOKS.md#step-426-dais-rooms-read-important) (426.2) | [S-426 task 5](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/tasks.md) brings seed 1's stage back; then it's a local-server look. |
