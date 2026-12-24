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
- **Two steps wait on fixes still to come:** 427.1 waits on
  [S-427 task 6](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) and 426.2 on
  [S-426 task 5](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/tasks.md). Leave those.
- **Since this page was written** (the morning's answers of 23 December): 79.2, 406.1 and PB.1
  passed and left the list, step 79 with them, so 25 steps waited. 427.3's walkway passed in the
  browser.
- **Part A is answered** (the afternoon of 23 December, [results](RESULTS-2026-12-23-pm.md)), all
  but 224.1. Seven steps passed and left the list: 455, 406, 401, 62, 417, 378 and 126 (401.1's
  second hall is only a little bigger than the rooms after it; that is parked as
  [P-5-406](../pillars/P-5-look-and-feel/OPEN.md#p-5-406)). Three failed and left it as fixes:
  459.3 ([S-459 task 11](../pillars/P-7-engaging/slices/S-459-hall-variety/tasks.md)), the
  panel bond's PB.3 ([P-5-405](../pillars/P-5-look-and-feel/OPEN.md#p-5-405); PB.2 passed) and
  54.1 ([P-7-201](../pillars/P-7-engaging/OPEN.md#p-7-201)). Each fix brings its look back. So
  **15 steps wait** now, and 6 more have to clear.
- **Part B is answered** (24 December): step 347's choices are recorded
  ([step 347 decision 4](../pillars/P-9-engineering/slices/S-347-design-review/archive.md#decisions))
  and its section left the list. Two looks joined since the count above: 459.3 came back with
  its fix and the fortress floor is new. So [LOOKS.md](LOOKS.md) holds **16 sections** now, and
  7 have to clear.
- **The looks of 24 December are answered** ([results](RESULTS-2026-12-24.md)): they were walked in a cloud
  copy and count as the owner's looks. The fortress floor (FF.1) passed and left the list. 459.3
  failed again, on its walls alone, and left it as
  [P-7-202](../pillars/P-7-engaging/OPEN.md#p-7-202); it comes back with that fix. One look joined:
  the [tomb ceiling](LOOKS.md#tomb-ceiling-long-roof-slabs) (TC.1), on the page. So
  [LOOKS.md](LOOKS.md) holds **15 sections** now, and 6 have to clear.

## The fewest steps that bring it under 10

1. **Part B, step 347.** Done: answered on 24 December.
2. **Part C, sessions C1 and C2 in the game (5 steps).** Two exports: seed 1 (with the seed 17
   cave for one SHOULD) and seed 11.
3. **Part C, sessions C3 and C4 (2 steps).** Seeds 9 and 20.

That clears 7 of 15 and leaves 8: step 224 in part A, the tomb ceiling (TC.1, on the page), the
rest of part C (4 steps) and the two in part D.

## Part A: in the browser, on the Pages site

Open the step's link from [LOOKS.md](LOOKS.md). One look is left here; the others were answered
on 23 December.

| # | Step | Tests | What it's for |
|---|---|---|---|
| A12 | [224: Sharp pixels](LOOKS.md#step-224-sharp-pixels) | 224.1 | Grass crisp up close, calm far off (filed under the client, but it's the page); it needs a moving eye |

## Part B: answers only

Nothing is left here. Step 347's design review was answered on 24 December
([step 347 decision 4](../pillars/P-9-engineering/slices/S-347-design-review/archive.md#decisions)).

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
