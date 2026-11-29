# 14 — Giant dungeons build in time

Index entry: `tasks.md` task 14. Requirement 7. Added 2026-11-28. The user: "if we are seeing common issues on what is causing longer build times in giant dungeons, we should consider how to optimize"

## Finding (task 7, master `417eff8`)
- A giant 30-room outdoor dungeon takes 77-152 s per attempt (median 127 s, five runs alone; task 4 measured
  119.6 s). An attempt over 120 s leaves no retry inside the 240 s budget.
- Giant and dragon plans are the big ones everywhere: task 4's host hill (radius 2019 u at 12 rooms), the tallest
  Levels and Tunnels, and task 13's extra layout tries toward the flank.

## Done when
- [ ] Profile first, on master after task 13: giant and dragon outdoor dungeons at 12 and 30 rooms, and a giant
      dungeon (districts on and off), seeds 1-5 each, alone. Time per phase (plan and its tries, layout, geometry,
      terrain and Mouth, Sites, gate, map files, GLB, write) in the first commit's body, with the top costs named.
- [ ] Fix the top costs at their root (vectorise, build once, cache what's read twice, don't lay out a try whose
      result can't win), output byte-identical unless a change is argued in the commit body.
- [ ] The bar: a giant or dragon 30-room outdoor dungeon's worst attempt at most 120 s, alone, seeds 1-10, so a
      retry fits in 240 s; the median of every case profiled drops.
- [ ] Gate sweeps and bands at master's count or better; quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- Never reintroduce a per-voxel or per-cell Python loop ([lessons-learned](../../../../../../.kiro/steering/lessons-learned.md), "opensimplex was the bottleneck").
- Timing on a shared machine moves up to 2x (task 7): measure alone, repeat, report ranges.

## Result
✔ 9e10828 · 4650 passed (full), 750 gate, 3353 quick · giant/dragon 30 worst 33.3 s over seeds 1-10, byte-identical
