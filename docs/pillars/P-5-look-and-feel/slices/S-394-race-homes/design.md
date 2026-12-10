# Design — S-394 Race homes survey (roadmap step 394)

Drafted at master `f079e010` for [S-394-Req-1](requirements.md#s-394-req-1). Task 1 fills in the measures and the proposal; the user picks ([task 3](tasks.md)).

## Attributes to measure

The user's list (2026-12-09) and the lead's answer to "are there any further attributes that would be interesting in determining how we define these recipes?". Each is measured per room where the mesh allows it, else from the zone's map or a careful look, saying which.

| Group | Attribute | What it would set |
|---|---|---|
| Shape | Plan shape: blob, long, cut, ell, cross, and compound (dog-bone: two lobes and a neck; ring; T; hall with alcoves; chains of cells) | shape weights per race |
| Shape | Symmetry: none, mirrored, axial (features and doors on the room's axis) | symmetry |
| Shape | Corners: organic, chamfered, square; wall flatness | corner style, wall wobble |
| Shape | Proportions: aspect, open vs long and narrow; the spread of room sizes (one great hall and many cells, or all alike) | proportions, size mix |
| Height | Ceiling height in H, and its profile (low, flat, vaulted, domed, stepped; taller at the centre) | ceiling profile |
| Tools and material | Finish of walls, floors, ceilings; widest span without a support, and supports left standing (rock pillars, timber, arches) | tool tier, span |
| Body | Headroom over body height; ledges, ladders, flooded ways, tall open rooms | movement |
| Planning | Planned (one module, aligned rooms, even ceilings) or grown (mixed sizes, rooms dug into each other) | planned vs grown |
| Society | Cells around a hub, an axial approach to a seat of power, a lone lair | room groups |
| Defence | Bent entries, narrow doors into big rooms, antechambers, raised floors inside a door | entries |
| Doors | Count per room; where (centred on a wall, aligned door to door, anywhere); form (dug arch, squared frame, gate) | doorway form |
| Cut features | Niches, alcoves, sleeping cells, benches, ledges, galleries, terraces, chimneys | features |
| Site | Host rock (rounded soft rock, angular hard rock, blocky fractured, layered); drains, channels, floors sloping to a sump | site |
| Age | Old core better finished than new digs; unfinished ends; a later race's reuse | age |

## Zones

Stock homes of a race, Classic to PoP (`.s3d`, read by `core/wld.py`), each present in `F:\everquest_rof2`: goblin (Runnyeye), orc (Crushbone), dwarf (Kaladim A and B), dark elf (Neriak A to C), ogre (Oggok), giant (Kael Drakkel), froglok and undead (Upper and Lower Guk), gnoll (Splitpaw), kobold (Solusek's Eye), sarnak (Chardok), human or vampire built (Befallen, Mistmoore, Unrest). Task 1 may add or drop zones, saying why.

## Measures

_Task 1._

## Proposal

_Task 1: the race build profile's fields and values per race, what each would change in the generator (`rules/`, `generators/outline.py`), size and risk, and the open questions for the user._
