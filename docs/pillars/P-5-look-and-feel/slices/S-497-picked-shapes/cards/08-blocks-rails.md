# 8 — Five styles of block and platform, and five rails, to pick from

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-497-Req-4](../requirements.md#s-497-req-4) for the blocks and platforms that stand in rooms and for rails, drawn as [the boulders](01-boulders.md) were: `candidates/boulders.py` and its sheet are the pattern.

## Done when
- [x] **Five styles of mason's work**, in `candidates/blocks.py`, each drawn as a block and as a platform with its steps, so that one pick settles both. They differ in kind: for example a slab that overhangs a plain body on a foot course; two tiers, the upper smaller; sides that lean in under a moulded cap; a frame of dressed corner stones round a plain panel; a low wall of large blocks under a flat coping.
- [x] **The block** is built from a plinth's floor outline (square, eight-sided or uneven, 6 to 18 u across) and its height (3 to 12 u). It keeps the outline at the floor, keeps a level top a prop can stand on, and has at most 44 triangles.
- [x] **The platform** is built from a dais's outline (4 to 20 corners, 30 to 140 u long), its height (5 or 8 u) and its steps (three or more, each at most 2 u high, on one side). Its edge can be seen from below and from on top: a course of another stone along the top's edge, a lip, or both. Nobody may trip on it or fall short of it: the top stays level to its edge, nothing stands out by more than 0.5 u, and each step keeps its height and depth.
- [x] Neither shows a wall's picture, or any picture cut off part way up a stone. A step's front shows whole stones: its picture is sized to its height.
- [x] On paving, whatever the walls are, both wear dressed stone, the kind the door frame wears. In a room whose floor is rock they are hewn from it: say how each of the five looks there, and leave out any that makes no sense.
- [x] **Rails**, in `candidates/rails.py`: five, each for both places, over a stairwell (`_well_rail` in `generators/mesh/bridges.py`, with its slope) and along a bridge (`_add_bridge_span` in `generators/mesh/passage/bridge.py`, a sheet with no thickness today). For example dressed stone with no joint across a post; timber posts and a beam; a low wall under a coping; iron bars; rough posts of the cave's rock. The height a player can't step over stays as it is, and so does the clear panel that stops a body at the gaps.
- [x] Each drawn in the same places, from the same point a player can stand at ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)). Styles: a wizard's lair hall, a lava forge (rock walls, paved floor) and a warren (all rock), the platform from below and from on top of it. Rails: a wizard's lair stairwell, and the warren's bridge at seed 1718275279 (`corr_16` over `room_6`), from where the look saw it: that one was taken for a seam across the wall.
- [x] Two sheets in your scratch folder, six rows each: the five, lettered a to e, and today's.
- [x] Checked as the other shapes were: every outline and slope the twelve random zones hold, no face turned the wrong way, no open edge; the counts are in the commit body.
- [x] Your report says which of each you would pick and why, and which existing picture each wears. One that needs a picture nobody has painted says so.

## Pitfalls
- A picture on a thin part must be sized for it: a post half a unit wide that wears a wall's brick shows slices of joint. That is the fault.
- A plinth's outline is the walk gate's and decor's: nothing may stand out of it at the height of a player's body by more than 0.5 u.
- The door frame's picture is a sheet of strips (`styles/texture_sheet.json`): use one strip, not a cut through several.

## Result

✔ 85b83eb1 · 21 passed (hygiene). Three sheets: platforms and blocks apart, and the hall views in the fortress and tomb, both as the lead asked.
