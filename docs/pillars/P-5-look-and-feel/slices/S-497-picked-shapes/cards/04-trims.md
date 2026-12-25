# 4 — Five corner trims to pick from

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-497-Req-4](../requirements.md#s-497-req-4) for corners.

## Done when
- [x] Five trims for a corner, inner and outer, as one small Python file in this slice's `candidates/`. They differ in kind: for example a stack of long and short corner blocks, a plain square pier, a pier with its edge cut off, a half-round post, one block at the band's height only. Each stands proud of the wall far enough to hide both pictures' ends, stands on the wall's foot or sill and stops under its cap, and has at most 40 triangles.
- [x] Each drawn in the same three corners, from the same point a player can stand at: the skull wall of `room_2` (tomb, graph, medium, 12 rooms, seed 3), a carved frieze in a temple, and an outer corner. The trim wears the wall's own stone, the stone the doorway frame wears.
- [x] One sheet in your scratch folder, six rows: the five, lettered a to e, and today's bare corner.
- [x] Your report says which you would pick and why, and what each costs in triangles over a whole tomb.

## Pitfalls
- A corner beside a door has little room: show what each does there.
- A corner that isn't square exists in cut rooms: say which trims can turn it.

## Result

✔ f98f5577 · sheets looked at (and one of the corner beside a door); 72 cases a trim of angle, width and height, 0 faulty (triangles, fronts, open edges)
