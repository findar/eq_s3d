# 14 — The picks, in the pack

Index entry: [`tasks.md`](../tasks.md) task 14. The art pipeline's session releases the pictures onto a branch of this repository; the lead merges it.

## Goal
[S-500-Req-9](../requirements.md#s-500-req-9) and [S-500-Req-10](../requirements.md#s-500-req-10), with the [picks](13-quiet-pick.md). No code: [`packed.find`](../../../../../../generators/textures/packed.py) takes a named picture before it falls back to the wall's.

## Done when
- [ ] The pipeline's own setting (`aim`) holds the picked strength, so later pictures come out alike. `docs/FINDINGS.md` there says what the numbers by wall area are, and that the twelve pictures of 2026-12-22 were not a fair sample.
- [ ] `packs/painted_all/` holds the new `ice_wall.png`, `ice_ceiling.png` with its line in `pack.toml`, and every laid, carved and bone picture refitted to the picked strength with its stones and joints where they were. `spare/` too. The ledger and `SOURCE.md` say so, and `python scripts/pack_ledger.py packs/painted_all` finds nothing stale.
- [ ] `tests/test_pack_textures.py`, over every committed pack: no picture's contrast is more than 1.5 over the picked strength; and no picture that `packed.find` gives for a natural set's roof runs one way (`coh` at most 0.45). Today's ice fails both, and most laid pictures the first.
- [ ] [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json): the open question on aiming at the middle of the band is answered in the style guide's words, with the strength as a number. No picture's fingerprint moves.
- [ ] `python scripts/equiv.py check`: every difference is a picture's; the cases are recorded again in the same `Behaviour:` commit.
- [ ] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- `release` empties the folder it writes to, `SOURCE.md` and `spare/` with it: release to a folder of its own and copy over.
- Refit from the accepted picture, not from a picture already refitted: each pass loses colours.
- Lowering the contrast lifts joints that were nearly black, and their colour noise then shows as red. Give dark pixels the hue of the stone round them, as the sheet did.
- Fine detail falls with contrast (at 7.4 it is 2.6, where real walls have 3.4). If the pick is near the real middle, fit the two apart.
- The temple's new sandstone floor starts at a contrast of 7.0. If the pick is b or c, it stays as it is.
- Clouded ice and soft folds are made by a rule that is only a scratch script today. If one is picked, the rule goes into the pipeline as a maker first.

## Result
