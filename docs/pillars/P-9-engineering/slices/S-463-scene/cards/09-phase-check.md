# 9 — A fresh session checks the phase

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
A session that did none of the work checks [phase 3's "Done when"](../../../../../REARCHITECTURE.md#phase-3-the-scene-at-the-builds-edge) itself.

## Done when
- [ ] Each clause has its command and result in [`archive.md`](../archive.md) "Notes"; the batch gate and full runs are green or their failures are the known ones.

## Pitfalls
- It doesn't take the workers' reports as proof.

## Result
✘ not closed: the gate has a regression ([hole 1](../archive.md#the-phase-check-task-9-at-7f808db7)); every other clause holds, Godot waits on the owner. Corpus 57 of 57; gate ✔ 889 passed; full 8226 passed, 1 known flake (P-9-46)
