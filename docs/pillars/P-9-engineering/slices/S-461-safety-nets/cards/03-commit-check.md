# 3 — The commit check

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-461-Req-3](../requirements.md#s-461-req-3). One rule, two callers: a `commit-msg` hook a tracked installer sets up, and `check_commits.py <range>` for the lead.

## Done when
- [x] `python -m pytest tests/test_check_commits.py -q` passes, on a throwaway repo: a fixture change with `Move:` or no prefix fails, with `Behaviour:` passes; a merge commit's own changes are read too.
- [x] `python scripts/install_hooks.py` leaves an existing hook it didn't write alone and says so.
- [x] quick tier ✔; gate and full: lead batch.

## Pitfalls
- Worktrees share one `.git/hooks`: the hook must run the checkout it is called from.
- The desktop app also has its own commit-message check; don't replace it.

## Result
✔ 85558663 · quick ✔ 6133 passed (7 known failures); gate and full: lead batch
