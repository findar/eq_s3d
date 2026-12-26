# 3 — A corpus case says what it is there for

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-492-Req-4](../requirements.md#s-492-req-4): the corpus ([`scripts/equiv.py`](../../../../../../scripts/equiv.py)) covers a list of things a build can have. Each case names what it alone brings in words (`why`); nothing checks that it still does. Two are known to say more than they hold, checked on 2026-12-25: `dungeon_junction` still has its two halls that cross at one square, but the walk gate, which its `why` says refuses it, lets it through; and `dungeon_warren` has its pit ramps but no one-way drop.

## Done when
- [ ] `Case` has `holds`: names of things its build must have, each a small function over the build's spec, sidecar and scene, in one table with a line saying what it looks for. Every case of the full list has at least one, and they say in code what its `why` says in words.
- [x] `Case` has `refused`: the gate that must refuse this build, for a case that is there for its refusal. Without it, a build that fails the walk gate or the format gate is an error.
- [x] `record` writes nothing for a case that lacks what it holds, or whose gates don't say what the case says; it prints which and why, and exits 1. `check` reports the same as a difference.
- [x] Every case is checked once: `python scripts/heavy.py run -- python scripts/equiv.py check --jobs 6`. Two are put right in words alone, with no new record, since `why` is not part of one: `dungeon_junction` gets the crossing check (`generators.routing.junctions(spec)`) and no `refused`, and its `why` drops the refusal; `dungeon_warren` gets the pit-ramp check and its `why` drops the one-way drop, which `dungeon_vaulted` holds (two of them: give that case a drop check). If any other case lacks what its `why` says, stop and report it: the lead picks its new seed.
- [x] Nothing under `tests/fixtures/equiv/` changes. `python scripts/check_commits.py master..HEAD` is clean.
- [x] `tests/test_equiv.py`: a case that lacks what it holds isn't recorded; a refused build isn't recorded without `refused`, and is with it; every case names something. No new build: hand it a made-up result.
- [x] The docstring's "Recorded in ..." part describes both fields.
- [x] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- A check must read the build, not the plan: a plan that asks for water and gets none is what this is for.
- Run the checks inside `run_case`, while the build's folder is there. A `server` case has only the files it wrote, so read its spec and sidecar from them.
- Hand the result back under a key that `diff` and `save` both leave out: no record gains a field, and `holds` and `refused` stay out of `Case.inputs()`, or all 47 records differ.
- Don't change how anything is hashed: every record must stay byte for byte as it is.
- Other steps re-record the corpus this week (S-489, S-493): merge master before the last check.

## Result
606281cd · 47 of 47 the same; quick 6503 passed, 7 xfailed. Open (first line): `districts_switchback` has no switchback stair and `generate_dungeon` no redraw; each needs a new seed, then its check (`switchback_stair`, `quality_redraw`) in `holds`.
