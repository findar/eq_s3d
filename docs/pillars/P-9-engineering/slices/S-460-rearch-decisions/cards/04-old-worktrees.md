# 4 — HUMAN: the old worktrees may go

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
**Type: human. Agents never tick this.** Three worktrees under `.claude/worktrees/` date from 2026-10-31 and were not made by the helper script. All their commits are on master. One (`m2-11-release-452f52`) also holds its own generated test builds in `output/`, which git does not track, so deleting it loses them.

## Done when
- [x] The owner says whether the three worktrees and the merged `claude/m2-*` branches may be deleted, and whether the stash and the remote branch `agent/s419-painted-lava` may go too.

## Pitfalls
- Deleting the untracked builds can't be undone.

## Result
✔ passed 2026-12-21: all of them may go; deleted the same day
