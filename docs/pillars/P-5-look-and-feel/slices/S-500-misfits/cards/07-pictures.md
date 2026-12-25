# 7 — The pictures, from the art pipeline

Index entry: [`tasks.md`](../tasks.md) task 7. The art pipeline's session does this in its own repository, `procedural-asset-pipeline`; the lead sends it one request, once task 6 has landed, and merges what comes back.

## Goal
[S-500-Req-5](../requirements.md#s-500-req-5), [S-500-Req-6](../requirements.md#s-500-req-6), and the picked colours painted.

## Done when
- [ ] **Joints, in the code.** `run_brief.fit_look` moves a picture's mean colour by adding, so grey joints turn blue. The colour is scaled instead, first in its loop, and `assemble.cut` gives the grout the hue of the stone. Tried on six pictures on 2026-12-25: joints come out in the stone's hue, contrast and mean on target.
- [ ] **Joints, in the seven accepted pictures**: `dungeon_floor`, `fortress_floor`, `ice_floor`, `lava_floor`, `wizard_lair_wall`, `wizard_lair_doorframe_wall`, `wizard_lair_panel_wall` (those task 6 has not replaced; the wizard's lair's stones keep their colours). A small command gives the joints the stone's own darker shade and leaves every stone as it is; the ledger keeps the brief's fingerprint and says what was done.
- [ ] **The rock.** One painting, whose crack slants one way, is `cave_wall`, `cave_floor`, `lava_wall`, `lava_rock_floor`, `ice_rock_floor`, `dungeon_ceiling`, `dungeon_rock_wall`, `dungeon_rock_floor` and `water_rock_wall`. Paint one without a direction, and more than one if it can be had, so that a floor and the wall over it are not the same picture. A picture is judged finished, laid out four by four on a floor, a wall and a roof: the pipeline's own repeat score is not enough, since pictures under its limit still show.
- [ ] **Black pits** in `fortress_wall` (row 142, column 93; row 187, column 2) and larger ones in `fortress_doorframe_wall`: gone. Count them with the picture's edges joined, or a pit cut by an edge is missed.
- [ ] **The picks** of [task 5](05-pick.md), painted or recoloured to task 6's briefs. The pale veins of a marble must not turn pink: change its lightness, not its colours.
- [ ] The owner accepts them all in one round, each laid out four by four and in a room, old beside new.
- [ ] The pack is released to a folder of its own and copied over (`release` empties the folder it writes to, SOURCE.md with it), with its ledger and the new commit in [`SOURCE.md`](../../../../../../packs/painted_all/SOURCE.md). `python scripts/pack_ledger.py packs/painted_all` finds nothing stale.
- [ ] `tests/test_pack_textures.py`, over every committed pack: in a laid picture the joints are no further than 8 from the stone in colour (Lab, a and b), as 95 of 100 real ones are. It fails on master for the seven.

## Pitfalls
- A brief that hasn't changed is not painted again unless `make` is told `--again`.

## Result
