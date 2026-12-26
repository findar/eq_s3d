# Looking for faults in twelve fresh dungeons, 26 December 2026

[The blind look](RESULTS-2026-12-25-blind.md) gives a dungeon a score. This look asked something else:
what is still wrong in dungeons nobody has looked at, and is somebody working on each of those things?
It gives no score and passes no theme.

## How it was done

1. **Build.** Twelve new dungeons, one a theme, sixteen rooms each, from master at `6ac2677d`.
2. **Draw.** Twelve pictures of each from places a player can stand, by the blind look's program: 144.
3. **Mark.** Six judges who don't know the project marked everything that looks wrong, and how it is
   noticed: at once, only when looking for it, or only by a builder.
4. **Trace.** Each mark was followed to its cause in the code, and each cause checked against the open steps.

## What came out

355 marks: 74 seen at once, 227 when looking, 54 only by a builder. No judge saw a hole or a gap;
the checkers found one hairline crack in a war city's passage, 0.006 u wide, of the kind
[step 489](../pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) counts and lets go.
Judges said more than once that the door frames and the brickwork read as real.

| Theme | Pictures with a fault seen at once, of 12 | Theme | Pictures with a fault seen at once, of 12 |
|---|---|---|---|
| Cave | 1 | Wizard's lair | 5 |
| Temple | 1 | War city | 5 |
| Corrupted sanctum | 2 | Fortress | 5 |
| Ice keep | 4 | Warren | 8 |
| Mine delve | 4 | Tomb | 10 |
| Sunken ruin | 4 | Lava forge | 10 |

A theme passes the blind look with about 3 in 12 ([the bar](BLIND.md)).

## Most of it was being worked on

The forge's paved floor, the ruin's marble, the temple's yellow pools and the ice keep's dark floor
([step 500](../pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md)); blocks, platforms and rails in
the wall's picture ([step 497](../pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md));
doorways that are square holes in rock
([step 502](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md)); and the shared
stone of the mine, the warren, the war city and the sanctum
([step 496](../pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md)).

## What nobody was working on

A picture counts once in a row, however often it was marked. The coarse pools were measured by the
checkers; all else was marked by the judges.

| What is wrong | Pictures | At once in | Where it goes |
|---|---|---|---|
| A room with little or nothing in it | 19 | 12 | [S-502 task 9](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/cards/09-room-rules.md) |
| A pillar or a block straight ahead of a doorway | 7 | 4 | the same |
| Pillars of raw rock that are square boxes | 2 | 2 | the same |
| Polished marble under walls of raw rock | 9 | 9 | [S-500 task 15](../pillars/P-5-look-and-feel/slices/S-500-misfits/cards/15-floors-pools-rubble.md) |
| Fallen rock papered with neat brick | 4 | 4 | the same |
| A mine's flooded room is cut from another dungeon's green rock | 1 | 0 | the same |
| A pool drawn four times coarser than the stone beside it | 7 | 1 | the same |
| Built pillars are plain boxes of wall brick; a long built passage has nothing in it | 11 | 3 | [S-497 task 16](../pillars/P-5-look-and-feel/slices/S-497-picked-shapes/cards/16-pillar-passage-sheets.md), a pick |
| The edge of a sunken floor or a pool can't be seen, or cuts the paving where it falls | 10 | 2 | [S-497 task 14](../pillars/P-5-look-and-feel/slices/S-497-picked-shapes/cards/14-rim.md) |
| A stair's fronts are slices of the wall's picture; a timber post's grain lies across it | 14 | 1 | [S-497 task 15](../pillars/P-5-look-and-feel/slices/S-497-picked-shapes/cards/15-steps-posts.md) |
| A rock roof's picture is drawn out where the roof slopes; a spiral stair's lid is folded | 17 | 1 | [S-493 task 7](../pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/cards/07-roof-picture.md) |
| Each side of a rock pillar starts the same picture again | 13 | 0 | [S-494 task 11](../pillars/P-5-look-and-feel/slices/S-494-stone-edges/cards/11-round-pillars.md) |
| A rail runs on over a level landing | 2 | 0 | [S-497 task 11](../pillars/P-5-look-and-feel/slices/S-497-picked-shapes/cards/11-rail.md) |
| One dark spot comes round again and again in a painted rock | 12 | 0 | the art pipeline: the same pictures without the spot |
| Small faults at doors: a head cut by a low roof, a jamb cut by a corner, a door hard in a corner | 15 | 0 | [P-5-423](../pillars/P-5-look-and-feel/OPEN.md#p-5-423), parked |

## What isn't taken up

- From on top, the edge of a platform cut from bare rock can't be seen (one picture, at once). It was so in
  all five styles the owner picked from.
- A long passage dug in rock with nothing in it (one picture, at once):
  [step 502](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) makes such passages darker
  and cuts their doorways' corners, and the next look will say if that is enough.
- The paving runs on over a stair's treads (two pictures); step 497's task 15 changes their fronts only.
- One picture each: a rock tunnel that jogs at a square corner, plaques unevenly spaced, a passage's
  roof stars off its middle.
- The blue strip in the forge is a fall of molten mithril. It is meant.
- The flat walls of the warren were marked at once in three pictures. Leaning walls were
  [tried and set aside](../pillars/P-5-look-and-feel/OPEN.md#p-5-409); the warren's own scooped clay is on its way,
  and the next look will say if that is enough. The shared rock drawn twice as large was tried on the
  three places and helps nothing.
- Bricks cut at a floor or a roof, tiles that jump at a door, and the picture's jump at a wall's bend are
  parked: real dungeons have them as often or more.
