# 1 — Large rock rooms hold rock, not blocks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-507-Req-1](../requirements.md#s-507-req-1) and [S-507-Req-2](../requirements.md#s-507-req-2). Two things made one mine's vault five of its ten marked pictures: a flat-topped block that reads as a sawn-off stump, and 21,238 square units of floor with one pillar on it. Raw rock lost its boulders and its platforms; its plinths stayed. And only collapsed galleries are filled ([step 506 task 1](../../S-506-third-look/cards/01-galleries.md)); vaults, storerooms and forges of raw rock are not.

## Done when
- [x] In a room of raw rock, earth or ice no plinth is placed but a throne's. Its point (treasure, altar, guard) stays, on the floor; a Prop that stood on it stands on the floor. Built halls keep theirs.
- [x] A count over the twelve themes and ten seeds, before and after, by kind of room: raw rock rooms over 6,000 square units whose widest circle with nothing standing in it is over 60 u, **the way through counted as bare**. (The rule on bare floor leaves the way through out: say whether that is why these rooms pass it.) After: none, but where a room can't hold more, each named with its cause.
- [x] They are filled with what is picked already: pillars of the room's own rock, of more than one thickness and never in a grid, and heaps against the walls where the room's kind allows; more in a larger room. Water and lava stay as they are.
- [x] No door, way in, headroom or walk is lost, and no room stands taller than it needs.
- [x] Stills of the mine's vault and the lava forge's storeroom of the run `look4` (`output/blind/look4/key.json` in the main checkout: `z02_02`, `z02_06`, `z04_04`, `z11_02`) and four more rooms by a fixed rule, before and after, looked at one by one, on one sheet: they read as a cave held up by its own rock, not as a hall of columns.
- [x] The corpus, the room recordings and the pins, each case that moves explained; `python scripts/tier.py quick`, and **the slow tests of every file that reads a room's features or height**, named in the report.

## Pitfalls
- The heights: [step 506 task 1](../../S-506-third-look/cards/01-galleries.md) stood rooms too tall at first, and a slow test nobody had run found it (`tests/test_pillar_height.py`).

## Result

0da5adfde · 981 passed, 1 failed over the files it touches (`test_decor_bands` dungeon-21: the survey counts one more chamber, 0.75 Props a room, floor 0.89) · open: `lavafall_path` and `lava_islands` still read `semantic_type`, so `test_advisory_clearing` can fail on a lava forge · 6 rooms of 452 still over 60 u, named in the commit · gate and full: lead batch
