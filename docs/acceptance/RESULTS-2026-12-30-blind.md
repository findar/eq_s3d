# The fourth blind look, 30 December 2026

Run by [its page](BLIND.md) under the name `look4`, on dungeons built from `6f48fe38`: one fresh
dungeon for each of the five themes that had not passed. The tomb, the warren and the lava forge
pass, so ten of twelve do.

## How it was done

- 160 pictures for four judges: two sets of ten of each of our dungeons, four real dungeons, two
  test sets with planted faults.
- The judges ran on Opus 5.6, from a session opened outside the project.
- No seed was refused.
- **The look counts:** the judges found 8 of the 8 planted faults (6 needed).

## Scores

The bar is **3.05**: the real dungeons' mean, 3.55, less half a point.

| Theme | Score | Judges' scores | Fault seen at once, of 20 | In the [third look](RESULTS-2026-12-29-blind.md) | Passes |
|---|---|---|---|---|---|
| Tomb | 3.85 | 3.9, 3.8 | 2 | 3.50, 7 | yes |
| Warren | 3.40 | 3.1, 3.7 | 1 | 3.35, 6 | yes |
| Mine delve | 3.15 | 3.0, 3.3 | 10 | 3.50, 7 | no |
| Lava forge | 3.10 | 3.2, 3.0 | 4 | 3.35, 6 | yes |
| Cave | 3.05 | 3.3, 2.8 | 6 | 3.30, 6 | no |

| Real dungeon | Score | Fault seen at once, of 10 |
|---|---|---|
| Solusek's Eye | 3.9 | 4 |
| Temple of Solusek Ro | 3.8 | 4 |
| Crypt of Dalnir | 3.6 | 3 |
| Veeshan's Peak | 2.9 | 6 |

## What the checker proved

One fresh agent checked the 29 marks of a fault seen at once in our sets.

| | Marks |
|---|---|
| Real | 14 |
| An error of the drawing, or a still misread | 9 |
| Taste | 6 |

- **Flat-topped stumps on a rock floor** (three marks, one block): the treasure block of a mine's vault, a
  plinth 12 u square and 4.2 u high. Raw rock lost its boulders in step 505 and kept its plinths, and to a
  stranger they are the same. The five dungeons have 16 in raw rock.
- **Large rock rooms left bare** (six pictures, two rooms): the mine's vault, 21,238 square units with one
  pillar and two of those blocks, and a lava forge's storeroom of 14,500. Step 506 filled only the
  collapsed galleries. 9 of 35 rooms measured hold a circle of 80 u or more with nothing in it.
- **A ledge high over a small doorway** (one picture of the warren): the level ledge that step 506 gave the mouths,
  where the room's roof is far above the passage. About 12 in the five dungeons have over 10 u of wall
  between the ledge and the passage.
- **A mouth beside its passage's line** (one picture of the cave): the passage is set 3 to 6 u to the side,
  and the jamb stands out as a thin slab. 11 of 176 passage ends measured.
- **Square tunnels in rock** (three pictures), filed as [P-7-202](../pillars/P-7-engaging/OPEN.md#p-7-202) and
  [P-5-275](../pillars/P-5-look-and-feel/OPEN.md#p-5-275).

**Why the mine fell from 7 marked pictures to 10.** Six of its twenty pictures stand in that one vault, and five of
them were marked. It is one fresh dungeon against another, and the third look's vault was two thirds as large
with more in it.

## The counts

`blind_look.py count` over the five dungeons: two doorways in set stones with no frame and 3 breaks of 70 in the
picture at the joints of a cut, all in the tomb; none of any other kind.

## What it says

[Step 507](../pillars/P-5-look-and-feel/slices/S-507-fourth-look/requirements.md) takes the first four; the next look
judges the mine and the cave.
