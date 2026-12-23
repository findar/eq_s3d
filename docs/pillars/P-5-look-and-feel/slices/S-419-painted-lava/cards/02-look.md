# 2 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 2.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

Look at a `lava_forge` dungeon and a wilderness zone with lava in the viewer and, if you like, in the client: does the lava read as lava at its texel density, and is the glow too strong beside the emissive pass?

## Result

✔ passed 2026-12-23 with one failure moved on ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 419.2 passed (the wilderness patch reads as lava); 419.1 failed (the forge's lava is drawn about 3.6 times coarser than the floor beside it), the case [P-5-395](../../../OPEN.md#p-5-395) covers, left for the texture pipeline.
