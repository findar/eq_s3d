# 3 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 3.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

420.1 passed, the user, 2026-12-11: "ok that fix worked for the zone" (lava_forge seed 5 exported as arena, `#zone arena` on the local server). 420.2 (a locked door in its doorway) not looked at yet.

420.2 blocked, the user, 2026-12-11: "i don't see any doors in this", then "there is no model for the door in zone" (lava_forge seed 5 with 2 locks, `OBJ_SOLTEMPDOOR101`, whose model lives only in `soltemple_obj.s3d`). Filed as [P-3-33](../../../OPEN.md#p-3-33).

✔ 420.2 passed with test 423.1, the user, 2026-12-12: "ok the door works": the locked doors stand in their doorways. With 420.1, the look passes.
