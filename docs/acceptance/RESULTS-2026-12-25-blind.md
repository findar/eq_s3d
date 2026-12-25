# Blind look, 25 December 2026

What people who don't know the project see in dungeons nobody picked. This is the starting point
for the blind look in [`GOALS.md`](../../GOALS.md#first-release)'s first release. Master was
`901adad1`; nothing was changed for it.

## How it was done

1. **Build.** One dungeon for each of the twelve themes: graph layout, 16 rooms, medium, the painted
   pack, no props, a seed made from the date and the theme's name.
2. **Draw.** 138 pictures from places a player can stand, at eye height: random views in four rooms
   and two passages of each zone, and 20 views known to hold a see-through gap, shuffled in unmarked.
3. **Judge.** Three judges, four zones each, told only that these are dungeon pictures from the
   game's first years. For each picture they gave a score from 1 to 5 and every fault with its place;
   for each zone a verdict: pass, close or fail.
4. **Check.** A fourth person tested each kind of fault against the zone's own mesh and pictures,
   from a second point or by reading the numbers. The lead ran the counts below again.

A theme **passes** when its zone's verdict is "pass" and no fault that a player would notice at once
is confirmed.

## Scores

The judges found 17 of the 20 hidden gaps and claimed none that wasn't there, so their eye can be
trusted. The mean is 2.9 of 5. No theme passes yet.

| Theme | Score | Verdict | What gives it away most |
|---|---|---|---|
| Wizard's lair | 3.9 | close | the colours, wide low bare halls, carvings cut at one side |
| Fortress | 3.8 | close | the ceiling picture is cut at every wall |
| War city | 3.7 | close | a raw cave roof on finished brick |
| Temple | 3.4 | close | polished tiles rolling like a blanket |
| Lava forge | 2.9 | fail | flat walls papered in one rock picture; boxes of raw rock |
| Warren | 2.9 | fail | walls, floor and roof of different rock; square-cut blocks |
| Cave | 2.9 | fail | blue walls under a brown roof |
| Mine delve | 2.6 | fail | stone paving draped over humps |
| Ice keep | 2.5 | fail | a brown rock roof over white ice |
| Tomb | 2.4 | fail | slab roofs that buckle; rubble cover that looks like camouflage |
| Corrupted sanctum | 2.2 | fail | raw rock on ruler-flat walls and square posts |
| Sunken ruin | 2.1 | fail | a brick roof over cave rock, bent like cloth |

## Faults that are real

Of 446 claims, about 190 are real, 70 can't be settled from pictures, 100 are taste and 65 come from
the simple drawing program. The real ones, the most noticed first:

| Fault | How often | Item |
|---|---|---|
| A roof that doesn't belong to the wall under it | 25 pictures in three zones for the colour, 12 in three for brick over rock; all marked "at once" | [step 493](../pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) |
| See-through gaps at the top corners of doorways | 20 pictures, ten zones | [step 489](../pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) |
| Laid roofs that hang in folds | 26 rooms, five zones | [P-5-413](../pillars/P-5-look-and-feel/OPEN.md#p-5-413) |
| Laid paving that bends over humps | 46 rooms, eight zones | [P-5-412](../pillars/P-5-look-and-feel/OPEN.md#p-5-412) |
| Boulders cut as square blocks | all 51 boulders, eight zones | [P-5-32](../pillars/P-5-look-and-feel/OPEN.md#p-5-32) |
| The tomb's and temple's "solid rock" is a picture of stones set in mortar | two zones, 36 bare doorways cut through it | [P-5-418](../pillars/P-5-look-and-feel/OPEN.md#p-5-418) |
| Rubble cover that reads as camouflage | five pictures, two zones | [P-5-380](../pillars/P-5-look-and-feel/OPEN.md#p-5-380) |
| Pit and pool sides in floor paving that starts again on every facet | 389 of 1,397 joints, eight zones | [P-5-414](../pillars/P-5-look-and-feel/OPEN.md#p-5-414) |
| A strip of wall picture across a doorway's floor | 116 of 420 doorways, nine zones | [P-5-399](../pillars/P-5-look-and-feel/OPEN.md#p-5-399) |
| Brick rooms with no stone frame at any door | 38 doorways, two zones | [P-5-417](../pillars/P-5-look-and-feel/OPEN.md#p-5-417) |
| Carved wall panels that lose a side of the carving | all 43 panels of the wizard's lair | [P-5-416](../pillars/P-5-look-and-feel/OPEN.md#p-5-416) |
| Ceiling panels cut at the walls where whole ones fit | 23 rooms, three zones | [P-5-415](../pillars/P-5-look-and-feel/OPEN.md#p-5-415) |
| A lava fall that is one flat sheet at the wrong scale | one zone | [P-5-395](../pillars/P-5-look-and-feel/OPEN.md#p-5-395) |

Small, and none noticed at once: the rock picture jumps sideways at a wall's bend
([P-5-419](../pillars/P-5-look-and-feel/OPEN.md#p-5-419)), and floors, roofs and platform tops cut a
brick course ([P-5-420](../pillars/P-5-look-and-feel/OPEN.md#p-5-420)). Four roofs are stretched
([P-5-381](../pillars/P-5-look-and-feel/OPEN.md#p-5-381), parked). The sunken ruin's sea shows straight
lines every 25 u, because the sides of `liquid_sea_water` don't match; that is for the painted liquids
([step 421](../pillars/P-5-look-and-feel/slices/S-421-painted-liquids/requirements.md)).

## For a person to settle

True as described, but whether they are wrong is a matter of design:

- platforms, steps and square pillars in the raw rock picture (seven zones);
- raw rock on rooms with flat walls and square corners (29 rooms, six zones;
  [P-5-409](../pillars/P-5-look-and-feel/OPEN.md#p-5-409));
- blue joints between brown paving stones, which are in the accepted pictures;
- framed doorways as tall as their room, so with no stones across the top (8 doorways);
- passage mouths that read as dark slits from far off: the game or the viewer has to settle it.

The cave roof on the war city's and the sanctum's brick rooms goes with the five themes' own
materials ([P-5-407](../pillars/P-5-look-and-feel/OPEN.md#p-5-407)).

## Not faults

- **Stretched walls.** No ordinary wall is stretched; walls seen at a steep slant look combed in the
  drawings.
- **Burnt-out marble.** The drawing program's lamp does that.
- **The wall picture repeats.** It does, every 24.1 u, as walls of that time do.
- **Bare rooms.** Props were off.
