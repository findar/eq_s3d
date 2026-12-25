# 3 — A corpus case says what it is there for

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-492-Req-4](../requirements.md#s-492-req-4): the corpus ([`scripts/equiv.py`](../../../../../../scripts/equiv.py)) covers a list of things a build can have. Each case names what it alone brings in words (`why`); nothing checks that it still does. Two are known to say more than they hold, checked on 2026-12-25: `dungeon_junction` still has its two halls that cross at one square, but the walk gate, which its `why` says refuses it, lets it through; and `dungeon_warren` has its pit ramps but no one-way drop.

## Done when
- [ ] `Case` has `holds`: names of things its build must have, each a small function over the build's spec, sidecar and scene, in one table with a line saying what it looks for. Every case of the full list has at least one, and they say in code what its `why` says in words.
- [ ] `Case` has `refused`: the gate that must refuse this build, for a case that is there for its refusal. Without it, a build that fails the walk gate or the format gate is an error.
- [ ] `record` writes nothing for a case that lacks what it holds, or whose gates don't say what the case says; it prints which and why, and exits 1. `check` reports the same as a difference.
- [ ] Every case is checked once: `python scripts/heavy.py run -- python scripts/equiv.py check --jobs 6`. Two are put right in words alone, with no new record, since `why` is not part of one: `dungeon_junction` gets the crossing check (`generators.routing.junctions(spec)`) and no `refused`, and its `why` drops the refusal; `dungeon_warren` gets the pit-ramp check and its `why` drops the one-way drop, which `dungeon_vaulted` holds (two of them: give that case a drop check). If any other case lacks what its `why` says, stop and report it: the lead picks its new seed.
- [ ] Nothing under `tests/fixtures/equiv/` changes. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] `tests/test_equiv.py`: a case that lacks what it holds isn't recorded; a refused build isn't recorded without `refused`, and is with it; every case names something. No new build: hand it a made-up result.
- [ ] The docstring's "Recorded in ..." part describes both fields.
- [ ] **In a commit of its own: the heavy-run lock is first come, first served.** Today everyone who waits asks again every five seconds and whoever asks at the right moment gets it: on 2026-12-25 a finished branch's tests waited 45 minutes while eight later runs went before them. `run` in [`scripts/heavy.py`](../../../../../../scripts/heavy.py) puts a ticket in a folder beside the lock (`heavy.queue/`, named by the time it came and its process), holds an OS lock on it as it does on `heavy.lock`, and only tries for the lock when no older ticket is held; a ticket nobody holds is a dead run's and is removed. `status` lists who waits, in order. A run started by the older script still works beside it.
- [ ] `tests/test_heavy.py` (new), in under five seconds and with a lock folder of its own (never the real one): three runs that come one after another start in that order; a run that dies while it waits doesn't hold up the next.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- A check must read the build, not the plan: a plan that asks for water and gets none is what this is for.
- Run the checks inside `run_case`, while the build's folder is there. A `server` case has only the files it wrote, so read its spec and sidecar from them.
- Hand the result back under a key that `diff` and `save` both leave out: no record gains a field, and `holds` and `refused` stay out of `Case.inputs()`, or all 47 records differ.
- Don't change how anything is hashed: every record must stay byte for byte as it is.
- Other steps re-record the corpus this week (S-489, S-493): merge master before the last check.

## Result
