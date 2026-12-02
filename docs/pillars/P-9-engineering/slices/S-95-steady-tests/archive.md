# Archive — S-95 Steady tests

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The bridge count plans without dressing rooms (13.4 to 4.4 s); the huge-trees timing stays open as P-9-35 | `03ec4953` |
| 2 | The P-2-8 thorough cases pass and are pinned; the outline test's budget scales again, and five outline faults it found at 300 examples are fixed (15 of 15 thorough runs) | `ab43b14d` |

## Decisions

1. **Steady tests is step 95** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The bridge count plans without dressing** (task 1): it monkeypatches `ai.expand._dress_rooms` away; only
   `LayoutGenerator._mark_bridges` sets `bridge`, and the 36 plans' Bridges are identical either way (13.4 s to 4.2 s).
3. **The huge-trees timing is left as it was** (task 1): process CPU time with interleaved none/dense pairs (median of
   three) still failed 3 of 5 runs beside a quick tier. The trees add about 2.2-2.6 CPU s to a 12 s huge build alone;
   under load both builds' CPU time grows about 20% (SMT and clock) and single pairs swing 1.4-3.8 s, so no
   wall-or-CPU difference of two 15 s builds keeps the 3 s bound steady. Not committed; see Follow-ups.
4. **P-2-8's four seeds pass on master** (task 2): raw_navigable 8869712 since `36a6e24d` (the layout redrawn, not a
   seam fix), f4 33757 since `fda9b143`, p3 tent 963196 since `8c54a8cd`, the outline's two cases since `34597c4e`
   and `ab4f5cc3`. All pinned. At 300 examples the outline test found five more faults in `generators/outline.py`
   (the module task 2 owns), fixed in `ab43b14d`: 5 of 578 rough rooms of step 88's set change.

## Follow-ups

- The huge-trees 3 s budget (P-9-35) needs headroom, not a new clock: the trees' cost is `structure_failures` (tree
  Footprints, +1.0-1.8 s loaded), `vegetation_for` (+0.4 s; the grove-centre spacing test is a Python loop over
  every centre, 300k comparisons, vectorised identically in a trial), the GLB node (+0.5 s). A step owning
  `analyzer/footprints.py` and `generators/vegetation/` could cut it, or the user could set the budget.
- `generators/outline.py` changed under step 91's Owns ("the generator module each seed's cause lives in"): merge
  this branch before or with step 91.
