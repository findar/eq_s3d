# P-3 Usable in RoF2 and EQEmu — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

A generated zone loads in the RoF2 client and can be entered on an EQEmu server. Because the
client's zone list is fixed, a zone is installed by taking over an existing short name; the
tool writes the files named for that zone and a reviewable SQL script, and the user copies them
in by hand.

## Scope

- Binary formats and their round-trips ([`core/`](../../../core): PFS, TER, ZON, EQG, WLD reading).
- The Tier-1 format gate ([`analyzer/rof2check.py`](../../../analyzer/rof2check.py)) in every build.
- Export ([`generators/export.py`](../../../generators/export.py)), the known short-name list ([`analyzer/zonelist.py`](../../../analyzer/zonelist.py)), the
  EQEmu SQL ([`generators/sqlexport.py`](../../../generators/sqlexport.py)), the bundle and `INSTALL.txt`.
- Proof in the client and on a server (manual: step 17's acceptance file, retired in [step 437](../P-9-engineering/slices/S-437-one-look-list/tasks.md) and kept in git history).

## Non-goals

- Writing into the EQ install or applying SQL: always the user's manual step ([ZG-Req-31](../../umbrella/requirements.md#requirement-31-file-system-confinement)).
- An automated in-engine test loop (needs a running server; [umbrella decision 4](../../umbrella/design.md#decisions-made-in-this-revision)).
- NPC spawns and loot ([umbrella decision 4](../../umbrella/design.md#decisions-made-in-this-revision); not wanted, for good: [P-3-7](OPEN.md#p-3-7), [GOALS "Not wanted"](../../../GOALS.md#not-wanted)).

## Requirements

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-3-req-1"></a>P-3-Req-1 | At Export, a build takes over an existing short name | [ZG-Req-8](../../umbrella/requirements.md#requirement-8-export-time-short-name-takeover) | Built ([step 17](slices/S-17-export/tasks.md)): a rename-only copy to `export/<short>/`, 496 known names, `arena` by default |
| <a id="p-3-req-2"></a>P-3-Req-2 | Every build passes the Tier 1 RoF2 format check | [ZG-Req-9](../../umbrella/requirements.md#requirement-9-tier-1-rof2-format-check) | Built ([M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6; [step 17](slices/S-17-export/tasks.md) re-checks every Export): 11 named checks. There is no normal-map check, because there are no normal maps |
| <a id="p-3-req-3"></a>P-3-Req-3 | Tier 2: EQEmu SQL that points the short name's database rows at the zone | [ZG-Req-10](../../umbrella/requirements.md#requirement-10-tier-2-eqemu-sql-export) | Built ([step 17](slices/S-17-export/tasks.md)): `UPDATE zone` (safe point, `underworld`), the `doors` rows replaced, optional spawn cleanup. Two exports were loaded in the game on 2026-11-28; the rest was closed on the owner's word ([P-3-1](OPEN.md#p-3-1)) |
| <a id="p-3-req-4"></a>P-3-Req-4 | Every file reader and writer round-trips | [ZG-Req-11](../../umbrella/requirements.md#requirement-11-format-and-ir-round-trips) | Built ([M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md)'s properties for PFS, the filename CRC, TER, ZON and the ZoneSpec) |

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-3-Req-1](#p-3-req-1) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6 (Build_Name), [step 17](slices/S-17-export/tasks.md) |
| [P-3-Req-2](#p-3-req-2) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6, [step 17](slices/S-17-export/tasks.md), [step 499](../P-9-engineering/slices/S-499-opens-in-both/tasks.md) (three levels built for the client, not walked) |
| [P-3-Req-3](#p-3-req-3) | [step 17](slices/S-17-export/tasks.md) |
| [P-3-Req-4](#p-3-req-4) | pre-spec Phase 1, [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md) |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| Phase 1 (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#phase-1--core-io)) | — | done | (before specs) | PFS read/write with EQ's CRC, TER/ZON serialisers, EQG assembler; WLD reader |
| 17 | [`zone-generator-export`](slices/S-17-export/tasks.md) | done 2026-11-17, acceptance skipped at the user's word | 27 | Export under a known short name, SQL, bundle, `INSTALL.txt` |
| 47 | [`S-47-zone-row`](slices/S-47-zone-row/tasks.md) | done 2026-12-23 | 5 | The zone row's sky, fog, clip planes and `ztype` from stock, by zone type ([P-3-4](OPEN.md#p-3-4)) |
| 55 | [`S-55-door-models`](slices/S-55-door-models/tasks.md) | done 2026-12-23 | 1 merge | Doors use stock models that fit ([P-3-11](OPEN.md#p-3-11)) |
| 84 | [`S-84-zone-row-doors`](slices/S-84-zone-row-doors/tasks.md) | done 2026-12-23 | 4 | The zone row's type, sky and fog; door models (P-3-4, P-3-11) |
| 105 | [`S-105-door-fit`](slices/S-105-door-fit/tasks.md) | done 2026-12-23 | 1 merge | Door choice by shape (P-3-14) |
| 171 | [`S-171-door-width`](slices/S-171-door-width/tasks.md) | done 2026-12-03 | 2 | A door model never scaled far past its width (P-3-14, P-3-15) |
| 173 | [`S-173-theme-doors`](slices/S-173-theme-doors/tasks.md) | done 2026-12-03 | 2 | A wide door per theme (P-3-16) |
| 264 | [`S-264-door-rows`](slices/S-264-door-rows/tasks.md) | done 2026-12-05 | 2 | SQL door rows centred on the cut |
| 305 | [`S-305-zone-row-sky`](slices/S-305-zone-row-sky/tasks.md) | done 2026-12-06 | 2 | Zone row type, sky, fog and clip |
| 307 | [`S-307-mine-door`](slices/S-307-mine-door/tasks.md) | done 2026-12-06 | 2 | A mine's own wide door |
| 341 | [`S-341-climb-and-slick`](slices/S-341-climb-and-slick/tasks.md) | done 2026-12-08 | 2 | How stock marks climbable and slick surfaces (308 look) |
| 420 | [`S-420-server-axes`](slices/S-420-server-axes/tasks.md) | done 2026-12-12 | 4 | The export writes server coordinates with x and y swapped from the mesh, as stock zones are |
| 423 | [`S-423-own-door-model`](slices/S-423-own-door-model/tasks.md) | done 2026-12-12 | 4 | The export builds its own door model and ships it in the zone (P-3-33) |

Also served by: [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md) (round-trip properties; P-9), [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6 (Build_Name naming, the
format gate, output confinement; P-2), [step 2](../P-5-look-and-feel/slices/S-2-wilderness-trees/tasks.md) (`.mod` trees and ZON objects in the archive; P-5),
[step 3](../P-5-look-and-feel/slices/S-3-placeholder-textures/tasks.md) (shader `Opaque_MaxCB1.fx`; P-5), [step 11](../P-5-look-and-feel/slices/S-11-room-decor/tasks.md) (stock Props packed, ZON lights; P-5).

## In-client proof

Two outdoor-dungeon exports were entered in the client on 2026-11-28, and on 2026-12-12 a
`lava_forge` dungeon, whose own doors stood in their doorways and opened
([step 423](slices/S-423-own-door-model/cards/03-look.md)). The other client checks (a city export, the
map window, a hand-renamed export) were not walked one by one: [P-3-1](OPEN.md#p-3-1) and its kin
closed on 2026-12-24 on the owner's word that the export works in the client. The
[first release](../../../GOALS.md#first-release) asks for one level of each theme in the client.
