# 2 — Every look a room's roles can pick, and a look registered as a build does

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-486-Req-3](../requirements.md#s-486-req-3) and [S-486-Req-5](../requirements.md#s-486-req-5): [`generators/materials.py`](../../../../../../generators/materials.py) gains `choices_for(spec, room, rules=None)` and `register_look(spec, look, surface, race)` ([`design.md`](../design.md#every-look-a-role-can-pick)); [`tests/test_tag_materials.py`](../../../../../../tests/test_tag_materials.py) gains their tests. No build calls either, so no build changes. On the step branch `agent/s486`. One `Move:` commit.

## Done when
- [ ] `choices_for(spec, room, rules=None)` gives, for each surface the room asks a role for, every look the role could pick there, in the role's order: `Role.choices` with the same facts `looks_for` builds. A room with a look of its own gives that look alone for each surface; a room that asks for nothing gives `{}`. For every room, the look `looks_for` gives a surface is one of `choices_for`'s for it.
- [ ] `register_look(spec, look, surface, race)` registers in `spec.materials` what `apply_tag_materials` registers for a room that took the look on that surface (the look's material, and for a wall its `trim` and `cap`; a `base` that is a texture set too, a `base` of `dungeon` nothing), points no room at them, and returns the names it added. A surface the look leaves out adds nothing.
- [ ] A test holds the two against a build's own: for the shipped rules and a tomb zone with an ossuary, each of the four bone looks registered by `register_look` on a zone that did not pick it gives materials whose name, colour, description and shader equal those `apply_tag_materials` registers in a zone that did (pick each by trying seeds, or by a role of one look in a made-up rule file, as the file's other tests do).
- [ ] A test holds `choices_for` on made-up rules: a role of three looks gives all three; a `by` row that holds for the room's theme gives its looks and not the role's own; a District-scoped role gives the same choices in each District; a room's own look wins.
- [ ] A check on the shipped rules, as a test: for every role with more than one look, no look's wall takes a doorway frame of its own (`door_frame(<its wall>) == ""`) and none takes carved tiles (its recipe has no `frieze` or `panel`, or the look has a `cap`). Its docstring says why: the brief does not make those for a wall no plan drew ([`design.md`](../design.md#what-is-still-missed)), so a look that would need them must be seen. The commit body lists the roles and looks it covered.
- [ ] If `apply_tag_materials` or `looks_for` is rewritten on the new functions, the order in which materials enter `spec.materials` is the same as before. If that can't be kept, leave both as they are and add the two functions beside them.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_tag_materials.py -q -n 0 --durations=5` passes; the new tests build no zone through the pipeline, are not marked `slow` or `gate`, and each takes under 10 s.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" says what the two functions give, and what a look not drawn does not get (its wall's frame and carved tiles).
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- This module is loaded by every build. The corpus is the judge of any line of `apply_tag_materials`, `looks_for`, `_material` or `_set_material` that changes: if the fast corpus differs, undo the rewrite and add the functions beside them. Never re-record.
- `spec.materials` keeps the order materials were added in, and that order reaches a build's bytes. `register_look` is for a caller outside a build; don't call it from one.
- `_material` names a palette look's material by the zone type and the race (`texture_set`), and takes the zone's race where the room's has the same scale. Pass the race as `apply_tag_materials` does (`room_race(spec, room) or ""`).
- `Role.choices(facts)` picks the most specific `by` row; the facts are the room's (`room_facts` with its own tags, `own_tags`). Build them once, in one place both `looks_for` and `choices_for` use.
- `_pick` is a hash of the seed, the role and the scope; don't change what it hashes.
- A look of a role with one choice is its only choice: `choices_for` gives it, and the caller finds it already registered.
- No shared build is used and none is added: these tests make a small `ZoneSpec` by hand, as the file's other tests do.
- `generators/materials.py` is held by no phase. If the change needs a file phase 5 holds, stop and say so.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): "A move out of `geometry` stops a test's patch reaching the moved code" (if a test patches `_pick`, patch the module that reads it and prove the patch is seen); commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 1dbb199e · quick ✔ 6105 passed; gate and full: lead batch
