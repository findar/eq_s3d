# P-8 World — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

How the World works now, inside one zone. Checked against the code at master `c282884` (2026-12-21, after phase 4 of
the re-architecture).

## The World ([`generators/world.py`](../../../generators/world.py))

`world_for(zone_type, seed, biome=...)` makes a `World`. It holds:

- the **Terrain** (height grid, `bowl_heights`, rim-seal and playable masks, cell types), or none
  for a dungeon or city;
- the water level, the regions, the Spawn and the placed **Landform** (an outdoor dungeon's hill);
- the **Sockets** it offers: typed attach points.

| Socket kind | Made for | What attaches |
|---|---|---|
| `root` | dungeon, city | the whole room layout |
| `hillside` | outdoor dungeon | the dungeon; the Attach stage picks the Mouth inside it |
| `ground` | wilderness, outdoor dungeon | the area Sites attach to (its `keep_clear` holds earlier shapes) |
| `site` | wilderness, outdoor dungeon (World version 2) | one Site per point; points come in Groups, with Free radii and a hill flag |
| `door` | reserved | read, but nothing makes one |

The JSON form (`<name>.world.json`) is versioned (`VERSION = 2`); a file of another version is refused, and the
error names both versions. Its text is stable: sorted keys, floats written exactly as Python's `repr` gives them,
and grids one row to a line. `world_of(spec)` remakes the World from a spec's own Landform.

## The Attach stage ([`generators/stages.py`](../../../generators/stages.py))

Sockets attach in a fixed order: `root`, `hillside`, `ground`, `site`. So the Apron digs the ground before Sites see
it, and Sites keep off the Tunnel and Apron.

- `attach_rooms` reads only the World (height grid, Spawn), the Socket, the plan's room fields
  and the seed. It synthesises no landscape and builds no TER.
- `attach_sites` reads the World with every earlier Attachment's `TerrainEdit`s applied.
- `apply_edits(world, attachments)` is the one function that applies terrain edits. The Attach stage and the Build
  (when it makes the TER) both use it, so the two can't disagree.
- `<name>.attach.json` saves the Attachments, and `scripts/stage.py` runs one stage from saved hand-offs.

## Seeds and blame

`seed` makes the World (and the trees), `rooms_seed` the rooms and Sites, and `decor_seed` the Props. Each defaults
to `seed`, so a build that names none is byte-identical to one from before [step 12](slices/S-12-world-sockets/tasks.md).
When the gate fails a random-seed build, the pipeline rerolls only the stage it blames, at most twice per World (see
P-2's design, "In the pipeline").

## Edges and invisible walls

Stock bounds an outdoor zone with an invisible `M0000_MDF` shell: a lid, a floor and sides standing across open
ground, with its zone lines about 18 u in front of it ([step 324](slices/S-324-zone-line-walls/design.md)). A
wilderness builds the same ([step 326](slices/S-326-zone-walls-build/tasks.md)):

- a `vista` edge, side walls, a lid and a floor in one hidden material (`library.HIDDEN_SHADER`, `Boundary.fx`; the
  wall's look in the game passed without the other material being tried, [P-8-5](OPEN.md#p-8-5)), with the ground running on past them as scenery;
- each zone line's `ATP` box is a gate across its wall;
- the walk gate stops at a wall standing on uncut ground;
- the map outlines the play area inside the walls and draws each zone line on its wall.

## Not yet

One zone per World and one dungeon per World ([P-8-1](OPEN.md#p-8-1), [P-8-3](OPEN.md#p-8-3)). Zone lines lead
nowhere yet: a wilderness's walls and a dungeon's entryway get zone line boxes, but no EQEmu `zone_points` row says
where they send you ([P-8-9](OPEN.md#p-8-9)). Since [step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md),
every outdoor-dungeon step reads the one World its area was built as (`area_world` in
[`generators/outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py)); none calls `landscape_for`.
