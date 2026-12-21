# 3 — Settle the branches and worktrees

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-460-Req-2](../requirements.md#s-460-req-2). Give every branch, worktree and stash a fate in [`archive.md`](../archive.md), then remove the merged agent ones.

## Done when
- [x] `git branch` lists only `master` and branches the archive's table keeps; `git worktree list` the same.

## Pitfalls
- `scripts/remove-worktree.ps1` only, never a bare `git worktree remove` ([LESSONS](../../../../../../docs/LESSONS.md)).

## Result
✔ 130db146 · three worktrees and seven merged branches removed; the rest wait on task 4
