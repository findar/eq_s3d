# The third blind look, 29 December 2026

Run by [its page](BLIND.md) under the name `look3`, on dungeons built from `584189ec`: one fresh
dungeon for each of the six themes that had not passed. The ice keep passes, so seven of twelve do.

## How it was done

- 200 pictures for five judges: two sets of ten of each of our dungeons, five real dungeons, three
  test sets with planted faults.
- The judges ran on Opus 5.6, from a session opened outside the project.
- No seed was refused.
- **The look counts:** the judges found 12 of the 12 planted faults (8 needed).

## Scores

The bar is **3.00**: the real dungeons' mean, 3.50, less half a point. All six are over it. Five fail
on the other limit, a fault seen at once in at most five of twenty.

| Theme | Score | Judges' scores | Fault seen at once, of 20 | In the [second look](RESULTS-2026-12-27-blind.md) | Passes |
|---|---|---|---|---|---|
| Mine delve | 3.50 | 3.4, 3.6 | 7 | 3.45, 8 | no |
| Tomb | 3.50 | 3.6, 3.4 | 7 | 3.30, 6 | no |
| Lava forge | 3.35 | 3.4, 3.3 | 6 | 3.00, 11 | no |
| Warren | 3.35 | 3.4, 3.3 | 6 | 3.15, 8 | no |
| Ice keep | 3.30 | 3.8, 2.8 | 4 | 3.10, 11 | yes |
| Cave | 3.30 | 3.4, 3.2 | 6 | 2.75, 8 | no |

| Real dungeon | Score | Fault seen at once, of 10 |
|---|---|---|
| Tower of Frozen Shadow | 3.9 | 1 |
| Nagafen's Lair | 3.8 | 1 |
| Howling Stones | 3.6 | 2 |
| Najena | 3.2 | 3 |
| Kaesora | 3.0 | 8 |

These judges gave the real dungeons 3.50 where the second look's gave 3.30, so part of our rise is
theirs. The six themes had 52 pictures with a fault seen at once in the second look and have 36 now.

## What the checker proved

One fresh agent checked the 38 marks of a fault seen at once in our sets.

| | Marks |
|---|---|
| Real | 12 |
| An error of the drawing, or a still misread | 16 |
| Taste | 10 |

- **Large collapsed galleries with nothing in them** (five pictures, four rooms, three dungeons). In
  the six dungeons 15 of 17 such rooms have no feature: the kind's own were boulders, which raw rock
  no longer has, and now and then a pit.
- **The new tunnel mouths, where the gap over them is closed** (three pictures of the ice keep): a
  steep hood in the ceiling's picture, a lintel that leans, a jamb that runs to a point. A rough count
  finds steep faces of the ceiling's picture near 78 of 218 passage ends in the six dungeons.
- **Straw on the upright fronts of steps** (two pictures of the warren): a step in natural ground wears
  the floor's picture, and the warren's floor has straw on it.
- **A strip of brick between two door linings** (one picture of the tomb):
  [P-5-423](../pillars/P-5-look-and-feel/OPEN.md#p-5-423).
- **A square stair landing in a cave** (one picture): [P-5-4](../pillars/P-5-look-and-feel/OPEN.md#p-5-4).
- **Misread stills:** a wall's end or a doorway that can't be told from the same rock behind it (five),
  tomb pillars that only line up with a door from where the eye stands (three), and rock called stretched
  that is to scale (three).
- **Taste:** cut-corner mouths where the new shape has no room (three), and others once each.

## The counts

`blind_look.py count`, the kinds of fault a program finds, over the six dungeons: one laid floor that bends (ice
keep), two doorways in set stones with no frame (tomb), 8 breaks of 26 in the picture at the joints of a cut (tomb), none
of any other kind.

## What it says

The rule stays as it was written before the look, and the ice keep is done.
[Step 506](../pillars/P-5-look-and-feel/slices/S-506-third-look/requirements.md) takes the real faults; the
next look judges the five that are left.
