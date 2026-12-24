# Archive — S-487 An ossuary's bone walls, shelves and cornice

## What landed

| Task | Commit | What |
|---|---|---|

## Decisions

- **Whole skulls only**: cracks, broken braincases and skulls with a jaw were tried and dropped. One odd skull is easy to spot, and when the tile repeats it shows as a pattern.
- **`kind` 4 is wood, in `bones` files only** (the lead's ruling): the shelves' boards and upright. No other family's file uses it without a new ruling.
- **Layouts were chosen from trial sheets**: five options a round, drawn with these painters' shapes outside the repository, then ported. The sheets are not kept.
- **A sill's joint falls over the middle of a brick**: its slabs are two bricks long, and the tile is slid along by the course it stands on. How far a course steps comes from the wall's own bond in its recipe, not from a number in the sheet, so a wall in another bond is right too. A trim asks for it by naming how many wall tiles it spans (`walls`, in [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json)).
- **A skull is sized to the player** (about 6 u tall): 3 u on the stacked, mortar and shelved walls, 1.7 to 2.1 u on the wall of skulls. That is still bigger than a real head, so its face reads at the game's texture size, but not a giant's.

## Follow-ups

## Notes
