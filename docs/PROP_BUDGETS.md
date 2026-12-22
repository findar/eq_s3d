# Prop budgets: how detailed a new Prop should be

This guide is for anyone making Props for an asset pack; the whole style, with a prompt block
for an agent, is [`PROP_STYLE.md`](PROP_STYLE.md). It says how many triangles and how
big a texture EverQuest's own props use, so a new model fits beside them and doesn't look
over-detailed. The numbers are measured, not guessed: every model in the 293 `_obj*.s3d`
archives of an RoF2 install (4,651 models) was read once by the stock catalogue, which
[step 465](pillars/P-9-engineering/slices/S-465-packs/tasks.md) deleted. Its data is still in
git: `git show caa17cca:rules/decor/catalogue.json` (each model's `measured.tris`, its
`textures` and its Tags).

The tables count only the 3,247 models the stock zones actually place and that are usable as
a Prop (not a building or a whole ruin). "Classic" is the classic era alone (741 models),
the default look.

## What the pack check holds a model to

[`rules/packs.toml`](../rules/packs.toml) `[limits]`: a model over 1,500 triangles is warned of
by `python scripts/check_pack.py`, and one over 20,000 is refused. Both are far above what
stock props use; aim for the tables below, not the limit.

## Triangles per model

| | Models | 25% | Median | 75% | 90% | Max |
|---|---|---|---|---|---|---|
| All eras | 3,247 | 55 | 120 | 272 | 610 | 3,822 |

| Era | Models | Median | 90% |
|---|---|---|---|
| Classic | 741 | 54 | 172 |
| Kunark | 444 | 80 | 266 |
| Velious | 221 | 120 | 485 |
| Luclin | 496 | 177 | 673 |
| PoP | 361 | 240 | 810 |
| Later | 984 | 178 | 861 |

Each era is mostly denser than the one before it. For the classic to PoP look, the classic and
Kunark rows are the ones to match.

## By kind

Every kind with at least five placed models. The classic columns show a dash when the classic
era has fewer than five of that kind. "Usual texture side" is the most common largest picture
side, in pixels, among that kind's models.

| Kind | Models | Median | 90% | Max | Classic median | Classic max | Usual texture side |
|---|---|---|---|---|---|---|---|
| altar | 14 | 375 | 903 | 1790 | — | — | 256 |
| banner | 89 | 148 | 281 | 392 | 124 | 268 | 256 |
| barrel | 18 | 96 | 268 | 516 | 88 | 162 | 256 |
| beam | 8 | 50 | 111 | 148 | — | — | 256 |
| bed | 88 | 180 | 554 | 876 | 80 | 586 | 256 |
| bench | 28 | 72 | 353 | 353 | 44 | 164 | 256 |
| bones | 12 | 184 | 609 | 836 | — | — | 256 |
| book | 25 | 72 | 172 | 288 | — | — | 256 |
| bookcase | 6 | 12 | 188 | 189 | — | — | 256 |
| box | 13 | 44 | 70 | 178 | — | — | 256 |
| brazier | 31 | 103 | 121 | 478 | 103 | 121 | 256 |
| building | 18 | 121 | 568 | 2091 | 100 | 262 | 256 |
| bush | 7 | 36 | 590 | 752 | — | — | 256 |
| cactus | 9 | 288 | 633 | 864 | — | — | 256 |
| cage | 14 | 136 | 588 | 968 | 78 | 126 | 256 |
| cart | 30 | 184 | 1806 | 2816 | 132 | 920 | 256 |
| chain | 12 | 90 | 538 | 1280 | — | — | 256 |
| chair | 72 | 136 | 355 | 516 | 92 | 516 | 256 |
| chest | 19 | 120 | 144 | 346 | — | — | 256 |
| container | 8 | 416 | 791 | 791 | — | — | 256 |
| corpse | 6 | 219 | 378 | 384 | 219 | 384 | 256 |
| couch | 6 | 110 | 130 | 148 | — | — | 256 |
| crate | 37 | 12 | 58 | 206 | 12 | 206 | 256 |
| crystal | 27 | 320 | 469 | 785 | 20 | 40 | 256 |
| debris | 80 | 166 | 413 | 1572 | — | — | 256 |
| desk | 7 | 120 | 217 | 280 | — | — | 256 |
| dresser | 8 | 20 | 52 | 74 | 20 | 74 | 256 |
| fire | 23 | 168 | 401 | 1012 | 80 | 408 | 256 |
| food | 8 | 71 | 182 | 296 | 71 | 296 | 256 |
| forge | 19 | 368 | 975 | 1130 | — | — | 512 |
| fountain | 7 | 167 | 859 | 1022 | — | — | 256 |
| gem | 11 | 48 | 100 | 302 | 33 | 90 | 256 |
| grass | 7 | 104 | 104 | 104 | — | — | 256 |
| ice | 7 | 40 | 77 | 92 | — | — | 256 |
| jar | 5 | 392 | 584 | 584 | — | — | 256 |
| keg | 5 | 288 | 301 | 308 | — | — | 256 |
| ladder | 16 | 131 | 452 | 952 | 78 | 138 | 256 |
| lamp | 12 | 95 | 165 | 222 | 95 | 160 | 256 |
| lantern | 11 | 100 | 124 | 172 | 100 | 124 | 256 |
| lever | 5 | 26 | 40 | 50 | — | — | 256 |
| light | 8 | 52 | 157 | 368 | — | — | 256 |
| log | 19 | 60 | 127 | 232 | 42 | 101 | 256 |
| machine | 6 | 61 | 183 | 188 | — | — | 256 |
| mound | 11 | 84 | 84 | 112 | 84 | 84 | 256 |
| mushroom | 13 | 828 | 880 | 880 | — | — | 256 |
| pillar | 49 | 112 | 1104 | 1149 | — | — | 256 |
| plank | 14 | 12 | 28 | 732 | 12 | 12 | 256 |
| plant | 63 | 176 | 980 | 1462 | 132 | 148 | 256 |
| post | 6 | 44 | 890 | 1088 | — | — | 256 |
| rack | 17 | 456 | 1823 | 2686 | — | — | 256 |
| reed | 10 | 52 | 356 | 356 | — | — | 256 |
| rock | 311 | 80 | 240 | 778 | 20 | 224 | 256 |
| root | 12 | 193 | 364 | 367 | — | — | 256 |
| rope | 5 | 300 | 659 | 888 | — | — | 256 |
| rug | 30 | 6 | 64 | 216 | 2 | 26 | 256 |
| sack | 15 | 324 | 340 | 352 | — | — | 256 |
| shelf | 15 | 256 | 994 | 2028 | — | — | 256 |
| sign | 72 | 94 | 490 | 976 | 88 | 88 | 256 |
| slime | 5 | 20 | 74 | 84 | — | — | 256 |
| spike | 10 | 69 | 376 | 2415 | 75 | 150 | 256 |
| stalactite | 30 | 80 | 210 | 480 | — | — | 256 |
| statue | 33 | 497 | 1745 | 3784 | 465 | 560 | 256 |
| stool | 15 | 176 | 274 | 302 | 52 | 72 | 256 |
| structure | 38 | 64 | 1017 | 2864 | 20 | 83 | 256 |
| table | 108 | 108 | 361 | 944 | 40 | 944 | 256 |
| tableware | 27 | 120 | 220 | 260 | 81 | 160 | 256 |
| tent | 42 | 110 | 786 | 1491 | 36 | 110 | 256 |
| throne | 25 | 128 | 1407 | 2231 | 98 | 290 | 256 |
| tiki | 5 | 40 | 52 | 52 | — | — | 256 |
| tool | 27 | 68 | 127 | 172 | 48 | 132 | 256 |
| torch | 53 | 94 | 356 | 848 | 57 | 105 | 256 |
| tree | 36 | 31 | 364 | 1266 | 31 | 40 | 256 |
| trophy | 18 | 207 | 428 | 724 | 163 | 224 | 256 |
| urn | 15 | 120 | 291 | 440 | 112 | 120 | 256 |
| vase | 26 | 688 | 1400 | 1640 | — | — | 256 |
| vine | 5 | 4 | 4 | 4 | — | — | 256 |
| weapon | 27 | 118 | 882 | 1088 | 12 | 12 | 256 |
| web | 15 | 4 | 4 | 755 | 4 | 4 | 256 |

## A rule of thumb

- **Small clutter** (crates, rocks, rugs, tools, books, food): under about 100 triangles.
- **Furniture** (chairs, tables, barrels, chests, beds, benches): about 50 to 250.
- **Showpieces** (statues, thrones, carts, altars, forges): up to about 500, 1,000 at most.
- **Textures:** 256 px square for most models (2,664 of the 3,247 have 256 px as their largest
  side), 512 px only for a big piece (432 models), almost never 1,024 (2 models). A typical
  prop uses 2 textures; 90% use 6 or fewer.

## The packs in the repo, for comparison

Measured with `packs.load` on 2026-12-21:

| Pack | Models | Median | 90% | Max |
|---|---|---|---|---|
| [`packs/fixture`](../packs/fixture) (the starter pack) | 113 | 108 | 247 | 658 |
| [`packs/wildenza_psx`](../packs/wildenza_psx) | 205 | 260 | 1,065 | 2,920 |

The starter pack sits on the stock middle. The Wildenza pack is denser than any stock era,
about five times classic's median.
