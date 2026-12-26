# Archive — S-503 The picked lava, dark water and slime

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `2c103269`, `d53f5568` | A pack names one liquid by what a zone draws, and says how large its picture is laid. The brief asks each theme for its own |
| 2 | `faafca14` | The default pack brings four loops, the owner's accepted files unchanged: lava (16 pictures), dark water (8), dark water falling down a shaft (16) and green slime (8), each repeating every 40 units |

Merged in `f4889ec9` and `3df2ee75`.

## Decisions

1. Picked by the owner, 2026-12-25, from moving samples laid at 40 units a repeat: lava 3, dark water 2, slime 3.
2. No look of their own (2026-12-25): the owner has seen all three move, at their size. How they sit in a dungeon is judged in [the second blind look](../S-498-blind-look/tasks.md).
3. The falling dark water is accepted too, as it was shown: on a built shaft over its pool, at a dungeon's size and speed (2026-12-25). It goes in with the other three.
4. The packs are asked for a liquid by `liquid_looks.name_for_packs`, and its size is `liquid_looks.liquid_repeat` (generator modules may not import the builder). The brief gives a liquid no size.
5. The pack's picked strength (`style.strength`) is a laid, carved or bone picture's. A liquid is held to its accepted files instead: slime measures 9.8 where that limit is 8.9.

## Follow-ups

## Notes

- A pack's `repeat` doesn't reach a wilderness lake: `generators/wilderness/water.py` lays it at a fixed 128 units. The first release is dungeons only.
- A themed liquid's brief still has the plain material's words and base colour (the tomb's ectoplasm reads "still dark cave water surface"): put it right before those liquids are painted.
- Lava's 16 frames are 8 different pictures twice over, and dark water's and slime's 8 are 4. Kept as accepted; half the files would show the same motion.
