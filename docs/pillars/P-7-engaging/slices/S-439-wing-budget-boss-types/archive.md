# Archive — S-439 Wing budget and boss types

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Wing budget and boss types is step 439** Opened from P-7-186 and P-7-187, the two graph-layer gaps step 436's wing layers left: the graph layer, worked first.
2. **Decision: wings claim grown branches, not new rooms (room count fixed by the umbrella requirement)** (task 1). The umbrella requirement fixes a zone at exactly the requested rooms, so a wing laid out on top of the base set had to take its rooms from the base draws, and showing wings only where the rest stage had room lost temple crypts and half the garrisons. The base set now grows the zone exactly as with no wings; then each wing claims one grown side branch of 2-4 rooms whose every link out goes to one gate room (neither the entrance nor the deep room in it or its gate) and tags it (`generators/topology/wings.py`). A free branch of the wing's own size first, then the deepest (garrison: the nearest the way in), the rng breaking ties; two wings never share one; no free branch, no wing. Layers carry a `[wing]` table (tag, rooms, near, chance, finish) in place of their wing rule and stage weight.
3. **The claim runs in the layout engine after the climax moves** (task 1): `layout_engine` calls `claim_wings` after `deep_to_far_end`, so no wing claims the climax's branch; Owns widened by that call. Chance wings: cell_block 0.2, treasury 0.1, den 0.1, pools 0.1 (master's show rates for a human fortress and a cave); the seven drawn-first wings claim in every zone with a free branch.
4. **The room corpus's sump recording is 12 rooms, seed 160** (task 1): an 8-room ogre delve seldom has a second free branch for its flooded wing (seeds 158-399 drew no sump); 160 is the first seed from 158 at 12 rooms holding every type 158 did and a sump (`scripts/record_rooms.py`, widened for the recipe). Likewise `test_edits_outdoor`'s short dug-ramp case moved from 5 rooms (seeds 453-1499 have none) to 8 rooms, seed 198, the first from 1.
5. **A boss type stands only on the deep room, checked when the rules load** (task 2). The climax types are every theme's `climax`; a `[[purpose]]` entry whose kinds include any kind but `deep` may not name one, and the error names the entry by its number and description. The theme tables' own `kinds` aren't checked: none names a climax type today.
6. **`branching` re-hangs a side way onto a hub when no fork made one** (task 1, lead): a temple grown whole by its base rules sits near `BRANCHING_DEAD` as drawn, so it forked once or not at all and drew no more hubs (45 -> 45), and a fork always adds a dead end the S-438 cap forbids. `fork_branches` now moves one bridge off a three-link room onto a three-link neighbour: a hub, no new dead end (temple hubs 45 -> 50, fortress 39 -> 53).
7. **A dais keeps off a throat narrower than a grid cell** (task 1): `RoomGrid.keeps_throats` protected a throat only through the cell centres inside it, and froglok 17's 1.39 u link throat held none, so a dais took it whole. A throat with no centre now counts the cells whose squares reach into it (`tests/test_s432_walk_faults.py`, froglok 17).

## Follow-ups

- Small zones seldom have a free branch, so their wings drop: at 8 rooms (seeds 1-60) a temple's crypt shows in 0 of 60, a fortress's garrison in 50, a mine delve's drowned wing in 8; at 6 rooms 14-17 of 60. Let a wing claim a lone dead end, or a branch gated at the entrance, in a small zone (step 439 task 1). Filed as [P-7-192](../../OPEN.md#p-7-192).
- `docs/TOPOLOGY_RULES.md` "Wing layers" still describes the wings as laid-out rules; describe the `[wing]` claim (outside task 1's Owns) (step 439 task 1). Filed as [P-7-193](../../OPEN.md#p-7-193).
- The rule editor's graph preview (`generators/topology/preview.py`) and `scripts/topology_rules.py` grow without the claim, so their drawn graphs show no wing tags (step 439 task 1). Filed as [P-7-194](../../OPEN.md#p-7-194).
- `test_corridor_clearance`'s unraced fortress seed 173 still passes, but its clash is now cleared by `_reroute_stair` and never moves a pair through a corridor; re-pin it to a seed that does (step 439 task 1). Filed as [P-7-195](../../OPEN.md#p-7-195).
- Crossing links that build a junction are rare after the re-layout (goblin seed 121 lost its one; the next goblin seed with one is 1059, and none in seeds 1-150 for gnoll, ogre or unraced); measure master against the claim before calling it a pin move (step 439 task 1). Filed as [P-7-196](../../OPEN.md#p-7-196).
- Themed zones out of band at one attempt, seeds 1-20 (master 60/60): temple's dead-end ratio at seeds 6 and 13, wizard lair's size spread at seed 18. Without the crypt's loop of four, a temple reads more dead-ended; a generate retries Draws until quality passes (step 439 task 1). Filed as [P-7-197](../../OPEN.md#p-7-197).
