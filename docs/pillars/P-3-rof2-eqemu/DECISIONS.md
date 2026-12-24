# P-3 Usable in RoF2 and EQEmu — decisions

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Umbrella decision numbers link to the umbrella design's
[Decisions Made in This Revision](../../umbrella/design.md#decisions-made-in-this-revision).

## Umbrella decisions

| # | Decision | In short |
|---|---|---|
| [4](../../umbrella/design.md#decisions-made-in-this-revision) | "RoF2-usable" has two tiers | Tier 1 an automated format check; Tier 2 minimal SQL plus a manual in-engine smoke load; spawns, loot and an automated in-engine loop are out |
| [15](../../umbrella/design.md#decisions-made-in-this-revision) | Short-name takeover is the install model | RoF2's zone list is client-side, so a zone takes over an existing short name, `arena` by default |
| [16](../../umbrella/design.md#decisions-made-in-this-revision) | SQL updates the target's existing rows | `UPDATE zone … WHERE short_name`, replace its `doors`, optional spawn cleanup; never a new zone row |
| [20](../../umbrella/design.md#decisions-made-in-this-revision) | Target short name is chosen at Export, never at generation | Builds are named by their Build_Name; Export is a rename-only copy. Rejected: prompt detection (it mistakes `arena`, `hole`, `bazaar` for zone names) |
| [36](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 17](slices/S-17-export/tasks.md) delivers [M6](../../umbrella/design.md#delivery-plan)'s export | (A1) rows are addressed by short name, with no zone id; (A2) the bundled list is the install's names; (A3) a Gate's door stands across the doorway nearest the lock |

## Slice decisions

| Slice | Where |
|---|---|
| [Step 17](slices/S-17-export/tasks.md) | [`zone-generator-export/archive.md`](slices/S-17-export/archive.md) "Decisions" (among them [step 17 decision 5](slices/S-17-export/archive.md#decisions), what the zone row sets, and [step 17 decision 9](slices/S-17-export/archive.md#decisions), the door heading) |
| [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6 | [`zone-generator-m1-controls-traversability/design.md`](../P-2-traversable/slices/S-M1-controls-traversability/design.md) [Format_Checker](../P-2-traversable/slices/S-M1-controls-traversability/design.md#format_checker-analyzerrof2checkpy-new) and [Build_Name naming](../P-2-traversable/slices/S-M1-controls-traversability/design.md#build_name-artifact-naming-generatorsbuilderpy-coreeqgpy) |

## Settled (don't relitigate)

- Doors are runtime records (EQEmu `doors`), produced by the SQL, never baked into the mesh.
- The tool writes only under `output/`; installing is manual and reversible (back up first).
- EQG collision is per triangle; no binary space partitioning (BSP) tree is needed.
- The tool makes no creatures, loot or spawn data. A build says what each room suits; it places nothing (2026-12-24, [GOALS "Not wanted"](../../../GOALS.md#not-wanted), [P-3-7](OPEN.md#p-3-7)). "Spawn data" there means creature spawns only. Two things stay: the player's spawn point a build places (the Spawn, written to the zone row as its safe point), and the SQL export's optional delete of the target zone's stock spawn rows.
- No EverQuest art in an export, ever. An old build that still holds `stock_` models is refused by the EverQuest Export, which says to build it again (2026-12-24, [P-3-8](OPEN.md#p-3-8); the refusal is [P-3-35](OPEN.md#p-3-35), built in `84dc8743`: [DESIGN "Export"](DESIGN.md#export)). The glTF export does not refuse such a build: it goes on leaving those models out and counting them (`left_out`).
- No `.s3d` output: `.eqg` is enough ([GOALS "Not wanted"](../../../GOALS.md#not-wanted); [P-3-9](OPEN.md#p-3-9) closed 2026-12-24).
