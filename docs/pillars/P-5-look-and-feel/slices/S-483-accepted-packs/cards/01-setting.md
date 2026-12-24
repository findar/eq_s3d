# 1 — The setting in a build and on the command line

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-483-Req-1](../requirements.md#s-483-req-1), [S-483-Req-2](../requirements.md#s-483-req-2) and the command line's part of [S-483-Req-3](../requirements.md#s-483-req-3). In [`generators/builder.py`](../../../../../../generators/builder.py), beside `pack_folders`: `offered_packs()` and the context manager `asked_pack(name)`, as [`design.md`](../design.md), "The setting", says. In [`main.py`](../../../../../../main.py): `generate --pack <name>`, round the build where `texture_mode` is, saved in the build's `<name>.request.json` as `pack` only when one is asked.

Unasked, `pack_folders()` runs the code it runs today.

## Done when
- [ ] `python -m pytest tests/test_pack_setting.py -q` passes. It shows:
  - `offered_packs()` is `["painted_all"]`, read from the folder (a pack written under a patched home, with `[textures]` and `may_commit = true`, is offered; one with `may_commit = false`, one with no `[textures]` and the fixture pack are not);
  - with nothing asked, `pack_folders()` is the tuple it is on master, with `EQ_S3D_PACKS` blank and with it set; inside `asked_pack("painted_all")` the asked folder is first, and after the `with` the tuple is the old one;
  - `asked_pack("nope")` raises `ValueError` naming `nope` and the offered names;
  - a spec of a wizard lair at seed 1, 12 rooms, made inside `asked_pack("painted_all")` names `wizard_lair_frieze_wall`; made outside, it does not;
  - one small dungeon (a temple, 6 rooms) built inside `asked_pack("painted_all")` has `temple_wall` in its sidecar's Texture_Manifest with `"texture_mode": "pack"` and `"pack": "painted_all"`, and its `.glb` holds that picture's pixels; the same plan built after the `with` has no `pack` entry;
  - `python main.py generate ... --pack painted_all` builds and its `<name>.request.json` has `"pack": "painted_all"`; `--pack nope` exits 2; with no `--pack` the request has no `pack` key.
- [ ] `python -m pytest tests/test_pack_sheet_build.py tests/test_pack_textures.py tests/test_packs.py tests/test_build_order.py tests/test_texture_control.py tests/test_cli_controls.py -q` passes with no test changed.
- [ ] `python scripts/heavy.py run -- python scripts/equiv.py check --fast`: every case the same, nothing recorded again.
- [ ] `python scripts/check_parts.py` and `python scripts/lint.py` are clean.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` passes.

## Pitfalls
- `shelf()` and `pack_sheets()` keep what they loaded by the tuple of folders. Keep the unasked tuple the same object shape as today, so nothing is loaded twice and no key moves.
- The pack has no models; `packs.load` must still take it (a pack of texture art needs no `[models]`). If it does not, stop and say so: [`packs/`](../../../../../../packs) is not in this task's `Owns`.
- A test that patches a name in `builder` must patch the module that reads it ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch").
- The build test needs a zone built with a pack, which no shared build is: say so in the test's opening lines, and build it once for the module. [`tests/conftest.py`](../../../../../../tests/conftest.py) is held by step 484; add nothing there.
- `main.py` and `generators/builder.py` are busy files ([`AGENTS.md`](../../../../../../AGENTS.md), "Parallel agents"): keep each change small.
- Commit message from a file in your worktree ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Environment / tooling").

## Result
✔ 32d471a3 · quick ✔ 6122 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone); `scripts/lint.py` not run (ruff and mypy not installed)
