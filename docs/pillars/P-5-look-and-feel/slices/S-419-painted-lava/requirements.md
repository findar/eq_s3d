# Requirements — S-419 Painted lava (roadmap step 419)

> **STATUS: roadmap step 419, built, look waiting.** Drafted 2026-12-12 at master `4355b050` by an agent, on the user, 2026-12-12: "can you find out everything related to the textures and appropriately work towards those tasks?". The step number may need moving at integration.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Kenney's pack has no lava ([P-5-85](../../OPEN.md#p-5-85)), so a dungeon's lava pool (`liquid_lava`) and wilderness lava (`wild_lava`) draw the labelled debug placeholder in the default texture mode, and that tile ships in the `.eqg`. This step paints both with a recipe painter, the way step 281 painted surfaces the pack lacks.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-419-req-1"></a>S-419-Req-1 | `liquid_lava` and `wild_lava` are painted lava in the pack's liquid style (glowing veins over a molten body drawn from the pack's water picture, repeating at its 64 px and drawn sharp in the preview, coloured from the material's base colour) in the default, `library` and `procedural` modes; `placeholder` mode keeps the labelled tile | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-419-req-2"></a>S-419-Req-2 | The sidecar's Texture_Manifest names the lava entries `procedural`, family `lava`, and the packed DDS is the painted texture, the same bytes in every process | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-419-req-3"></a>S-419-Req-3 | Painted lava flips frames, as stock lava does: a seamless loop of `FRAMES` pictures (`FRAME_MS` ms each), the first the still; the `.eqg` packs the other frames as `<stem>_fNN.dds` and `<stem>.txt` (count, ms, every frame's file), and the preview GLB carries the loop in the material's `extras.frames`, which the viewer flips | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
