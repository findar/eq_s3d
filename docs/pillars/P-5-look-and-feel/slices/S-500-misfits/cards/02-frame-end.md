# 2 — A frame stands at the room that wants the door

Index entry: [`tasks.md`](../tasks.md) task 2. Second commit on task 1's branch.

## Goal
[S-500-Req-2](../requirements.md#s-500-req-2). `draw_transition` in [`generators/transitions.py`](../../../../../../generators/transitions.py) takes the "from" end first, or the passage's middle, and never asks which of the two rooms wants a door. So an armoury's door can hang at the storeroom at the other end.

## Done when
- [x] Where one end's room wants a door and the other's doesn't, the frame stands at the end that does. Where that end can't take a frame, the passage keeps the place it has today. Tried on 108 zones (twelve themes, nine seeds): 45 frames before and 45 after, 20 of them moved. Before the branch `elif form == FRAME and (not plain or not differ):`:

  ```python
  elif (form == FRAME and len(ends) == 2 and rules.wants_door(ends[:1]) != rules.wants_door(ends[1:])
        and (wanted := door_at(rules.wants_door(ends[:1]))) is not None
        and not _touches_a_room(cor, wanted, depth, rooms)
        and _lintel(cor, h, wanted.grade * depth) is not None):
      line = wanted
  ```

  `ends` is in from, to order. The branch for the larger race stays first. Write it as a small named function if that reads better.
- [x] `tests/test_transition_rules.py`, both ways round:
  - a straight passage from a storeroom to a vault, one style, has its frame by the vault: its record's `x` is 145, and 55 on master;
  - a stair passage whose wanting end can't take a frame keeps one at its other end.
- [x] The door's record in the sidecar and the map stands at the frame: they read the same `Door_Spot`, so one test holds it. The SQL export hangs a Gate's door at the passage's opening nearest the lock.
- [x] One `Behaviour:` commit; the body lists the cases that moved and why. They may be many: a frame that moves takes its passage's change of look with it.

## Pitfalls
- Where the two rooms' styles differ, the line where the passage's look changes moves with the frame.
- `door_at` turns to the other end where the wanted one is a drop's lower end: that is meant.

## Result

✔ 83648215 · quick ✔ 6495 passed (6491 in the run, four pins re-recorded and run again); gate and full: lead batch
