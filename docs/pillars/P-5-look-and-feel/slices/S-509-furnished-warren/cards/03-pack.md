# 3 — The accepted pieces as a pack

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-509-Req-3](../requirements.md#s-509-req-3). `packs/painted_props` holds the accepted common pieces and the warren's, written by the pipeline's `deliver`.

## Done when
- [ ] Every model is one the owner accepted; the pack's `SOURCE.md` says what each was made with, and [`CREDITS.md`](../../../../../../CREDITS.md) has its row.
- [ ] Models are `.gltf` files whose pictures lie beside them, each picture once in the pack, so that the page's download grows by little: the pack's size is in the commit, and is under 12 MB.
- [ ] `python scripts/check_pack.py packs/painted_props` finds no fault.
- [ ] No EverQuest art, and no stand-in of ours, is in it.

## Pitfalls
- The pipeline's own tests and its ledger stay true: a delivered piece that changes later shows as stale.

## Result
