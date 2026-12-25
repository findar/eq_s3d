# 3 — Rail feet and the ledge slit

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-489-Req-5](../requirements.md#s-489-req-5): the two small leftovers ([`design.md`](../design.md#what-is-left-after-both-fixes)) are closed, so that the check finds nothing in the twelve zones: the open underside of a stair-rail post whose foot hangs over the sloping parapet, and the slit along the ledge of a dropped corridor.

## Done when
- [ ] The cause of each is traced to a function and named in the commit body before the fix. The posts are already traced: `_rail_posts` in `generators/mesh/bridges.py` draws a post's four sides and no underside, down to the lowest floor under it, so on a slope the high side of its foot hangs open. The slit, in the fortress's `corr_13`, is still there with sills and doorway linings switched off.
- [ ] The check of [task 1](01-check.md) finds no gap in any of the twelve zones, rebuilt as in [task 2](02-doorways.md), and none sees out.
- [ ] A test in `tests/test_closed.py` holds each: a stair with rails on a slope, and a ledge with a drop of 7 u.
- [ ] At most 12 more triangles a stair. The walk gate passes on all twelve.
- [ ] Re-recorded, listed and explained as in task 2. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock. Gate and full: lead batch.

## Pitfalls
- A closed foot must not become something to stand on or catch on: the walk gate reads it.
- `rail_clear` is the invisible barrier between posts, not a face to close against. The check leaves it out on a build and not on an archive read back, so judge the scene a build makes: the wizard's lair then has 10 open feet, not 9, and the tomb 3, not 1 ([decision 2](../archive.md#decisions)).
- Running a post down past the slope closes its foot with no new triangle; a cap adds two a post.
- If either needs a change outside `_rail_posts`, `generators/mesh/stairs.py` and `generators/mesh/passage/`, stop and say so.

## Result
