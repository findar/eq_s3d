"""The shape contract (roadmap step 396, S-396-Req-1): what every room Outline must hold.

Stage A of step 394's shape path (its design, "Answers so far"): before a new shape exists,
one contract says what a room's Outline is owed, and a property test
(``tests/test_outline_contract.py``) runs it over every shape, complex, Box size, race height
and door set. A new shape is done when it passes, not when it passes a look.

Each rule is a check the generator or the gate already makes, called here, not a second copy:

``gate``
    The walk gate's own verdict on the room's mesh (``analyzer.traverse.check_outline``): every
    door has a Throat, every Throat reaches the Core, no wall stands across one, the floor walks
    from the Core to each Throat (a 6 u player, 3 u step, 40 degree slope), and no seam is open.
``doors``
    Every door reaches the main floor (``analyzer.traverse.check_features``, the gate's clear
    reading on a 2 u grid, a body 2 u either side of its middle): no door blocked, no two doors
    cut off from each other, and no floor of 64 u^2 or more (``WALLED_OFF``) a door can't reach.
``lip``
    No lip beside a door (steps 355, 386 to 388): the wall lies 0.4 to 2.6 u in from the door's
    plane (``outline.LIP_BAND``) along under 3.5 u of it (``LIP_RUN``) within 22 u of either end
    of the door (``DOOR_REACH``), read as ``outline._door_steps`` reads it (``_lip_run``).
``sliver``
    No sliver of floor (steps 39 and 79): no dead-end finger of floor a body (``LINK_MIN``, 4 u
    across) doesn't fit, 4 u long or more, on the 0.25 u grid (``outline._floor_fingers`` at
    ``SHAVE_RES``, after the shave's own coarse glance).
``narrow``
    The narrowest floor is at least the corridor's width plus a body height (3 H + 1 H,
    ``CLEAR_H``): the floor opened by a disc that wide is one piece meeting every door, so no
    neck, arm or door strip of the room is as thin as the corridor that feeds it. Read on a grid
    of H / 6 (1 u for a 6 u body) with ``outline._raster`` and ``_by_disc``.
``fill``
    The floor is at least ``outline.FILL_FLOOR`` (0.65) of the Box (``Outline.fill``).

A vertical link (a pit, well, shaft or ladder hole: the lead, from the user, "in some cases a
connection might be directly above or below a shape... via a pit or well") reaches a room through
a slot, a Rect of floor (or ceiling) the Outline is drawn round (``draw_outline``'s ``slots``):

``slot_floor``
    The slot lies wholly on the Outline's floor (sampled 0.5 u apart).
``slot_clear``
    No wall comes within 1 H (``CLEAR_H``) of the slot.
``slot_ring``
    The floor less the slot, opened by a body (``LINK_MIN``, 4 u) on the 0.5 u grid, is one
    piece meeting every door: the floor round the slot stays joined.
``slot_neck``
    The floor less the slot still holds ``narrow``: the slot is not in the narrowest part.
``slot_pair``
    Where a pair is built (``check_pair``), the upper room's floor slot and the lower room's
    ceiling slot line up in plan within 0.05 u (the gate's ``OUTLINE_TOL``), each wholly on its
    room's floor.

``check`` returns the breaches, an empty list for a room that holds them all. A Bridge's
ceiling slot (``geometry._bridge_slots``) runs wall to wall by design and is not a slot here.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

import numpy as np
from scipy.ndimage import label

from . import outline as O
from .outline import Door, Outline, Rect
from .semantics import CORRIDOR_HEIGHT_H, CORRIDOR_WIDTH_H, ROOM_HEIGHT_BAND

#: The rules, by name, in the order ``check`` reads them.
RULES: Dict[str, str] = {
    "gate": "the walk gate's outline verdict passes on the room's mesh (check_outline)",
    "doors": "every door reaches the main floor; nothing of 64 u^2 walled off (check_features)",
    "lip": "no wall 0.4-2.6 u in from a door's plane along 3.5 u or more within 22 u of it",
    "sliver": "no dead-end finger of floor a 4 u body doesn't fit, 4 u long or more",
    "narrow": "the narrowest floor is at least the corridor's width (3 H) plus 1 H",
    "fill": "the floor is at least 0.65 of the Box",
    "slot_floor": "a slot lies wholly on the floor",
    "slot_clear": "no wall within 1 H of a slot",
    "slot_ring": "the floor less the slots, opened by a 4 u body, is one piece meeting every door",
    "slot_neck": "the floor less the slots still holds narrow",
    "slot_pair": "a floor slot over a ceiling slot lines up in plan within 0.05 u (check_pair)",
}
#: The clearance past the corridor's width the narrowest floor keeps, in body heights.
CLEAR_H = 1.0
#: The ``narrow`` rule's grid, in body heights (1 u for a 6 u body).
NARROW_RES_H = 1.0 / 6.0


@dataclass(frozen=True)
class Breach:
    rule: str       # a key of ``RULES``
    detail: str

    def __str__(self) -> str:
        return f"{self.rule}: {self.detail}"


def check(outline: Outline, box: Rect, doors: Sequence[Door], body_h: float, *,
          slots: Sequence[Rect] = (), height: Optional[float] = None,
          rules: Sequence[str] = tuple(RULES)) -> List[Breach]:
    """Every breach of the contract by ``outline``, drawn in ``box`` with ``doors``
    ((side, c0, c1), each a corridor's width) and ``slots`` for a race ``body_h`` tall.
    ``height`` is the room's (the one its relief was drawn for; the lowest room's, 2.5 H, by
    default). ``rules`` picks a few of ``RULES``."""
    doors, slots = list(doors), list(slots)
    height = ROOM_HEIGHT_BAND[0] * body_h if height is None else height
    out: List[Breach] = []
    if "gate" in rules or "doors" in rules:
        out += _gate(outline, box, doors, body_h, height, rules)
    if "lip" in rules:
        out += _lips(outline, box, doors)
    if "sliver" in rules:
        out += _slivers(outline)
    if "narrow" in rules:
        out += _narrow(outline, box, doors, body_h)
    if "fill" in rules:
        share = outline.fill(box)
        if share < O.FILL_FLOOR:
            out.append(Breach("fill", f"floor {share:.3f} of the Box, under {O.FILL_FLOOR}"))
    out += _slots(outline, box, doors, body_h, slots, rules)
    return out


def _gate(outline: Outline, box: Rect, doors: List[Door], body_h: float, height: float,
          rules: Sequence[str]) -> List[Breach]:
    """``gate`` and ``doors``: the room alone, its doors cut as a Tunnel's are (``extra_doors``),
    meshed and walked as the gate walks a build."""
    from analyzer.traverse import AgentModel, build_walk_surface, check_features, check_outline
    from .geometry import MeshBuilder, _ensure_materials
    from .zone_spec import RoomSpec, ZoneSpec

    x0, y0, x1, y1 = box
    own = copy.deepcopy(outline)
    own.extra_doors = [tuple(d) for d in doors]
    room = RoomSpec("contract", (x0 + x1) / 2, (y0 + y1) / 2, width=x1 - x0, depth=y1 - y0,
                    height=height, open_walls=sorted({d[0] for d in doors}), outline=own)
    spec = ZoneSpec(name="contract", zone_type="dungeon", safe_point=(room.center_x, room.center_y, 1.0))
    spec.rooms = [room]
    _ensure_materials(spec)
    top = min(height, CORRIDOR_HEIGHT_H * body_h)
    extra: Dict[str, list] = {}
    for side, c0, c1 in doors:
        extra.setdefault(side, []).append((c0, c1, top))
    mb = MeshBuilder()
    mb.add_room(room, spec, extra_doors=extra)
    agent = AgentModel()
    surf = build_walk_surface(mb.to_ter("contract"), agent)
    out = []
    if "gate" in rules:
        got = check_outline(surf, room, spec, agent)
        if not got.ok:
            out.append(Breach("gate", got.reason))
    if "doors" in rules:
        got = check_features(surf, room, spec, agent)
        if not got.ok:
            out.append(Breach("doors", got.reason))
    return out


def _lips(outline: Outline, box: Rect, doors: List[Door]) -> List[Breach]:
    """``lip``: each wall loop read along each door's plane, past each end of the door."""
    out = []
    loops = [[outline.verts[i] for i in loop] for loop in outline.wall_loops()]
    for side, c0, c1 in doors:
        at = O._on_side(box, side)
        for sign, end in ((-1.0, c0), (1.0, c1)):
            lo, hi = sorted((end, end + sign * O.DOOR_REACH))
            worst = 0.0
            for loop in loops:
                pts = [at(p) for p in loop]
                # Start the walk at a point out of the band, so no run is split at the seam.
                k = next((j for j, (a, d) in enumerate(pts)
                          if not (O.LIP_BAND[0] <= d <= O.LIP_BAND[1] and lo <= a <= hi)), 0)
                pts = pts[k:] + pts[:k + 1]
                worst = max(worst, O._lip_run(pts, lo, hi))
            if worst >= O.LIP_RUN:
                out.append(Breach("lip", f"{side} {c0:.1f}..{c1:.1f}: {worst:.1f} u in the band "
                                         f"{'before' if sign < 0 else 'past'} it"))
    return out


def _slivers(outline: Outline) -> List[Breach]:
    """``sliver``: the shave's own reading of the floor (a coarse glance, then the fine grid)."""
    if not outline.cells:
        return []
    if not O._floor_fingers(O._raster(outline.verts, outline.cells, O.GLANCE_RES)[1],
                            O.GLANCE_RES, O.GLANCE_LENGTH)[1]:
        return []
    lo, mask = O._raster(outline.verts, outline.cells, O.SHAVE_RES)
    _opened, fingers = O._floor_fingers(mask, O.SHAVE_RES)
    out = []
    for iy, ix in fingers:
        x, y = lo + O.SHAVE_RES * np.array([ix.mean(), iy.mean()])
        out.append(Breach("sliver", f"finger of {len(iy) * O.SHAVE_RES ** 2:.1f} u^2 at ({x:.1f}, {y:.1f})"))
    return out




def _floor(outline: Outline, res: float, holes: Sequence[Rect] = ()):
    """The floor on a ``res`` grid (``outline._raster``), less ``holes``: (origin, mask, xs, ys)."""
    lo, mask = O._raster(outline.verts, outline.cells, res)
    ny, nx = mask.shape
    xs, ys = lo[0] + res * np.arange(nx), lo[1] + res * np.arange(ny)
    for h in holes:
        mask[np.ix_((ys >= h[1]) & (ys <= h[3]), (xs >= h[0]) & (xs <= h[2]))] = False
    return lo, mask, xs, ys


def one_piece(outline: Outline, box: Rect, doors: Sequence[Door], width: float, res: float,
              holes: Sequence[Rect] = ()) -> Optional[str]:
    """None when the floor (less ``holes``), opened by a disc ``width`` across on a ``res``
    grid, is one piece meeting every door; else what's wrong. A neck under ``width`` splits
    the opened floor in two; an arm or a door's strip under it leaves a door unmet."""
    if not outline.cells:
        return "no floor"
    _lo, mask, xs, ys = _floor(outline, res, holes)
    r = max(1, int(math.floor(width / 2 / res)))
    inner = O._by_disc(mask, r, grow=False)
    if not inner.any():
        return "no floor that wide anywhere"
    opened = O._by_disc(inner, r, grow=True) & mask
    lab, count = label(opened, np.ones((3, 3)))
    gx, gy = np.meshgrid(xs, ys)
    met = set()
    for side, c0, c1 in doors:
        a, d = O._on_side(box, side)((gx, gy))
        near = (a >= c0) & (a <= c1) & (d >= -res) & (d <= 1.5 * res) & opened
        pieces = set(np.unique(lab[near]).tolist()) - {0}
        if not pieces:
            return f"door {side} {c0:.1f}..{c1:.1f} unmet"
        met |= pieces
    if count > 1:
        return f"{count} pieces"
    return None


def _narrow(outline: Outline, box: Rect, doors: List[Door], body_h: float) -> List[Breach]:
    width = (CORRIDOR_WIDTH_H + CLEAR_H) * body_h
    why = one_piece(outline, box, doors, width, NARROW_RES_H * body_h)
    if why is None:
        return []
    return [Breach("narrow", f"floor opened by {width:.1f} u ({CORRIDOR_WIDTH_H:g} H + {CLEAR_H:g} H): {why}")]


# ---------------------------------------------------------------------------
# Slots: a vertical link (a pit, well, shaft or ladder hole) through the floor or ceiling
# ---------------------------------------------------------------------------

def _seg_rect_dist(p, q, r: Rect) -> float:
    """The least plan distance from the segment ``p``..``q`` to the rect ``r`` (0 if they meet)."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    corners = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        if _segments_cross(p, q, np.asarray(a), np.asarray(b)):
            return 0.0
    if r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]:
        return 0.0

    def to_rect(x):
        return math.hypot(max(r[0] - x[0], 0.0, x[0] - r[2]), max(r[1] - x[1], 0.0, x[1] - r[3]))

    def to_seg(x):
        d = q - p
        t = 0.0 if not d.any() else min(max(float((np.asarray(x) - p) @ d / (d @ d)), 0.0), 1.0)
        return float(np.hypot(*(p + t * d - np.asarray(x))))
    return min([to_rect(p), to_rect(q)] + [to_seg(c) for c in corners])


def _segments_cross(p, q, a, b) -> bool:
    def orient(u, v, w):
        return (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    d1, d2, d3, d4 = orient(a, b, p), orient(a, b, q), orient(p, q, a), orient(p, q, b)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def _slot_on_floor(outline: Outline, slot: Rect, step: float = 0.5) -> float:
    """The share of ``slot``'s samples (``step`` u apart, its edges a hair in) off the floor."""
    xs = np.linspace(slot[0] + 0.01, slot[2] - 0.01, max(2, int((slot[2] - slot[0]) / step) + 1))
    ys = np.linspace(slot[1] + 0.01, slot[3] - 0.01, max(2, int((slot[3] - slot[1]) / step) + 1))
    on = outline.contains_grid(xs, ys)
    return float(1.0 - on.mean())


def _slots(outline: Outline, box: Rect, doors: List[Door], body_h: float,
           slots: Sequence[Rect], rules: Sequence[str]) -> List[Breach]:
    out: List[Breach] = []
    clear = CLEAR_H * body_h
    walls = [[outline.verts[i] for i in loop] for loop in outline.wall_loops()]
    for s in slots:
        name = f"slot ({s[0]:.1f}, {s[1]:.1f})..({s[2]:.1f}, {s[3]:.1f})"
        if "slot_floor" in rules:
            off = _slot_on_floor(outline, s)
            if off > 0:
                out.append(Breach("slot_floor", f"{name}: {off:.1%} of it off the floor"))
        if "slot_clear" in rules and walls:
            near = min(_seg_rect_dist(a, b, s) for loop in walls for a, b in zip(loop, loop[1:] + loop[:1]))
            if near < clear:
                out.append(Breach("slot_clear", f"{name}: a wall {near:.1f} u off it, under {clear:.1f} u (1 H)"))
    if slots and "slot_ring" in rules:
        why = one_piece(outline, box, doors, O.LINK_MIN, O.GLANCE_RES, holes=slots)
        if why is not None:
            out.append(Breach("slot_ring", f"floor round the slots opened by a body ({O.LINK_MIN:g} u): {why}"))
    if slots and "slot_neck" in rules:
        width = (CORRIDOR_WIDTH_H + CLEAR_H) * body_h
        why = one_piece(outline, box, doors, width, NARROW_RES_H * body_h, holes=slots)
        if why is not None:
            out.append(Breach("slot_neck", f"floor round the slots opened by {width:.1f} u: {why}"))
    return out


def check_pair(upper: Outline, floor_slot: Rect, lower: Outline, ceiling_slot: Rect,
               tol: float = 0.05) -> List[Breach]:
    """``slot_pair``: a vertical link built as a pair, the upper room's floor slot over the lower
    room's ceiling slot, lines up in plan (within ``tol``, the gate's ``OUTLINE_TOL``) and lies
    wholly on each room's floor."""
    out = []
    off = max(abs(a - b) for a, b in zip(floor_slot, ceiling_slot))
    if off > tol:
        out.append(Breach("slot_pair", f"floor slot {floor_slot} and ceiling slot {ceiling_slot} "
                                       f"{off:.2f} u apart in plan"))
    for which, o, s in (("upper", upper, floor_slot), ("lower", lower, ceiling_slot)):
        miss = _slot_on_floor(o, s)
        if miss > 0:
            out.append(Breach("slot_pair", f"the {which} room's slot {miss:.1%} off its floor"))
    return out
