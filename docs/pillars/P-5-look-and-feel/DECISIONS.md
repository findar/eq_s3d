# P-5 EverQuest look and feel — decisions

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Umbrella decision numbers link to the umbrella design's
[Decisions Made in This Revision](../../umbrella/design.md#decisions-made-in-this-revision).

## Umbrella decisions

| # | Decision | In short |
|---|---|---|
| [8](../../umbrella/design.md#decisions-made-in-this-revision) | Conformance is measured and reported, not a retry gate | It depends on parameters, not seeds; enforced as a sweep property ([Property 38](../../umbrella/design.md#property-38-conformance-is-measured-and-in-range)). Not built ([P-5-2](OPEN.md#p-5-2)) |
| [12](../../umbrella/design.md#decisions-made-in-this-revision) | Normal maps are in scope | A separate DDS per material, named in the `e_TextureNormal0` material slot. Deferred by [umbrella decision 24](../../umbrella/design.md#decisions-made-in-this-revision) |
| [18](../../umbrella/design.md#decisions-made-in-this-revision) | Room shape vocabulary (captured, not a requirement) | Quarter-arc n-gon corners carving inward; superseded in practice by [umbrella decision 28](../../umbrella/design.md#decisions-made-in-this-revision)'s Outlines |
| [22](../../umbrella/design.md#decisions-made-in-this-revision) | Wilderness may carry generated trees | One `.mod` per species, placed as ZON objects; refines [ZG-Req-32.4](../../umbrella/requirements.md#requirement-32-settled-design-constraints) |
| [23](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 3](slices/S-3-placeholder-textures/tasks.md): diffuse preview and the UV convention | EQ's Direct3D convention measured on stock; `<Texture_Set>_<Surface>` names |
| [24](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 4](slices/S-4-interesting-textures/tasks.md): texture metrics, [ZG-Req-16](../../umbrella/requirements.md#requirement-16-procedural-normal-maps) deferred | Measured Texture_Profile per theme; normal maps stay planned because Classic–PoP has none (user's choice) |
| [28](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 8](slices/S-8-room-walls/tasks.md): shaped walls | Outline inside the Box from Cells; replaces the [M5](../../umbrella/design.md#delivery-plan) natural-style sketch |
| [31](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 11](slices/S-11-room-decor/tasks.md): stock Props from the user's install | Catalogued, tagged, copied unchanged; needs `EQ_PATH`; refines [ZG-Req-32.4](../../umbrella/requirements.md#requirement-32-settled-design-constraints) and [ZG-Req-32.7](../../umbrella/requirements.md#requirement-32-settled-design-constraints) |
| [34](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 15](slices/S-15-decor-rules/tasks.md): decor rules as base plus layers; the room view | Layers ride beside the ZoneSpec, read only by Decor |
| [40](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 21](slices/S-21-cave/tasks.md): the `cave` Purpose | The look is the measured `rough` style, not the planned [M5](../../umbrella/design.md#delivery-plan) natural style; cave words choose the Purpose |
| [42](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 23](slices/S-23-winding-tunnels/tasks.md): rough corridors wind | Plain legs along a centreline, into measured clearance only; numbers from 113 stock tunnels |
| [43](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 25](slices/S-25-winding-routes/tasks.md): wind door to door | One centreline replaces the legs where it fits; `CorridorSpec.path`; cave rooms sit 4 corridor widths apart instead of 9 |
| [44](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 26](slices/S-26-winding-control/tasks.md): the Winding scalar; caves off the lattice | 0..2, default 1; cave zones changed at every setting (the user's choice) |
| [46](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 29](slices/S-29-cave-clumps/tasks.md): cave throats and clumps | ~0.33 of level cave Graph edges are throats; decor refuses a Prop that would leave the gate's core in a hollow |

## Slice decisions

| Slice | Where |
|---|---|
| [Step 1](slices/S-1-wilderness/tasks.md) | [`zone-generator-wilderness/archive.md`](slices/S-1-wilderness/archive.md) |
| [Step 2](slices/S-2-wilderness-trees/tasks.md) | [`zone-generator-wilderness-trees/archive.md`](slices/S-2-wilderness-trees/archive.md) |
| [Step 3](slices/S-3-placeholder-textures/tasks.md) | [`zone-generator-placeholder-textures/archive.md`](slices/S-3-placeholder-textures/archive.md) |
| [Step 4](slices/S-4-interesting-textures/tasks.md) | [`zone-generator-interesting-textures/archive.md`](slices/S-4-interesting-textures/archive.md) |
| [Step 8](slices/S-8-room-walls/tasks.md) | [`zone-generator-room-walls/archive.md`](slices/S-8-room-walls/archive.md) |
| [Step 11](slices/S-11-room-decor/tasks.md) | [`zone-generator-room-decor/archive.md`](slices/S-11-room-decor/archive.md) |
| [Step 15](slices/S-15-decor-rules/tasks.md) | [`zone-generator-decor-rules/archive.md`](slices/S-15-decor-rules/archive.md) |
| [Step 21](slices/S-21-cave/tasks.md) | [`zone-generator-cave/archive.md`](slices/S-21-cave/archive.md) |
| Steps [23](slices/S-23-winding-tunnels/tasks.md), [24](slices/S-24-flooded-rooms/tasks.md), [25](slices/S-25-winding-routes/tasks.md), [26](slices/S-26-winding-control/tasks.md) and [29](slices/S-29-cave-clumps/tasks.md) | [`winding-tunnels`](slices/S-23-winding-tunnels/archive.md), [`flooded-rooms`](slices/S-24-flooded-rooms/archive.md), [`winding-routes`](slices/S-25-winding-routes/archive.md), [`winding-control`](slices/S-26-winding-control/archive.md), [`cave-clumps`](slices/S-29-cave-clumps/archive.md) |

## Settled (don't relitigate)

- voxel ≈ 12 u matches Classic–PoP triangle size (~12–14 u median edge).
- No bespoke trained mesh model for the core.
- Grid-and-rule-tile rooms read as modern roguelike; not used.
- Classic–PoP is the default look; later-era art is opt-in at most.
- The order textures are made in is the art pipeline's call, not this project's. The materials research is input for it (2026-12-24, [P-5-263](OPEN.md#p-5-263)).
- A dais marks a zone's few important rooms. In a temple or a tomb the most important rooms keep one and the other shrines and ritual chambers have one only now and then (2026-12-24, [P-5-351](OPEN.md#p-5-351)).
- An update of [`packs/painted_all/`](../../../packs/painted_all/SOURCE.md) that holds only pictures the owner accepted in the art pipeline is committed and pushed without asking each time. The pack is still read before it is published, and anything in an update other than accepted pictures (a picture not yet accepted, code, a change to another pack or to a default build) still needs asking (2026-12-23).
- Where no painted picture exists, a build draws our own generated textures, the recipes. That holds for a theme, a city and a wilderness once the Kenney pack goes; no other pack stands in for it (2026-12-25).
- Every theme has its own materials. The five that share the plain `dungeon_*` picture set (corrupted sanctum, mine delve, warren, war city, and a build with no theme) each get their own in their theme file, as work after re-architecture phase 4d ends (2026-12-23, [P-5-407](OPEN.md#p-5-407)).
