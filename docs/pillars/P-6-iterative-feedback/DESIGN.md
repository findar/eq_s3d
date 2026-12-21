# P-6 Iterative feedback — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Checked against the code at master `c3d9b99` (2026-11-27, the commit that opened the project-docs spec).

## Versions are the history

- Generate makes `v1` of a zone in `output/web/<zone>/v1/`. Every reroll, rebuild or edit
  writes the next free `v<n+1>` beside it; versions are never overwritten or evicted.
- Each version's sidecar has a `version` block (`n`, `parent`, `changed`, `how`); an edit adds an
  `edit` block (`ops`, `notes`, `affected`).
- `GET /api/zones/{zone}/versions` lists them. The page's header steps through them (◂ v2 ▸) and
  names each one's parent and what changed.
- **Undo** opens the parent version and **redo** the newest child, on the page, with no server
  call. An edit made against an older version branches from it.

## Rebuilds ([`generators/rebuild.py`](../../../generators/rebuild.py), `POST /api/rebuild`)

A rebuild starts from the parent's saved inputs: `<name>.spec.json`, `<name>.request.json`, the
TER and textures inside its `.eqg` (`SavedStages`), and the sidecar's texture modes.

| Change | How it's built |
|---|---|
| New `decor_seed`, or one room's own decor seed (room view "Use in zone") | **Partial**: texture drawing is skipped and everything after it runs (Sites, trees, Decor, ZON, Pack, sidecar, GLB); the gate re-checks only what changed against the parent's kept result (`shell_report`) |
| New `rooms_seed` or `seed` | Full build |

A partial rebuild must equal a full build of the same request and seeds byte for byte, footer
aside ([`tests/test_partial_rebuild.py`](../../../tests/test_partial_rebuild.py) per zone type). A room's own decor seed changes only that
room. A pinned decor seed that fails the gate is reported, never rerolled.

The kept shell's key holds the spec's regions, so a shell never carries swims for water a later spec no longer has; a
moved water column's `shaft_<id>` region is rebuilt over its new stairwell (`layout.move_shaft_regions`), measured
against the spec the edit started from, so an unmoved spec keeps its regions byte for byte
([step 73](slices/S-73-rebuild-edits/tasks.md)).

## Edits (`POST /api/edit`, `main.py --edit`)

An edit is a list of ops, never words ([step 464](../P-9-engineering/slices/S-464-no-prompt/tasks.md)). The page sends one;
`main.py --edit <zone> <version> <op> [key=value ...]` takes one; the route takes several.

```
 ops (checked against ai/edits.OPS)
      ──► generators/edits.apply_edits(saved spec) ──► new spec + affected set
      ──► rebuild.build_spec ──► generate_validated (same gates) ──► v<n+1>
```

| Op | Applied |
|---|---|
| `set_purpose`, `add_lock`, `remove_lock` | yes (locks through the layout's own gating rule, so the result stays solvable) |
| `reroll_room`, `reroll_decor`, `set_decor_level`, `regenerate` | yes |
| `widen_room`, `narrow_room`, `taller_room`, `lower_room` | yes ([`generators/resize.py`](../../../generators/resize.py), clamped, the share applied named); under a hill a room keeps inside it, and the entrance room resizes from the Tunnel's wall ([step 175](slices/S-175-outdoor-room-edits/tasks.md)); a narrow whose moved hall meets another slides its door along the wall ([step 189](slices/S-189-narrow-clash/tasks.md)), as does one that would leave a door off its shortened wall ([step 191](slices/S-191-door-slide/tasks.md)), a straight hall sliding whole and each door in turn ([step 197](slices/S-197-both-doors/tasks.md)), a U or Z hall sliding whole too ([step 207](slices/S-207-u-hall-doors/tasks.md)), and a far door part way, the note naming the check that stopped it ([step 209](slices/S-209-far-doors/tasks.md)), each try copying only what it moves ([step 213](slices/S-213-narrow-speed/tasks.md)), a bent ramp's jog lengthened for its grade and a Bridge's hall slid ([step 220](slices/S-220-last-narrows/tasks.md)); each room's water and lava carried with it ([step 250](slices/S-250-resize-regions/tasks.md)), a narrow clamped to its lava pool ([step 255](slices/S-255-narrow-clamp/tasks.md)) |
| `add_room`, `remove_room`, `add_region`, `remove_region`, `set_verticality`, `set_topology` | yes (room edits since [step 85](slices/S-85-room-edits/tasks.md); `add_room` takes a Z or ramped hall where a straight one is blocked, [step 165](slices/S-165-add-room-reach/tasks.md)); wilderness zones refuse the room and topology ops; under a hill `more loops` cuts a hall or stair between two rooms where a replan adds none ([step 180](slices/S-180-hill-loops/tasks.md)), and the op names the pair so a later replan cuts it again ([step 184](slices/S-184-loop-replay/tasks.md)), warning when it cuts another pair ([step 192](slices/S-192-moved-loop-note/tasks.md)), the page saying it in plain words ([step 198](slices/S-198-replay-words/tasks.md)) |

`set_topology {shape | delta}` replans at the parent's seeds, as `set_verticality` does. The plan's `topology` is a
layout input: "" or `branching` is the engine's graph as drawn, `linear` a spanning tree, `looped` the same draw laid
out again with more spare loops (`layout.shape_topology`, `trim_topology`, `LayoutGenerator._looped`); "fewer loops"
steps back along linear, branching, looped ([step 73](slices/S-73-rebuild-edits/tasks.md)). "More loops" first lays the
request out as the replan will and, where no loop fits (the layout's `topology_unchanged` note), refuses without making a
version (`_no_loop_fits`, [step 85](slices/S-85-room-edits/tasks.md)).

Room ops edit the saved spec, not the plan ([step 85](slices/S-85-room-edits/tasks.md)): `add_room` hangs a new room off
its anchor through free space, takes the anchor's District, and records its draw `seed` so a replan replays it;
`remove_room` is refused when the zone would lose strong connectivity, a solvable lock, its entrance or a bridged room.
After a removal `_relink` drops a District with no rooms, enters one whose entrance or Threshold went by the corridor
joining it at its shallowest room, and moves a gone climax (role and boss) to the deepest room left in its District, or
the zone's. A room's saved `graph_depth` is the depth its corridors give it as built (`layout.corridor_depths`, breadth
first from the entrance, a drop one way), so a new room's depth counts from a true base
([step 99](slices/S-99-hill-edits/tasks.md)). A resize under a hill passes `resize.resize_room` a `check` and a `dress`
(`edits._hill_check`: rooms and corridors inside the Envelope, nothing newly meeting the Tunnel or Apron, the entrance
room no lower than the Tunnel; `_redress`) ([step 99](slices/S-99-hill-edits/tasks.md)).

An edit that can be built from the parent's stages is built that way (a partial rebuild); otherwise it builds in full.
The answer is `applied: false` (with HTTP status 200) when nothing was built: no ops (with help text), invalid ops, every
op rejected, or every candidate failing the gate; nothing on disk changes. One build per zone runs at
a time; a second request gets HTTP 429 (too many requests). An edit outside the quality bands is still built and marked
`edit_outside_bands`.

## On the page

[`web/src/edits.ts`](../../../web/src/edits.ts): the Edit section (one op and its fields, drawn from `/api/controls` `edit_ops`), the ops applied, notes, and a tint over the affected
rooms and halls (graph rooms fill their outline; classic and city rooms get a disc; a hall's tint lies on its floor,
trimmed off every box room's floor on its level by [`generators/edit_tint.py`](../../../generators/edit_tint.py)). The
tint flashes: full for 0.3 s from the first frame drawn after the edit opens, fading to nothing over 1.7 s, then
dropped (`scene.ts` `flashLevel`); a name in the notes' "Changed" line flashes that room or hall again
(`flashEdited`). It tints floors only, depth-tested, each pixel once through a stencil
([step 373](slices/S-373-edit-flash/tasks.md)).

Looks ([step 342](slices/S-342-look-focus/tasks.md)): a link's `focus=` names a room, corridor, region or point; the
page builds the real zone, flies the camera to it and clips every drawn material to its box (a room's outline bounds,
80 u under its floor to 260 u over it, cut at rooms stacked over or under), with Focus and Show neighbours rows in the
Overlays (`scene.ts` `focusView`). [`scripts/feature_gallery.py`](../../../scripts/feature_gallery.py) builds one
feature kind across many seeds through the server's own generate path, one tile a seed by default, cuts each room out of
its build's GLB, and the page shows the tiles at `/?gallery=<name>`, each linking to its whole build focused on it.
[`scripts/warm_looks.py`](../../../scripts/warm_looks.py) sends each waiting look link's generate ahead with `warm`; the
server keeps the answer in `output/warm/` under a key of what decides the build (the resolved plan, Rim, trees and
Sites, the pinned and stage seeds, the Textures choice and the running source's fingerprint), so a warmed link with a
pinned seed opens at once.
