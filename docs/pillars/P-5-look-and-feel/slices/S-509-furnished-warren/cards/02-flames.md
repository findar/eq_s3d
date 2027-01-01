# 2 — Flames that add light and flicker

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-509-Req-2](../requirements.md#s-509-req-2). A flame of a pack's model burns as the classic game's do.

## What there is
The pipeline's models wear a flame on two crossed cards whose material says, in its glTF extras, `eq.shader` (`AddAlpha_MPLBasicA.fx`), `frames` (the loop's pictures by name) and `frame_ms`. The reader drops extras and takes only the first picture; the EverQuest export lays the flame over what is behind it (`Alpha_MaxCB1.fx`). Liquids already carry a loop through the scene, both exports and the page.

## Done when
- [x] The reader takes the shader and the loop, checks both as it checks everything else of a strange file, and refuses a wrong one in words.
- [x] The scene says that a material adds, in its own words, not by a shader's name. The EverQuest export writes the adding shader and the loop, as stock does; the glTF export and the preview carry both, and the page draws them so.
- [x] A light with such a flame gets one lamp, inside the flame, and none for a second time.
- [x] A test with a small model made in the test; the corpus and pins re-recorded only where a flame is in the build.
- [x] Looked at on the page: a pipeline torch and brazier (copied to scratch, never committed) in front of a dark and a light wall, each turned.

## Pitfalls
- How the client shows it is not seen: say so in the Result.
- A reader that knows none of it must still show a still flame.

## Result

✔ 8caddb2fa · 1249 passed, 10 xfailed; equiv 48 of 48 the same. Looked at on the page; how the RoF2 client shows it is not seen. gate and full: lead batch
