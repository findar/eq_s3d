# 9 — Set stones no longer stand for rock

Index entry: [`tasks.md`](../tasks.md) task 9. Same branch as [step 501](../../S-501-painted-default/tasks.md) task 1, in a commit of its own after it: before that task a missing picture draws the old stock library's, not ours.

## Goal
[S-500-Req-7](../requirements.md#s-500-req-7), the first half. `fortress_rock_wall`, `fortress_rock_floor`, `temple_rock_wall`, `tomb_rock_wall` and `wizard_lair_rock_wall` are painted as rounded stones set in mortar. The generator cuts boulders, steps, pillars and roofs out of these surfaces, as out of solid rock, so they draw our own generated rock until [task 10](10-rock.md) brings a painting. The owner's decision, 2026-12-25 ([archive](../archive.md#decisions), decision 5).

## Done when
- [ ] The five pictures move to `packs/painted_all/spare/`, out of `[textures]` and out of the ledger's list of what a build draws, and [`SOURCE.md`](../../../../../../packs/painted_all/SOURCE.md) says in a sentence what they are: set stones, accepted, kept for walls that are built. `python scripts/check_pack.py packs/painted_all` and `python scripts/pack_ledger.py packs/painted_all` pass. If either can't stand a folder of spares, say what it says and leave the files where they are, out of `[textures]` only.
- [ ] A test: in those four themes a rock wall, a rock floor and a rock roof draw our own recipe, all three the same rock. It fails while the pictures stand for rock.
- [ ] Before and after pictures of a rock room of each of the four, looked at: the same zone, the same place to stand, drawn with [`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md).
- [ ] The corpus and pins that move are re-recorded in the same commit, and the body says which and why.
- [ ] One `Behaviour:` commit.

## Pitfalls
- A roof with no picture of its own takes its wall's (step 493): with the wall's gone, both must reach our recipe and not the plain dungeon ceiling.

## Result

Dropped 2026-12-25: the owner picked the four rocks before [step 501](../../S-501-painted-default/tasks.md) was built, so the painted rock replaces these pictures at once. [Task 10](10-rock.md) keeps the set stones as spares.
