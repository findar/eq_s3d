# P-7 Engaging every time — decisions

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Umbrella decision numbers link to the umbrella design's
[Decisions Made in This Revision](../../umbrella/design.md#decisions-made-in-this-revision).

## Umbrella decisions

| # | Decision | In short |
|---|---|---|
| [7](../../umbrella/design.md#decisions-made-in-this-revision) | Quality is soft, traversability hard | Quality checked before building and redrawn cheaply; on exhaustion the best walkable candidate is returned, degraded |
| [9](../../umbrella/design.md#decisions-made-in-this-revision) | Districts are cut from a breadth-first tree of the room graph | Contiguity and one Threshold per pair by construction |
| [10](../../umbrella/design.md#decisions-made-in-this-revision) | Topology control is in; multi-level and one-way are follow-ons | Topology is the plan's `topology` field and the `set_topology` edit ([P-7-1](OPEN.md#p-7-1), closed as built); multi-level landed in [step 7](slices/S-7-dungeon-verticality/tasks.md), one-way drops in [step 31](slices/S-31-district-races/tasks.md) |
| [14](../../umbrella/design.md#decisions-made-in-this-revision) | Degraded quality is always visible | One `quality_summary` shape in responses and sidecar; a banner with no close button |
| [25](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 5](slices/S-5-outdoor-dungeon/tasks.md): the `outdoor_dungeon` zone type and the 3D Envelope | A Host_Hill Landform, one Entrance, dungeon and wilderness controls together |
| [26](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 6](slices/S-6-graph-layout/tasks.md): the `LayoutEngine` seam and the Graph engine, made the default | TOML rule sets; [ZG-Req-32.1](../../umbrella/requirements.md#requirement-32-settled-design-constraints) (TinyKeep) holds for the Classic layout only; no locks in the grammar |
| [27](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 7](slices/S-7-dungeon-verticality/tasks.md): Levels, stairs, Bridges; stock scale from body height H | Replaces the race multiplier; changed every room-graph build once |
| [29](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 9](slices/S-9-room-layouts/tasks.md): Features in rooms; what a room is like in the rules | Scales Finish, Structure, Clutter; Transitions; the line with [step 11](../P-5-look-and-feel/slices/S-11-room-decor/tasks.md)'s Props |
| [30](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 10](slices/S-10-wilderness-pois/tasks.md): Sites in the wilderness | Structures as ZON objects on unchanged ground; the gate learns Footprints first |
| [33](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 13](slices/S-13-site-sockets/tasks.md): Sites on point Sockets | Groups as stock hamlets cluster; keep the dungeon under the hill clear, not the whole hill |
| [38](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 19](slices/S-19-quality/tasks.md): the quality gate | Bands from the generator's own output, one-sided, at most 1% of Draws failing; rebuilds and edits measured, not redrawn |
| [39](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 20](slices/S-20-districts/tasks.md): Districts | Off by default; dungeons only; 11 Purposes; partition before pacing |
| [41](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 22](slices/S-22-district-looks/tasks.md): District looks | Scales and decor follow the District's Purpose; untouched zones byte-identical |
| [45](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 27](slices/S-27-random-placement/tasks.md): random placement and room-size spread | Built and hewn keep the lattice (the user's choice); caves at any bearing |
| [47](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 30](slices/S-30-hall-length/tasks.md): Hall length | 0.5–3.0; outdoor stops at ~1.6× on its hill |
| [48](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 31](slices/S-31-district-races/tasks.md): District races, intrusion, drops | Links sized by the smaller race; drops one-way, never the only way back; map layers |

## Slice decisions

Each slice's `archive.md` "Decisions" (steps [5](slices/S-5-outdoor-dungeon/tasks.md), [6](slices/S-6-graph-layout/tasks.md), [7](slices/S-7-dungeon-verticality/tasks.md), [9](slices/S-9-room-layouts/tasks.md), [10](slices/S-10-wilderness-pois/tasks.md), [13](slices/S-13-site-sockets/tasks.md), [19](slices/S-19-quality/tasks.md), [20](slices/S-20-districts/tasks.md), [22](slices/S-22-district-looks/tasks.md), [27](slices/S-27-random-placement/tasks.md), [30](slices/S-30-hall-length/tasks.md), [31](slices/S-31-district-races/tasks.md) and [32](slices/S-32-races-followups/tasks.md), in that order): [outdoor-dungeon](slices/S-5-outdoor-dungeon/archive.md),
[graph-layout](slices/S-6-graph-layout/archive.md),
[dungeon-verticality](slices/S-7-dungeon-verticality/archive.md),
[room-layouts](slices/S-9-room-layouts/archive.md),
[wilderness-pois](slices/S-10-wilderness-pois/archive.md),
[site-sockets](slices/S-13-site-sockets/archive.md),
[quality](slices/S-19-quality/archive.md),
[districts](slices/S-20-districts/archive.md),
[district-looks](slices/S-22-district-looks/archive.md),
[random-placement](slices/S-27-random-placement/archive.md),
[hall-length](slices/S-30-hall-length/archive.md),
[district-races](slices/S-31-district-races/archive.md),
[races-followups](slices/S-32-races-followups/archive.md).

## Settled (don't relitigate)

- TinyKeep over binary space partitioning, wave function collapse, prefabs, a pure random walk
  and grid rule-tiles ([ROADMAP "NOT doing"](../P-9-engineering/history/ROADMAP-2026-11-28.md#deliberately-not-doing-and-why)).
- Pacing is analytical (read off the room graph), not a mission-graph grammar.
- Gating adopted only the solvability invariant; multi-key fragments are not needed.
- Gates and pacing are suggestions; they never alter geometry or collision.
- Districts are off by default and stay off, whatever the room count; the control or `--districts` turns them on (2026-12-24, [P-7-2](OPEN.md#p-7-2)).
