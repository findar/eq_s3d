# Painted dungeon textures (procedural-asset-pipeline)

Pictures made for this project by the owner's own art pipeline. Please don't edit the `.png` files
by hand: a picture is painted again in the pipeline, accepted there, and the pack is released here
whole.

| | |
|---|---|
| What | 49 wall, floor, ceiling, door frame, carved band, carved panel, rough wall and doorway pictures for the twelve dungeon themes, 256 pixels a side |
| Author | Andrew Hodge |
| Licence | MIT |
| Made with | [procedural-asset-pipeline](https://github.com/findar/procedural-asset-pipeline) at `cf365d9`, from this project's theme briefs ([`docs/BRIEF_FORMAT.md`](../../docs/BRIEF_FORMAT.md)); plain material slabs painted by Stable Diffusion XL base 1.0 on the owner's machine, then cut, lit and laid by the pipeline's own code |
| Accepted | 2026-12-23, by the owner, from the pipeline's contact sheets |

[`ledger.json`](ledger.json) says, for each picture, the brief it answers (a fingerprint of the
slot, its tile size and its layout), the seed and method it was made with, and when it was
accepted. A picture whose brief has since changed is stale and is painted again.

Not in the pack yet: the fortress floor and the tomb ceiling (their themes are changing), the
tomb's trims and bone walls, and liquids. Five themes (corrupted sanctum, mine delve, warren, war
city, and no theme) share the plain `dungeon_` pictures.

No build reads this folder yet: a build reads a pack only when `EQ_S3D_PACKS` names it.
