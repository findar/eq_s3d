# Requirements — S-505 Bare rock that reads as a cave (roadmap step 505)

> **STATUS: done 2026-12-29 (roadmap step 505, opened 2026-12-27).**
> Serves: Priority 0; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[The second blind look](../../../../acceptance/RESULTS-2026-12-27-blind.md) passed every theme of built stone but the tomb and none of bare rock: cave, warren, mine, ice keep and lava forge. Four of the five are over the bar by score and fail on faults seen at once. Four readers then measured why, on the ten judged dungeons and on ten real ones with rock (Lower and Upper Guk, Droga, Permafrost, Crystal Caverns, Blackburrow, Solusek A and B, Velketor, the Warrens).

**What is not the cause.** Real rock walls are as upright, as flat and as straight as ours: 98% of their wall stands within 2 degrees of plumb against our 93%, and their largest flat pieces are larger. Ours have 2.5 times as many triangles. So leaning walls ([P-5-409](../../OPEN.md#p-5-409)) would not bring us nearer.

**What is.**

1. **A tunnel mouth is a hole in a wall.** In real rock the room's wall turns into the tunnel's and the roof carries on: of 178 mouths measured, 6 have 4 u or more of wall over them. Of our 177, 141 do. Nearly all of ours are 18 u wide, all 15 u high, both top corners cut alike, and the passage goes dark exactly on the wall's plane. They show in 60 of our 100 rock pictures and in none of 34 real ones.
2. **Pits, cracks, ledges and steps are cut as if from paper:** upright sides of pale wall rock in a dark level floor, sharp points, square steps in the floor's picture. In 24 of the 100 pictures and in 9 of the 14 worst.
3. **Some rock rooms are boxes.** A room takes its outline from the finish it drew and its walls from its dungeon's look, and nothing compares the two. So 11 of 90 rooms with rock walls get a mason's room: level floor and roof, square corners, six of them plain rectangles. The worst, 156 by 156 u and 59 u high, is in six pictures marked at once.
4. **Boulders stand alone on open floor.** In 34 of our 100 pictures, in none of the 34 real ones.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-505-req-1"></a>S-505-Req-1 | A room whose walls are raw rock, earth or ice is never shaped as a mason's room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-505-req-2"></a>S-505-Req-2 | A tunnel mouth in bare rock reads as the cave going on, not as a hole cut in a wall, in a shape the owner picks from at least five | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-505-req-3"></a>S-505-Req-3 | Pits, cracks, pools, ledges, steps and boulders in bare rock look worn or fallen, not cut or set down, as the owner picks | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-505-req-4"></a>S-505-Req-4 | None of it costs a walk, a gap or a place that sees out | [P-2-Req-1](../../../P-2-traversable/PLAN.md#p-2-req-1) |

## Not in this step

- Leaning or jutting walls, and more triangles in walls: see above.
- More rock pictures a theme. Real dungeons show about eight where ours show two, but the count takes their brick in, and it is a job for the art pipeline once the shapes are right.
- Doorways with a frame, and passages of laid stone: no judge marked them in number.

## Held files

[`generators/mesh/`](../../../../../generators/mesh), [`generators/geometry.py`](../../../../../generators/geometry.py) and [`generators/room_features.py`](../../../../../generators/room_features.py) are held by phase 5: its step 5 waits for the release, and each task says what it may edit.
