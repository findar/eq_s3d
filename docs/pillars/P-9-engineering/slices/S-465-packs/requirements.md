# Requirements — S-465 Props from asset packs (roadmap step 465)

> **STATUS: roadmap step 465, in flight.** Opened 2026-12-21 by the lead.
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-3 Usable in RoF2 and EQEmu](../../../P-3-rof2-eqemu/PLAN.md).

## Introduction

[Phase 4b](../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs) of the re-architecture. Today a room's Props and its stock doors are models copied out of an EverQuest install, so a build depends on the machine it runs on, the browser page can't make them, and a glTF export has to leave them out. This step reads Props from asset packs instead: a folder with a manifest and glTF models. The stock import, its catalogue and every use a build made of the install then go.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-465-req-1"></a>S-465-Req-1 | A pack is a folder with a manifest (name, source, author, licence, whether it may be committed, each model's facts) and glTF files, and loads into scene models in plain Python, in the browser page too | [P-3-Req-4](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-4) |
| <a id="s-465-req-2"></a>S-465-Req-2 | `scripts/check_pack.py` refuses a pack the tool can't use or that has no licence, and `--recipes` names each recipe line no loaded model can fill | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-465-req-3"></a>S-465-Req-3 | A committed fixture pack, made by a script, fills every recipe line, so decor runs whole in the corpus and in CI | [P-9-Req-8](../../PLAN.md#p-9-req-8) |
| <a id="s-465-req-4"></a>S-465-Req-4 | Decor places pack models, and they export whole: in the `.eqg`, the preview and the glTF | [P-3-Req-4](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-4) |
| <a id="s-465-req-5"></a>S-465-Req-5 | No build reads an EverQuest install: the same seed and packs give the same zone on a machine without one | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Not in this step

- A real pack: the owner sources those, and how one reads is a look for content work.
- Texture sheets in packs: phase 4c.
- Splitting the builder or moving decor onto the scene: phase 5.
