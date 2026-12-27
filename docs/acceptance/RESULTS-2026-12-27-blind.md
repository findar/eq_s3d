# The second blind look, 27 December 2026

Run by [its page](BLIND.md) under the name `look2`, on dungeons built from `00a9568c`: one fresh
dungeon for each of the ten themes that had not passed (the
[fortress and the wizard's lair](RESULTS-2026-12-25-control.md) had). Four more pass, so six of twelve do.

## How it was done

- 320 pictures for eight judges: two sets of ten of each of our dungeons, eight real dungeons, four
  test sets with planted faults.
- The judges ran on Opus 5.6, from a session opened in the pictures' own folder. Their records show
  that each opened its own forty pictures and nothing else.
- One seed was refused: the sunken ruin's first had a stair that didn't meet its room. The run's next
  seed took its place.
- **The look counts:** the judges found 16 of the 16 planted faults (11 needed).

## Scores

The bar is **2.80**: the real dungeons' mean, 3.30, less half a point.

| Theme | Score | Judges' scores | Fault seen at once, of 20 | Passes |
|---|---|---|---|---|
| Corrupted sanctum | 4.00 | 3.9, 4.1 | 0 | yes |
| Sunken ruin | 3.80 | 3.3, 4.3 | 2 | yes |
| War city | 3.75 | 3.6, 3.9 | 3 | yes |
| Temple | 3.55 | 3.2, 3.9 | 3 | yes |
| Mine delve | 3.45 | 4.0, 2.9 | 8 | no |
| Tomb | 3.30 | 3.3, 3.3 | 6 | no |
| Warren | 3.15 | 3.2, 3.1 | 8 | no |
| Ice keep | 3.10 | 3.0, 3.2 | 11 | no |
| Lava forge | 3.00 | 3.2, 2.8 | 11 | no |
| Cave | 2.75 | 2.3, 3.2 | 8 | no |

| Real dungeon | Score | Fault seen at once, of 10 |
|---|---|---|
| The Hole | 3.9 | 2 |
| Qeynos Aqueduct | 3.6 | 4 |
| Lower Guk | 3.4 | 1 |
| Kurn's Tower | 3.3 | 3 |
| Temple of Droga | 3.3 | 2 |
| Crypt of Dalnir | 3.0 | 2 |
| Temple of Solusek Ro | 3.0 | 7 |
| Tower of Frozen Shadow | 2.9 | 8 |

**These judges were harder than the last ones on everything.** Real dungeons got 3.3, where
[the trial](RESULTS-2026-12-25-control.md)'s got 4.1, and 29 of their 80 pictures have a fault seen at once, against 60 of
our 200. The trial had 18 of 100 and 48 of 100. The bar moves with the real scores; the limit of five
pictures in twenty does not: four of the eight real dungeons are over it themselves. The rule stays as it was written before the look.

## What the checker proved

One fresh agent checked the 73 marks of a fault seen at once in our sets.

| | Marks |
|---|---|
| Real | 13 |
| An error of the drawing, or a still misread | 21 |
| Taste | 38 |
| Not settled | 1 |

- **Raw rock rooms with ruler-flat walls** (nine pictures, four dungeons):
  [P-5-409](../pillars/P-5-look-and-feel/OPEN.md#p-5-409). Six of the nine show one room of the lava forge, a plain rectangle
  in raw rock, 156 by 156 u and 59 u high.
- **The low wall beside a stair** (two pictures of the temple; the sanctum has it too): its stones
  slant with the stair, its coping is squeezed about 7 to 1, and its foot drops in steps. New:
  [P-5-425](../pillars/P-5-look-and-feel/OPEN.md#p-5-425).
- **The rock picture starts again at a sharp corner of a passage** (one picture; 680 of 756 such
  corners in seven dungeons): [P-5-419](../pillars/P-5-look-and-feel/OPEN.md#p-5-419).
- **Every mark of stretched rock** (ten) is the drawing program, which takes the nearest pixel: a wall
  seen at a slant shows streaks. The marked walls are to scale within 4 in 100. Real dungeons get the
  same mark.
- **The matter of taste most often marked** is the cut-corner tunnel mouth in bare rock: eight pictures in
  four dungeons. Then square steps in natural rooms, boulders set down on a flat floor, and pools cut
  sharp into it.

## The counts

`blind_look.py count`, the kinds of fault a program finds, over the ten dungeons:

| Fault | Found |
|---|---|
| Laid floors that bend; laid roofs that bend or don't start on a wall | 0 |
| Doorway floors in a wall's picture | 0 of 358 |
| Doorways in brick with no frame | 0 |
| Doorways in set stones with no frame | 9 (temple 7, tomb 2) |
| Breaks in the picture at the joints of a cut | 6 of 24 |
| Carved panels that miss the carving | 0 of 76 |
| Rooms with a natural wall under another rock | 0 |
| Square boulders | 0 of 92 |

## What it says

Five of the six themes that fail are the ones of bare rock. Measured afterwards against ten real
dungeons with rock, flat upright walls are not what sets ours apart: theirs are as flat. What does is
tunnel mouths cut as holes in a wall, pits and steps with paper-sharp edges, rock rooms shaped like a
mason's, and boulders alone on open floor. [Step 505](../pillars/P-5-look-and-feel/slices/S-505-rock-rooms/requirements.md)
takes them. The tomb misses by one picture.
