# Archive — S-497 Boulders, blocks, platforms, rails and corner trims, from a pick

## What landed

| Task | Commit | What |
|---|---|---|
| 13 | `dfbe4a94` | The solid wall of skulls is gone; an ossuary picks among the three walls that stay, evenly |
| 3 | `d953cb37`, `2b572d30` | Every boulder is two rocks grown together, on the outline it had; no reader of floor takes its faces for ground. One taller than it is wide (8 in a hundred) keeps a blunt top |
| 11 | `cb4d1eec`, `2e6e8481`, `f0a61727`, `a0447ab4` | Rails: a low stone wall under a coping over laid floors, timber posts and beams over rock, clay and ice; none between two floors of one height. `generators/stonework.py` says what a shape is cut from |
| 18 | `e2058316`, `cc48f43e` | A boulder has a wide shoulder, a low crown and a blunt top, where it had read as folded paper or a tent; and its picture is cut once and spread flat over it |
| 20 | `61daf4da`, `583a72ae` | A long, straight, level stretch of a passage has its doorway's frame at even steps: stone about every 48 u, pit props about every 24 u |
| 10, 12, 19 | `d8a047f5` (recorded), merged in `fdff20fa` | Blocks and platforms with leaning sides and a moulded cap, in whole stones over a laid floor and hewn from the rock elsewhere; pillars of the wall's brick between a stone foot and cap, of plates between casings in the iron city, and of natural rock, wider at both ends, in rock and ice |
| 14 | `3d48de22`, `457b6eab` | A course of cut stone runs round every sunken floor, pit and pool of a laid floor, flush with it |
| 15 | `794a8283`, `1ff5a5ae`, `737ec374`, `088eef53`, `3a05ffe5`, `457b6eab` | A step's front is one course of whole cut stones over a laid floor and the floor's own picture in rock and ice, each step beginning at another stone; a timber post wears its planks upright; a frame across a passage in an iron wall wears the iron casing. A platform's steps (task 12) still each begin with the same stone |

Task 3 merged in `bb65f66e` and `87ba719d`, task 11 in `08a3ee3b`, task 18 in `b07763cd`, task 20 in `2812d55c`.

## Decisions

1. Opening (2026-12-25): the picked shape is the look. It is chosen from pictures of real rooms, so it gets no second look of its own; the blind look judges it with the rest.
2. Blocks, platforms and rails joined on 2026-12-25, after [the control look](../../../../acceptance/RESULTS-2026-12-25-control.md): judges marked a platform in 20 of our 120 pictures and in 1 of the real ones. One pick settles blocks and platforms, so that a room's pieces look made by one hand.
3. **Every boulder is shape d, two rocks grown together** (the owner's pick, 2026-12-25): an uneven outline with two tops, the least like a crate from every side.
4. **No corner trim, and no wall of skulls** (the owner's answer to the five trims, 2026-12-25). The wall of skulls is what made the joint plain: a whole column of skulls is cut at every corner. The shelved wall has the same skulls and turns the corner on its boards; the lead drew the same corner with each of the bone walls that stay, and there a skull is cut only on the few rows that hold skulls. The three that stay share the choice evenly. The rule that eases the carved band to whole skulls stays.
5. **Blocks and platforms are style c, leaning sides under a moulded cap** (the owner's pick, 2026-12-25): it reads best as a mason's work, and a block hewn from bare rock looks natural too. A platform's steps keep flat fronts, as on row b: the folded ones on the sheet looked wrong.
6. **Rails are the low stone wall (c) where the floor is laid, and timber (b) where it is natural ground** (the owner's pick, 2026-12-25): cut stone looks out of place in a cave.
7. What a shape is cut from (the lead, 2026-12-25). 67 of the 113 blocks and platforms in the twelve random zones stand on a laid floor in a room with no door frame, so "the door frame's stone" alone is no rule. One function answers it for rooms and passages, from the recipes of the floor and the wall; [task 11](cards/11-rail.md) makes it, tasks 10 and 12 use it.
8. A boulder has no level top (task 3). `feature_top_faces` is `lid_faces` (level tops, which the walk gate also takes out of its walls) or `boulder_faces` (the up-facing faces of a rock, which stay walls). A tall one keeps a blunt top.
9. **A boulder has a blunt top** (the lead, 2026-12-26). It is still the owner's shape d, two rocks grown together. Several forms were drawn on twelve boulders of eight dungeons; the one taken has a wide shoulder and a low crown, for about 18 triangles more ([task 18](cards/18-blunt-boulder.md)).
10. **A frame in an iron wall is the owner's iron casing** (the lead, 2026-12-26), laid along its bars. Timber stays in the fortress, the warren, the mine and the cave, as the owner's rule for frames has it ([task 15](cards/15-steps-posts.md)).
11. **A pillar is brick between a stone foot and a stone cap, style a** (the owner's pick, 2026-12-26; first d, an eight-sided column, changed to a the same day after a second look at [the sheet](cards/16-pillar-passage-sheets.md)). In rock and ice it is a natural column, wider at both ends. Judges had taken the plain square block for a piece of wall left standing; the foot and the cap show where a pillar begins and ends, and it stays closest to what the walls are built of.
12. **A long level passage has frames across it, way a** (the owner's pick, 2026-12-26): stone at even steps, like the frames at the doors, and wooden pit props where a tunnel is dug. It breaks the length up the most of the five.
13. **What a shape is cut from is `generators/stonework.py`** (`stone_of`, `dressed_of`; task 11). A rail's flat tops lie under a clear ridge and are no floor: a check that reads up-facing faces as floor leaves them out.
14. **Where a passage's frames stand is worked out from the plan** (`generators/shapes/passage_frames.py`, task 20), never stored. A check that measures walls or floors leaves them out by where they stand, not by material: doorways wear the same ones.
15. **Whole stones have one exception** (task 10): a shape cut from the floor wears a running-bond picture, so a face of more than one course has half stones at its ends on alternate courses.
16. Between iron walls (for rails also a laid floor between ice walls) a shape is cut from the floor's stone (`doorway_<floor>_wall`), never the door frame's, and no shape takes a passage's dark copy of a rock (tasks 10 and 12).
17. A pillar's brick is measured on the wall's recipe picture even in a placeholder build, so its shape is the painted build's (task 19); such a build paints more pictures.
18. **A rim is the floor's own triangles, cut** (task 14): flush, so it trips nobody; 3 u at a human's size, narrowed beside a wall or another hole and left out under 1.5 u. Natural ground and cracks keep a raw edge.
19. **One function lays a step's front** (`lay_step_front`, task 15). Which stone a front begins with goes by how high it stands, with no random draw, so stones don't line up into coloured stripes. A platform's steps don't share the function and still all begin alike.
20. `casing` in a theme's `[doorways]` list is a word, not a picture: the casing of the doorways of the wall the frame stands in. Anything that lists doorway pictures skips it (task 15).
21. **A platform's cap stands upright over a short slant, a fifth of the cap** (the owner's pick, 2026-12-27, of four on a sheet; task 21), in a commit of its own (a91ff7bc) that can be taken back alone. A block of 7 or more corners may take 44 + 2 triangles a corner. A pillar's stone ends stop `joint_clear` (the texture sheet) short of the picture's joints. A platform's side against a wall goes straight up it and wears the floor's picture, so Decor doesn't read it as wall.
22. **A stair's wall is laid level; a bridge's rail is not changed** (task 22). The body's course is a level rail's body height and its foot runs through the treads' inner corners. A sloped bridge rail keeps its leaning stones (12 faces each in the second blind look's temple and sanctum), and a level rail's coping is still squeezed about 8 to 1.

## Follow-ups

## Notes
