# 1 — The part check fails on a theme's name in code

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-485-Req-1](../requirements.md#s-485-req-1), [S-485-Req-2](../requirements.md#s-485-req-2) and [S-485-Req-5](../requirements.md#s-485-req-5): [`scripts/check_parts.py`](../../../../../../scripts/check_parts.py) gains a second check, for a string constant that is a shipped theme's name ([`design.md`](../design.md#the-check)); [`scripts/parts.toml`](../../../../../../scripts/parts.toml) gains the keys `theme_files` and `theme_also` and the six recorded tables ([`design.md`](../design.md#the-recorded-list)); [`tests/test_check_parts.py`](../../../../../../tests/test_check_parts.py) gains its tests. On the step branch `agent/s485`. One commit with a plain subject, `S-485: ...`: not a `Move:` and not a `Behaviour:` ([`design.md`](../design.md#no-build-changes)).

## Done when
- [ ] The survey is taken again before any edit: a scratch script in `F:\Dev Projects\eq_s3d-scratch\s485\` lists every string constant, docstrings left out, that is a theme's name, in every module of the part map's `folders` and in `main.py`, with file and line. Its answer is [`design.md`](../design.md#a-constant-that-equals-a-themes-name-and-is-something-else)'s ten constants in five modules. One more or fewer is told to the lead before anything is recorded; a new one that is a theme compared by name is a finding, not a line to record.
- [ ] `python scripts/check_parts.py` exits 0 and its output says how many themes it looked for (12), how many recorded names it holds (6 tables, 10 constants) and how many of those are under `generators/`. `python scripts/check_parts.py --list` also prints each recorded name with its lines and its `what`.
- [ ] It fails when it should, each shown on a scratch copy of the tree (`--root`, `--map`) and named in the commit body with the line the check printed: (a) `if theme == "tomb":` added to a module with no recorded line exits 1 and names the module, the name and the line; (b) a fourth `"cave"` in the copy of `generators/layout.py` exits 1 and prints all four lines; (c) one recorded constant taken out exits 1 until its count is lowered; (d) a table with no `what` exits 1; (e) a table for a module or a name that is not there exits 1.
- [ ] It passes when it should, in the same scratch copy: a theme's name in a docstring, in a comment, in a string that is a statement of its own, and inside longer text (`'when = { theme = "temple" }'`) are each no finding; `"tomb cave".split()` is one.
- [ ] `scripts/parts.toml`: `theme_files = "rules/themes"` and `theme_also = ["main.py"]` are top-level keys above the recorded imports' marker, with a comment that says what they are; the six `[[theme_names]]` tables are at the end of the file, each with `module`, `name`, `count` and `what`, under a comment that says the list is written by hand and why. `git diff master -- scripts/parts.toml` shows no other line changed.
- [ ] `--write` and `--record-new` leave the tables as they are: `python scripts/check_parts.py --write` on this branch changes no byte of `scripts/parts.toml` (`git diff --stat` after it is empty for that file).
- [ ] A map with no `theme_files` key gets no theme check: the seven tests that `tests/test_check_parts.py` held before this task pass with their `MAP` text not edited.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_check_parts.py -q -n 0` passes. The new tests use a small made-up tree with its own `themes/` folder (the theme there has a made-up name), and hold: a new constant fails; a recorded one passes; one more than recorded fails; one fewer fails; a table with no `what` fails; a docstring, a comment and longer text pass; a list of names in one string fails; `--write` keeps the tables. None is slow.
- [ ] The script still imports nothing of ours and reads no theme file's contents, only the files' names: `git grep -nE "^(from|import) (ai|generators|core|server|packs|scene|exporters|analyzer)" scripts/check_parts.py` finds nothing.
- [ ] `git grep -nE "\"(fortress|war_city|warren|temple|tomb|wizard_lair|corrupted_sanctum|mine_delve|sunken_ruin|lava_forge|ice_keep|cave)\"" scripts/check_parts.py tests/test_check_parts.py` finds nothing: neither the check nor its tests name a shipped theme.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" (this slice's own entries) says: what counts as a theme's name in code and what does not; the six recorded tables and what each is; that the count is the guard; where the check looks.
- [ ] The commit's subject starts `S-485:`; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch. The scratch folder is deleted.

## Pitfalls
- A `Move:` subject is refused here: `scripts/check_commits.py` rejects a `Move:` that changes `scripts/check_parts.py` (`CHECKERS`). Don't edit `scripts/check_commits.py` to let it through.
- No module under `ai/`, `analyzer/`, `generators/` or any other product folder is edited. The ten constants are recorded, not changed. If one looks like a real test of a theme's name, stop and tell the lead.
- Use `ast`, not a pattern over the text: a pattern can't tell a docstring or a comment from a constant, and the files phase 5 holds name themes in comments.
- A string that is a statement of its own is an `ast.Expr` whose value is a string constant. A docstring is one of those; so is a note under an assignment. Skip both the same way.
- Pieces of an f-string are constants too. Count them as any other; today none is a theme's name.
- Take the names from the folder's file names (`Path.stem`), and don't read the files: the check imports nothing and parses no rule.
- `--root` and `--map` already let a test point the script at a made-up tree. The theme folder is found under `--root`, from the map's `theme_files`.
- `--write` cuts the file at the recorded imports' marker and keeps what follows that list's closing `]` line. Tables at the end are after it. A table placed above the marker would be kept too, but TOML wants top-level keys before the first table: keep the two keys above and the tables at the end.
- TOML: `[[theme_names]]` after `[parts.app]` is a new top-level list of tables, not a child of `parts`.
- The message for a new name says what to do: take the name out, or, if it is a name of something else, add a table with what it is.
- Keep the import check's output as it is: the push run and people read it. The theme lines are added after it.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit; `fullmatch`, not `match` with `^…$`, if a pattern checks a name. Scratch files go under `F:\Dev Projects\eq_s3d-scratch\s485\`.

## Result
✔ 983d23cd · quick ✔ 6096 passed; gate and full: lead batch
