"""The doors' planes: a modifier per end.

Its functions: ``_door_runout``, ``_door_at``, ``_trim_door_ends`` and ``_trim_at_door`` (task 7),
and :func:`outline_edges`, which the two cuts through walls (these and the door sill's) share.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, Dict, List, Optional, Sequence, Set, Tuple

from ..context import NO_PASSAGE

if TYPE_CHECKING:
    from ...geometry import Polygon


def _door_runout(mb, axis: int, cross: float, end: float, other: float,
                 passage=None) -> Optional[float]:
    """``door_runout`` over the doors of the corridor being built."""
    from ...geometry import door_runout
    if passage is None:
        passage = NO_PASSAGE
    return door_runout(passage.doors, axis, cross, end, other)


def _door_at(mb, p, q, passage=None):
    """``door_at`` over the doors of the corridor being built."""
    from ...geometry import door_at
    if passage is None:
        passage = NO_PASSAGE
    return door_at(passage.doors, p, q)


def outline_edges(polys: Sequence[Polygon]) -> Set[Tuple[int, int]]:
    """The edges only one of ``polys`` uses, as (lower, higher) vertex numbers: the outline
    of what they cover, where an edge two share is a diagonal inside it."""
    uses = Counter((min(a, b), max(a, b)) for p in polys
                   for a, b in ((p.v1, p.v2), (p.v2, p.v3), (p.v3, p.v1)))
    return {edge for edge, count in uses.items() if count == 1}


def _trim_door_ends(mb, doors, start: int, flared=None, ledge: Optional[float] = None) -> None:
    """End the corridor's floor, walls and ceiling at each room's wall plane (step 252,
    S-252-Req-1; step 256, S-256-Req-1).

    A corridor's end stands ``_wall_point``'s inset (2 u) inside its room, so at a flush
    door its end floor lay on the room's floor, coplanar, over a strip that deep (where
    the two materials differ the seam z-fought there), and its walls and ceiling stood
    that far into the room past the door's jambs and lintel. Every face this corridor
    added (from polygon ``start``) whose corners past a door's plane lie within
    ``DOOR_TRIM_REACH`` of it is cut at the plane and keeps the part outside the room:
    a wall or ceiling face always, there meeting the room wall's jamb or lintel; an
    up-facing face only when those corners lie on the room's floor, which reaches the
    plane and holds the rest, or at ``ledge``, the height at which a drop corridor enters
    its lower room (S-489-Req-7): its floor ends on the wall plane too, since a strip past
    it would hang over the room with no underside. No route decision or draw moves. ``doors`` is ``_door_planes``'s list; ``flared``
    ``(axis, plane)`` -> ``(lo, hi)``, a raced door's splay (``door_flares``), whose jambs
    are trimmed across its whole cut."""
    if not doors:
        return
    cut_at: Dict[Tuple[int, int, int, float], int] = {}
    outline = outline_edges(mb.polygons[start:])

    def cut(i, j, axis, plane):
        return mb._edge_cut(cut_at, i, j, axis, plane, outline)

    kept: List[Polygon] = []
    for poly in mb.polygons[start:]:
        pieces = [poly]
        for axis, plane, inward, c0, c1, floor, fits in doors:
            lo, hi = (flared or {}).get((axis, plane), (0.0, 0.0))
            pieces = [q for p in pieces for q in mb._trim_at_door(p, axis, plane, inward,
                                                                 c0 - lo, c1 + hi, floor, cut,
                                                                 fits, ledge)]
        kept.extend(pieces)
    mb.polygons[start:] = kept


def _trim_at_door(mb, poly: Polygon, axis: int, plane: float, inward: float, c0: float,
                  c1: float, floor: float, cut, fits: bool = True,
                  ledge: Optional[float] = None) -> List[Polygon]:
    """``poly`` less its part past one door's plane (``_trim_door_ends``): its pieces
    outside when it is a wall or ceiling face there, or an up-facing face lying on the
    room's `floor` there or on a drop's ``ledge``; else itself."""
    from ...geometry import DOOR_TRIM_EPS, DOOR_TRIM_REACH, DOOR_TRIM_TOL, _fan_cut
    ids = (poly.v1, poly.v2, poly.v3)
    vs = [mb.vertices[i] for i in ids]
    d = [inward * ((v.x if axis == 0 else v.y) - plane) for v in vs]
    if max(d) <= DOOR_TRIM_EPS:
        return [poly]
    ax_, ay_ = vs[1].x - vs[0].x, vs[1].y - vs[0].y
    bx_, by_ = vs[2].x - vs[0].x, vs[2].y - vs[0].y
    up = ax_ * by_ - ay_ * bx_ > 0
    if not up and not fits:
        return [poly]
    # A wall stands on the strip's edge, c0 or c1 at the plane; an angled run-out's walls
    # lean off it by up to the inset times the angle's tangent, inside the reach.
    slack = DOOR_TRIM_EPS if up else DOOR_TRIM_REACH
    across = sum((v.y if axis == 0 else v.x) for v in vs) / 3
    if across < c0 - slack or across > c1 + slack:
        return [poly]
    floors = (floor,) if ledge is None else (floor, ledge)
    if any(dk > DOOR_TRIM_EPS
           and (dk > DOOR_TRIM_REACH or (up and all(abs(v.z - z) > DOOR_TRIM_TOL for z in floors)))
           for dk, v in zip(d, vs)):
        return [poly]
    out = []
    for k in range(3):
        i, j = ids[k], ids[(k + 1) % 3]
        di, dj = d[k], d[(k + 1) % 3]
        if di <= DOOR_TRIM_EPS:
            out.append(i)
        if (di < -DOOR_TRIM_EPS and dj > DOOR_TRIM_EPS) or (di > DOOR_TRIM_EPS and dj < -DOOR_TRIM_EPS):
            out.append(cut(i, j, axis, plane))
    return _fan_cut(out, poly)
