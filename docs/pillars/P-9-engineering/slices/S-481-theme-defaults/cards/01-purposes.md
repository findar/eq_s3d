# 1 — The purposes file names its default, and the loader gives it

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-481-Req-1](../requirements.md#s-481-req-1) and [S-481-Req-5](../requirements.md#s-481-req-5): [`rules/rooms/purposes.toml`](../../../../../../rules/rooms/purposes.toml) gains `default = "fortress"`; `parse_purposes` and `Purposes` in [`generators/purposes.py`](../../../../../../generators/purposes.py) take it and give a theme with no table the default's room types under the theme's own name; the template describes the field ([`design.md`](../design.md#the-default-in-the-purposes-file)). The script that proves tasks 1 and 2 is written here. `generators/semantics.py` is not edited: its plain read takes `[purposes]` only and does not see the new key. On the step branch `agent/s481`. One `Move:` commit.

## Done when
- [ ] `F:\Dev Projects\eq_s3d-scratch\s481\tables.py` writes, as text, each name of [`design.md`](../design.md#no-build-changes)'s table but the last, in order and again sorted. It is run on this branch before any file is edited: `before.txt`. `python tables.py --compare before.txt <out.txt>` exits 1 unless every section is the same. Neither is committed; both stay in the scratch folder until task 4.
- [ ] `python -c "from generators.purposes import load_purposes as l; p = l(); print(p.default, len(p.themes), p.kind_types('fortress') == p.kind_types('nobody'), p.theme('nobody').name)"` prints `fortress 12 True nobody` (the name of the asking function is the worker's; say it in the archive).
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_room_purposes.py -q -n 0` passes with no test there edited, and with new ones: a file with a default gives a theme with no table the default's entrance, climax, hub, arc, tint and kinds under its own name; a `[[purpose]]` entry whose `when` names the default theme does not hold for that theme; a `default` that names no table, or is not a string, is refused as `default`; a file with no default still refuses a missing table as `purposes.<theme>` (the case at line 54 stands); the shipped file names a default.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_rule_registry.py tests/test_rule_templates.py tests/test_rule_schema.py tests/test_rule_forms.py -q -n 0` passes: `default` is in [`rules/_templates/purposes.toml`](../../../../../../rules/_templates/purposes.toml) with a type, a `kind` and help, and `purposes`'s help no longer says every theme needs an entry.
- [ ] `python tables.py` after the edit, compared with `before.txt`: every section the same. The commit body gives the comparison's last line.
- [ ] `python -c "import generators.purposes"`, `python -c "import generators.semantics"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python scripts/check_parts.py` passes with no new line under `violations`.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" (this slice's own entries) says what was settled: the key, what the loader refuses, the new names on `Purposes`.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- TOML reads a top-level key only above the first table header. `default` goes above `[purposes.fortress]`, with its comment; the file's header comment gains a line for it. Below a header it becomes that table's key and the loader refuses it there.
- `default` names a theme; it is not a table of `[purposes]`. A `[purposes.default]` table would become a Purpose in `semantics.ARCHETYPES` and join every District draw ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 3).
- `Purposes.themes` stays the file's own tables: 12 for the shipped file. The default is given when a theme is asked for, not by filling the map, so no list of themes is needed.
- `climaxes` (line 139) is built from the file's tables; the default adds no type to it.
- A file with no default behaves as today, message for message: the tests' `_base` data names none.
- `generators/purposes.py` imports `ai.schema`; don't add an import of `ai.themes` or of `generators.semantics` at its top (`load_purposes` imports `semantics` inside the function, as now).
- The name check `name not in VALID_DUNGEON_THEMES` for a `[purposes.<name>]` table stays: step 6 widens the list.
- Before you start, `git fetch origin` and `git log --oneline master..origin/master -- rules/ generators/rule_registry.py`: another session has changed the format of `rules/` before. If a format change is there, stop and tell the lead.
- If the corpus differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Big files go under `F:\Dev Projects\eq_s3d-scratch\`.

## Result
✔ 68150765 · quick 6060 passed; gate and full: lead batch
