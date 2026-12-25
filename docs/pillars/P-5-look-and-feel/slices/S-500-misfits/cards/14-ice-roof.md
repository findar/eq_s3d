# 14 — The picked roof, in the pack

Index entry: [`tasks.md`](../tasks.md) task 14. The art pipeline's session releases the picture onto a branch of this repository; the lead merges it.

## Goal
[S-500-Req-9](../requirements.md#s-500-req-9), with the [picked](13-ice-pick.md) picture. No code: [`packed.find`](../../../../../../generators/textures/packed.py) takes a named picture before it falls back to the wall's.

## Done when
- [ ] `packs/painted_all/` holds `ice_ceiling.png`, its line in `pack.toml`, its place in the ledger and the new commit in `SOURCE.md`. `python scripts/pack_ledger.py packs/painted_all` finds nothing stale. No other picture changes.
- [ ] `tests/test_pack_textures.py`: over every committed pack, no picture that `packed.find` gives for a natural set's roof runs one way (`coh` at most 0.45; the ice's 0.61 fails before this task, the nine others score 0.38 or less).
- [ ] `python scripts/equiv.py check` names only builds with an ice keep in them, and those are recorded again in the same `Behaviour:` commit.
- [ ] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- `release` empties the folder it writes to, `SOURCE.md` and `spare/` with it: release to a folder of its own and copy over.

## Result
