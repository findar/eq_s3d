# 1 — The brief reads a theme's colours from its file

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-486-Req-1](../requirements.md#s-486-req-1), [S-486-Req-2](../requirements.md#s-486-req-2) and [S-486-Req-5](../requirements.md#s-486-req-5): `colours` in [`generators/theme_brief.py`](../../../../../../generators/theme_brief.py) takes a theme's colours, words and where they hold from its file through [`ai/themes.py`](../../../../../../ai/themes.py), not from `semantics.PURPOSE_PALETTES` and `semantics._THEME_PALETTES` ([`design.md`](../design.md#the-read)). [`docs/BRIEF_FORMAT.md`](../../../../../BRIEF_FORMAT.md) says where the two fields come from now. On the step branch `agent/s486`. One `Move:` commit; no file under `tests/fixtures/` is edited.

## Done when
- [ ] Before any edit, the brief as it is: `python scripts/texture_brief.py --theme <theme> --seeds 1 --output "F:\Dev Projects\eq_s3d-scratch\s486\before\<theme>"` for each of the 12 themes (`python -c "from ai.themes import themes; print(' '.join(t.name for t in themes()))"`), and once with no `--theme` (`...\before\none`).
- [ ] `colours(theme)` finds the theme among `ai.themes.themes()` by name. `colours` holds every role the file lists, in the order of `ai.themes.ROLES`, each `{"rgb": [r, g, b], "words": ...}`; `colours_hold` is the file's `colours_hold`; `faded` is the floor and the wall at levels 1 and 2, as before. A theme with no colours, a name no file has, and no theme each give `{}`, `""` and `{}`.
- [ ] `git grep -n "PURPOSE_PALETTES\|_THEME_PALETTES" generators/theme_brief.py` finds nothing, in code or in the module's docstring. `light` is as it was (`semantics.PURPOSE_LIGHTS`, `semantics.purpose_light`).
- [ ] The same bytes, all 13: the same 13 commands written to `...\s486\after\`, then `python -c "import filecmp,pathlib; b=pathlib.Path(r'F:\Dev Projects\eq_s3d-scratch\s486\before'); [print(d.name, filecmp.cmp(d/'brief.json', b.parent/'after'/d.name/'brief.json', shallow=False)) for d in sorted(b.iterdir())]"` prints `True` 13 times. The commit body says so, and names the four themes whose colours hold in multi-District zones only.
- [ ] The fixture, value for value: `python scripts/heavy.py run -- python -m pytest tests/test_theme_brief.py -q -n 0` passes (it is a `slow` test; the quick tier does not run it), and `git status --short tests/fixtures/` is empty.
- [ ] It can fail: in a scratch run, with `colours_hold` returned as the other value, the same test fails naming `brief.json: colours_hold`. Say how it was shown in the commit body; the scratch change is not committed.
- [ ] `python scripts/check_parts.py` exits 0 with no new recorded line, and `git diff master -- scripts/parts.toml` is empty.
- [ ] `docs/BRIEF_FORMAT.md`: the "From" of `colours` and `colours_hold` names the theme's file (`rules/themes/<theme>.toml`, read by `ai/themes.py`); `colours` says it holds each role the file lists, the floor and the wall in every shipped theme today; the line under "What the brief doesn't promise" about colour roles the code doesn't read says they come when a file lists them. No other row changes. `python scripts/check_links.py` is clean.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" says: what the brief reads from the file and what it still takes from `semantics` (the fade, the light) and why; that `colours` gives every role the file lists; how "unchanged between step 1 and step 8" was held.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch. The scratch folder is deleted.

## Pitfalls
- **If a value differs, stop and tell the lead.** The proof of this step is that nothing moves. Don't refresh the fixture: another session owns it ([step 482](../../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)), and a refresh here would hide the very thing the test is for.
- A `Colour` of `ai.themes` is `(rgb, words)` with `rgb` a tuple of three whole numbers; `_colour` already turns it into a list. Keep the key order `rgb`, `words`.
- The order of roles is `ai.themes.ROLES`' (floor, then wall), not the file's own: a file that writes its wall first must still give the bytes the brief gives today.
- `ai.themes.themes()` is kept for the process and holds the themes of `EQ_S3D_THEMES` too. Don't read the folder again, and don't clear its cache.
- Keep `from generators import semantics` inside the functions that use it, as the module does: `semantics` is slow to load and the brief's import stays light.
- `faded`'s words start `"<level>, faded: "`; the level names come from `semantics.VARIANTS`. Don't write them out.
- [`tests/test_theme_files.py`](../../../../../../tests/test_theme_files.py) holds the palette tables to the files (line 309). It is [step 485](../../S-485-theme-checks/requirements.md#held-files)'s and is not edited; the tables stay, since builds read them.
- `--seeds 1` is enough for the before and after: `colours` does not depend on the plans. The test still writes the tomb's at 8.
- If the art session's colour commit lands on master while this task runs, nothing here changes: the test compares the tree's code with the tree's fixture. Merge master only when the lead says.
- If the corpus differs, the cause is not this task (no module a build loads is edited): stop and report.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Scratch files go under `F:\Dev Projects\eq_s3d-scratch\s486\`.

## Result
✔ 113d2e08 · quick ✔ 6105 passed; gate and full: lead batch
