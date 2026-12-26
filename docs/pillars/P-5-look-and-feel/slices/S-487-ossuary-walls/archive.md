# Archive — S-487 An ossuary's bone walls, shelves and cornice

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `036f378b` | The three bone walls redrawn: a skull after real ossuary skulls, bone ends packed until they touch |
| 2 | `cca70cb1` | Shelves of three thin boards on one upright a tile, no bone cut by it, and their brief structure |
| 3 | `9b14e178`, `94b320c4` | A stone cornice of a rope and carved skulls; its and the shelves' numbers in the texture sheet |
| 6 | `d72c5b7d`, `76bf57e9` | A sill of long slabs, two bricks each, its joints over the middle of a brick |
| 7 | `2738478a`, `726375ad` | Skulls sized to the player, and where a bone wall can be cut without cutting one |
| 8 | `bee1e24c`, `39eb2ab6` | The stone band runs whole and level round the room; in a low room the shelf gives way first |
| 4 |  | The looks of all of it passed |

Merged in `e0a0233f`, `7a4f1167`, `4d26426d`, `669bc00f` and `c314648d`.

## Decisions

- **Whole skulls only**: cracks, broken braincases and skulls with a jaw were tried and dropped. One odd skull is easy to spot, and when the tile repeats it shows as a pattern.
- **`kind` 4 is wood, in `bones` files only** (the lead's ruling): the shelves' boards and upright. No other family's file uses it without a new ruling.
- **Layouts were chosen from trial sheets**: five options a round, drawn with these painters' shapes outside the repository, then ported. The sheets are not kept.
- **A sill's joint falls over the middle of a brick**: its slabs are two bricks long, and the tile is slid along by the course it stands on. How far a course steps comes from the wall's own bond in its recipe, not from a number in the sheet, so a wall in another bond is right too. A trim asks for it by naming how many wall tiles it spans (`walls`, in [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json)).
- **A skull is sized to the player** (about 6 u tall): 3 u on the stacked, mortar and shelved walls, 1.7 to 2.1 u on the wall of skulls. That is still bigger than a real head, so its face reads at the game's texture size, but not a giant's.
- **The band is one level line round the room** (the owner's pick of three drawn ways): laid along the ceiling's edge, the band leaned where the ceiling curves, and the bones under it ended on a slope that cut skulls. The bones and the band now stop level where the curve starts, and the tomb's own brick fills up to the ceiling.
- **A ceiling that is nearly level leaves no thin wedge of brick**: a dip of up to 0.84 u, the depth of the band's plain top and rope, laps over the band, which stays at the ceiling's own height; one between that and half a brick course (2.0 u) takes the band half a course lower, so half a course of brick or more shows. Of 81 ossuaries in 40 tombs, 46 are level, 1 laps, 2 are lowered and 32 are curved.
- **The band stands where it cuts no skull**: the bones are eased in height, once for the whole room, to end on a clear line (`matched.clear_stretch`). Where brick stands over the band, it may first come down by up to half a course to reach such a line, which cleared all 13 of the 81 ossuaries under brick that would else be eased by over 5%. Under a level ceiling the most is 19% (2 of 81), and it does not show.
- **A doorway's lintel breaks the band**: a level band can cross a doorway, and the frame ended at the band's top, which left brick over an opening with no lintel (20 of 181 ossuary doorways in 40 tombs fell under half a stone, 9 to none). The lintel now keeps its own height, on a bed joint of the brick over the band, and the band stops against its sides; where the ceiling is lower than a whole lintel, the lintel goes up to the ceiling. The 52 still under half a stone all have the ceiling right on them.
- **Under a low ceiling the shelf gives way to the bones, never the band**: where the ceiling dips low, the level band left as little as 2.6 u of bones over the shelf. A band raised to make room vanishes into the dip, so the band stays and the shelf comes down, by the fewest whole brick courses that show a whole row of skulls, or else 6 u, or else 5 u of bones, with a course of brick or more left under it. A room that has 5 u gives up one course at most, and only for a whole row. Where no shelf leaves 5 u, there is no shelf and no brick: the bones stand on the floor. Of 81 ossuaries in 40 tombs, 10 have a lower shelf, 7 have none and 64 are as they were.

## Follow-ups

- **A small see-through gap over a doorway** in tomb seed 6 `room_1`: [P-5-410](../../OPEN.md#p-5-410).
- **The band's skulls don't turn a corner cleanly**; a trim piece over the corner: [P-5-411](../../OPEN.md#p-5-411).

## Notes

- A doorway's stone can still cut a skull of the bone wall beside it: the frame stands where the door is, and the bones run on behind it.
- A wall narrower than one carved skull shows it folded round the corner: seed 33's `room_11` has four such corners.
- An ossuary 15 or 16 u high under a level ceiling keeps its shelf with 5.1 to 6 u of bones, which on the stacked wall is too low for a band of skulls. Look 487.1 uses seed 10 for that wall.
- `scripts/record_rooms.py` builds a room without `assign_texel_densities`, so every texture is 100 u a tile and a brick course 16.7 u high. It hid this fault's real size (no bones at all in two recordings, where a real build had 3 to 4 u) and it records bands and shelves at heights no zone has. The recorder should set the densities; that re-records every room.
