# 1 — Split the painters' shape code, the same bytes

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-480-Req-1](../requirements.md#s-480-req-1): in `generators/textures/painters/crafted.py`, each bone layout that is only bones (stack, cemented, skulls) stamps its wall in a function of its own, and `bones_wall(params, seed)` returns it. A knuckle cornice's bone ends come from `knuckle_heads`, and the sill's and the cornice's band rows are named constants. The painters call these themselves, with the same generator in the same order.

## Done when
- [ ] A sha256 of every bones picture (four layouts) and every trim picture (fourteen profiles), at six seeds and two colours, taken before the edit, is equal after. The commit body gives the count and the hash of the list.
- [ ] `python -m pytest tests/test_crafted_painters.py -q` passes.
- [ ] `python scripts/material_snapshot.py --check` says unchanged.
- [ ] A `Move:` commit; `python scripts/equiv.py check --fast` passes before it, with no re-record.

## Pitfalls
- No other painter function changes, and nothing a picture is toned with.
- The shelves' boards and posts stay as they are: `bones_wall` gives `None` for them.
- Commit message from a file in your worktree.

## Result

✔ `67082f3d` · 564 pictures the same bytes; `equiv.py check --fast` 38 of 38 the same; 69 passed; quick ✔ with task 2; gate and full: lead batch
