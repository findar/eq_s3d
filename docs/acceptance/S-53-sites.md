# Step 53: Wilderness sites

[Step 53](../pillars/P-7-engaging/slices/S-53-sites/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on the user's look
([task 5](../pillars/P-7-engaging/slices/S-53-sites/cards/05-look.md)).

## What changed

A farm in the wilderness often had no barn: the house was put down first, in a random spot, and took the only ground
the big barn fit on ([P-7-32](../pillars/P-7-engaging/OPEN.md#p-7-32)). Now the barn goes down first, and the house and
barn stand close to the fenced pen, the way farms do in the Karanas. The altar stone, a flat stone on two
uprights, was built but never used ([P-7-33](../pillars/P-7-engaging/OPEN.md#p-7-33)). Now some shrines have one in the
middle in place of the tall monument, like the lone dolmens of the Feerrott. And Dense never has fewer of any kind of
place than Normal ([P-7-31](../pillars/P-7-engaging/OPEN.md#p-7-31)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). The Sites are the buildings and stones out in the open. Click
**Map** to find them: the filled points on the map are where Sites stand.

## 53.1 A farm with its barn

A small wilderness with one farm in the north-east: a house, a big barn and a fenced pen.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=6&generate=1)

- [ ] **[MUST]** Does the farm have a house, a big barn and a fenced pen?
- [ ] **[MUST]** Do the house and the barn stand near the pen, so the farm looks like one place, not two?
- [ ] **[MUST]** Can you walk into the house?
- [ ] **[MUST]** Can you walk all the way round the barn and into the pen's open side?
- [ ] **[SHOULD]** Is there a clear way into the farm from the open ground, not blocked by the barn?

## 53.2 An altar stone

The same zone has a shrine in the north-west: a ring of standing stones with an altar stone in the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=6&generate=1)

- [ ] **[MUST]** Is there a flat stone on two upright stones in the middle of the ring?
- [ ] **[MUST]** Does the altar stone sit on the ground, not floating or sunk out of sight?
- [ ] **[MUST]** Can you walk up to the altar stone between the standing stones?
- [ ] **[SHOULD]** Does it look like an old shrine you would find in the wilds?

## 53.3 More places at Dense

The same small zone at Dense. It should have more places than at Normal: here a second farm near the middle, and the
hut in the far north-east becomes a camp.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&sites=dense&seed=6&generate=1)

- [ ] **[MUST]** Are there more places than in 53.1?
- [ ] **[MUST]** Does the second farm near the middle have its barn, standing by its pen?
- [ ] **[SHOULD]** Do the places still sit in small groups with open land between them, not spread evenly everywhere?
- [ ] **[SHOULD]** Can you walk between all the places without getting stuck?

## Known, not this step

- Farms are rarer here than in stock plains zones, and ruins more common
  ([P-7-29](../pillars/P-7-engaging/OPEN.md#p-7-29)).
- An outdoor dungeon's hill points mostly fit only small places, so farms are rare there
  ([P-7-30](../pillars/P-7-engaging/OPEN.md#p-7-30)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| Seed 6, small, Normal | 2550 x 3900 u; 6 Sites: a farmstead at (1066, 908) (hut, barn, a pen of four fences), a shrine at (-643, 916) (an altar stone ringed by five standing stones), a ruin, a camp and two huts |
| Seed 6, small, Dense | 8 Sites: Normal's first five; a second farmstead at (377, 38) (hut, barn, three fences); at (1173, 1470) a camp where Normal has a hut; a hut at (-153, 1383); POIs by purpose at Dense: interior 5, gathering 4, Light_Spot 2, altar 1, treasure 1 (Normal: 4, 2, 1, 1, 1) |
| Placement | [`generators/sites/placement.py`](../../generators/sites/placement.py): lines of one rank go biggest Structure first; a cluster line draws `CLUSTER_TRIES` (120) spots and takes the fitting one nearest a Structure already standing |
| Recipe | [`rules/sites/sites.toml`](../../rules/sites/sites.toml): the shrine's monument line has `instead = { altar_stone = 0.15 }` (9 of 55 stock lone stone Sites are dolmens) |
| Barns, seeds 1-100 at Normal, human | 15 of 28 farmsteads before, 28 of 28 after |
| The survey's read-back, seeds 1000-1079 at Normal | farmsteads split in two by [`scripts/site_survey.py`](../../scripts/site_survey.py)'s 100 u linkage: 74 before, 0 after |
| Checked | through the plan path the page uses (`plan_to_spec`, `sites_for`); both zones built and passed the walk gate on the first build; not looked at in 3D |

</details>
