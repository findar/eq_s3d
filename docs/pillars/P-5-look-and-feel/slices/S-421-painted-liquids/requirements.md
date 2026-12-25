# Requirements — S-421 Painted liquids (roadmap step 421)

> **STATUS: roadmap step 421, done 2026-12-25; the looks passed on 2026-12-15.** Drafted 2026-12-12 by an agent, on the user, 2026-12-12: "ok the lava texture work turned out good. let's do it for a myriad of other liquids." The step number may need moving at integration.
> Decisions: [`archive.md`](archive.md). Pillar: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 419 painted lava in the pack's liquid style and flipped its frames. This step paints the zone's other open liquids the same way: each liquid has its own properties (how thick it is, how fast it churns and falls, how it lights, what floats on it), a pool form and a falling form, and a zone draws its water and slime as the liquid its type and theme call for.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-421-req-1"></a>S-421-Req-1 | `painters.liquids` paints every liquid as a seamless 8-frame loop at the pack's 64 px, in a pool form and a falling form; thick liquids fall at under half of water's speed | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-421-req-2"></a>S-421-Req-2 | A zone's water (`liquid_water`) and slime (`liquid_slime`) keep their material names but take the texture `liquid_<look>.dds` of the liquid their zone calls for (`liquid_looks`): a city's sewer water, open country's lake water, a dungeon's by its archetype; a hand-set texture is kept | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-421-req-3"></a>S-421-Req-3 | A water column's pillar and pour are drawn in its water's falling form (`liquid_waterfall`, `liquid_<look>_fall.dds`) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-421-req-4"></a>S-421-Req-4 | Each loop flips at its liquid's own pace: the `.eqg`'s `<stem>.txt` and the GLB's `extras.frames` carry its ms; the preview keeps a painted water's loop instead of its procedural ripple, and draws it sharp | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-421-req-5"></a>S-421-Req-5 | A clear liquid (`clarity` > 0: lake, sea, swamp water, icy water, hot spring, moonwell, fountain, holy water, ectoplasm, mana) is see-through: every frame's DDS carries an alpha, `255 * (1 - clarity)` in the dark troughs up to 255 on its crests, foam and glints, in 4 flat steps, which the zone water's `Alpha_MaxCB1.fx` blends by; the GLB preview's water carries the same alpha at full factor. A pool is a little more solid than its fall (`clarity` 0.2 to 0.35 on a pool, `fall_clarity` 0.35 to 0.55 on a fall; lake water's fall is 0.5), since standing water reads more opaque than a thin falling sheet. Every other liquid stays solid (alpha 255) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
