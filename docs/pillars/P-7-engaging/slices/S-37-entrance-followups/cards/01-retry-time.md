# 1 — The Tunnel retry plans in bounded time

Index entry: [`tasks.md`](../tasks.md) task 1. [S-37-Req-1](../requirements.md#s-37-req-1), [S-37-Req-3](../requirements.md#s-37-req-3). Open item [P-9-21](../../../../P-9-engineering/OPEN.md#p-9-21).

## Goal
A Tunnel past the bar (step 36 decision 4, `plan_dungeon`, `tunnel_run`) finds its short layout without laying out a
wide layout's every later try one by one.

## Finding (step 36 task 4, master `72f1ce9`)
- Giant 30, unpinned job rng 10 (seed 139951793): 80.6 s of planning before a 22 s build (base 6.2 s); worst attempt
  102.8 s against the 120 s budget. Its first layout ran a 618 u cliff opening; the retry found a 107 u Mouth.
- Scripts: `C:\Users\andre\AppData\Local\Temp\claude\7af22c7d9e6a9b7d\2791b50c-1094-440a-81c8-af54bb1532a0\scratchpad\t4\gentime.py` (copy, don't edit).

## Done when
- [ ] Profile that case first (where the 80 s goes: tries laid out, each try's cost); numbers in the commit body.
- [ ] Fix at the root: cheapest first (predict a try's Tunnel run before laying it out, order the tries by it, or stop
      at a try that can't beat the best so far); a plan already under the bar is byte-identical.
- [ ] That case's planning at most 2x base (12.4 s); giant and dragon 30 rooms unpinned rng seeds 1-10 worst attempt
      reported; 0 Tunnels over 380 u at human, giant, dragon x 5, 12, 30 rooms, seeds 1-20 (step 36 task 1's measure).
- [ ] Quick tier; `-m gate` and the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- Don't trade the bar for time: the retry still finds a Tunnel under 380 u wherever one exists.

## Result
✔ 43eb9a3 · 4679 passed
