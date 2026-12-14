# Step 60: Site weights

[Step 60](../pillars/P-7-engaging/slices/S-60-site-weights/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on the user's look
([task 5](../pillars/P-7-engaging/slices/S-60-site-weights/cards/05-look.md)).

## What changed

The places out in the open now come in the same mix as in the Karanas and Qeynos Hills: mostly farms and lone huts,
some camps and shrines, and ruins and watchtowers only now and then
([P-7-29](../pillars/P-7-engaging/OPEN.md#p-7-29)). Before, farms were rare and ruins common. An outdoor dungeon's land
round its hill now has room for a farm about as often as a plain wilderness of the same size
([P-7-30](../pillars/P-7-engaging/OPEN.md#p-7-30)). Before, its spots mostly sat on the hill's slopes, where only a
ruin or a tower fits.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). The places (Sites) are the buildings and stones out in the
open. Click **Map** to find them: the filled points on the map are where they stand.

## 60.1 A wilderness of farms and huts

A small wilderness with two farms, two huts and a gnoll shrine. One farm is south-west of the middle and the other south
of it, a little east; one hut stands far to the south and the other north-east of the middle. The shrine stands alone in
the far north-west.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=6&generate=1)

- [ ] **[MUST]** Are there two farms, each with a house, a big barn and a fenced pen?
- [ ] **[MUST]** Are farms and huts most of the places, with no ruin or watchtower?
- [ ] **[MUST]** Can you walk into each farmhouse and both huts?
- [ ] **[SHOULD]** Does the mix feel like the Karanas: farms and huts in open fields, a camp here and there?
- [ ] **[SHOULD]** Can you walk between all the places without getting stuck?

## 60.2 A farm by an outdoor dungeon

A small outdoor dungeon with a farm far to the north-east, on flat land well away from the hill, and a hut far to the
west. The hill is south of the middle, and the dungeon's way in faces north.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&size=small&seed=11&generate=1)

- [ ] **[MUST]** Is there a farm with a house, a big barn and a fenced pen on flat ground?
- [ ] **[MUST]** Does the farm keep clear of the dungeon's way in, so you can walk from the start to the cave mouth?
- [ ] **[MUST]** Can you walk into the farmhouse and the hut?
- [ ] **[SHOULD]** Does the farm look like it belongs there, not squeezed onto the hill's slope?

## Known, not this step

- `scripts/topology_rules.py draw-sites` draws the shrine's monument, never its altar stone (a
  [step 53](S-53-sites.md) follow-up).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| Stock mix | [`scripts/site_survey.py`](../../scripts/site_survey.py) `--kinds`, the five plains zones' 77 Sites sorted into our kinds: hut 28, farmstead 26, camp 11, shrine 11, ruin 1, watchtower 0 |
| Weights | [`rules/sites/biomes.toml`](../../rules/sites/biomes.toml) plains: Inhabitants human 8.5, gnoll 0.5, centaur 1, orc 0.25; kinds camp 65, hut 485, farmstead 475, watchtower 2, shrine 120, ruin 1 |
| Wilderness seeds 1-40, Normal | hut 34, farmstead 19, shrine 8, camp 7, ruin 5, watchtower 3 (76 Sites; before: farmstead 2, ruin 10, watchtower 8 of 84) |
| 60.1, seed 6, small (2550 x 3900 u), Normal, at step 60 | farmstead (-604, -389), hut (-807, -368), centaur camp (-859, 1940), shrine (-1041, 1860), farmstead (-765, 289). Before: farmstead, ruin, gnoll shrine, hut, centaur camp, hut |
| 60.1 now (2026-12-14), same link | farmstead (414, -526), gnoll shrine (-748, 1924), gnoll hut (98, -1208), hut with a fence (431, 802), farmstead (-632, -458); the start at (105, 230); every farmhouse and hut enterable |
| 60.2, seed 6 (1800 x 2400 u, way in east), Normal, at step 60 | farmstead (436, -531), hut (-591, 1114). Before: two centaur shrines and a centaur camp. Dense adds a hut, a centaur camp and a shrine in the north |
| 60.2 now (2026-12-14), seed 11, small (2400 x 1800 u, hill at (0, -450), way in north at (0, 160)), Normal | farmstead (1075, 691: house, barn, three fence runs; its ground varies 6.9 u across its 90 u radius) and hut (-823, -145: ground varies 3.3 u), both enterable, each over 800 u from the line from the start to the cave mouth. Seed 6 now builds a farmstead and a gnoll shrine at its old size and a lone farmstead at small; of small seeds 1-22, only seed 11 builds a farmstead and a hut |
| Outdoor dungeons, seeds 1-39 | a usable point fits a farmstead on 38 (before 28); a wilderness of the same size 39 (before 34); farmsteads built at Normal 12 of 39 Sites (before 8 of 40) |
| Code | [`generators/sites/placement.py`](../../generators/sites/placement.py) `_place_on_points`: the kind first, then a Group it fits; [`generators/sites/points.py`](../../generators/sites/points.py): off the hill, the first Group starts stand where each recipe's ground fits, one each, the biggest first |
| Checked | both zones through `main.py generate` (the plan path): walk gate passed on the first build; not looked at in 3D |

</details>
