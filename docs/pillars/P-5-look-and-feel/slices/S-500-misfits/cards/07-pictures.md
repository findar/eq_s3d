# 7 — The picked colours, painted

Index entry: [`tasks.md`](../tasks.md) task 7. The art pipeline's session does this in its own repository, `procedural-asset-pipeline`; the lead sends it one request, once task 6 has landed, and merges what comes back.

## Goal
The [picks of task 5](05-pick.md), painted, in place of our own generated pictures ([S-500-Req-4](../requirements.md#s-500-req-4)).

## Done when
- [ ] The picked floors and frames, painted or recoloured to task 6's briefs, with [task 10's](10-rock.md) joints. The pale veins of a marble must not turn pink: change its lightness, not its colours.
- [ ] The owner accepts them in one round, each laid out four by four and in a room, old beside new.
- [ ] The pack is released to a folder of its own and copied over (`release` empties the folder it writes to, SOURCE.md with it), with its ledger and the new commit in [`SOURCE.md`](../../../../../../packs/painted_all/SOURCE.md). `python scripts/pack_ledger.py packs/painted_all` finds nothing stale.

## Pitfalls
- A brief that hasn't changed is not painted again unless `make` is told `--again`.

## Result
Dropped 2026-12-25: a build draws the picks as the sheets showed them, with nothing painted ([decision 10](../archive.md#decisions))
