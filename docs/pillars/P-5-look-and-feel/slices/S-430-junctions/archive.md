# Archive — S-430 Corridor junctions

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Links crossing square on one floor within a step build a junction (`routing.junction`, `MeshBuilder.add_junction`): conflict drops 212 to 210, 2 junctions over seeds 1-160 | `b3d8eab8` |
| 2 | Acceptance file, tests 430.1 and 430.2 | `509228f8` |

## Decisions

1. **Corridor junctions is step 430** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Measured first: few crossings meet within a step** (task 1). Probe over seeds 1-160 (dungeon moderate 12 rooms, nine races at home theme, twelve unraced themes; `F:\Dev Projects\eq_s3d-scratch\s430\probe430.py`) at `efc16ec7`: 212 conflict drops, 44 a crossing. 10 are a clean cross (a leg of each square through the other, nothing else); 33 run along each other for a stretch (two Z routes' jogs side by side) or meet at a bend square; 1 meets only on the gate's 16 u cell. 30 have floors more than 6 u apart where they meet. Of the clean crosses only gnoll and ogre seed 121 (room_4-room_8 across room_1-room_0) meet within a step at the middle; the rest are 6-12 u apart. After: drops 212 to 210, crossings 44 to 42, 2 junctions, nothing else moved; fidelity raced .9897 to .9898, unraced .9734 the same.
3. **A junction is a straight cross, flush** (task 1): `routing.junction` is the one rule the layout (`_clash_3d`), the mesh (`MeshBuilder._add_leg`, `add_junction`) and the gate (`corridor_conflicts`) read. Floors within `JUNCTION_STEP` (2 u, the riser cap) at the square's middle; the square at the level passage's height (else halfway), each arm regraded to it (within 0.5 grade), so no riser; one roof at the taller passage's, a lintel over a lower one's arms. Arms at least `JUNCTION_ARM` (4 u) past the square. Only on stacked builds (`_clash_3d`); a non-stacked build's clash test is unchanged.
4. **Owns widened to `analyzer/traverse.py`** (task 1): the gate's `corridor_conflicts` lets a junction's pair meet, as two corridors from one room do; without it every junction failed the gate's corridor check. The skip reads `routing.junctions(spec)`, so it applies only where the mesh builds the joint.

## Follow-ups

1. 42 crossing drops over seeds 1-160 remain: 33 are two links running along each other for a stretch or meeting at a bend (a merge or a T: one passage's leg shared, or ending in the other's side), and about 30 cross with floors more than 6 u apart (a route over or under on another Level, a corridor that dips). Neither is a straight cross; each is its own joint ([P-5-349](../../OPEN.md#p-5-349)). ([P-5-368](../../OPEN.md#p-5-368))
2. A kept junction is judged on the floors the settle passes leave; a later floor move (`_fit_floors` in an Envelope, a drop) could break it into a gate conflict. None did in the sweeps (walk 720/720, 200/200); a final check after the corridors are built would make it certain. ([P-5-369](../../OPEN.md#p-5-369))
