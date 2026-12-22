# 4 — A fresh session checks the step

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
A session that did none of tasks 1 to 3 checks [S-469-Req-1](../requirements.md#s-469-req-1) to [S-469-Req-6](../requirements.md#s-469-req-6) itself, on master after the step branch's merge, over the step's range (from the merge's first parent to master). Phase 4d does not close here: this is its first stop point.

## Done when
- [x] Each line has its command and result in [`archive.md`](../archive.md) "Notes":
  - the full corpus with no re-record: `python scripts/heavy.py run -- python scripts/equiv.py check`;
  - `python scripts/texture_brief.py --theme tomb --output <scratch>` gives the fixture's four files byte for byte;
  - `python -m pytest tests/test_theme_brief.py -q` passes;
  - every key path in the fixture's `brief.json` and `props.json`, and in `styles/art_style.json`, is in `docs/BRIEF_FORMAT.md`, and every field the doc lists is in them (a scratch script);
  - `styles/art_style.json` against `docs/PROP_STYLE.md` and `docs/PROP_BUDGETS.md`, number by number (a scratch script of your own, not task 1's);
  - `git diff --stat <start>..master` touches none of phase 5's held files nor `generators/semantics.py`;
  - `python scripts/check_parts.py` is clean; `python scripts/check_commits.py <start>..master` finds no bad commit;
  - one merge into master for tasks 1 to 3 (`git log --merges --first-parent <start>..master`);
  - the Pages smoke passes (the Pages workflow on GitHub for the merge).
- [x] The lead's batch gate and full runs are green, or their failures are known ones.

## Pitfalls
- Read `props.json` as an art tool would: pick three kinds and trace each `asked_by` entry back to its line in [`rules/decor/rooms.toml`](../../../../../../rules/decor/rooms.toml) or a layer; a kind the rules never ask a tomb for is a finding.
- Try a race (`--theme warren --race goblin`): `sets` should start with `goblin`, and `decor_layers` hold the race's layers if `themes.toml` gives it any.
- A field task 2 named differently from the design: the doc and the code must agree; fix the doc in this task's commit only if the code is right, else file it for the lead.
- Delete the scratch folder when done.

## Result
✔ c4245ba4 · pre-merge checks in archive Notes (full corpus 47/47); one merge `b9c1ccfe`; Pages run for it passed; lead batch over `b9c1ccfe`: gate 887 passed, full 8253 passed and 5 failed while three worker quick tiers shared the machine (3 MemoryError, 2 timing), all 5 pass alone
