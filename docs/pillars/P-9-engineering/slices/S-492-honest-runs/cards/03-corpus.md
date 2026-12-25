# 3 — A corpus case says what it is there for

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-492-Req-4](../requirements.md#s-492-req-4): the corpus ([`scripts/equiv.py`](../../../../../../scripts/equiv.py)) covers a list of things a build can have. Each case names what it alone brings in words (`why`); nothing checks that it still does. `dungeon_junction` is there for two halls that cross at one square, and after later layout changes it has no crossing.

## Done when
- [ ] `Case` has `holds`: names of things its build must have, each a small function over the build's spec, sidecar and scene, in one table with a line saying what it looks for. Every case of the full list has at least one, and they say in code what its `why` says in words.
- [ ] `Case` has `refused`: the gate that must refuse this build, for a case that is there for its refusal. Without it, a build that fails the walk gate or the format gate is an error.
- [ ] `record` writes nothing for a case that lacks what it holds, or whose gates don't say what the case says; it prints which and why, and exits 1. `check` reports the same as a difference.
- [ ] Every case is checked once: `python scripts/heavy.py run -- python scripts/equiv.py check --jobs 6`. For each that has lost what it is there for, find the nearest seed or `rooms_seed` that has it, change the case and re-record that case alone. Only `dungeon_junction` is expected; if there are more than two, stop and report them.
- [ ] The re-recorded cases go in a commit of their own that starts `Behaviour:`, whose body says that no build changed, only which build the corpus holds. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] `tests/test_equiv.py`: a case that lacks what it holds isn't recorded; a refused build isn't recorded without `refused`, and is with it; every case names something. No new build: hand it a made-up result.
- [ ] The docstring's "Recorded in ..." part describes both fields.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- A check must read the build, not the plan: a plan that asks for water and gets none is what this is for.
- Other steps re-record the corpus this week (S-488, S-489, S-493). Keep your change to `tests/fixtures/equiv/` to the cases you re-point, and merge master before you finish.
- Don't change how anything is hashed: every other record must stay byte for byte as it is.

## Result
