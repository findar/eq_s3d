# 4 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 4.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

2026-12-06, seed 31337: the grass and dirt blend looks good; dirt and grass into mountain rock looks bad. 268.1's grass-to-dry-grass passed; its grass-to-rock failed ([step 321](../../S-321-mountain-blend/tasks.md)). 268.2 and 268.3 not looked at yet. Stays open until step 321's look.

✘ 268.2 failed in part 2026-12-08: some spots show sharp texture edges (the image, seed 224 size small: the river bank's mud meets green grass in hard square steps). Fix: [step 367](../../S-367-green-dirt-corner/tasks.md). 268.3 not looked at yet.

✘ 268.3 failed in part 2026-12-08: most spots look fine, a few don't (five images, seed 31337 size small, default textures: green grass meets dry grass and dirt along hard square cell edges). Fix: [step 367](../../S-367-green-dirt-corner/tasks.md).

~ dropped 2026-12-21: replaced by steps 367, 321 and 334, passed.
