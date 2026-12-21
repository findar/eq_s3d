# 9 — A fresh session checks the phase

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
A session that did none of the work checks [phase 3's "Done when"](../../../../../REARCHITECTURE.md#phase-3-the-scene-at-the-builds-edge) itself.

## Done when
- [x] Each clause has its command and result in [`archive.md`](../archive.md) "Notes"; the batch gate and full runs are green or their failures are the known ones.

## Pitfalls
- It doesn't take the workers' reports as proof.

## Result
✔ `2c6acec9` · every clause holds but the owner's Godot look (task 8). The check found two holes in the gate at `7f808db7`; the fixes are checked again ([archive](../archive.md#the-fixes-checked-again)). Corpus 57 of 57 at `7f808db7`; gate and full over the fix: lead batch
