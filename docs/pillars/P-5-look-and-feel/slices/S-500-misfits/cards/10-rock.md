# 10 — Rock without a mark, and joints without blue

Index entry: [`tasks.md`](../tasks.md) task 10. The art pipeline's session does this in its own repository, `procedural-asset-pipeline`; the lead merges what comes back. Nothing here waits for the owner's colour picks, so it can start before tasks 4 to 6.

## Goal
[S-500-Req-5](../requirements.md#s-500-req-5), [S-500-Req-6](../requirements.md#s-500-req-6) and [S-500-Req-7](../requirements.md#s-500-req-7).

## Done when
**The rock that repeats**
- [ ] One painting, whose crack slants one way, is `cave_wall`, `cave_floor`, `lava_wall`, `lava_rock_floor`, `ice_rock_floor`, `dungeon_ceiling`, `dungeon_rock_wall`, `dungeon_rock_floor` and `water_rock_wall`. They are painted again from a slab of even grain and pits: no direction, no crevice, no diagonal (`style.json`, `slabs.cave_rock`). At least two different paintings, so that a floor and the wall over it are not the same picture.
- [ ] The pipeline measures the mark and tries again while it is too strong: `peak` (how far the picture's lightness, blurred by a 24th of its side, gets from its mean, as a share of the mean) times `coh` (how much its fine edges run one way, 0 to 1, by the structure tensor). Today's nine score 0.28 to 0.43. Of 22 rock pictures of the real game the highest is 0.138 and the middle one 0.039. The limit is 0.15. A slab that fails four times is reported, not kept. `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\repeats\measure.py` has the measure.
- [ ] Each is judged by eye too, finished and laid out four by four on a floor, a wall and a roof: a picture under the limit may still show where it repeats.

**Solid rock for four themes**
- [ ] `fortress_rock_wall`, `fortress_rock_floor`, `temple_rock_wall`, `tomb_rock_wall` and `wizard_lair_rock_wall`: solid rock in the theme's own colours, under the same limit, no stones and no mortar. Five candidates for each theme; the fortress's floor goes with its wall's pick. Each is shown in a room, beside the theme's laid wall.

**Joints**
- [ ] In the code: `run_brief.fit_look` moves a picture's mean colour by adding, so grey joints turn blue. The colour is scaled instead, first in its loop, and `assemble.cut` gives the grout the hue of the stone. Tried on six pictures on 2026-12-25: joints come out in the stone's hue, contrast and mean on target.
- [ ] In the seven accepted pictures `dungeon_floor`, `fortress_floor`, `ice_floor`, `lava_floor`, `wizard_lair_wall`, `wizard_lair_doorframe_wall` and `wizard_lair_panel_wall`: a small command gives the joints the stone's own darker shade and leaves every stone as it is. The ledger keeps the brief's fingerprint and says what was done.
- [ ] The black pits in `fortress_wall` (row 142, column 93; row 187, column 2) and the larger ones in `fortress_doorframe_wall` are gone. Count them with the picture's edges joined, or a pit cut by an edge is missed.

**In the pack**
- [ ] The owner picks the four rocks and accepts the rest in one round, old beside new.
- [ ] The pack is released to a folder of its own and copied over (`release` empties the folder it writes to, SOURCE.md with it), with its ledger and the new commit in [`SOURCE.md`](../../../../../../packs/painted_all/SOURCE.md). `python scripts/pack_ledger.py packs/painted_all` finds nothing stale.
- [ ] `tests/test_pack_textures.py`, over every committed pack: no rock picture's mark is over 0.2, which fails on nine today; and in a laid picture the joints are no further than 8 from the stone in colour (Lab, a and b), as 95 of 100 real ones are, which fails on seven. Only the part of the difference that lies across the stone's own hue counts, so a joint that is a stronger shade of its stone passes (the sunken ruin's floor, the wizard's lair's); for a stone that is nearly grey (under 4 from it), and for a joint of the opposite hue, all of it counts.

## Pitfalls
- Classic EverQuest rock is dark, quiet and low in detail. A rock whose every boulder can be counted is the fault this card mends.
- A brief that hasn't changed is not painted again unless `make` is told `--again`.
- The wizard's lair's stones keep their colours; only their joints change.

## Result
