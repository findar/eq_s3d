# 3 — A spiral stair for a big climb

Index entry: [`tasks.md`](../tasks.md) task 3. [S-38-Req-2](../requirements.md#s-38-req-2), [S-38-Req-4](../requirements.md#s-38-req-4).

## Goal
A climb too big for its corridor's footprint as a switchback becomes a spiral stair (a newel and treads turning round
it, landings at task 2's interval), chosen where the corridor's room favours it; shapes in stock's shares (task 1).

## Done when
- [ ] A spiral stair shape in `geometry.py`, chosen by climb and footprint (rule in the commit body), walkable by the
      agent (headroom over every tread, risers under the 3 u step).
- [ ] Shape shares over the task 2 sweep within stock's shares, or argued; every stair passes the gate.
- [ ] Byte changes named; quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- Headroom: a spiral's upper turn passes over its lower; the gate's headroom check ([P-2-1](../../../OPEN.md#p-2-1)) does
  not look over ordinary faces, so test headroom directly.

## Result
✔ 5adb2f7b · quick ✔ 3574 passed (on decd10fd); gate and full: lead batch
