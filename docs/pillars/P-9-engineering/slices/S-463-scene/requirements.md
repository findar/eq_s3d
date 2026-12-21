# Requirements — S-463 The scene at the build's edge (roadmap step 463)

> **STATUS: roadmap step 463, in flight.** Opened 2026-12-21 at master `aa814a6b` by the lead.
> Serves: Priority 0; G-4
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-3 Usable in RoF2 and EQEmu](../../../P-3-rof2-eqemu/PLAN.md).

## Introduction

[Phase 3](../../../../REARCHITECTURE.md#phase-3-the-scene-at-the-builds-edge) of the re-architecture. Today a build goes straight from the generator's `TerFile` to an EverQuest archive, and everything after it (the walk gate, the maps, the preview) reads EverQuest files. This step puts a neutral scene between them. The archive is then one export of the scene and a glTF for game engines is another. No generator internals change, and every archive stays byte for byte what it is today.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-463-req-1"></a>S-463-Req-1 | A build makes a scene (meshes, materials, models, instances, lights, volumes, markers) that saves to a file and loads back equal, without regenerating | [P-3-Req-4](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-4) |
| <a id="s-463-req-2"></a>S-463-Req-2 | Every `.eqg` entry is written from the scene alone, byte for byte as before, over the full corpus | [P-3-Req-4](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-4) |
| <a id="s-463-req-3"></a>S-463-Req-3 | A build exports as glTF: Y up, metres, textures, lights, a collision mesh Godot's stock importer takes, and named volumes and markers. It passes the Khronos validator | [P-3-Req-4](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-4) |
| <a id="s-463-req-4"></a>S-463-Req-4 | The walk gate and the map files read the scene, not the archive, and give the same verdicts and files over the full corpus | [P-3-Req-2](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-2) |
| <a id="s-463-req-5"></a>S-463-Req-5 | The browser preview and the sidecar are written from the scene, outside `core/` | [P-3-Req-4](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-4) |

## Not in this step

- Any change inside the generators, or to a `TerFile` they hand each other.
- Models copied from an EverQuest install in the glTF export: left out until phase 4b.
- The values a build writes back into its spec (safe point, ladders, liquid looks, texel densities): phase 7.
