# Archive — S-141 Site band split

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The site-band sweep's pieces are dealt to every worker first (`spread` marker): the band test 1077.6 s to under 72.5 s, full run 1750 to 1785 s (noise) | `b3a6b90d` |

## Decisions

1. **Site band split is step 141** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The sweep was already split; its pieces were scheduled badly** (task 1). `test_built_zones`
   (48 pieces) sat in one worker's first worksteal batch, whose tail (the band test) an idle
   worker took early and then built 63 of 80 Normal zones serially. `@pytest.mark.spread`
   (conftest section 5) deals the pieces to the head of every worker's batch; the band test
   builds 0 and takes under 72.5 s (was 1077.6 s). Same 5842 tests and asserts.
3. **The full run's wall did not drop** (1749.6 -> 1784.9 s, alone under the lock): it is
   bound by total worker time, not by this test.

## Follow-ups
- **The full run is bound by total worker time** (task 1): with the band test fixed, 1785 s at
  12 workers; the new single longest test is `test_shafts::test_a_shaft_is_never_the_only_way`
  (563 s). Cutting the wall needs less work (build cost), not reordering.
