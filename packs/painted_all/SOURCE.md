# Painted dungeon textures (procedural-asset-pipeline)

Pictures made for this project by the owner's own art pipeline. Please don't edit the `.png` files
by hand: a picture is painted again in the pipeline, accepted there, and the pack is released here
whole.

| | |
|---|---|
| What | 77 wall, bone wall, floor, ceiling, cornice, sill, door frame, iron door casing, carved band, carved panel, rough wall and doorway pictures for the twelve dungeon themes, and 22 liquids, 256 pixels a side |
| Author | Andrew Hodge |
| Licence | [PolyForm Noncommercial 1.0.0](../../LICENSE), as the rest of the project. The pictures published here under MIT, up to 2026-12-30, stay under MIT |
| Made with | [procedural-asset-pipeline](https://github.com/findar/procedural-asset-pipeline) at `76944d0`, from this project's theme briefs ([`docs/BRIEF_FORMAT.md`](../../docs/BRIEF_FORMAT.md)); plain material slabs painted by Stable Diffusion XL base 1.0 on the owner's machine, then cut, lit and laid by the pipeline's own code |
| Accepted | 2026-12-23 to 31, by the owner, from the pipeline's contact sheets |

[`ledger.json`](ledger.json) says, for each picture, the brief it answers (a fingerprint of the
slot, its tile size and its layout), the seed and method it was made with, and when it was
accepted. A picture whose brief has since changed is stale and is painted again.

The laid, carved and bone pictures were brought down on 2026-12-25 to the real game's own middle
strength, a contrast of 7.4 (they had about 11.6), with nothing painted again: every stone and joint
is where it was. The ledger's method for each says from what to what. The ice keep's wall and roof
are soft folds of ice drawn by a rule; a painted slab gives only their grain.

The four carved panels of the wizard's lair, the temple, the corrupted sanctum and the tomb had their carving drawn anew by a rule
on 2026-12-31: a crescent, a laurel in a ring, a closed laurel and an urn. No pixel outside the carved field changed.

[`spare/`](spare/) holds five accepted pictures of set stones (the fortress's wall and floor, and the
temple's, tomb's and wizard's lair's walls) that solid rock replaced on 2026-12-25: they are kept
for walls that are built, at the same strength, and neither `pack.toml` nor the ledger names them, so no build draws them.

Thirteen pictures were mended on 2026-12-26 with nothing painted again: ten of rough rock had a dark patch
that showed where the picture repeats, now covered with rock from elsewhere in the same picture, and
three of iron had straight cuts, now joined. The pipeline's `mends.json` says where.

The liquids are lava, slime, blood, bog mud, acid and venom; and dark water, sea water (the pools of the
sunken ruin and of the temple), swamp water, icy water, ectoplasm, mana, void water and mithril, each
of these eight also falling down a shaft. They are loops of 4 (a pool), 8 (lava) or 16 (a fall) still pictures, since the
game can only flip through pictures. Each starts as a painted slab; its colours and its movement are put in by
code. One repeat covers 40 units, the size the owner picked them at. A zone whose water or slime is
another liquid (lake water, holy water) still draws the generator's own. So would the forge's tar: its
look is picked, but no plan drawn so far asks for it.

The mine delve, the warren, the war city and the corrupted sanctum have had pictures of their own since
step 496; before that they shared the plain `dungeon_` ones, which a dungeon of no theme draws. Code
draws some of what shows on them: the coal's faint blue sheen, the scoop marks in the warren's clay,
the war city's rivets and bolts, and the blood in the sanctum's joints.

A dungeon build reads this folder with no setting, after any pack it is asked for and any
`EQ_S3D_PACKS` names (step 501). Cities and wilderness draw what they drew, but
for a slime that follows its theme: an outdoor corrupted sanctum's blood, an outdoor warren's bog mud
and a mine delve city's acid are the pictures here, as in their dungeons.

## A stale picture

`python scripts/pack_ledger.py packs/painted_all` makes each picture's fingerprint again from the
themes as they are now and says which pictures are stale; a test runs it
([`tests/test_pack_ledger.py`](../../tests/test_pack_ledger.py)). When a theme's material changes
on purpose and the check then fails,
the pack is released again from the art pipeline with the picture painted and accepted again, or
the picture is taken out of the pack (its file, its `[textures]` line and its ledger entry) in the
commit that changed the material. The check is never loosened: no fingerprint is typed into the
ledger by hand, and there is no list of pictures allowed to be stale.
