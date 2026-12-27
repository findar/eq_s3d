# 2 — Tunnel mouths to pick from

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-505-Req-2](../requirements.md#s-505-req-2). A sheet the owner picks from: at least five ways for a bare rock passage to open into a bare rock room, each really built by the generator, beside today's.

## The candidates
The walked opening stays at least as wide and as high as now in all of them.

| | Mouth |
|---|---|
| now | cut corners, 18 by 15 u, dark from the wall's plane |
| a | **open to the roof:** where the room is up to about twice the passage's height, the passage's side walls run up to the room's roof and its own roof slopes down to 15 u over 10 to 15 u behind the mouth; a taller room gets a tall uneven gap. No cut corners |
| b | **uneven funnel:** one jamb runs out 6 to 9 u and the other 1 to 3 u, at the full height of the opening, so that the wall turns into the tunnel |
| c | **broken arch:** five to seven points, other ones at each mouth, the head 1 to 5 u higher than now and off centre, the jambs out by 0 to 3 u above the floor |
| d | a and b together |
| e | b and c together |

For a, d and one more of your choice, a second column where the first 6 to 8 u of the passage keep the room's own light before the dark rock starts.

## Done when
- [x] Each candidate is a setting in the code of a trial branch, built whole and walked by the gate in three dungeons: the cave, ice keep and lava forge of the second blind look (`output/blind/look2/zones/`, seeds in the `.spec.json`).
- [x] One sheet: a row a candidate, the same three places (a low room, a middling one, a tall one) from the same points, drawn smoothly (each still drawn at twice its size and scaled down), with the row's letter on it. Another place where you see no mouth clearly is worth nothing: pick the points by looking.
- [x] Per candidate: triangles against today's, how many mouths could take it and why the others couldn't, and what the walk and the check for gaps said.
- [x] Nothing on master; no recording; no quick tier.

## Pitfalls
- Lifting the opening's top alone was tried in step 502: only the dark underside grows. The roof has to slope, and near the mouth wear the room's picture.
- Another room may lie over the passage: the raised roof stays under it.
- Framed, breached and laid doorways are left as they are.

## Result
✔ `2e0b3dec` on `agent/s505mouths`, not merged · 27 builds walked, no gap
