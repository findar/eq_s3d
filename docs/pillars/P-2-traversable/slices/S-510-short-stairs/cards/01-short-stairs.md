# 1 — Floors nearer together, flights longer

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-510-Req-1](../requirements.md#s-510-req-1), [S-510-Req-2](../requirements.md#s-510-req-2), [S-510-Req-3](../requirements.md#s-510-req-3). A stair costs a player about as much time as a long hallway, not twelve.

## Done when
- [ ] The height between floors comes from the race's body height (40 u for a human's 6 u), never more than today's, and never less than a passage with a Slab over it needs. Both places that set it (`embed.level_height` as the engine reads it, `_stack_for`) agree, and an intruder's own storeys follow the same rule.
- [ ] A room taller than that is left without a room, passage or stair in its space; rooms that clear each other may still stand one over the other.
- [ ] A flight climbs up to 4 body heights. A landing's depth, a riser, a tread and the headroom are as they were.
- [ ] Measured over tomb, cave, warren, temple, mine, ice keep, fortress and war city at seeds 1 to 8, before and after: stairs by shape, the median and p90 of a stair's walk, of its climb and of a level passage's walk, rooms, passages, loops, the zone's size in plan. The median stair is at most 220 u.
- [ ] Walk fails 0, gaps 0 and see-outs 0 over the twelve themes at seeds 1 to 3, and over every body size (`tests/test_race_sizing.py -m ""`).
- [ ] The corpus and pins re-recorded in the `Behaviour:` commit.

## Pitfalls
- A room drawn apart because it no longer fits over another makes hallways longer: the total walking is the measure, not the stairs alone.
- [LESSONS "Bound elevation by the corridor run"](../../../../../LESSONS.md#geometry--fields).

## Result
