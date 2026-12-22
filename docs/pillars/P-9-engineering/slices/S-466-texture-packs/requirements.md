# Requirements — S-466 Texture sheets from packs (roadmap step 466)

> **STATUS: roadmap step 466, drafted 2026-12-21 for the lead to open.**
> Serves: Priority 0; G-5, G-1
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-5 Look and feel](../../../P-5-look-and-feel/PLAN.md).

## Introduction

[Phase 4c](../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs) of the re-architecture, the last before the plan's first stopping point. Texture art will come as sheets, sourced or commissioned, in the same asset packs as Props ([step 465](../S-465-packs/tasks.md)). The texture sheet ([`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json)) already says what art a build can take, and `scripts/texture_brief.py` writes the brief an artist works from. Nothing reads that art back: the only art on disk a build reads is one folder named in code, Kenney's pictures under `assets/textures/kenney-retro-fantasy/`, with the tables that pick from it ([`generators/textures/library.py`](../../../../../generators/textures/library.py)).

This step lets a pack carry texture images, checks each against its slot, draws a material from a pack image where a pack has one, and turns the Kenney folder into the first pack. With no pack that carries sheets, every build is the same bytes as before.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-466-req-1"></a>S-466-Req-1 | A pack's manifest lists texture images by the brief's material names, each with its slot, under the same licence and source as its models. It names a liquid's frames and a material's wear variants. A pack may hold textures and no models | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-466-req-2"></a>S-466-Req-2 | `scripts/check_pack.py` refuses an image that doesn't fit its slot: the wrong slot for its material, the wrong size for the slot's layout, a side that isn't a power of two, or over the size cap. The texture sheet stays whole | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-466-req-3"></a>S-466-Req-3 | A build draws a material from a pack image where a pack it reads has one, and in the `.eqg` and the `.glb` alike; every other material is drawn as before | [P-5-Req-3](../../../P-5-look-and-feel/PLAN.md#p-5-req-3) |
| <a id="s-466-req-4"></a>S-466-Req-4 | The Kenney library is a pack: its folder and its pick tables live in its manifest, not in `generators/textures/`, and every build comes out byte for byte as before | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-466-req-5"></a>S-466-Req-5 | A build with no pack that carries sheets is unchanged, so the corpus is not re-recorded in this step | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its tasks edit these (the lead names them in [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture", at integration):
`generators/textures/factory.py`, `generators/textures/library.py`, `generators/builder.py`, `packs/`, `scripts/check_pack.py`, `rules/packs.toml`, `assets/textures/kenney-retro-fantasy/`.

## Not in this step

- Real art: the owner sources or commissions it, and how a sheet reads is a look for content work.
- Edge layers and state as its own axis: content work ([phase 9](../../../../REARCHITECTURE.md#phase-9-content-work-resumes)), built on this.
- Providers returning pixels through the whole chain: the builder still holds DDS until [phase 5](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) splits it (see [`design.md`](design.md)).
- A pack chosen in the page: the page builds with the fixture pack and the library pack, as now.
