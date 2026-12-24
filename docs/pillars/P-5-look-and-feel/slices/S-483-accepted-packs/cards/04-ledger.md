# 4 — The staleness check

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-483-Req-5](../requirements.md#s-483-req-5): `python scripts/pack_ledger.py <pack folder>` and its test, as [`design.md`](../design.md), "The staleness check", says. The script reads the pack's `ledger.json` and `pack.toml`, makes each picture's hash again from the themes as they are now, prints one line a picture (`fresh`, `stale`, `unasked`, and for the cheap half `changed file`, `not in the manifest`, `not in the ledger`) and exits 1 unless every picture is fresh. `--quick` runs the cheap half alone.

Write the hash's recipe into [`docs/BRIEF_FORMAT.md`](../../../../../BRIEF_FORMAT.md) (a section "The ledger of an accepted pack"): the parts, their order, the length prefix, and that a change to `slots.json`'s fields changes every fingerprint. Add to [`packs/painted_all/SOURCE.md`](../../../../../../packs/painted_all/SOURCE.md) how a stale picture is cleared: the pack is released again, or the picture is taken out (its file, its `[textures]` line, its ledger entry) in the commit that changed the material; the test is never loosened.

No file a build reads is touched.

## Done when
- [ ] `python scripts/pack_ledger.py packs/painted_all --quick` exits 0, and `python scripts/heavy.py run -- python scripts/pack_ledger.py packs/painted_all` exits 0 with every picture `fresh`.
- [ ] `python -m pytest tests/test_pack_ledger.py -q -m "not slow"` passes: the cheap half on the committed pack; and on a copy in `tmp_path`, a picture with one pixel changed is a `changed file`, a ledger entry with no manifest line is `not in the manifest`, a manifest line with no ledger entry is `not in the ledger`.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_pack_ledger.py -q` passes, with the `slow` test: every picture of every committed pack that has a ledger is `fresh`; and on a copy of the pack whose ledger has one fingerprint altered, that picture alone is `stale` and the message names it and says how it is cleared (the words of `SOURCE.md`, not "update the test").
- [ ] The commit body lists, for no theme and each theme, the seed at which its last pack picture was first named over 24 seeds, and the `SEEDS` chosen. The slice's `archive.md` "Decisions" gets one line: the largest seed and the constant.
- [ ] `python scripts/check_links.py` and `python scripts/lint.py` are clean.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` passes.

## Pitfalls
- The hash is the pipeline's, byte for byte: SHA-256 over the parts in order, each preceded by its length as 8 bytes, little end first; the slot as `json.dumps(entry, sort_keys=True)` of the entry as `slots.json` holds it after a round trip through JSON (a tuple becomes a list). Tomb's seven pictures matched this way on 2026-12-23.
- Themes come from `ai.themes.themes()` (their `name`), plus no theme, which the five themes that share the `dungeon_` pictures stand behind. Write no theme's name.
- The brief's default of 8 seeds is too few: the warren and the corrupted sanctum first name a pack picture at seed 12.
- Plans are made in the `procedural` mode with `assign_texel_densities`, as [`scripts/texture_brief.py`](../../../../../../scripts/texture_brief.py) makes them; another mode leaves out carved bands.
- The many-seed draw is read by one test. If a second test needs it, it goes through `shared_results` ([`AGENTS.md`](../../../../../../AGENTS.md), "Reuse a shared build"), and [`tests/conftest.py`](../../../../../../tests/conftest.py) is held by step 484: keep it to one test.
- The hashes are this kind of machine's ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A build's bytes depend on the processor and the system"); the slow test is not for the push run.
- The art session may release the pack again while this runs (52 pictures). Merge master in before the last run; a picture that is stale then is the art session's to clear, not the test's.
- Scratch folders go under `F:\Dev Projects\eq_s3d-scratch` or `tmp_path`, and are deleted when done.

## Result
✔ 10599f90 · quick ✔ 6105 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
