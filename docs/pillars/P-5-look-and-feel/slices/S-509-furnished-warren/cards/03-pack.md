# 3 — The accepted pieces as a pack

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-509-Req-3](../requirements.md#s-509-req-3). `packs/painted_props` holds the accepted common pieces and the warren's, written by the pipeline's `deliver`.

## Done when
- [x] Every model is one the owner accepted; the pack's `SOURCE.md` says what each was made with, and [`CREDITS.md`](../../../../../../CREDITS.md) has its row.
- [x] Models are `.gltf` files whose pictures lie beside them, each picture once in the pack, so that the page's download grows by little: the pack's size is in the commit, and is under 12 MB.
- [x] `python scripts/check_pack.py packs/painted_props` finds no fault.
- [x] No EverQuest art, and no stand-in of ours, is in it.

## Pitfalls
- The pipeline's own tests and its ledger stay true: a delivered piece that changes later shows as stale.

## Result
✔ cd4e610ae and the commit after it · 217 models, 93 pictures, 7.3 MB · quick 7431 passed, 4 failed: all four read the pack's `ledger.json` as a texture pack's; the file is now `props.json` and the four pass alone; gate and full: lead batch
