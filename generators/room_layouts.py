"""What goes where in a room (roadmap step 9, design "The Spine and clearance").

Features come after everything else: the room's Box, walls and doors are final, and nothing
here changes them. A plan grid marks the floor. The Spine, the paths joining the doors, and
each door's approach, stays clear. Arrangements propose spots; a spot that doesn't fit is
dropped and recorded, so a room can be too full for its recipe but a build never fails for it.

After each placement the doors are checked again, as the gate will check them from the mesh.
"""

from __future__ import annotations

import math
import random
from collections import deque
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label

from .room_features import (BOULDER, CUT_KINDS, DAIS, FEATURE_KINDS, HEAPED, PILLAR, PIT, PLINTH, POI, SUNKEN, Feature,
                            CUT, ROUGH, SQUARE, dais_plan, solid_plan)
from .semantics import ROOM_TYPES
from .shapes import mound
from .shapes.pillars import foot_of
from .textures.recipes import NATURAL, resolve as resolve_recipe
from .topology.graph import ROOM_KINDS
from .topology.ruleset import _Checker, _is_number, _one_of, _read_toml

CELL = 2.0              # the plan grid (u)
SPINE_HALF_H = 1.0      # the Spine's half width, in H: 2 H clear, a corridor's clear width
WALL_MARGIN_H = 1.0     # a solid stands this far from a wall, in H, so nothing snags behind it
DOOR_VIEW_H = 4.2       # nothing stands this near straight ahead of a doorway, in H, where it hides
DOOR_VIEW_SHARE = 0.25  # this share of the doorway's width or more (S-502-Req-5)
BODY_RADIUS = 2.0       # a player's middle stays this far from a solid (u), as the gate has it
POCKET = 16.0           # free floor this big cut off from the doors is too much (u^2). Smaller than
                        # the gate's: this reckons a body wider, which shrinks what it sees
LOOSE_POCKET = 32.0     # the same on the gate's own reading (``_loose``): half the gate's 64 u^2
                        # (``analyzer.traverse.WALLED_OFF``), as this grid's cells are coarser
ARRANGEMENTS: Tuple[str, ...] = ("centre", "far_end", "ring", "rows", "corners", "along_wall",
                                 "scatter", "on_dais")
MIN_HEAD_H = 1.5        # a dais leaves this much headroom, in H: a body (the walk agent's player
                        # height, 1 H) and half a body clear over its head (S-397)
DAIS_RISE_H = 0.85      # a dais's rise, in H: stock's is 4-5 u, about two steps
DAIS_LOW_H = 0.5        # a low room's dais rises less, down to this (H): 3 u for a human, over the
                        # room survey's 2.5 u step; stock's rises run from 2.5 u (p10 4 u, S-320)


@dataclass(frozen=True)
class Ask:
    """One line of a recipe: put these Features here."""
    kind: str
    at: str
    count: Tuple[int, int] = (1, 1)
    side_h: float = 1.5             # across, in H
    height_h: float = 0.0           # over the floor, in H; 0 is floor to ceiling
    spacing_h: float = 8.0          # between neighbours in rows and along walls
    radius: float = 0.35            # a ring, as a share of the room's short side
    share: float = 0.25             # a dais's floor, as a share of the room's
    chance: float = 1.0             # how likely this line is at all
    stage: float = 0.0              # a dais: how likely it's a stage across one end (S-426)
    aisle: float = 0.0              # a dais: how likely it's a sunken aisle's raised sides (S-427)
    poi: str = ""                   # a POI this Feature carries
    by: str = "structure"           # the Scale that moves this line
    at_least: int = 0               # the line is there only from this value of it up
    themes: Tuple[str, ...] = ()    # the line holds only in these themes (any when empty)


@dataclass
class Placed:
    features: List[Feature] = field(default_factory=list)
    pois: List[POI] = field(default_factory=list)
    dropped: List[str] = field(default_factory=list)
    bare_pillars: int = 0    # pillars a bare floor took (``_break_up``), the last of ``features``
    left_solids: List[Feature] = field(default_factory=list)    # boulders and blocks drawn, then left out


def _in_rim(rim, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Which plan points lie inside a lava pool's convex, counter-clockwise rim."""
    inside = np.ones(np.shape(xs), bool)
    for (ax, ay), (bx, by) in zip(rim, list(rim[1:]) + [rim[0]]):
        inside &= (bx - ax) * (ys - ay) - (by - ay) * (xs - ax) >= -1e-9
    return inside


def lava_rims(room, spec) -> List[Tuple[Tuple[float, float], ...]]:
    """``room``'s lava pools' rims (``semantics.lava_pools``): the holes its floor is cut by."""
    from .geometry import _room_lava
    return [p.rim for p in _room_lava(room, spec)]


def pool_forms(room, spec) -> List[str]:
    """The forms of ``room``'s pools (``semantics.pool_form``); a flooded room's water pool
    reads ``flood`` whatever its sheet."""
    from .geometry import _room_lava
    from .semantics import ROOM_TYPES
    rt = ROOM_TYPES.get(room.semantic_type)
    floods = rt is not None and rt.region == "water"
    return ["flood" if floods and p.kind == "water" else p.form for p in _room_lava(room, spec)]


def basin_axes(room, spec) -> List[Tuple[float, float]]:
    """The middles of ``room``'s pools that sit square in it (a built room's basin, step 371):
    a dais keeps off their axes, or lines up on one (S-407)."""
    from .geometry import _room_lava
    from .semantics import pool_outline
    pools = [p for p in _room_lava(room, spec) if p.form in ("pool", "basin", "slime")]
    if not pools or pool_outline(spec, room) != "square":
        return []
    out = []
    for p in pools:
        xs, ys = [q[0] for q in p.rim], [q[1] for q in p.rim]
        out.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
    return out


class RoomGrid:
    """The room's floor on a plan grid, with what must stay clear. ``lava`` is the room's
    pools' rims (``lava_rims``): no floor, so the Spine's paths go round them."""

    def __init__(self, room, doors: Sequence, slots: Sequence, body_height: float,
                 lava: Sequence = ()):
        (self.x0, self.y0, self.z0), (self.x1, self.y1, self.z1) = room.bounds
        self.room, self.h, self.doors = room, body_height, list(doors)
        self.xs = np.arange(self.x0 + CELL / 2, self.x1, CELL)
        self.ys = np.arange(self.y0 + CELL / 2, self.y1, CELL)
        gx, gy = np.meshgrid(self.xs, self.ys, indexing="ij")
        self.gx, self.gy = gx, gy
        # The outline's floor: where the Spine's paths may run (a door whose only way round a
        # pool is through it still gets its path, cut back to the floor below).
        self.outline_floor = (room.outline.contains(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
                              if room.outline is not None else np.ones(gx.shape, bool))
        # Less each lava pool's rim (``lava_rims``): the hole the floor is cut by, sunk lava
        # under it, so the paths and the Spine go round on the walkway (step 246).
        self.floor = self.outline_floor
        for rim in lava:
            self.floor = self.floor & ~_in_rim(rim, gx, gy)
        self.taken = np.zeros(gx.shape, bool)
        self.raised = np.zeros(gx.shape, bool)      # what's taken by a dais you can walk over
        self.keep = np.zeros(gx.shape, bool)        # floor kept clear: a cut's way in (step 415)
        #: A sunken aisle's walkway (S-427): no pillar stands in it, and it is bare on purpose.
        self.walkway = np.zeros(gx.shape, bool)
        #: The aisle's middle line: (the axis across it, 0 for x and 1 for y; where it lies).
        self.aisle: Optional[Tuple[int, float]] = None
        for s in slots:
            self.taken |= self.rect(s)
        self.door_cells = [self._door_cell(d) for d in doors]
        self.spine = self._spine(doors)
        self.by_wall = self._by_wall()
        self.cut_already = self._cut_off(self._free(self.taken))
        self.cut_loose = self._cut_off(self._loose(self.taken))

    def _by_wall(self) -> np.ndarray:
        """Cells a body's radius from the outline's own walls, measured from the wall edges
        as the gate does. ``floor`` samples cell centres, so a slit in a wall narrower than a
        cell falls between them and only the edges show it (district-looks task 5: a boulder
        closed the gap under such a slit and walled floor off)."""
        near = np.zeros(self.gx.shape, bool)
        o = self.room.outline
        if o is None:
            # A room with no outline is its Box: its four walls (step 415: froglok seed 30's
            # room_11, a pillar and a boulder left 3.9 and 4.2 u strips to a corner, which this
            # reading joined to the room with no wall to measure from, and the gate found it
            # walled off).
            return ((self.gx - self.x0 < BODY_RADIUS) | (self.x1 - self.gx < BODY_RADIUS)
                    | (self.gy - self.y0 < BODY_RADIUS) | (self.y1 - self.gy < BODY_RADIUS))
        from .outline import _wall_edges
        v = np.asarray(o.verts, float)
        # Each edge reaches only the cells in its own box grown by a body's radius (and a cell
        # more, so no rounding drops one), not the whole grid: the same sums on those cells, so
        # the same answer (step 168).
        pad = BODY_RADIUS + CELL
        for i, j in _wall_edges(o.cells):
            a, ab = v[i], v[j] - v[i]
            ix = slice(int(np.searchsorted(self.xs, min(a[0], v[j][0]) - pad)),
                       int(np.searchsorted(self.xs, max(a[0], v[j][0]) + pad, "right")))
            iy = slice(int(np.searchsorted(self.ys, min(a[1], v[j][1]) - pad)),
                       int(np.searchsorted(self.ys, max(a[1], v[j][1]) + pad, "right")))
            gx, gy = self.gx[ix, iy], self.gy[ix, iy]
            if gx.size == 0:
                continue
            t = np.clip(((gx - a[0]) * ab[0] + (gy - a[1]) * ab[1]) / max(float(ab @ ab), 1e-9),
                        0.0, 1.0)
            near[ix, iy] |= np.hypot(gx - (a[0] + t * ab[0]), gy - (a[1] + t * ab[1])) < BODY_RADIUS
        return near

    def rect(self, r) -> np.ndarray:
        return (self.gx >= r[0]) & (self.gx <= r[2]) & (self.gy >= r[1]) & (self.gy <= r[3])

    def _door_cell(self, door) -> Tuple[int, int]:
        side, c0, c1 = door
        mid = (c0 + c1) / 2
        px, py = {"N": (mid, self.y1), "S": (mid, self.y0), "E": (self.x1, mid), "W": (self.x0, mid)}[side]
        cand = np.argwhere(self.floor)
        d = np.hypot(self.xs[cand[:, 0]] - px, self.ys[cand[:, 1]] - py)
        c = cand[int(d.argmin())]
        return int(c[0]), int(c[1])

    def _path(self, a: Tuple[int, int], b: Tuple[int, int]) -> List[Tuple[int, int]]:
        """A shortest way over the floor from cell a to cell b; over the outline's floor (lava
        and all) only when the floor has none."""
        return self._path_on(self.floor, a, b) or (
            self._path_on(self.outline_floor, a, b) if self.outline_floor is not self.floor else [])

    def _path_on(self, floor: np.ndarray, a: Tuple[int, int], b: Tuple[int, int]) -> List[Tuple[int, int]]:
        """A shortest way over ``floor`` from cell a to cell b."""
        # The breadth-first search over flat cell numbers and plain lists, not tuples, a dict
        # and numpy indexing per step (seconds on a giant zone's rooms, step 35 task 14): the
        # same neighbour order, so the same path. The floor is padded with a ring of wall, and
        # a cell leaves ``open_`` once seen, so each neighbour is one look-up (step 168).
        nx, ny = floor.shape
        w = ny + 2
        open_ = np.pad(floor, 1).ravel().tolist()
        came = [-2] * ((nx + 2) * w)            # -2 unseen, -1 the start
        start, goal = (a[0] + 1) * w + a[1] + 1, (b[0] + 1) * w + b[1] + 1
        open_[start], came[start] = False, -1
        queue = deque([start])
        pop, push = queue.popleft, queue.append
        while queue:
            cur = pop()
            if cur == goal:
                break
            nb = cur + w
            if open_[nb]:
                open_[nb] = False
                came[nb] = cur
                push(nb)
            nb = cur - w
            if open_[nb]:
                open_[nb] = False
                came[nb] = cur
                push(nb)
            nb = cur + 1
            if open_[nb]:
                open_[nb] = False
                came[nb] = cur
                push(nb)
            nb = cur - 1
            if open_[nb]:
                open_[nb] = False
                came[nb] = cur
                push(nb)
        out = []
        if came[goal] == -2:
            return out
        cur = goal
        while cur != -1:
            i, j = divmod(cur, w)
            out.append((i - 1, j - 1))
            cur = came[cur]
        return out

    def _spine(self, doors) -> np.ndarray:
        """Paths joining the doors, and in a shaped room each door to its Core's edge, a
        corridor's clear width wide, and each door's own strip going in. The entrance room
        keeps its middle clear too: the spawn stands there. The gate walks each door's way to
        the Core a body ``CLEAR_WIDTH`` wide (``throat_narrow``); with Features across its
        Throat, the only wide way left can be a detour a single Prop shuts (random placement
        task 12: warren graph moderate 19, seed 1960233453, room_11's one door, two boulders
        in its Throat). The Core itself stays free for a centre piece."""
        spine = np.zeros(self.floor.shape, bool)
        for a, b in zip(self.door_cells, self.door_cells[1:]):
            for c in self._path(a, b):
                spine[c] = True
        for a in self.door_cells:
            edge = self._core_edge_cell(a)
            if edge is not None:
                for c in self._path(a, edge):
                    spine[c] = True
        for c in self.door_cells:
            spine[c] = True
        if self.room.role == "entrance":
            cx, cy = (self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2
            cand = np.argwhere(self.floor)
            mid = cand[int(np.hypot(self.xs[cand[:, 0]] - cx, self.ys[cand[:, 1]] - cy).argmin())]
            spine[int(mid[0]), int(mid[1])] = True
        reach = max(1, int(round(SPINE_HALF_H * self.h / CELL)))
        spine = binary_dilation(spine, iterations=reach)
        for door in doors:
            spine |= self.rect(self.door_clear(door))
        return spine & self.floor

    def _core_edge_cell(self, door_cell: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """The floor cell of a shaped room's Core nearest a door's cell; None in a plain Box
        (no Outline: its floor is all one) or with the door already in the Core."""
        o = self.room.outline
        if o is None or o.core is None:
            return None
        inside = self.floor & self.rect(o.core)
        if inside[door_cell]:
            return None
        cand = np.argwhere(inside)
        if len(cand) == 0:
            return None
        dx, dy = self.xs[door_cell[0]], self.ys[door_cell[1]]
        k = int(np.hypot(self.xs[cand[:, 0]] - dx, self.ys[cand[:, 1]] - dy).argmin())
        return int(cand[k, 0]), int(cand[k, 1])

    def door_clear(self, door) -> Tuple[float, float, float, float]:
        """A door's own strip going in, (x0, y0, x1, y1): the door's width, two bodies and a
        step deep. Part of the Spine."""
        side, c0, c1 = door
        depth = 2 * self.h + 2.0
        if side in "NS":
            y = self.y1 - depth if side == "N" else self.y0
            return (c0, y, c1, y + depth)
        x = self.x1 - depth if side == "E" else self.x0
        return (x, c0, x + depth, c1)

    def footprint(self, plan) -> np.ndarray:
        pts = np.array(plan)
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        return self.rect((lo[0], lo[1], hi[0], hi[1]))

    def hides_a_door(self, plan) -> bool:
        """Whether a solid on ``plan`` would stand straight ahead of a doorway, within
        ``DOOR_VIEW_H`` of it, and cover ``DOOR_VIEW_SHARE`` of its width or more."""
        xs, ys = [p[0] for p in plan], [p[1] for p in plan]
        walls = {"N": self.y1, "S": self.y0, "E": self.x1, "W": self.x0}
        for side, c0, c1 in self.doors:
            across, out = (xs, ys) if side in "NS" else (ys, xs)
            if (min(abs(v - walls[side]) for v in out) < DOOR_VIEW_H * self.h
                    and min(max(across), c1) - max(min(across), c0) >= DOOR_VIEW_SHARE * (c1 - c0)):
                return True
        return False

    def clear_for(self, cells: np.ndarray) -> bool:
        """Do these cells stand on floor, clear of walls, the Spine and what's placed?"""
        if not cells.any():
            return False
        margin = max(1, int(round(WALL_MARGIN_H * self.h / CELL)))
        inner = ~binary_dilation(np.pad(~self.floor, 1, constant_values=True), iterations=margin)[1:-1, 1:-1]
        return bool((cells <= inner).all() and not (cells & (self.spine | self.taken | self.keep)).any())

    def _free(self, solid: np.ndarray) -> np.ndarray:
        """The floor a body can stand on with ``solid`` taken: a body's radius from walls and
        solids, a cell stricter than the gate. The Spine reaches the doors, which stand in the
        wall's own margin."""
        reach = int(math.ceil(BODY_RADIUS / CELL)) + 1
        walls = np.pad(~self.floor, 1, constant_values=True)
        placed = binary_dilation(solid, iterations=reach) if solid.any() else solid
        walled = binary_dilation(walls, iterations=reach)[1:-1, 1:-1] | self.by_wall
        return (self.floor & ~placed) & (~walled | self.spine)

    def _loose(self, solid: np.ndarray) -> np.ndarray:
        """The floor as the gate reads it: a body's radius from the outline's walls (``by_wall``)
        and from what's placed (a cell's middle beside a taken cell is within a body's radius of
        its plan). ``_free`` reads a cell stricter, which joins no gap the gate shuts but also
        shrinks the floor behind one: a strip between boulders and a wall can vanish there while
        the gate finds it walled off (random placement task 12: outdoor case a, seed 7,
        room_1's two boulders left 2.8-3.7 u gaps to a 52 u^2 strip by the north wall)."""
        placed = binary_dilation(solid) if solid.any() else solid
        return self.floor & ~placed & (~self.by_wall | self.spine)

    def _cut_off(self, free: np.ndarray) -> np.ndarray:
        """The free floor not joined to a door. Measured on the bare room (``cut_already``): what
        the outline itself cuts off, a voronoi room's thin finger say, which placement can't
        make worse and so isn't counted against a Feature."""
        labels, _n = label(free)
        marks = {int(labels[c]) for c in self.door_cells} - {0}
        return free & ~np.isin(labels, list(marks))

    def keeps_throats(self, cells: np.ndarray) -> bool:
        """With these cells raised too, does every Throat keep floor of its own? The gate reads
        a Throat's floor by the faces whose middles lie in it, and a dais's top is fanned from
        its own middle, so a Throat a dais takes whole can hold no face at all: "no walkable
        path from the core to throat" though the dais is walked over (S-432: temple seed 34's
        room_9, a dais over a Bridge slot's link). A Throat narrower than a cell can hold no
        cell centre, so it counts the cells whose squares reach into it (S-439: froglok seed
        17's room_3, a 1.39 u Throat sliver between centres 0.008 u off its side, a dais took it
        whole)."""
        o = self.room.outline
        if o is None:
            return True
        over = self.raised | cells
        h = CELL / 2
        for t in o.throats:
            own = self.rect(t) & self.floor
            if not own.any():
                own = ((self.gx + h > t[0]) & (self.gx - h < t[2]) & (self.gy + h > t[1])
                       & (self.gy - h < t[3]) & self.floor)
            if own.any() and not (own & ~over).any():
                return False
        return True

    def doors_stay_joined(self, cells: np.ndarray, raised: bool = False) -> bool:
        """With these cells taken too, are the doors joined, and no floor cut off? As the
        gate has it: a body's radius from walls and solids. Floor behind a dais isn't cut off,
        since you can walk over the dais to it, and nor is floor the outline cut off already."""
        reach = int(math.ceil(BODY_RADIUS / CELL)) + 1
        free = self._free(self.taken | cells)
        labels, _n = label(free)
        marks = {int(labels[c]) for c in self.door_cells}
        if len(marks) > 1 or 0 in marks:
            return False
        over = self.raised | cells if raised else self.raised
        labels, n = label(free | (binary_dilation(over, iterations=reach) & self.floor) if over.any() else free)
        marks = {int(labels[c]) for c in self.door_cells}
        joined = next(iter(marks), 0)
        sizes = np.bincount(labels[free & ~self.cut_already], minlength=n + 1)
        if any(sizes[k] * CELL * CELL >= POCKET for k in range(1, n + 1) if k != joined):
            return False
        # And as the gate reads the floor: a pocket it would find walled off.
        loose = self._loose(self.taken | cells)
        labels, n = label(loose | (binary_dilation(over, iterations=reach) & self.floor) if over.any() else loose)
        marks = {int(labels[c]) for c in self.door_cells} - {0}
        sizes = np.bincount(labels[loose & ~self.cut_loose], minlength=n + 1)
        return not any(sizes[k] * CELL * CELL >= LOOSE_POCKET for k in range(1, n + 1) if k not in marks)


def _door_side(grid: RoomGrid) -> Tuple[float, float]:
    """A unit vector from the doors toward the far side of the room."""
    cx, cy = (grid.x0 + grid.x1) / 2, (grid.y0 + grid.y1) / 2
    if not grid.door_cells:
        return (0.0, 1.0)
    dx = np.mean([grid.xs[c[0]] for c in grid.door_cells]) - cx
    dy = np.mean([grid.ys[c[1]] for c in grid.door_cells]) - cy
    n = math.hypot(dx, dy)
    return (-dx / n, -dy / n) if n > 1e-6 else (0.0, 1.0)


def _spots(grid: RoomGrid, ask: Ask, count: int, rng: random.Random) -> List[Tuple[float, float]]:
    """Where an arrangement would put ``count`` things, best first."""
    cx, cy = (grid.x0 + grid.x1) / 2, (grid.y0 + grid.y1) / 2
    w, d = grid.x1 - grid.x0, grid.y1 - grid.y0
    if ask.at == "centre":
        # As near the middle as the way through allows.
        step = ask.side_h * grid.h
        return [(cx, cy)] + [(cx + sx * step, cy + sy * step) for sx, sy in
                             ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1))]
    if ask.at == "far_end":
        fx, fy = _door_side(grid)
        return [(cx + fx * w * s / 2, cy + fy * d * s / 2) for s in (0.7, 0.55, 0.4, 0.25)]
    if ask.at == "ring":
        r = ask.radius * min(w, d)
        start = rng.uniform(0.0, 2 * math.pi / max(count, 1))
        return [(cx + r * math.cos(start + 2 * math.pi * k / count),
                 cy + r * math.sin(start + 2 * math.pi * k / count)) for k in range(count)]
    if ask.at == "corners":
        # Further in if a shaped room has no floor that far out.
        return [(cx + sx * w * s, cy + sy * d * s) for s in (0.32, 0.25, 0.18)
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if ask.at == "rows":
        step = ask.spacing_h * grid.h
        if w >= d:
            n = max(1, int(w * 0.8 // step))
            run = [cx + (k - (n - 1) / 2) * step for k in range(n)]
            return [(x, cy + s * d * 0.28) for x in run for s in (-1, 1)]
        n = max(1, int(d * 0.8 // step))
        run = [cy + (k - (n - 1) / 2) * step for k in range(n)]
        return [(cx + s * w * 0.28, y) for y in run for s in (-1, 1)]
    if ask.at == "along_wall":
        step = ask.spacing_h * grid.h
        fx, fy = _door_side(grid)
        if abs(fx) >= abs(fy):
            x = cx + math.copysign(w * 0.36, fx)
            n = max(1, int(d * 0.8 // step))
            return [(x, cy + (k - (n - 1) / 2) * step) for k in range(n)]
        y = cy + math.copysign(d * 0.36, fy)
        n = max(1, int(w * 0.8 // step))
        return [(cx + (k - (n - 1) / 2) * step, y) for k in range(n)]
    # scatter: any floor; more tries than asked, since many won't fit
    cand = np.argwhere(grid.floor & ~grid.spine & ~grid.taken & ~grid.keep)
    if len(cand) == 0:
        return []
    picks = [cand[rng.randrange(len(cand))] for _ in range(count * 6)]
    return [(float(grid.xs[p[0]]), float(grid.ys[p[1]])) for p in picks]


def _open_floor_near(grid: RoomGrid, x: float, y: float) -> Optional[Tuple[float, float]]:
    """The open floor nearest a point, a body's radius from walls and what's placed."""
    reach = int(math.ceil(BODY_RADIUS / CELL)) + 1
    walls = binary_dilation(np.pad(~grid.floor, 1, constant_values=True), iterations=reach)[1:-1, 1:-1]
    free = grid.floor & ~walls & ~binary_dilation(grid.taken, iterations=reach)
    cand = np.argwhere(free)
    if len(cand) == 0:
        return None
    k = int(np.hypot(grid.xs[cand[:, 0]] - x, grid.ys[cand[:, 1]] - y).argmin())
    return float(grid.xs[cand[k, 0]]), float(grid.ys[cand[k, 1]])


def _lift_at(room, x: float, y: float) -> float:
    """The floor's rise at a point."""
    return 0.0 if room.outline is None else float(room.outline.rise_at(x, y))


def _local_lift(room, plan) -> float:
    """The most a moving floor rises under this footprint: a solid's top is measured from there."""
    o = room.outline
    if o is None or not o.lift:
        return 0.0
    pts = np.array(plan)
    lo, hi = pts.min(axis=0) - 16.0, pts.max(axis=0) + 16.0
    v = np.array(o.verts)
    near = (v[:, 0] >= lo[0]) & (v[:, 0] <= hi[0]) & (v[:, 1] >= lo[1]) & (v[:, 1] <= hi[1])
    return float(np.array(o.lift)[near].max()) if near.any() else 0.0


def _over(room, values, box, reach: float = BODY_RADIUS) -> float:
    """The most a per-vertex relief (``values``: the Outline's ``lift`` or ``drop``) reaches
    over ``box`` grown by ``reach``, as the mesh's fans draw it: each Cell a fan from its centre
    at the mean of its corners, so it is linear over each fan triangle and its most over the box
    lies on a corner of that triangle clipped to the box (S-410: a dais by a wall reads the
    ceiling over itself and a player's reach, not the wall's own fall beside it)."""
    o = room.outline
    if o is None or not values:
        return 0.0
    x0, y0, x1, y1 = box[0] - reach, box[1] - reach, box[2] + reach, box[3] + reach
    v = np.asarray(o.verts, dtype=np.float64)
    vals = np.asarray(values, dtype=np.float64)
    best = 0.0
    planes = ((0, 1.0, x0), (0, -1.0, -x1), (1, 1.0, y0), (1, -1.0, -y1))  # s * p[axis] >= c
    for cell in o.cells:
        pts = v[cell]
        if pts[:, 0].max() < x0 or pts[:, 0].min() > x1 or pts[:, 1].max() < y0 or pts[:, 1].min() > y1:
            continue
        c = pts.mean(axis=0)
        mid = float(vals[cell].mean())
        for k in range(len(cell)):
            k2 = (k + 1) % len(cell)
            poly = [(c[0], c[1], mid), (pts[k, 0], pts[k, 1], float(vals[cell[k]])),
                    (pts[k2, 0], pts[k2, 1], float(vals[cell[k2]]))]
            for axis, s, lim in planes:
                out = []
                for a, b in zip(poly, poly[1:] + poly[:1]):
                    da, db = s * a[axis] - lim, s * b[axis] - lim
                    if da >= 0:
                        out.append(a)
                    if (da >= 0) != (db >= 0):
                        t = da / (da - db)
                        out.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
                poly = out
                if not poly:
                    break
            if poly:
                best = max(best, max(p[2] for p in poly))
    return best


#: A dais shrinks to these shares of what it asks, only when no wall of its room holds it larger.
DAIS_SCALES = (1.0, 0.8, 0.65, 0.5, 0.35)
#: A room drawn a dais room that holds none of these, nor a stage or an aisle, takes one this
#: small (S-427-Req-2: a big room's middle ways leave its walls too little for a quarter of its
#: floor), but never one under ``DAIS_LEAST_H`` (in H) on a side.
DAIS_LAST = (0.25, 0.18, 0.12)
DAIS_LEAST_H = 3.0
#: A dais stands against its wall when more than this share of the cells just behind its back
#: edge are the wall's own margin (not open floor): it can go no further out. A shaped room's
#: wall is uneven, so a curved one meets a dais at its corners only (S-407).
DAIS_BACKED = 0.0
#: A dais runs this share of its wall's floor (times the root of its scale), the first that fits:
#: stock's mostly run along their wall; a longer, shallower one keeps off a room's middle ways;
#: 0 is a square one, for a wall shorter than the room is long (a shaped room's end).
DAIS_RUNS = (0.6, 0.8, 0.45, 0.0)
#: How many of a side's best spots against its wall are tried in full (the doors' check).
DAIS_TRIES = 6


def _dais_spots(grid: RoomGrid, clear: np.ndarray, inner: np.ndarray, far: str, run: float,
                deep: float) -> List[Tuple[float, Tuple[float, float, float, float]]]:
    """Boxes ``run`` along the ``far`` wall by ``deep`` off it, on ``clear`` cells only, their
    back edge against the room's own floor edge on that side (the wall's margin behind more than
    ``DAIS_BACKED`` of it: it goes no further out), not the Box's: best first, the nearest the
    Box's wall and the middle of the wall (S-407), as (that score, the box). A box's edges stand
    on cell centres; it covers the cells whose centres it holds, as ``RoomGrid.rect`` reads it."""
    along_x = far in "NS"
    lx, ly = (run, deep) if along_x else (deep, run)
    kx, ky = int(lx // CELL) + 1, int(ly // CELL) + 1
    nx, ny = clear.shape
    if kx > nx or ky > ny:
        return []
    sat = np.pad(np.cumsum(np.cumsum(~clear, 0), 1), ((1, 0), (1, 0)))
    blocked = sat[kx:, ky:] - sat[:-kx, ky:] - sat[kx:, :-ky] + sat[:-kx, :-ky]
    fits = np.argwhere(blocked == 0)            # the box's low corner cell (i0, j0)
    if len(fits) == 0:
        return []
    i0, j0 = fits[:, 0], fits[:, 1]
    i1, j1 = i0 + kx - 1, j0 + ky - 1
    # Behind the floor's edge: no open floor (the wall's margin, the wall, outside the room).
    wall = np.pad(~inner, 1, constant_values=True).astype(np.int32)
    # The row (or column) of cells just behind each box's back edge, summed along it.
    if along_x:
        cs = np.pad(np.cumsum(wall, 0), ((1, 0), (0, 0)))
        row = j1 + 2 if far == "N" else j0
        back = (cs[i1 + 2, row] - cs[i0 + 1, row]) / kx
        gap = grid.y1 - grid.ys[j1] if far == "N" else grid.ys[j0] - grid.y0
        mid = np.abs(grid.xs[i0] + run / 2 - (grid.x0 + grid.x1) / 2)
    else:
        cs = np.pad(np.cumsum(wall, 1), ((0, 0), (1, 0)))
        col = i1 + 2 if far == "E" else i0
        back = (cs[col, j1 + 2] - cs[col, j0 + 1]) / ky
        gap = grid.x1 - grid.xs[i1] if far == "E" else grid.xs[i0] - grid.x0
        mid = np.abs(grid.ys[j0] + run / 2 - (grid.y0 + grid.y1) / 2)
    ok = np.flatnonzero(back > DAIS_BACKED)
    if len(ok) == 0:
        return []
    score = gap + mid / 2
    best = ok[np.argsort(score[ok], kind="stable")[:DAIS_TRIES]]
    out = []
    for k in best:
        x0, y0 = float(grid.xs[i0[k]]), float(grid.ys[j0[k]])
        if far == "N":
            top = float(grid.ys[j1[k]])
            box = (x0, top - ly, x0 + lx, top)
        elif far == "E":
            right = float(grid.xs[i1[k]])
            box = (right - lx, y0, right, y0 + ly)
        else:
            box = (x0, y0, x0 + lx, y0 + ly)
        out.append((float(score[k]), box))
    return out


def _on_axes(box, far: str, axes: Sequence[Tuple[float, float]]):
    """``box`` against the ``far`` wall kept off each basin's axes (``axes``, their middles):
    slid along its wall to stand centred on the axis running to that wall where it crosses it,
    and None where it reaches across the axis running along it (S-407)."""
    along_x = far in "NS"
    for ax, ay in axes:
        lo, hi = (box[0], box[2]) if along_x else (box[1], box[3])
        to_wall = ax if along_x else ay           # the axis running to the dais's wall
        if lo < to_wall < hi:
            shift = to_wall - (lo + hi) / 2
            box = (box[0] + shift, box[1], box[2] + shift, box[3]) if along_x else                   (box[0], box[1] + shift, box[2], box[3] + shift)
        a, b = (box[1], box[3]) if along_x else (box[0], box[2])
        if a < (ay if along_x else ax) < b:       # across the axis along its wall
            return None
    return box


def _dais(grid: RoomGrid, ask: Ask, form: str, rng: random.Random,
          axes: Sequence[Tuple[float, float]] = (), scales: Sequence[float] = DAIS_SCALES,
          least: float = 0.0) -> Optional[Feature]:
    """A raised floor against a wall, its steps toward the room, on the side furthest from the
    doors that it fits: ``ask.share`` of the room's floor, laid against the room's own floor
    edge on that side (a shaped room's wall stands inside its Box). It shrinks only when no
    wall of the room holds it full size (S-407). It yields to a basin set square in the room
    (``axes``, its middle): it keeps off the basin's axes, or stands centred on the one running
    to its wall, lined up with it (step 371); off the basin's own box, which is taken."""
    cx, cy = (grid.x0 + grid.x1) / 2, (grid.y0 + grid.y1) / 2
    rise = (ask.height_h or DAIS_RISE_H) * grid.h
    door_x = [grid.xs[c[0]] for c in grid.door_cells] or [cx]
    door_y = [grid.ys[c[1]] for c in grid.door_cells] or [cy]

    def clearance(side: str) -> float:
        """How far this side's wall stands from the nearest door."""
        if side in "NS":
            y = grid.y1 if side == "N" else grid.y0
            return float(min(abs(y - v) for v in door_y))
        x = grid.x1 if side == "E" else grid.x0
        return float(min(abs(x - v) for v in door_x))

    margin = max(1, int(round(WALL_MARGIN_H * grid.h / CELL)))
    inner = ~binary_dilation(np.pad(~grid.floor, 1, constant_values=True), iterations=margin)[1:-1, 1:-1]
    clear = inner & ~grid.spine & ~grid.taken & ~grid.keep
    if not clear.any():
        return None
    floor_area = float(grid.floor.sum()) * CELL * CELL
    span_x = np.flatnonzero(inner.any(axis=1))
    span_y = np.flatnonzero(inner.any(axis=0))
    ext_x = float(grid.xs[span_x[-1]] - grid.xs[span_x[0]]) + CELL
    ext_y = float(grid.ys[span_y[-1]] - grid.ys[span_y[0]]) + CELL
    # The rise a flat floor's dais would take: its steps' run, to find floor for them too.
    flat_rise = min(rise, grid.room.height - MIN_HEAD_H * grid.h)
    sides = sorted("NSEW", key=lambda f: (-clearance(f), f))

    def stand(far: str, box) -> Tuple[Optional[Feature], float]:
        """The dais ``box`` against ``far``, if it stands there: (it, the run its steps need)."""
        toward = {"N": "S", "S": "N", "E": "W", "W": "E"}[far]
        box = _on_axes(box, far, axes)
        if box is None:
            return None, 0.0
        # A low room keeps its dais, lower: the rise gives way to the headroom (S-397), so a
        # room of 2.5 H still raises a quarter of its floor as stock does.
        # Both read over the dais and a player's reach round it, not the wall beside it (S-410).
        o = grid.room.outline
        lift = _over(grid.room, o.lift if o is not None else (), box)
        room_rise = grid.room.height - _over(grid.room, o.drop if o is not None else (), box) - lift             - MIN_HEAD_H * grid.h
        if room_rise < min(rise, DAIS_LOW_H * grid.h):
            return None, 0.0
        height = lift + min(rise, room_rise)
        # Its steps need floor too: the footprint grows toward the room by their run.
        run_out = _steps_run(height)
        grown = (box[0] - (run_out if toward == "W" else 0), box[1] - (run_out if toward == "S" else 0),
                 box[2] + (run_out if toward == "E" else 0), box[3] + (run_out if toward == "N" else 0))
        cells = grid.rect(grown)
        # The gate walks over a dais only where its top stands half a unit over the outline's
        # highest lift (``analyzer.traverse._clear_at``'s raised floor); a lower one is a
        # solid to it, so floor behind it is walled off (step 415: kobold seed 14's room_10, a
        # 3.05 u dais in a room lifted 3.51 u, closed a strip by the east wall).
        walk = height > max(o.lift if o is not None and o.lift else (0.0,)) + 0.5
        if not (grid.clear_for(cells) and grid.keeps_throats(cells)
                and grid.doors_stay_joined(cells, raised=walk)):
            return None, run_out
        grid.taken |= cells
        if walk:
            grid.raised |= cells
        return Feature(DAIS, dais_plan(form, box, toward, rng), height=round(height, 3), steps_side=toward), run_out

    def back(far: str, spot, deep: float):
        """The dais's own box in a ``spot`` that holds it and its steps: its back ``deep``."""
        if far == "N":
            return (spot[0], spot[3] - deep, spot[2], spot[3])
        if far == "S":
            return (spot[0], spot[1], spot[2], spot[1] + deep)
        if far == "E":
            return (spot[2] - deep, spot[1], spot[2], spot[3])
        return (spot[0], spot[1], spot[0] + deep, spot[3])

    # At each scale, each side in turn (furthest from the doors first): every run's spots
    # together, the nearest its wall first, so a curved wall takes the dais that fits closest.
    flat_steps = _steps_run(max(flat_rise, 0.0))
    for scale in scales:
        area = ask.share * floor_area * scale
        if area < least ** 2:
            break
        runs = [(ext_x if far in "NS" else ext_y) * long * math.sqrt(scale) if long else math.sqrt(area)
                for far in "NE" for long in DAIS_RUNS]
        for far in sides:
            shapes = runs[:len(DAIS_RUNS)] if far in "NS" else runs[len(DAIS_RUNS):]
            steps = [flat_steps] * len(shapes)
            # A flat floor's steps first; then, where the floor rises under a spot (a taller
            # dais, a longer flight), spots with floor for the longer flight.
            for _again in range(2):
                cands = sorted((score, k, spot) for k, run in enumerate(shapes)
                               for score, spot in _dais_spots(grid, clear, inner, far, run, area / run + steps[k]))
                longer = list(steps)
                for _score, k, spot in cands:
                    feat, run_out = stand(far, back(far, spot, area / shapes[k]))
                    if feat is not None:
                        return feat
                    longer[k] = max(longer[k], run_out)
                if all(n <= o + 1e-6 for n, o in zip(longer, steps)):
                    break
                steps = longer
    return None


#: A stage runs at least this deep (in H), so a player stands on it with room round him, and at
#: most this share of the room's length on its axis, so the hall in front stays the room (S-426).
STAGE_MIN_DEEP_H = 2.0
STAGE_MOST = 0.4
#: A stage's front runs at least this share of the room across: it reads as the room's end.
STAGE_FRONT_MIN = 0.5
#: Where a drawn stage's own depth holds none, the depths tried instead stand this far apart (u).
STAGE_DEPTH_STEP = 4.0


def _floor_ring(room) -> Optional[List[Tuple[float, float]]]:
    """The room's floor edge as one ring, counter-clockwise from above: its Box, or its
    Outline's wall edges chained; None when they don't close into one ring."""
    o = room.outline
    if o is None:
        (x0, y0, _), (x1, y1, _) = room.bounds
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    from .outline import _wall_edges
    edges = _wall_edges(o.cells)
    if not edges:
        return None
    nxt: Dict[int, int] = {}
    for i, j in edges:
        if i in nxt:
            return None             # a pinch: two rings meet at a corner
        nxt[i] = j
    start = edges[0][0]
    ring, k = [], start
    while k is not None and len(ring) <= len(edges):
        ring.append(k)
        k = nxt.get(k)
        if k == start:
            break
    if k != start or len(ring) != len(edges):
        return None                 # more than one ring (an island), or an open one
    return [(float(o.verts[i][0]), float(o.verts[i][1])) for i in ring]


def _end_piece(ring: Sequence[Tuple[float, float]], far: str, deep: float
               ) -> Optional[Tuple[List[Tuple[float, float]], float, float]]:
    """The floor ``deep`` in from its ``far`` end (``ring``: the floor's edge), cut off by one
    straight front across the room: (its plan, counter-clockwise, and where the front meets the
    walls, low and high along it). None when the front meets the walls other than twice (the
    end isn't one piece)."""
    axis = 1 if far in "NS" else 0
    sign = 1.0 if far in "NE" else -1.0
    end = max(sign * p[axis] for p in ring)
    line = sign * (end - deep)              # the front's coordinate
    inside = [sign * (p[axis] - line) >= 0 for p in ring]
    out: List[Tuple[float, float]] = []
    cuts: List[float] = []
    n = len(ring)
    for k in range(n):
        pa, pb = ring[k], ring[(k + 1) % n]
        ia, ib = inside[k], inside[(k + 1) % n]
        if ia:
            out.append(pa)
        if ia != ib:
            t = (pa[axis] - line) / (pa[axis] - pb[axis])
            q = (pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t)
            q = (q[0], line) if axis == 1 else (line, q[1])
            out.append(q)
            cuts.append(q[1 - axis])
    # No corner twice (a wall's corner on the front itself).
    out = [q for k, q in enumerate(out) if math.hypot(q[0] - out[k - 1][0], q[1] - out[k - 1][1]) > 1e-6]
    if len(cuts) != 2 or len(out) < 3:
        return None
    return out, min(cuts), max(cuts)


def _fans(plan) -> bool:
    """Does ``plan``'s top fan from its middle as the mesh builds a solid's
    (``geometry._add_solid``), every triangle facing up?"""
    from .geometry import _solid_ring
    pts = _solid_ring(plan)
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return all((a[0] - cx) * (b[1] - cy) - (a[1] - cy) * (b[0] - cx) > 1e-9
               for a, b in zip(pts, pts[1:] + pts[:1]))


def _other_depths(drawn: float, least: float, most: float) -> List[float]:
    """The depths from ``least`` to ``most``, ``STAGE_DEPTH_STEP`` apart, nearest ``drawn``
    first."""
    steps = int(max(most - least, 0.0) // STAGE_DEPTH_STEP) + 1
    return sorted((least + k * STAGE_DEPTH_STEP for k in range(steps)), key=lambda d: (abs(d - drawn), d))


def _stage(grid: RoomGrid, ask: Ask, axes: Sequence[Tuple[float, float]] = (),
           any_depth: bool = False) -> Optional[Feature]:
    """A stage (S-426-Req-2): a dais across the whole of one end of the room, wall to wall,
    its steps across its whole front, as a playhouse's. It is the room's own floor beyond a
    straight front, so it meets the walls however they run; it takes ``ask.share`` of the floor
    (at least ``STAGE_MIN_DEEP_H`` deep, at most ``STAGE_MOST`` of the room's length), at the
    end furthest from the doors that holds one: one piece, its front at least
    ``STAGE_FRONT_MIN`` of the room across, its steps on floor, no door's way, nothing placed,
    no cut's way in and no lava on it or its steps, and the doors still joined. ``any_depth``,
    for a built room whose line drew this form: where no end holds one that deep (a wall's jog in the
    way of its front), the ends are tried again at the other depths it may have, nearest first.
    None when no end holds one; a room with a basin set square in it (``axes``) takes none, as its dais
    lines up on the basin instead."""
    if axes:
        return None
    ring = _floor_ring(grid.room)
    if ring is None:
        return None
    cx, cy = (grid.x0 + grid.x1) / 2, (grid.y0 + grid.y1) / 2
    door_x = [grid.xs[c[0]] for c in grid.door_cells] or [cx]
    door_y = [grid.ys[c[1]] for c in grid.door_cells] or [cy]

    def clearance(side: str) -> float:
        if side in "NS":
            y = grid.y1 if side == "N" else grid.y0
            return float(min(abs(y - v) for v in door_y))
        x = grid.x1 if side == "E" else grid.x0
        return float(min(abs(x - v) for v in door_x))

    floor_area = float(grid.floor.sum()) * CELL * CELL
    least = STAGE_MIN_DEEP_H * grid.h
    wide, tall = grid.x1 - grid.x0, grid.y1 - grid.y0
    spans = {far: (tall, wide) if far in "NS" else (wide, tall) for far in "NSEW"}   # along, across
    ends = sorted("NSEW", key=lambda f: (-clearance(f), f))
    deeps = {far: max(least, ask.share * floor_area / max(spans[far][1], 1e-6)) for far in ends}
    tries = [(far, deeps[far]) for far in ends]
    if any_depth:
        tries += [(far, d) for far in ends
                  for d in _other_depths(deeps[far], least, STAGE_MOST * spans[far][0])]
    for far, deep in tries:
        length, across = spans[far]
        if deep > STAGE_MOST * length:
            continue
        piece = _end_piece(ring, far, deep)
        if piece is None:
            continue
        plan, lo, hi = piece
        raised = _raised(grid, ask, plan, lo, hi, far, STAGE_FRONT_MIN * across, grid.spine)
        if raised is None:
            continue
        feat, cells, walk = raised
        grid.taken |= cells
        if walk:
            grid.raised |= cells
        return feat
    return None


def _raised(grid: RoomGrid, ask: Ask, plan, lo: float, hi: float, far: str, front_min: float,
            way: np.ndarray, height: Optional[float] = None
            ) -> Optional[Tuple[Feature, np.ndarray, bool]]:
    """The floor ``plan`` toward the room's ``far`` side raised as a dais, its steps across its
    whole front (``lo`` to ``hi`` along it: a stage's, ``_stage``; an aisle's side, ``_aisle``):
    (it, the cells it and its steps take, whether the gate walks over it), or None where it
    doesn't stand: its front under ``front_min``, a top that doesn't fan, no headroom, steps off
    the floor, or a door's way (``way``), something placed, a cut's way in or lava on it or its
    steps, or the doors no longer joined. ``height``: its top's, where ``plan`` is one piece of a
    floor that has one height (``_aisle``); None reads it over ``plan``. Takes nothing from
    ``grid``."""
    from .geometry import dais_steps, step_plans
    o = grid.room.outline
    toward = {"N": "S", "S": "N", "E": "W", "W": "E"}[far]
    if hi - lo < front_min or not _fans(plan):
        return None
    xs, ys = [p[0] for p in plan], [p[1] for p in plan]
    box = (min(xs), min(ys), max(xs), max(ys))
    if height is None:
        height = _raised_height(grid, ask, box)
    if height is None:
        return None
    feat = Feature(DAIS, plan, height=round(height, 3), steps_side=toward)
    steps = step_plans(feat, dais_steps(feat.height), across=True)
    # The steps stand on floor: each one's corners, a hair in from their ends.
    if o is not None and steps:
        k = 0 if far in "NS" else 1
        corners = []
        for st in steps:
            for q in st:
                q = list(q)
                q[k] = min(max(q[k], lo + 0.01), hi - 0.01)
                corners.append(q)
        if not o.contains(np.array(corners)).all():
            return None
    run = _steps_run(height)
    grown = (box[0] - (run if toward == "W" else 0), box[1] - (run if toward == "S" else 0),
             box[2] + (run if toward == "E" else 0), box[3] + (run if toward == "N" else 0))
    cells = grid.rect(grown) & grid.outline_floor
    if not cells.any() or (cells & ~grid.floor).any() \
            or (cells & (way | grid.taken | grid.keep)).any():
        return None
    walk = height > max(o.lift if o is not None and o.lift else (0.0,)) + 0.5
    if not grid.keeps_throats(cells) or not grid.doors_stay_joined(cells, raised=walk):
        return None
    return feat, cells, walk


def _raised_height(grid: RoomGrid, ask: Ask, box) -> Optional[float]:
    """A raised floor's height over ``box`` as a dais's: its rise over the floor's highest lift
    under it, the headroom kept; None where the room has too little."""
    o = grid.room.outline
    rise = (ask.height_h or DAIS_RISE_H) * grid.h
    lift = _over(grid.room, o.lift if o is not None else (), box)
    room_rise = grid.room.height - _over(grid.room, o.drop if o is not None else (), box) - lift \
        - MIN_HEAD_H * grid.h
    if room_rise < min(rise, DAIS_LOW_H * grid.h):
        return None
    return lift + min(rise, room_rise)


#: A sunken aisle's walkway runs at least this share of the room across (S-427-Req-1): it reads
#: as the room's thoroughfare, not a gap between two daises. Its raised sides each run at least
#: ``STAGE_FRONT_MIN`` of the room's length; a piece of one (a side door's way cuts it) at least
#: ``AISLE_PIECE_H`` (in H) along the walkway, else that floor stays down between two side doors;
#: against an end wall it takes no aisle, as the side would stop short of its wall.
AISLE_SHARE = 1.0 / 3.0
AISLE_PIECE_H = 4.0
#: A sunken aisle's POI stands this far (in H) short of its walkway's far end: room behind it for
#: what the walkway leads to, a throne (S-426 task 6).
HEAD_BACK_H = 1.5


def _bounds(plan) -> Tuple[float, float, float, float]:
    xs, ys = [p[0] for p in plan], [p[1] for p in plan]
    return min(xs), min(ys), max(xs), max(ys)


def _jogs(plan, axis: int) -> List[float]:
    """Where on ``axis`` the corners stand at which ``plan`` (counter-clockwise) turns back into
    itself, as it does round a wall's jog."""
    before, after = plan[-1:] + plan[:-1], plan[1:] + plan[:1]
    return sorted({b[axis] for a, b, c in zip(before, plan, after)
                   if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < -1e-6})


def _fanned(part, axis: int) -> List[Tuple[List[Tuple[float, float]], float, float]]:
    """``part`` (its plan, and where it runs from and to on ``axis``) as pieces whose tops fan
    (``_fans``): itself, else cut at its walls' jogs (``_jogs``), each piece as long as its top
    still fans, so that together they cover all of it; none where no jog's cut makes it fan."""
    plan, q0, q1 = part
    if _fans(plan):
        return [part]
    cuts = [q for q in _jogs(plan, axis) if q0 + 1e-6 < q < q1 - 1e-6] + [q1]
    out, start = [], q0
    while start < q1:
        for end in reversed([q for q in cuts if q > start]):
            piece = _clip(_clip(plan, axis, start, False), axis, end, True)
            if len(piece) >= 3 and _fans(piece):
                break
        else:
            return []
        out.append((piece, start, end))
        start = end
    return out


def _without_spikes(plan) -> List[Tuple[float, float]]:
    """``plan`` without a corner twice, and without the corners where its edge goes out and
    straight back, as a clip along a wall's jog leaves them."""
    out = list(plan)
    i = 0
    while i < len(out) and len(out) > 2:
        a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        if abs(u[0] * v[1] - u[1] * v[0]) < 1e-6 and u[0] * v[0] + u[1] * v[1] <= 1e-12:
            del out[i]
            i = max(i - 1, 0)
        else:
            i += 1
    return out


def _clip(plan, axis: int, bound: float, low: bool) -> List[Tuple[float, float]]:
    """``plan`` (counter-clockwise) clipped to the half-plane ``axis`` at most ``bound`` (``low``)
    or at least it: still counter-clockwise, no corner twice."""
    sign = 1.0 if low else -1.0
    inside = [sign * (bound - p[axis]) >= 0 for p in plan]
    out: List[Tuple[float, float]] = []
    n = len(plan)
    for i in range(n):
        pa, pb = plan[i], plan[(i + 1) % n]
        if inside[i]:
            out.append(pa)
        if inside[i] != inside[(i + 1) % n]:
            t = (bound - pa[axis]) / (pb[axis] - pa[axis])
            q = (pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t)
            out.append((bound, q[1]) if axis == 0 else (q[0], bound))
    return _without_spikes(out)


def _aisle(grid: RoomGrid, ask: Ask, doors: Sequence,
           axes: Sequence[Tuple[float, float]] = ()) -> Optional[List[Feature]]:
    """A sunken aisle (S-427-Req-1): the room's middle walkway left at its floor, and the floor
    along both its sides raised as a dais (``_raised``), wall to wall, steps down into the
    walkway along each one's whole front, as a nave's. The walkway runs between the end walls
    holding the most doors (the room's long axis on a tie), through those doors, and at least
    ``AISLE_SHARE`` of the room across, about their middle. A door in a side wall keeps its way
    to the walkway at the floor, a cross passage cutting that side in two (a transept), and the
    walkway and those ways join the Spine. Each side is at least ``STAGE_MIN_DEEP_H`` deep; both
    sides, or none: a room with a basin set square in it (``axes``) takes none, as its dais
    lines up on the basin instead."""
    from .geometry import TREAD_DEPTH
    if axes or not doors:
        return None
    ring = _floor_ring(grid.room)
    if ring is None:
        return None
    on_x = sum(d[0] in "EW" for d in doors)          # doors at the ends of a walkway along x
    on_y = len(doors) - on_x
    long_x = grid.x1 - grid.x0 >= grid.y1 - grid.y0
    k = 1 if (on_x, long_x) > (on_y, not long_x) else 0  # the walkway's across axis
    ends, pair = ("EW", ("S", "N")) if k == 1 else ("NS", ("W", "E"))
    if not any(d[0] in ends for d in doors):
        return None
    reach = SPINE_HALF_H * grid.h + CELL
    a0, a1 = min(p[k] for p in ring), max(p[k] for p in ring)
    # The walkway holds the end doors' ways, at least AISLE_SHARE across about their middle.
    lo = min(c0 for side, c0, _c1 in doors if side in ends) - reach
    hi = max(c1 for side, _c0, c1 in doors if side in ends) + reach
    want = AISLE_SHARE * (a1 - a0)
    if hi - lo < want:
        mid = (lo + hi) / 2
        lo, hi = mid - want / 2, mid + want / 2
    # Each side door's way, the walkway's floor through its side: (its side, low, high along).
    cross = [(side, c0 - reach, c1 + reach) for side, c0, c1 in doors if side not in ends]
    coords = grid.gy if k == 1 else grid.gx
    along = grid.gx if k == 1 else grid.gy
    way = (coords > lo) & (coords < hi)
    for side, b0, b1 in cross:
        way |= (along > b0) & (along < b1) & ((coords >= hi) if side in "NE" else (coords <= lo))
    for d in doors:
        way |= grid.rect(grid.door_clear(d))
    way &= grid.floor
    length = (grid.x1 - grid.x0) if k == 1 else (grid.y1 - grid.y0)
    rise = (ask.height_h or DAIS_RISE_H) * grid.h
    flat = _steps_run(max(min(rise, grid.room.height - MIN_HEAD_H * grid.h), 0.0))
    taken, raised = grid.taken.copy(), grid.raised.copy()
    out: List[Feature] = []
    for far in pair:
        cuts = sorted((b0, b1) for side, b0, b1 in cross if side == far)
        run, made = flat, None
        for _again in range(3):
            deep = (a1 - (hi + run)) if far in "NE" else ((lo - run) - a0)
            if deep < STAGE_MIN_DEEP_H * grid.h:
                break
            piece = _end_piece(ring, far, deep)
            if piece is None:
                break
            plan, p0, p1 = piece
            # The side, less each side door's way: the pieces between them.
            parts, start, short = [], p0, False
            for b0, b1 in cuts + [(p1, p1)]:
                end = min(b0, p1)
                if end - start >= AISLE_PIECE_H * grid.h:
                    part = _clip(_clip(plan, 1 - k, start, False), 1 - k, end, True)
                    if len(part) >= 3:
                        parts.append((part, start, end))
                elif end - start > TREAD_DEPTH and (start == p0 or end == p1):
                    short = True        # floor left down against an end wall: a gap in the side
                start = max(start, b1)
            if short or not parts or sum(q1 - q0 for _p, q0, q1 in parts) < STAGE_FRONT_MIN * length:
                break
            # Each stretch between doors has one height, whatever pieces its walls' jogs cut it
            # into (S-427-Req-1): read over the whole of it.
            heights = [_raised_height(grid, ask, _bounds(part)) for part, _q0, _q1 in parts]
            pieces = [_fanned(part, 1 - k) for part in parts]
            # A higher side (the floor lifts under it) needs a longer flight: again with it.
            if any(z is None for z in heights) or not all(pieces):
                break
            longest = max(_steps_run(z) for z in heights)
            if longest > run + 1e-6:
                run = longest
                continue
            # Each piece in turn, the ones before it taken.
            snap, got = (grid.taken.copy(), grid.raised.copy()), []
            todo = [(piece, height) for stretch, height in zip(pieces, heights) for piece in stretch]
            for (part, q0, q1), height in todo:
                one = _raised(grid, ask, part, q0, q1, far, 0.0, way, height)
                if one is None:
                    break
                got.append(one[0])
                grid.taken |= one[1]
                if one[2]:
                    grid.raised |= one[1]
            if len(got) == len(todo):
                made = got
            else:
                grid.taken, grid.raised = snap
            break
        if made is None:
            grid.taken, grid.raised = taken, raised
            return None
        out += made
    # The side doors' ways stay clear of what's placed after, as the Spine does.
    walkway = (coords > lo) & (coords < hi)
    grid.spine |= way & ~grid.taken & ~walkway
    grid.walkway = way & ~grid.taken & walkway
    grid.aisle = (k, _walkway_middle(out, k))
    return out


def _walkway_middle(sides: Sequence[Feature], k: int) -> float:
    """Where a sunken aisle's middle line lies across axis ``k``: halfway between the feet of
    the steps of its two sides."""
    low, high = [], []
    for side in sides:
        coords = [p[k] for p in side.plan]
        run = _steps_run(side.height)
        if side.steps_side in ("N", "E"):        # the low side: its steps go up the axis
            low.append(max(coords) + run)
        else:
            high.append(min(coords) - run)
    return (max(low) + min(high)) / 2


def _walkway_head(grid: RoomGrid) -> Optional[Tuple[float, float]]:
    """Where a sunken aisle's POI stands: on its middle line, ``HEAD_BACK_H`` short of the far
    end of its floor, so a throne fits behind it at the head of the walkway. None where the
    middle line has no open floor."""
    k, middle = grid.aisle
    along = 1 - k
    far = _door_side(grid)[along]
    sign = -1.0 if far < 0 else 1.0
    reach = int(math.ceil(BODY_RADIUS / CELL)) + 1
    walls = binary_dilation(np.pad(~grid.floor, 1, constant_values=True), iterations=reach)[1:-1, 1:-1]
    free = grid.floor & ~walls & ~binary_dilation(grid.taken, iterations=reach)
    xy = np.stack([grid.gx, grid.gy])
    on_line = np.argwhere(free & (np.abs(xy[k] - middle) <= CELL / 2))
    if not len(on_line):
        return None
    at = sign * xy[along][on_line[:, 0], on_line[:, 1]]
    cell = on_line[int(np.abs(at - (at.max() - HEAD_BACK_H * grid.h)).argmin())]
    point = [float(grid.xs[cell[0]]), float(grid.ys[cell[1]])]
    point[k] = middle
    return point[0], point[1]


def _covers_poi(plan, pois: Sequence[POI]) -> bool:
    """Does the solid ``plan``, grown by a body's radius, hold any of ``pois``?"""
    pts = np.array(plan)
    lo, hi = pts.min(axis=0) - BODY_RADIUS, pts.max(axis=0) + BODY_RADIUS
    return any(lo[0] <= p.x <= hi[0] and lo[1] <= p.y <= hi[1] for p in pois)


def _middle(plan) -> Tuple[float, float]:
    """The middle of ``plan``'s floor (its area's centroid)."""
    pts = np.asarray(plan, dtype=np.float64)
    x, y = pts[:, 0], pts[:, 1]
    xn, yn = np.roll(x, -1), np.roll(y, -1)
    cross = x * yn - xn * y
    a = cross.sum() / 2
    if abs(a) < 1e-9:
        return float(x.mean()), float(y.mean())
    return float(((x + xn) * cross).sum() / (6 * a)), float(((y + yn) * cross).sum() / (6 * a))


def _before_solid(poi: POI, dais: Feature, plan, centre=None) -> POI:
    """``poi`` moved onto ``dais``'s top between the solid ``plan`` standing on it and the
    dais's edge on its steps side, halfway, along the line from the dais's centre (``centre``,
    else its plan's corners' mean)."""
    d = {"N": (0.0, 1.0), "S": (0.0, -1.0), "E": (1.0, 0.0), "W": (-1.0, 0.0)}.get(dais.steps_side)
    if d is None:
        return poi
    c = np.array(dais.plan).mean(axis=0) if centre is None else np.asarray(centre, dtype=np.float64)
    reach = lambda pts: float(max((np.array(pts) - c) @ np.array(d)))
    t = (reach(plan) + reach(dais.plan)) / 2
    return replace(poi, x=float(c[0] + d[0] * t), y=float(c[1] + d[1] * t))


def _steps_run(height: float) -> float:
    from .geometry import RISER_CAP, TREAD_DEPTH, dais_steps
    return dais_steps(height) * TREAD_DEPTH if height > RISER_CAP else 0.0


# ---------------------------------------------------------------------------
# Floor cuts: a sunken floor and a pit (step 328, S-328-Req-2; S-320 design "The build")
# ---------------------------------------------------------------------------

#: A sunken floor: this deep, in H, never past ``SUNKEN_DEEPEST`` (u: inside the gate's room
#: floor band, ``analyzer.traverse.FLOOR_Z_TOL`` 8 u); this share of the room's floor, at
#: least ``CUT_MIN_H`` across; steps down its side facing the doors (``dais_steps``).
SUNKEN_DEPTH_H = (0.6, 1.3)
SUNKEN_DEEPEST = 7.5
SUNKEN_SHARE = (0.1, 0.25)
SUNKEN_ASPECT = (1.0, 1.5)
CUT_MIN_H = 2.0
#: Floor left at a sunken floor's foot past its steps, in H.
SUNKEN_FOOT_H = 1.5
#: A pit: this deep, in H, long and wide (H); its ramp out runs the length of its side
#: facing the doors, this wide (H), at a grade of at most ``PIT_GRADE`` (the layout's ramp
#: grade, 0.5), so a long pit is the deep one.
PIT_DEPTH_H = (2.0, 3.0)
PIT_LONG_H = (4.0, 6.0)
PIT_SHORT_H = (3.0, 4.0)
PIT_GRADE = 0.5
RAMP_WIDTH_H = 1.25
#: A cut stands on floor flat within this (u): its steps and ramp meet the floor level.
CUT_FLAT = 0.25
CUT_SCALES = (1.0, 0.85, 0.7)


def _box_plan(box: Tuple[float, float, float, float]) -> List[Tuple[float, float]]:
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _door_facing(grid: RoomGrid) -> Tuple[str, str]:
    """(the side facing the doors on the room's x axis, on its y axis)."""
    fx, fy = _door_side(grid)
    return ("W" if fx > 0 else "E"), ("S" if fy > 0 else "N")


#: A cut's spots past its arrangement's own: this many cell centres where its box fits on
#: clear floor, nearest the arrangement's spots (step 333: an arrangement's few spots mostly
#: met the Spine, which runs through a room's middle between its doors).
CUT_NEAREST = 8


def _clear_spots(grid: RoomGrid, clear: np.ndarray, lx: float, ly: float,
                 spots: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """Cell centres where an ``lx`` by ``ly`` box centred there lies on ``clear`` cells only,
    the ``CUT_NEAREST`` nearest the first of ``spots`` (the arrangement's best)."""
    hx, hy = int(lx / 2 // CELL), int(ly / 2 // CELL)
    nx, ny = clear.shape
    if not spots or 2 * hx + 1 > nx or 2 * hy + 1 > ny:
        return []
    # A box centred on cell (i, j) covers cells i-hx..i+hx, j-hy..j+hy: it fits where none
    # of them is blocked (a summed-area table of the blocked cells).
    sat = np.pad(np.cumsum(np.cumsum(~clear, 0), 1), ((1, 0), (1, 0)))
    kx, ky = 2 * hx + 1, 2 * hy + 1
    blocked = sat[kx:, ky:] - sat[:-kx, ky:] - sat[kx:, :-ky] + sat[:-kx, :-ky]
    fits = np.argwhere(blocked == 0) + (hx, hy)
    if len(fits) == 0:
        return []
    px, py = spots[0]
    d = np.hypot(grid.xs[fits[:, 0]] - px, grid.ys[fits[:, 1]] - py)
    order = np.argsort(d, kind="stable")[:CUT_NEAREST]
    return [(float(grid.xs[fits[k, 0]]), float(grid.ys[fits[k, 1]])) for k in order]


def _cut(grid: RoomGrid, ask: Ask, form: str, rng: random.Random, below=None,
         pois: Sequence[POI] = ()) -> Optional[Feature]:
    """A sunken floor or a pit (``ask.kind``) at the arrangement's spots, on flat floor clear
    of the ways and the walls and a body's radius from ``pois`` (those already placed: a
    leading line's altar), cut no deeper than ``below(box)`` allows (what lies under the
    room). Its steps (a sunken floor) or ramp (a pit) face the doors. None when none fits."""
    from .geometry import TREAD_DEPTH, dais_steps
    h = grid.h
    wx, wy = _door_facing(grid)
    fx, fy = _door_side(grid)
    door_on_x = abs(fx) >= abs(fy)
    area = float(grid.floor.sum()) * CELL * CELL
    if ask.kind == SUNKEN:
        share = rng.uniform(*SUNKEN_SHARE)
        aspect = rng.uniform(*SUNKEN_ASPECT)
        depth = min(rng.uniform(*SUNKEN_DEPTH_H) * h, SUNKEN_DEEPEST)
        long = math.sqrt(share * area * aspect)
        short = long / aspect
    else:
        long, short = rng.uniform(*PIT_LONG_H) * h, rng.uniform(*PIT_SHORT_H) * h
        depth = rng.uniform(*PIT_DEPTH_H) * h
    spots = _spots(grid, ask, 1, rng)
    steep = _steep_floor(grid)
    o = grid.room.outline
    margin = max(1, int(round(WALL_MARGIN_H * h / CELL)))
    inner = ~binary_dilation(np.pad(~grid.floor, 1, constant_values=True), iterations=margin)[1:-1, 1:-1]
    clear = inner & ~grid.spine & ~grid.taken & ~steep
    for scale in CUT_SCALES:
        for along_x in ((not door_on_x, door_on_x) if ask.kind == SUNKEN else (True, False)):
            lx, ly = (long * scale, short * scale) if along_x else (short * scale, long * scale)
            if min(lx, ly) < CUT_MIN_H * h:
                continue
            if ask.kind == SUNKEN:
                side = wx if door_on_x else wy
                cut_depth = depth
                run = dais_steps(cut_depth) * TREAD_DEPTH
                if (lx if side in "EW" else ly) < run + SUNKEN_FOOT_H * h:
                    continue
            else:
                lane = wy if along_x else wx            # the long side facing the doors
                high = wx if along_x else wy            # its end toward the doors
                side = lane + high
                cut_depth = min(depth, PIT_GRADE * max(lx, ly))
                if cut_depth < PIT_DEPTH_H[0] * h - 1e-9 or min(lx, ly) < (RAMP_WIDTH_H + 1.5) * h:
                    continue
            # The arrangement's own spots, then the nearest where the box lies on clear floor.
            for x, y in spots + _clear_spots(grid, clear, lx, ly, spots):
                box = (x - lx / 2, y - ly / 2, x + lx / 2, y + ly / 2)
                if _covers_poi(_box_plan(box), pois):
                    continue
                cells = grid.rect(box)
                if not cells.any() or (cells & steep).any():
                    continue
                if o is not None and o.lift:
                    rises = [o.rise_at(px, py) for px in (box[0], x, box[2]) for py in (box[1], y, box[3])]
                    if max(abs(r) for r in rises) > CUT_FLAT:
                        continue
                if below is not None and grid.z0 - cut_depth < below(box):
                    continue
                if not grid.clear_for(cells) or not grid.doors_stay_joined(cells):
                    continue
                # Floor to walk in from at its steps or ramp, a wall margin deep, not under
                # another Feature (step 415: lizardman seed 68's room_8 put a sunken floor's
                # steps against a dais's side, 5 u high, and the gate couldn't walk into it).
                reach = WALL_MARGIN_H * h
                apron = {"N": (box[0], box[3], box[2], box[3] + reach),
                         "S": (box[0], box[1] - reach, box[2], box[1]),
                         "E": (box[2], box[1], box[2] + reach, box[3]),
                         "W": (box[0] - reach, box[1], box[0], box[3])}[side[0]]
                if (grid.rect(apron) & grid.taken).any():
                    continue
                plan = dais_plan(form, box, side[0], rng)
                grid.taken |= cells
                grid.keep |= grid.rect(apron)       # and the solids placed after it keep off it
                return Feature(ask.kind, plan, height=-round(cut_depth, 3), steps_side=side)
    return None


# ---------------------------------------------------------------------------
# A bare floor is broken up
# ---------------------------------------------------------------------------

#: How many places a ring of pillars is tried at, each turned on by this share of the gap between
#: two of them.
RING_TURNS = 8


def _turned_ring(grid: RoomGrid, spots: Sequence[Tuple[float, float]], side: float) -> List[Tuple[float, float]]:
    """A ring's ``spots`` about the room's middle, turned to where the most of its pillars,
    ``side`` across, can stand clear of the way through and of every doorway's view; as they
    are where no turn stands more."""
    cx, cy = (grid.x0 + grid.x1) / 2, (grid.y0 + grid.y1) / 2

    def turned(angle: float) -> List[Tuple[float, float]]:
        c, s = math.cos(angle), math.sin(angle)
        return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in spots]

    def standing(ring) -> int:
        plans = [_box_plan((x - side / 2, y - side / 2, x + side / 2, y + side / 2)) for x, y in ring]
        return sum(not grid.hides_a_door(plan) and grid.clear_for(grid.footprint(plan)) for plan in plans)

    step = 2 * math.pi / max(len(spots), 1) / RING_TURNS
    return max((turned(step * k) for k in range(RING_TURNS)), key=standing)


#: A recipe's lines don't know how large the room is, so a hall could stand as one empty box: every
#: line rolled out, no line at all (a passage, a sump), or one plinth in 21,000 u2. A floor whose
#: widest bare circle (clear of walls, pools and its Features) has a radius over ``BARE_H`` (H),
#: or in a rough room ``BARE_ROUGH_H``, stands pillars till none has.
BARE_H = 5.0
BARE_ROUGH_H = 4.5
#: In a rough room that is a mess (its Clutter as written or more), this share of what a bare floor
#: takes is a fallen rock instead of a column, as wide, and this high over the ground (H).
ROCK_SHARE = 0.5
ROCK_H = (1.3, 1.9)
BARE_SIDE_H = {SQUARE: 2.0, CUT: 2.0, ROUGH: 3.0}   # their width, in H, by form (a rock column's is uneven)
#: A built or hewn hall's sets, as shares of a circle's radius from its middle: a pair either way,
#: or a square of four where the circle is over ``BARE_FOUR_H`` (H) and the recipe stood no pillar.
BARE_PAIRS = (((-0.4, 0.0), (0.4, 0.0)), ((0.0, -0.4), (0.0, 0.4)))
BARE_FOUR = ((-0.36, -0.36), (0.36, -0.36), (0.36, 0.36), (-0.36, 0.36))
BARE_FOUR_H = 8.0
BARE_SHIFTS = (1.0, 0.85, 1.15)     # a set is drawn in or out a little where the way through runs under one
BARE_RINGS = 6                      # one pillar alone tries this many rings out, a tenth of the radius apart
BARE_STRETCHES = 8                  # at most this many bare stretches are broken up (an L's arms are two)


def _widest_circle(grid: RoomGrid, bare: np.ndarray) -> Tuple[float, float, float]:
    """The widest circle inside ``bare`` (cells of the plan grid): its middle and its radius. A
    long hall holds a whole row of them: the middle one."""
    far = distance_transform_edt(np.pad(bare, 1))[1:-1, 1:-1] * CELL
    most = np.argwhere(far >= far.max() - CELL)
    i, j = most[np.abs(most - most.mean(0)).sum(1).argmin()]
    return float(grid.xs[i]), float(grid.ys[j]), float(far.max())


def _bare_floor(grid: RoomGrid, features: Sequence[Feature]) -> np.ndarray:
    """The cells of floor nothing breaks up: clear of walls, pools and the Features' own
    outlines. A dais's steps and a cut's way in are bare, though ``grid.taken`` holds them too,
    and so is the floor under a Bridge's slot, which is a hole in the roof."""
    bare = grid.floor & ~grid.walkway
    for f in features:
        bare &= ~grid.footprint(f.plan)
    return bare


def _set_tries(grid: RoomGrid, circles: Sequence[Tuple[float, float, float]], pairs: Sequence,
               squares: Sequence) -> List[List[Tuple[float, float]]]:
    """Where a hall's sets of pillars may stand: each of ``pairs``, and in a wide circle each of
    ``squares``, about each circle's middle, at each of ``BARE_SHIFTS``."""
    tries: List[List[Tuple[float, float]]] = []
    for x, y, r in circles:
        sets = list(pairs) + (list(squares) if r > BARE_FOUR_H * grid.h else [])
        tries += [[(x + dx * r * f, y + dy * r * f) for dx, dy in spots] for spots in sets for f in BARE_SHIFTS]
    return tries


def _lone_tries(circle: Tuple[float, float, float], turn: float) -> List[List[Tuple[float, float]]]:
    """Where one pillar alone may stand: the middle of ``circle``, then further off, eight ways
    round, starting at ``turn``."""
    x, y, r = circle
    tries = [[(x, y)]]
    for ring in range(1, BARE_RINGS + 1):
        off = r * 0.1 * ring
        for eighth in range(8):
            way = turn + math.pi / 4 * eighth
            tries.append([(x + off * math.cos(way), y + off * math.sin(way))])
    return tries


def _stand_pillars(grid: RoomGrid, spots: Sequence[Tuple[float, float]], form: str, rng: random.Random,
                   keep: Sequence[POI], rock: float = 0.0, wide_h: float = 0.0
                   ) -> Optional[Tuple[List[Feature], np.ndarray]]:
    """A pillar at each of ``spots``, or where ``rock`` is over 0 a fallen rock that high over the
    ground, and the cells they cover, or None: a set stands whole or not at all. None stands on
    ``keep``, within a wall margin of what stood before, in the way through or ahead of a doorway.
    ``grid`` is left as it was. ``wide_h``: how wide each is in H (0: ``BARE_SIDE_H``)."""
    side, gap = (wide_h or BARE_SIDE_H[form]) * grid.h, max(1, int(round(WALL_MARGIN_H * grid.h / CELL)))
    before = grid.taken
    grid.taken = before.copy()      # the set's own pillars count against the way through
    pillars: List[Feature] = []
    covered = np.zeros_like(before)
    for at in spots:
        plan = solid_plan(form, *at, side, rng)
        cells = grid.footprint(plan)
        if (_covers_poi(plan, keep) or (binary_dilation(cells, iterations=gap) & before).any()
                or (cells & grid.walkway).any()
                or grid.hides_a_door(plan) or not grid.clear_for(cells) or not grid.doors_stay_joined(cells)):
            break
        grid.taken |= cells
        covered |= cells
        pillars.append(Feature(BOULDER, plan, height=round(_local_lift(grid.room, plan) + rock, 3)) if rock
                       else Feature(PILLAR, plan))
    grid.taken = before
    return (pillars, covered) if len(pillars) == len(spots) else None


def _least_bare(grid: RoomGrid, tries: Sequence, bare: np.ndarray, form: str, rng: random.Random,
                keep: Sequence[POI], rock: float = 0.0) -> Optional[Tuple[List[Feature], np.ndarray]]:
    """Of ``tries``, what leaves the narrowest bare circle. One pillar alone stands only where no
    set does, and then the first that fits."""
    best, narrowest = None, math.inf
    for spots in tries:
        if best is not None and len(spots) == 1:
            break
        stood = _stand_pillars(grid, spots, form, rng, keep, rock)
        if stood is None:
            continue
        left = _widest_circle(grid, bare & ~stood[1])[2]
        if left < narrowest:
            best, narrowest = stood, left
    return best


def _break_up(grid: RoomGrid, form: str, rng: random.Random, placed: Placed, rocks: bool) -> List[Feature]:
    """Pillars for a floor still bare over ``BARE_H``, or over ``BARE_ROUGH_H`` in a rough room
    (``form`` is ``ROUGH``). A built or hewn hall takes the set that leaves the least bare, about
    its own middle or its bare stretch's; a rough room, and a hall no set fits, takes one by the
    bare stretch's middle, which with ``rocks`` may be a fallen rock (``ROCK_SHARE``)."""
    pairs = rng.sample(BARE_PAIRS, 2)       # of two that do as well, either
    squares = [] if any(f.kind == PILLAR for f in placed.features) else [BARE_FOUR]
    # The room's one lamp hangs over its middle (``layout._add_room_lights``): a pillar round it
    # would stand black, so none stands there, as none stands on a POI.
    lamp = POI("", grid.room.center_x, grid.room.center_y, grid.z0)
    keep = [*placed.pois, lamp]
    bare = _bare_floor(grid, placed.features)
    widest_allowed = (BARE_ROUGH_H if form == ROUGH else BARE_H) * grid.h
    out: List[Feature] = []
    for stretch in range(BARE_STRETCHES):
        widest = _widest_circle(grid, bare)
        if widest[2] <= widest_allowed:
            break
        if form == ROUGH:
            circles = []                    # a rock column stands alone
        elif stretch:
            circles = [widest]
        else:
            circles = [_widest_circle(grid, grid.floor), widest]
        tries = _set_tries(grid, circles, pairs, squares) + _lone_tries(widest, rng.uniform(0.0, 2 * math.pi))
        fallen = form == ROUGH and rocks and rng.random() < ROCK_SHARE
        stood = _least_bare(grid, tries, bare, form, rng, keep,
                            rng.uniform(*ROCK_H) * grid.h if fallen else 0.0)
        if stood is None:
            placed.dropped.append("pillar at a bare floor")
            break
        pillars, covered = stood
        grid.taken = grid.taken | covered
        bare = bare & ~covered
        out += pillars
    return out


# ---------------------------------------------------------------------------
# A room of raw rock, earth or ice (S-505-Req-3): no boulders, and a swell of the floor
# (``shapes.mound``) where a built room has a platform
# ---------------------------------------------------------------------------

#: A mound's flat top is its platform drawn in to this share of itself, and out again round
#: what stands on it, with this much room about each of its corners and POIs.
MOUND_TOP = 0.55
MOUND_MARGIN = 1.5
#: A mound's foot stays this far off a doorway, and this far off a block, a cut or a pool; its
#: top stays as far off a pillar.
MOUND_OFF_DOOR = 4.0
MOUND_OFF_SOLID = 1.0
#: The most floor (u2) a mound's foot may shut off, read to the foot itself (``_leaves_no_pocket``).
MOUND_POCKET = 16.0
#: What the record says of a platform whose room holds no whole mound.
NO_MOUND = "dais: no whole mound"


def _drop_features(placed: Placed, gone: Sequence[int]) -> None:
    """Take the features numbered ``gone`` out, and number the POIs' features again."""
    for poi in placed.pois:
        if poi.feature is not None:
            poi.feature = None if poi.feature in gone else poi.feature - sum(i < poi.feature for i in gone)
    placed.features = [f for i, f in enumerate(placed.features) if i not in gone]


def _stands_on_dais(feat: Feature, dais: Feature) -> bool:
    """Whether the solid ``feat`` stands on the platform ``dais``."""
    if feat.kind in CUT_KINDS or feat.kind == DAIS or feat.height <= dais.height:
        return False
    return bool(_inside_plan(dais.plan, *np.array(feat.plan).mean(axis=0)))


def _inside_plan(plan, x: float, y: float) -> bool:
    """Whether (x, y) lies inside the outline ``plan``."""
    inside = False
    for (ax, ay), (bx, by) in zip(plan, list(plan[1:]) + list(plan[:1])):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def _door_lines(room, doors: Sequence) -> List[List[Tuple[float, float]]]:
    """Each door ``(side, c0, c1)`` as the two ends of its line in plan."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    return [[(c0, y1 if side == "N" else y0), (c1, y1 if side == "N" else y0)] if side in "NS"
            else [(x1 if side == "E" else x0, c0), (x1 if side == "E" else x0, c1)]
            for side, c0, c1 in doors]


def _cells_in(grid: RoomGrid, plan) -> np.ndarray:
    """The grid's cells whose middles lie inside the outline ``plan``, convex or not."""
    inside = np.zeros(grid.gx.shape, bool)
    for (ax, ay), (bx, by) in zip(plan, list(plan[1:]) + list(plan[:1])):
        if ay != by:
            inside ^= ((ay > grid.gy) != (by > grid.gy)) & (grid.gx < ax + (grid.gy - ay) * (bx - ax) / (by - ay))
    return inside


def _all_behind_doors(grid: RoomGrid, loose: np.ndarray, pocket: float = LOOSE_POCKET) -> bool:
    """Are the doors in one piece of the floor ``loose``, and every other piece smaller than
    ``pocket`` (u2)?"""
    labels, count = label(loose)
    doors = {int(labels[cell]) for cell in grid.door_cells} - {0}
    sizes = np.bincount(labels[loose & ~grid.cut_loose], minlength=count + 1)
    return len(doors) <= 1 and not any(sizes[k] * CELL * CELL >= pocket
                                       for k in range(1, count + 1) if k not in doors)


def _leaves_no_pocket(grid: RoomGrid, ground, solids: Sequence, more: Sequence = ()) -> bool:
    """With the floor under a mound (``ground``) and the ``solids`` both left out, are the doors
    still joined, and no floor behind either cut off? A mound could be walked over, but the walk
    reads the floor under it as taken. Read twice: with the mound as any solid, a body's radius
    round it (``RoomGrid._loose``), and as the walk gate reads it, taken to its foot and no
    farther, having no upright side. The floor beside the foot then shows at its full width: a
    strip there that the first reading takes for nooks too small to count. A cell's middle can
    miss half of a strip a body wide, so this reading allows only ``MOUND_POCKET``. ``more``: the
    feet of the room's other mounds and heaps, read with ``ground``: two of them can shut off
    between them what neither does alone."""
    foot = _cells_in(grid, ground)
    for other in more:
        foot |= _cells_in(grid, other)
    others = np.zeros_like(foot)
    for plan in solids:
        others |= _cells_in(grid, plan)
    return (_all_behind_doors(grid, grid._loose(foot | others))
            and _all_behind_doors(grid, grid._loose(others) & ~foot, MOUND_POCKET))


def _mound_top(grid: RoomGrid, placed: Placed, dais: Feature, doors: Sequence, holes: Sequence,
               hold: Sequence[Tuple[float, float]] = ()) -> Optional[List[Tuple[float, float]]]:
    """The flat top of the mound that takes the platform ``dais``'s place, or None where none
    stands whole: its top on the floor, its foot clear of every doorway, of ``holes`` (the
    pools' rims), of every cut and of every block that isn't on it, and
    no floor shut off behind it. A pillar may rise out of its slope, as out of any floor, but
    not out of its top. ``hold``: more points the top has round it, with the same room."""
    room = grid.room
    on = [f for f in placed.features if _stands_on_dais(f, dais)]
    standing = [p for p in placed.pois if _on_dais(p, dais, room.floor_z)]
    m = MOUND_MARGIN
    points = [(q[0] + dx, q[1] + dy)
              for q in [c for f in on for c in f.plan] + [(p.x, p.y) for p in standing] + list(hold)
              for dx, dy in ((-m, -m), (m, -m), (m, m), (-m, m))]
    top = mound.top_of(dais.plan, MOUND_TOP, points)
    if top is None or not mound.top_in_room(room, top):
        return None
    ground = mound.foot(room, top, dais.height)
    if not all(mound.clear_of(ground, line, MOUND_OFF_DOOR) for line in _door_lines(room, doors)):
        return None
    pillars = [f.plan for f in placed.features if f.kind == PILLAR]
    others = [f.plan for f in placed.features if f.kind not in (DAIS, PILLAR) and f not in on]
    if not all(mound.clear_of(ground, plan, MOUND_OFF_SOLID) for plan in [*others, *holes]):
        return None
    if not all(mound.clear_of(top, plan, MOUND_OFF_SOLID) for plan in pillars):
        return None
    return top if _leaves_no_pocket(grid, ground, [*others, *pillars]) else None


def _on_dais(poi: POI, dais: Feature, floor_z: float) -> bool:
    """Whether ``poi`` is on the platform's top."""
    return abs(poi.z - floor_z - dais.height) < 0.01 and _inside_plan(dais.plan, poi.x, poi.y)


def _is_cut_block(feat: Feature) -> bool:
    """Whether ``feat`` is a boulder or a block, which raw rock does not hold: to a stranger a
    flat-topped block is a sawn-off stump, and a seat on one on a swell of the floor is two
    seats, one on the other."""
    return feat.kind in (BOULDER, PLINTH)


# ---------------------------------------------------------------------------
# The seat of a throne room of raw rock (S-509-Req-5): no block, a swell of the floor
# ---------------------------------------------------------------------------

#: The swell under a ruler's seat has room for a square this much (u) wider than its race's body
#: height, and ``MOUND_MARGIN`` more each side: a throne stands its sitter's height and 6 u
#: (``decor.placement.THRONE_OVER_SITTER``) and none of the packs' is wider than that by more
#: than the margin.
SEAT_ACROSS_OVER = 6.0
#: Where no swell stands whole where the block was, it is tried this far from there (u), in steps
#: of ``SEAT_STEP``, the nearest first.
SEAT_SEARCH = 24.0
SEAT_STEP = 2.0
#: What the record says of a throne room of raw rock that holds no swell for its seat.
NO_SEAT_SWELL = "seat: no whole mound"


def _seat_square(middle: Tuple[float, float], across: float) -> List[Tuple[float, float]]:
    """The corners of a square ``across`` u about ``middle``, counter-clockwise from above."""
    (x, y), h = middle, across / 2
    return [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]


def _way_to_door(grid: RoomGrid, at: Tuple[float, float]) -> Tuple[float, float]:
    """The way from ``at`` to the nearest door, along the room's nearest axis."""
    doors = [(float(grid.xs[i]), float(grid.ys[j])) for i, j in grid.door_cells] or [(at[0], grid.y0)]
    door = min(doors, key=lambda d: math.dist(d, at))
    dx, dy = door[0] - at[0], door[1] - at[1]
    if abs(dx) >= abs(dy):
        return (math.copysign(1.0, dx), 0.0)
    return (0.0, math.copysign(1.0, dy))


def _way_is_open(grid: RoomGrid, middle: Tuple[float, float], pillars: Sequence) -> bool:
    """Whether no column of ``pillars`` (plans) stands on the straight way from a seat at
    ``middle`` to the nearest door, where the runner lies."""
    way = np.array(_way_to_door(grid, middle))
    doors = [(grid.xs[i], grid.ys[j]) for i, j in grid.door_cells]
    far = max((float(np.dot(np.subtract(d, middle), way)) for d in doors), default=0.0)
    lane = _near_line(grid, np.array(middle), np.array(middle) + way * far, (grid.h + SEAT_ACROSS_OVER) / 2)
    return not any((lane & _cells_in(grid, plan)).any() for plan in pillars)


def _seat_swell(grid: RoomGrid, placed: Placed, at: Tuple[float, float], doors: Sequence,
                holes: Sequence) -> Optional[Feature]:
    """A swell of the floor for a seat, its top's middle at ``at`` or as near as one stands whole:
    on the floor, every face walkable, its foot clear of every doorway, of every cut and of the
    tops of the other mounds, and no floor shut off behind it. As high as a platform rises, else
    as a low room's does. A spot whose way to the door no column stands on is taken before one
    nearer."""
    room = grid.room
    across = grid.h + SEAT_ACROSS_OVER
    steps = [k * SEAT_STEP for k in range(-int(SEAT_SEARCH // SEAT_STEP), int(SEAT_SEARCH // SEAT_STEP) + 1)]
    shifts = sorted(((dx, dy) for dx in steps for dy in steps), key=lambda d: (math.hypot(*d), d))
    others = [f for f in placed.features if f.kind == DAIS]
    o = room.outline
    pillars = [f.plan for f in placed.features if f.kind == PILLAR]
    for open_way, rise in ((True, DAIS_RISE_H), (True, DAIS_LOW_H), (False, DAIS_RISE_H), (False, DAIS_LOW_H)):
        for dx, dy in shifts:
            square = _seat_square((at[0] + dx, at[1] + dy), across)
            if not mound.top_in_room(room, square) or \
                    (open_way and not _way_is_open(grid, (at[0] + dx, at[1] + dy), pillars)):
                continue
            box = (square[0][0], square[0][1], square[2][0], square[2][1])
            lift = _over(room, o.lift if o is not None else (), box)
            swell = Feature(DAIS, square, height=round(lift + rise * grid.h, 3))
            top = _mound_top(grid, placed, swell, doors, holes, hold=square)
            if top is None or not mound.walks_all_over(room, top, swell.height):
                continue
            ground = mound.foot(room, top, swell.height)
            if not all(mound.clear_of(ground, f.plan, MOUND_OFF_SOLID) for f in others):
                continue
            swell.plan = top
            if _keeps_the_walk(grid, placed.features, swell):
                return swell
    return None


def _raise_seat(room, placed: Placed, stands: Sequence[Feature], doors: Sequence, slots: Sequence,
                lava: Sequence, body_height: float) -> None:
    """The swell of floor a throne room of raw rock seats its ruler on: the mound under the
    ruler's spot where it holds where the block was drawn (``stands``), else one swollen there,
    or behind the ruler's spot where no block was drawn. The ruler's POI names the swell and
    stands before its middle, where the seat goes; a room whose recipe drew the block and no
    ruler's spot (no dais) gets one."""
    middles = [_middle(f.plan) for f in stands]
    boss = next((p for p in placed.pois if p.purpose == "boss"), None)
    if boss is None:
        if not middles:
            return
        boss = POI("boss", middles[0][0], middles[0][1], room.floor_z)
    grid = RoomGrid(room, doors, slots, body_height, lava)
    across = body_height + SEAT_ACROSS_OVER
    swell = None if boss.feature is None else placed.features[boss.feature]
    if swell is None or swell.kind != DAIS or not all(_inside_plan(swell.plan, *m) for m in middles):
        spot = (boss.x, boss.y)
        if middles:
            at = min(middles, key=lambda m: math.dist(m, spot))
        else:
            way = _way_to_door(grid, spot)
            at = (spot[0] - way[0] * across / 2, spot[1] - way[1] * across / 2)
        swell = _seat_swell(grid, placed, at, doors, [list(rim) for rim in lava])
        if swell is None:
            placed.dropped.append(NO_SEAT_SWELL)
            return
        end = len(placed.features) - placed.bare_pillars
        for poi in placed.pois:
            if poi.feature is not None and poi.feature >= end:
                poi.feature += 1
        placed.features.insert(end, swell)
        boss.feature = end
        if boss not in placed.pois:
            placed.pois.append(boss)
    # The seat stands on the swell's middle, and the ruler before it, toward the way in.
    middle = _middle(swell.plan)
    way = _way_to_door(grid, middle)
    boss.x, boss.y = middle[0] + way[0] * across / 2, middle[1] + way[1] * across / 2
    boss.z = room.floor_z + mound.height_at(room, swell.plan, swell.height, boss.x, boss.y)
    boss.z = max(boss.z, room.floor_z + _lift_at(room, boss.x, boss.y))


def _wear_to_rock(room, placed: Placed, doors: Sequence, slots: Sequence, lava: Sequence,
                  body_height: float) -> None:
    """In a room of raw rock, earth or ice: leave out every boulder and every block
    (S-507-Req-1), and make each platform a mound, or nothing where no mound stands whole. A
    throne room's seat stands on a swell of the floor in its block's place (``_raise_seat``,
    S-509-Req-5). A POI stays; what stood on a platform left out stands on the floor. Every
    other feature stays where it was drawn."""
    stands = [f for f in placed.features if f.kind == PLINTH] if room.semantic_type == "throne" else []
    cut = [i for i, f in enumerate(placed.features) if _is_cut_block(f)]
    placed.bare_pillars -= sum(i >= len(placed.features) - placed.bare_pillars for i in cut)
    placed.left_solids = [placed.features[i] for i in cut]
    _drop_features(placed, cut)
    holes = [list(rim) for rim in lava]     # a Bridge slot is in the roof: no hole in the floor
    gone = []
    for i, dais in enumerate(placed.features):
        if dais.kind != DAIS:
            continue
        held = [c for f in stands if _inside_plan(dais.plan, *_middle(f.plan))
                for c in _seat_square(_middle(f.plan), body_height + SEAT_ACROSS_OVER)]
        top = _mound_top(RoomGrid(room, doors, slots, body_height, lava), placed, dais, doors, holes, held)
        if top is not None:
            dais.plan, dais.steps_side = top, ""
            continue
        for f in placed.features:
            if _stands_on_dais(f, dais):
                f.height = round(_local_lift(room, f.plan) + f.height - dais.height, 3)
        for poi in placed.pois:
            if _on_dais(poi, dais, room.floor_z):
                poi.z = room.floor_z + _lift_at(room, poi.x, poi.y)
        gone.append(i)
        placed.dropped.append(NO_MOUND)
    _drop_features(placed, gone)
    if room.semantic_type == "throne":
        _raise_seat(room, placed, stands, doors, slots, lava, body_height)


# ---------------------------------------------------------------------------
# A collapsed gallery of raw rock (S-506-Req-1): heaps of fallen floor against its walls, and in
# a large one a pillar or two of its rock, so the roof that stayed up has something under it
# ---------------------------------------------------------------------------

#: The room type that fell in.
FALLEN_IN = "collapsed_gallery"
#: A gallery over this floor (u2) is large: it takes two or three heaps and one or two pillars.
#: A smaller one takes one or two heaps.
LARGE_GALLERY = 6000.0
#: A heap's height over the floor (its lumps stand higher, ``mound.HEAP_BUMP``), and half its crown's length along the wall and width out
#: from it, all in H.
HEAP_HIGH_H = (0.85, 1.2)
HEAP_LONG_H = (0.8, 1.5)
HEAP_SHORT_H = (0.35, 0.6)
#: No heap is lower than this (H): where the roof leaves less, the spot takes none.
HEAP_LEAST_H = 0.6
#: A heap is tried at its drawn size, and where no spot holds that, at this share of it.
HEAP_SCALES = (1.0, 0.7)
#: A heap's foot stays this far off a doorway (u).
HEAP_OFF_DOOR = 4.0
#: The spots along the walls a heap is tried at are this far apart (u), and this many are tried
#: in full.
HEAP_SPOT_STEP = 6.0
HEAP_TRIES = 40
#: What the record says of a gallery whose walls hold no heap.
NO_HEAP = "heap at a wall"


def _floor_area(grid: RoomGrid) -> float:
    """The room's floor (u2)."""
    return float(grid.floor.sum()) * CELL * CELL


def _wall_spots(grid: RoomGrid) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Spots along the room's walls, each as (the point on the wall, the unit way along it)."""
    spots = []
    for a, b in mound.wall_lines(grid.room):
        length = math.dist(a, b)
        if length < 1e-6:
            continue
        along = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
        count = max(1, int(length // HEAP_SPOT_STEP))
        spots += [((a[0] + along[0] * length * (k + 0.5) / count, a[1] + along[1] * length * (k + 0.5) / count),
                   along) for k in range(count)]
    return spots


def _head_over(room, ground, body_height: float) -> float:
    """What the roof over ``ground`` takes of the room's height: how far it hangs under the
    ceiling there, and a player's headroom."""
    from .wall_styles import MIN_HEAD, MIN_HEAD_H
    xs, ys = [p[0] for p in ground], [p[1] for p in ground]
    low = _over(room, room.outline.drop if room.outline is not None else None,
                (min(xs), min(ys), max(xs), max(ys)))
    return low + max(MIN_HEAD_H * body_height, MIN_HEAD)


def _most_height(spec, room, body_height: float) -> float:
    """How tall ``room`` may stand with what fell in it: as tall as its pillars may stand it
    (``semantics.pillar_lift``), its own height in an outdoor dungeon."""
    from .semantics import PILLAR_LIFT, ROOM_HEIGHT_BAND, _above_limit
    if spec.zone_type == "outdoor_dungeon":
        return room.height
    want = min(room.height * PILLAR_LIFT, ROOM_HEIGHT_BAND[1] * body_height)
    top = room.floor_z + room.height
    return room.height + max(0.0, min(room.floor_z + want, _above_limit(spec, room, top)) - top)


def _heap_top(height: float) -> float:
    """The highest a heap of ``height`` stands: on a lump."""
    return height * (1.0 + mound.HEAP_BUMP)


def _heap_highest(room, feat) -> float:
    """How high the heap ``feat`` stands as it is built: its highest corner over the floor."""
    built = mound.faces(room, feat.plan, feat.height, 1.0, True)
    return max(z for face in built for _x, _y, z in face.corners) - room.floor_z


def _heap_lift(spec, room, body_height: float) -> float:
    """How far ``room`` stands taller so a player on any of its heaps keeps his headroom: no
    less than a roof's step, so no hair of wall shows over a passage (S-493-Req-8), and no
    taller than it may stand (``_most_height``, which its heaps were held to)."""
    from .semantics import ROOF_STEP_LEAST
    short = max((_heap_highest(room, feat) + _head_over(room, mound.foot(room, feat.plan, feat.height, True), body_height)
                 for feat in room.features if feat.kind == DAIS and feat.steps_side == HEAPED),
                default=0.0) - room.height
    if short <= 0.01:
        return 0.0
    return min(max(short, ROOF_STEP_LEAST), _most_height(spec, room, body_height) - room.height)


def _heap_at(grid: RoomGrid, placed: Placed, spot, taken: Sequence, holes: Sequence,
             tall: float, scale: float, rng: random.Random,
             heaped: bool = True) -> Optional[Tuple[Feature, list]]:
    """A heap leaning on the wall at ``spot``, with its foot, or None where none stands whole
    in a room that may stand ``tall``: its crown on the floor, headroom over it, every face in
    the room walkable, its foot clear of every doorway, of ``holes``, of every cut and solid
    but a pillar, of the other heaps (``taken``, their feet) and of every POI, its crown off
    every pillar, and no floor shut off behind it. Not ``heaped``: a smooth swell of the floor,
    lower, held to the same (S-508-Req-4)."""
    room, h = grid.room, grid.h
    point, along = spot
    half_long = rng.uniform(*HEAP_LONG_H) * scale * h
    half_short = rng.uniform(*HEAP_SHORT_H) * scale * h
    height = rng.uniform(*(HEAP_HIGH_H if heaped else SWELL_HIGH_H)) * scale * h
    # Into the room from the wall: the walls run counter-clockwise or not, so read the floor.
    for side in (1.0, -1.0):
        centre = (point[0] - along[1] * side * (half_short + 1.0), point[1] + along[0] * side * (half_short + 1.0))
        top = mound.crown(centre, along, half_long, half_short, rng)
        if top is not None and mound.top_in_room(room, top):
            break
    else:
        return None
    # A swell has no lumps, and may be as low as a low room's platform.
    most = (tall - _head_over(room, mound.foot(room, top, height, heaped), h)) / (_heap_top(1.0) if heaped else 1.0)
    height = round(min(height, most), 3)
    if height < (HEAP_LEAST_H if heaped else DAIS_LOW_H) * h:
        return None
    ground = mound.foot(room, top, height, heaped)
    if grid.hides_a_door(top) or any(_inside_plan(ground, p.x, p.y) for p in placed.pois):
        return None
    if not all(mound.clear_of(ground, line, HEAP_OFF_DOOR) for line in _door_lines(room, grid.doors)):
        return None
    if (_cells_in(grid, ground) & (grid.keep | grid.walkway)).any():    # a cut's way in, an aisle
        return None
    pillars = [f.plan for f in placed.features if f.kind == PILLAR]
    solids = [f.plan for f in placed.features if f.kind not in (DAIS, PILLAR)]
    others = [*solids, *holes, *[f.plan for f in placed.features if f.kind == DAIS], *taken]
    if not all(mound.clear_of(ground, plan, MOUND_OFF_SOLID) for plan in others):
        return None
    if not all(mound.clear_of(top, plan, MOUND_OFF_SOLID) for plan in pillars):
        return None
    if not _leaves_no_pocket(grid, ground, [*solids, *pillars, *taken]):
        return None
    if not mound.walks_all_over(room, top, height, heaped):
        return None
    return Feature(DAIS, top, height=height, steps_side=HEAPED if heaped else ""), ground


def _heaps(grid: RoomGrid, placed: Placed, holes: Sequence, count: int, tall: float,
           rng: random.Random) -> List[Feature]:
    """Up to ``count`` heaps against the room's walls, each as far from the doors and from the
    heaps before it as the spots tried allow."""
    spots = _wall_spots(grid)
    rng.shuffle(spots)
    away = [((grid.xs[i]), (grid.ys[j])) for i, j in grid.door_cells]
    heaps: List[Feature] = []
    feet: list = []
    for _ in range(count):
        spots.sort(key=lambda s: -min((math.dist(s[0], q) for q in away), default=0.0))
        # From the farther half, in an order of the room's own, so no two galleries fill alike.
        tries = rng.sample(spots[:len(spots) // 2 + 1], min(HEAP_TRIES // 2, len(spots) // 2 + 1))
        tries += spots[len(spots) // 2 + 1:][:HEAP_TRIES // 2]
        found = next((heap for heap in (_heap_at(grid, placed, s, feet, holes, tall, scale, rng)
                                        for scale in HEAP_SCALES for s in tries) if heap), None)
        if found is None:
            break
        heap, ground = found
        heaps.append(heap)
        feet.append(ground)
        away.append(tuple(np.array(heap.plan).mean(axis=0)))
    return heaps


def _rock_pillars(grid: RoomGrid, placed: Placed, count: int, rng: random.Random) -> List[Feature]:
    """Up to ``count`` columns of the room's rock, each by the middle of the widest floor still
    bare. Marks ``grid.taken`` with them."""
    lamp = POI("", grid.room.center_x, grid.room.center_y, grid.z0)     # as in ``_break_up``
    bare = _bare_floor(grid, placed.features)
    out: List[Feature] = []
    for _ in range(count):
        tries = _lone_tries(_widest_circle(grid, bare), rng.uniform(0.0, 2 * math.pi))
        stood = _least_bare(grid, tries, bare, ROUGH, rng, [*placed.pois, lamp])
        if stood is None:
            break
        pillars, covered = stood
        grid.taken = grid.taken | covered
        bare = bare & ~covered
        out += pillars
    return out


def _fall_in(room, placed: Placed, doors: Sequence, slots: Sequence, lava: Sequence,
             body_height: float, tall: float, rng: random.Random) -> None:
    """Show that a collapsed gallery of raw rock fell in: heaps of the floor against its walls
    and, in a large one, a pillar or two of its rock. Whatever the room's Scales: they are the
    room itself, not its furniture. They are listed before the pillars of a bare floor.
    ``tall``: how tall the room may stand (``_most_height``)."""
    grid = RoomGrid(room, doors, slots, body_height, lava)
    for feat in placed.features:
        grid.taken |= grid.footprint(feat.plan)
    large = _floor_area(grid) > LARGE_GALLERY
    pillars: List[Feature] = []
    if large and not any(f.kind == PILLAR for f in placed.features):
        pillars = _rock_pillars(grid, placed, rng.randint(1, 2), rng)
    end = len(placed.features) - placed.bare_pillars
    before, after = placed.features[:end], placed.features[end:]
    placed.features = before + pillars + after
    count = rng.randint(2, 3) if large else rng.randint(1, 2)
    heaps = _heaps(grid, placed, [list(rim) for rim in lava], count, tall, rng)
    if not heaps:
        placed.dropped.append(NO_HEAP)
    end = len(placed.features) - placed.bare_pillars
    placed.features[end:end] = heaps


# ---------------------------------------------------------------------------
# A large room of raw rock (S-507-Req-2): whatever its kind, no wide stretch of it is bare.
# A room of the mine's or the cave's own rock is large sooner (S-508-Req-4)
# Heaps lean on its walls where its kind allows, and columns of its rock, thick and thin, stand
# where the floor is widest
# ---------------------------------------------------------------------------

#: A room of raw rock over this floor (u2) is held up by its own rock.
LARGE_ROCK_ROOM = LARGE_GALLERY
#: The same for a room of the mine's or the cave's own rock (``_own_rock``), which also holds
#: something whatever its widest circle (``_fill_empty``): an empty one read as bare.
OWN_ROCK_ROOM = 4000.0
#: The widest circle (u across) such a room may keep with nothing standing in it, the way
#: through counted as bare: swells and platforms are floor, not something standing.
#: A room built for a body taller than a human's may keep ``BARE_WIDEST_H`` of its H, the same
#: ten body heights (``_widest_allowed``).
BARE_WIDEST = 60.0
BARE_WIDEST_H = 10.0
#: A column's width, in H, drawn for each place tried, so no two need match; the last places
#: tried, where none has held one, try ``HELD_THIN_H``.
HELD_SIDE_H = (2.0, 3.6)
HELD_THIN_H = 1.5
#: Of this many places that hold a column about the widest floor, the one that leaves the least
#: of the floor too wide is taken. This many places are tried for them, and more only while none
#: holds a column, up to ``HELD_LAST_TRY``.
HELD_CHOICES = 8
HELD_TRIES = 80
HELD_LAST_TRY = 240
#: A room takes at most this many columns, and where none fitted no place this near (u) is
#: started from again.
HELD_MOST = 24
HELD_GIVE_UP = 8.0
#: After this many such places the room holds no more.
HELD_MOST_MISSES = 12
#: A column stands no higher than this (u) up the slope of a mound or a heap: under the height of
#: its foot block, which the floor would else cover on one side.
HELD_TOE = 2.5
#: The room types that are built or kept as halls of worship, rule or watch: no fallen rock
#: lies in them.
HEAPLESS_TYPES = frozenset({"throne", "shrine", "ritual_chamber", "sacrifice_chamber", "inner_sanctum",
                            "summoning_hall", "laboratory", "barracks", "entry_hall", "gatehouse",
                            "guard_post", "battle_arena"})
#: A room with this floor (u2) takes a second heap.
TWO_HEAPS = 12000.0
#: What a throne's court keeps clear, in H: this far round the ruler's spot, and half the width
#: of the way to it from each door.
COURT_ROUND_H = 5.0
COURT_WAY_H = 2.5
#: What the record says of a room that keeps a wide bare stretch: no column fits in it.
NO_ROOM_TO_HOLD = "pillar at a wide floor"


def _standing_bare(grid: RoomGrid, features: Sequence[Feature]) -> np.ndarray:
    """The cells of floor with nothing standing on them: a swell or a platform is floor, and
    the way through is as bare as the rest."""
    bare = grid.floor.copy()
    for f in features:
        if f.kind != DAIS or f.steps_side == HEAPED:
            bare &= ~_cells_in(grid, f.plan)
    return bare


def _widest_allowed(body_height: float) -> float:
    """The widest circle (u across) a large rock room built for ``body_height`` may keep bare."""
    return max(BARE_WIDEST, BARE_WIDEST_H * body_height)


def _reach(bare: np.ndarray) -> np.ndarray:
    """For each cell, the radius (u) of the widest circle about it that stays on ``bare``."""
    return distance_transform_edt(np.pad(bare, 1))[1:-1, 1:-1] * CELL


def _near_line(grid: RoomGrid, start: np.ndarray, end: np.ndarray, reach: float) -> np.ndarray:
    """The cells within ``reach`` (u) of the line from ``start`` to ``end``."""
    way = end - start
    t = np.clip(((grid.gx - start[0]) * way[0] + (grid.gy - start[1]) * way[1])
                / max(float(way @ way), 1e-9), 0.0, 1.0)
    return np.hypot(grid.gx - start[0] - t * way[0], grid.gy - start[1] - t * way[1]) < reach


def _keep_court(grid: RoomGrid, pois: Sequence[POI]) -> None:
    """Mark the floor a throne's court is laid on as floor no column takes: round the ruler's
    spot, along the way to it from each door, and along the room's axis from it toward each
    door, where the runner lies (the throne stands square to its room)."""
    half = COURT_WAY_H * grid.h
    for poi in (p for p in pois if p.purpose == "boss"):
        spot = np.array((poi.x, poi.y))
        grid.keep |= np.hypot(grid.gx - poi.x, grid.gy - poi.y) < COURT_ROUND_H * grid.h
        for i, j in grid.door_cells:
            door = np.array((grid.xs[i], grid.ys[j]))
            way = door - spot
            axis = np.where(np.abs(way) >= np.abs(way).max(), way, 0.0)
            grid.keep |= _near_line(grid, spot, door, half)
            grid.keep |= _near_line(grid, spot, spot + axis * 2.0, half)


def _walk_stays_open(grid: RoomGrid, features: Sequence[Feature]) -> bool:
    """Whether the mounds, heaps and solids of ``features`` shut no floor off between them
    (``_leaves_no_pocket``)."""
    feet = [mound.foot(grid.room, f.plan, f.height, f.steps_side == HEAPED) for f in features if f.kind == DAIS]
    if not feet:
        return True
    return _leaves_no_pocket(grid, feet[0], [f.plan for f in features if f.kind != DAIS], feet[1:])


def _keeps_the_walk(grid: RoomGrid, features: Sequence[Feature], new: Feature) -> bool:
    """Whether ``new``, a column or a heap, shuts no floor off among ``features``. Where their
    heaps already read as shutting some off between them (this grid reads floor coarser than
    the gate), ``new`` is read with each mound or heap by itself."""
    if _walk_stays_open(grid, [*features, new]):
        return True
    if _walk_stays_open(grid, features):
        return False
    solids = [f for f in [*features, new] if f.kind != DAIS]
    return all(_walk_stays_open(grid, [*solids, f]) for f in [*features, new] if f.kind == DAIS)


def _stands_high(room, features: Sequence[Feature], column: Feature) -> bool:
    """Whether the floor under ``column`` rises more than ``HELD_TOE`` up the slope of a mound
    or a heap, which runs out past its plan: the floor would bury one side of the column's foot."""
    return any(mound.height_at(room, f.plan, f.height, x, y, f.steps_side == HEAPED) > HELD_TOE
               for f in features if f.kind == DAIS for x, y in foot_of(column))


def _column_near(grid: RoomGrid, placed: Placed, bare: np.ndarray, at: Tuple[float, float], reach: float,
                 keep: Sequence[POI], rng: random.Random) -> Optional[Tuple[Feature, np.ndarray]]:
    """A column of the room's rock within ``reach`` of ``at``, with the cells it covers, or
    None: somewhere off the middle, so no room's columns stand in a grid, and of those that
    fit the one that leaves the least floor too wide. None shuts floor off with a swell or a
    heap (``_keeps_the_walk``)."""
    off = np.hypot(grid.gx - at[0], grid.gy - at[1])
    cand = np.argwhere((off < reach) & grid.floor & ~grid.taken & ~grid.spine & ~grid.keep)
    order = sorted(range(len(cand)), key=lambda k: off[tuple(cand[k])] / reach + rng.random())
    best, least, found = None, math.inf, 0
    for n, k in enumerate(order):
        if n >= HELD_LAST_TRY or (n >= HELD_TRIES and found):
            break
        x, y = float(grid.xs[cand[k, 0]]), float(grid.ys[cand[k, 1]])
        wide = HELD_THIN_H if found == 0 and n >= HELD_TRIES // 2 else rng.uniform(*HELD_SIDE_H)
        stood = _stand_pillars(grid, [(x, y)], ROUGH, rng, keep, wide_h=wide)
        if stood is None:
            continue
        (column,), covered = stood
        if _stands_high(grid.room, placed.features, column) \
                or not _keeps_the_walk(grid, placed.features, column):
            continue
        left = int((_reach(bare & ~covered) > _widest_allowed(grid.h) / 2).sum())
        if left < least:
            best, least = (column, covered), left
        found += 1
        if found >= HELD_CHOICES:
            break
    return best


def _hold_up(room, grid: RoomGrid, placed: Placed, slots: Sequence, lava: Sequence, tall: float,
             rng: random.Random) -> None:
    """Whatever the room's Scales, since its rock is the room itself and not its furniture: in
    a large room of raw rock with a wide bare stretch, heaps against its walls where its
    kind allows (a collapsed gallery has its own already), then columns of its rock until no
    circle over ``_widest_allowed`` across stands empty, or until no more fit. ``grid``: the room's,
    with its cuts' ways in and its aisle, but nothing standing and no slot taken; what stands is
    read from ``placed``. Nothing is stood in ``slots``, under a Bridge or about a pool, but the
    walk to the doors reads them as floor: a Bridge's slot is a hole in the roof, and one by a
    door would otherwise read as shutting it, so that no column could stand. The heaps are listed before the pillars of a bare floor, the columns with
    them."""
    if _floor_area(grid) <= (OWN_ROCK_ROOM if _own_rock(room) else LARGE_ROCK_ROOM):
        return
    margin = max(1, int(round(WALL_MARGIN_H * grid.h / CELL)))
    for slot in slots:
        grid.keep |= binary_dilation(grid.rect(slot), iterations=margin)
    for f in placed.features:
        if f.kind != DAIS:
            grid.taken |= grid.footprint(f.plan)
    # A throne stands on its swell: the floor under it is not bare.
    for poi in placed.pois:
        swell = placed.features[poi.feature] if room.semantic_type == "throne" \
            and poi.purpose == "boss" and poi.feature is not None else None
        if swell is not None and swell.kind == DAIS:
            grid.taken |= grid.footprint(_seat_square(_middle(swell.plan), grid.h + SEAT_ACROSS_OVER))
    radius = _widest_allowed(grid.h) / 2
    if not (_reach(_standing_bare(grid, placed.features)) > radius).any():
        return
    if room.semantic_type == "throne":
        _keep_court(grid, placed.pois)
    if room.semantic_type not in HEAPLESS_TYPES and room.semantic_type != FALLEN_IN:
        count = 2 if _floor_area(grid) > TWO_HEAPS else 1
        for heap in _heaps(grid, placed, [list(rim) for rim in lava], count, tall, rng):
            if _keeps_the_walk(grid, placed.features, heap):    # with the swells before it
                placed.features.insert(len(placed.features) - placed.bare_pillars, heap)
    # A swell or a heap is walked over, so the walk to the doors does not read it as taken (a
    # heap by a door would read as shutting it, and no column would stand). No column stands
    # on its top or within a wall margin of it, nor high on its slope (``_stands_high``).
    for f in (f for f in placed.features if f.kind == DAIS):
        grid.keep |= binary_dilation(grid.footprint(f.plan), iterations=margin)
    # The room's one lamp hangs over its middle: a column round it would stand black.
    keep = [*placed.pois, POI("", room.center_x, room.center_y, grid.z0)]
    given_up = np.zeros(grid.gx.shape, bool)
    columns = misses = 0
    while columns < HELD_MOST and misses < HELD_MOST_MISSES:
        bare = _standing_bare(grid, placed.features)
        reach = _reach(bare)
        wide = (reach > radius) & ~given_up
        if not wide.any():
            break
        i, j = np.unravel_index(int(np.where(wide, reach, 0.0).argmax()), wide.shape)
        at = float(grid.xs[i]), float(grid.ys[j])
        stood = _column_near(grid, placed, bare, at, float(reach[i, j]), keep, rng)
        if stood is None:
            given_up |= np.hypot(grid.gx - at[0], grid.gy - at[1]) < HELD_GIVE_UP
            misses += 1
            continue
        column, covered = stood
        placed.features.append(column)
        placed.bare_pillars += 1
        grid.taken |= covered
        columns += 1
    if (_reach(_standing_bare(grid, placed.features)) > radius).any():
        placed.dropped.append(NO_ROOM_TO_HOLD)


# ---------------------------------------------------------------------------
# A room of the mine's or the cave's own rock that holds nothing (S-508-Req-4): a column of its
# rock or a swell of its floor, off to the side of the way through
# ---------------------------------------------------------------------------

#: A swell's height, in H: a platform's.
SWELL_HIGH_H = (DAIS_LOW_H, DAIS_RISE_H)
#: A room longer than each of these (u) takes one piece more.
LONGER_TAKES_MORE = (90.0, 160.0)
#: A column stands within this (H) of a wall, and this share of the room's narrower side off
#: its middle line.
SIDE_REACH_H = 4.0
OFF_MIDDLE = 0.2
#: Pieces stand this far apart (u), and no two mirror each other about the middle of the
#: room's length more nearly than this share of it.
PIECES_APART = 30.0
UNEVEN_BY = 0.08
#: What the record says of such a room that takes nothing: no column or swell fits in it.
NO_ROOM_TO_FILL = "pillar in a bare room"


def _own_rock(room) -> bool:
    """Whether ``room``'s wall is the mine's or the cave's own rock: a set the texture sheet
    names under ``raw_rock``, race and wear words aside."""
    from .semantics import VARIANTS, set_race
    from .textures.sheet import load_sheet
    tex_set = room.wall_material.rpartition("_")[0]
    if set_race(tex_set):
        tex_set = tex_set.partition("_")[2]
    head, _, last = tex_set.rpartition("_")
    if head and last in VARIANTS:
        tex_set = head
    return tex_set in load_sheet()["raw_rock"]["sets"]


def _holds_something(spec, room, placed: Placed, lava: Sequence) -> bool:
    """Whether a player sees anything from ``room``'s floor: a Feature, a pool or a crack
    (``lava``: their rims), water over the floor, or a ledge a drop enters by."""
    from .geometry import door_sills, room_water_line
    return bool(placed.features or lava or door_sills(room, spec)
                or (room_water_line(room, spec) or room.floor_z) > room.floor_z)


def _beside_the_way(grid: RoomGrid, slots: Sequence) -> None:
    """Keep clear of ``grid`` the straight line from each doorway to each other, a corridor's
    clear width wide, and what a Bridge's slot leaves open over the floor."""
    middles = [np.array((grid.xs[i], grid.ys[j])) for i, j in grid.door_cells]
    for n, start in enumerate(middles):
        for end in middles[n + 1:]:
            grid.keep |= _near_line(grid, start, end, SPINE_HALF_H * grid.h)
    margin = max(1, int(round(WALL_MARGIN_H * grid.h / CELL)))
    for slot in slots:
        grid.keep |= binary_dilation(grid.rect(slot), iterations=margin)


def _stands_unevenly(room, at: Tuple[float, float], others: Sequence[Tuple[float, float]]) -> bool:
    """Whether a piece at ``at`` stands well apart from the pieces at ``others``, and mirrors
    none of them about the middle of the room's length."""
    axis = 0 if room.width >= room.depth else 1
    middle, length = (room.center_x, room.center_y)[axis], max(room.width, room.depth)
    return all(math.dist(at, other) >= PIECES_APART
               and abs(at[axis] + other[axis] - 2 * middle) >= UNEVEN_BY * length for other in others)


def _side_column(grid: RoomGrid, placed: Placed, others: Sequence, rng: random.Random
                 ) -> Optional[Feature]:
    """A column of the room's rock near a wall and off the room's middle line, or None."""
    room = grid.room
    reach = distance_transform_edt(np.pad(grid.floor, 1))[1:-1, 1:-1] * CELL
    across = np.abs(grid.gy - room.center_y if room.width >= room.depth else grid.gx - room.center_x)
    cand = np.argwhere(grid.floor & (reach <= SIDE_REACH_H * grid.h)
                       & (across >= OFF_MIDDLE * min(room.width, room.depth))
                       & ~(grid.spine | grid.keep | grid.taken))
    keep = [*placed.pois, POI("", room.center_x, room.center_y, grid.z0)]    # the lamp
    order = list(range(len(cand)))
    rng.shuffle(order)
    for n, k in enumerate(order[:HELD_LAST_TRY]):
        at = float(grid.xs[cand[k, 0]]), float(grid.ys[cand[k, 1]])
        if not _stands_unevenly(room, at, others):
            continue
        wide = HELD_THIN_H if n >= HELD_TRIES else rng.uniform(*HELD_SIDE_H)
        stood = _stand_pillars(grid, [at], ROUGH, rng, keep, wide_h=wide)
        if stood is not None:
            grid.taken |= stood[1]
            return stood[0][0]
    return None


def _side_swell(grid: RoomGrid, placed: Placed, others: Sequence, holes: Sequence, tall: float,
                rng: random.Random) -> Optional[Feature]:
    """A swell of the floor against a wall, under the columns already stood, or None."""
    spots = _wall_spots(grid)
    rng.shuffle(spots)
    feet = [mound.foot(grid.room, f.plan, f.height) for f in placed.features if f.kind == DAIS]
    for scale in HEAP_SCALES:
        for spot in [s for s in spots if _stands_unevenly(grid.room, s[0], others)][:HEAP_TRIES]:
            found = _heap_at(grid, placed, spot, feet, holes, tall, scale, rng, heaped=False)
            if found is not None:
                return found[0]
    return None


def _fill_empty(spec, room, placed: Placed, doors: Sequence, slots: Sequence, lava: Sequence,
                body_height: float, rng: random.Random) -> None:
    """Give a large room of the mine's or the cave's own rock that holds nothing
    (``_holds_something``) columns of its rock or swells of its floor, whichever fits, to the
    side of the way from door to door; a long room more than one. Whatever the room's Scales.
    The room is no taller for it than its pillars make any room."""
    if not _own_rock(room) or _holds_something(spec, room, placed, lava):
        return
    grid = RoomGrid(room, doors, [], body_height, lava)
    if _floor_area(grid) <= OWN_ROCK_ROOM:
        return
    _beside_the_way(grid, slots)
    pieces = 1 + sum(max(room.width, room.depth) > longer for longer in LONGER_TAKES_MORE)
    holes = [list(rim) for rim in lava]
    stood: List[Tuple[float, float]] = []
    for n in range(pieces):
        ways = [lambda: _side_column(grid, placed, stood, rng),
                lambda: _side_swell(grid, placed, stood, holes, room.height, rng)]
        if n and rng.random() < 0.5:
            ways.reverse()
        piece = next((found for found in (way() for way in ways) if found is not None), None)
        if piece is None:
            break
        if piece.kind == PILLAR:
            placed.features.append(piece)
            placed.bare_pillars += 1
        else:       # before the columns, which are listed last
            placed.features.insert(len(placed.features) - placed.bare_pillars, piece)
        stood.append(tuple(np.array(piece.plan).mean(axis=0)))
    if not stood:
        placed.dropped.append(NO_ROOM_TO_FILL)


def _rest_on_mounds(room) -> None:
    """Stand each POI of ``room`` on the mound or heap under it, where one rises over its
    height."""
    for feat in room.features:
        if feat.kind == DAIS and feat.steps_side in ("", HEAPED):
            for poi in room.pois:
                over = mound.height_at(room, feat.plan, feat.height, poi.x, poi.y, feat.steps_side == HEAPED)
                poi.z = max(poi.z, room.floor_z + over)


def place(room, doors: Sequence, slots: Sequence, asks: Sequence[Ask], body_height: float,
          form: str, rng: random.Random, lava: Sequence = (), below=None, theme: str = "",
          cut_ok: bool = True, axes: Sequence[Tuple[float, float]] = (),
          dais_room: Optional[Tuple[bool, float]] = None, break_up: bool = False,
          natural: bool = False, rocks: bool = False, tall: float = 0.0) -> Placed:
    """Stand a recipe's Features in a finished room. Touches nothing else about it.
    ``below(box)``: the lowest a cut's bed may go there (``semantics._below_limit``);
    ``theme``: the room's, which a line's ``themes`` name; ``cut_ok``: whether the room may
    take a floor cut (a room with a floor feature pool takes no other, step 328); ``axes``:
    the middles of the basins that sit square in it (``basin_axes``), whose axes a dais keeps
    off unless it lines up on one (S-407); ``dais_room``: whether the layout drew the room as a
    dais room before its size, and the odds it drew it at (``dais_odds``; None: a room no
    engine drew so, whose dais lines roll their own chance as before). A dais room takes its
    dais lines, the draw having been their chance (S-427-Req-2: typed to a kind that has one,
    ``semantics._dais_typed``), in the form each draws, else any other form its line may take
    before none; any other room takes none (S-426-Req-1). ``break_up``: whether
    a floor still bare after its recipe takes pillars, last in the list (``_break_up``,
    S-502-Req-1); ``natural``: whether the room's wall is raw rock, earth or ice, which makes
    every pillar an uneven column whatever ``form`` the room drew (S-502-Req-6); ``rocks``:
    whether a rough room's bare floor may take fallen rocks. No pillar, block or boulder stands
    ahead of a doorway (``RoomGrid.hides_a_door``), but for what stands on a dais. A
    ``natural`` room ends with no boulder, no block and its platforms worn to mounds, a
    throne's seat on one (``_wear_to_rock``), every line having drawn as it does elsewhere; a
    ``natural`` collapsed gallery takes its heaps and pillars after that (``_fall_in``), and a
    large ``natural`` room of any kind, whatever its Scales, is held up until no wide stretch
    is bare (``_hold_up``, S-507-Req-2). Heaps are held to a room that may stand ``tall``
    (0: its own height)."""
    grid = RoomGrid(room, doors, slots, body_height, lava)
    out = Placed()
    dais_at: Optional[Tuple[float, float, float, int]] = None
    aisled = False
    # Floor cuts are carved before the solids, so the solids keep off them (step 333: placed
    # last, a room's pillar ring and plinths left a cut no clear box), but after the lines
    # that lead the recipe with its POI (a ritual chamber's altar dais, a summoning hall's
    # altar plinth): the room's purpose stands first. A dais is filler beside a cut, though:
    # the cut is carved before it, and the dais yields its floor (S-407, the lead's ruling).
    # Cuts draw from their own stream, a copy
    # of the room's taken without drawing from it, so a room that takes no cut draws every
    # solid as before; a cut is listed last, so no POI's Feature index moves.
    cut_rng = random.Random(str(rng.getstate()))
    bare_rng = random.Random(f"bare:{rng.getstate()}")
    fall_rng = random.Random(f"fall:{rng.getstate()}")
    hold_rng = random.Random(f"hold:{rng.getstate()}")
    column = ROUGH if natural else form         # the form a pillar takes
    cuts: List[Feature] = []
    cut_drops: List[str] = []

    def carve() -> None:
        for ask in cut_asks:
            if ask.themes and theme not in ask.themes:
                continue
            if ask.chance < 1.0 and cut_rng.random() >= ask.chance:
                continue
            if cut_rng.randint(*ask.count) <= 0:
                continue
            feat = _cut(grid, ask, form, cut_rng, below, out.pois) if cut_ok else None
            if feat is None:
                cut_drops.append(f"{ask.kind} at {ask.at}")
            else:
                cuts.append(feat)
        cut_asks.clear()

    cut_asks = [a for a in asks if a.kind in CUT_KINDS]
    asks = [a for a in asks if a.kind not in CUT_KINDS]
    lead = 0
    while lead < len(asks) and asks[lead].poi and asks[lead].at != "on_dais":
        lead += 1
    for k, ask in enumerate(asks):
        if k == lead or ask.kind == DAIS:
            carve()
        if ask.themes and theme not in ask.themes:
            continue
        chance = ask.chance
        if ask.kind == DAIS and dais_room is not None:
            if not dais_room[0]:
                continue
            # The layout drew it a dais room, and sized it for one: its dais line holds
            # (S-427-Req-2); the draw was the line's chance.
            chance = 1.0
        if chance < 1.0 and rng.random() >= chance:
            continue
        count = rng.randint(*ask.count)
        if count <= 0:
            continue
        if ask.kind == DAIS:
            # A sunken aisle, as its line's ``aisle`` odds draw (where the doors line up), else
            # a stage across one end, as its ``stage`` odds draw, else (or where neither holds)
            # a dais against a wall.
            drawn = dais_room is not None and dais_room[0]
            tried_aisle = ask.aisle > 0 and rng.random() < ask.aisle
            sides = _aisle(grid, ask, doors, axes) if tried_aisle else None
            feat, stage = None, False
            if not sides:
                tried_stage = ask.stage > 0 and rng.random() < ask.stage
                # (In raw rock the platform is worn to a mound, so no depth gets it to the walls.)
                feat = _stage(grid, ask, axes, any_depth=not natural) if tried_stage else None
                stage = feat is not None
                if feat is None:
                    feat = _dais(grid, ask, form, rng, axes)
                # A room drawn a dais room that holds no dais against a wall takes the other
                # forms its line may take before it stands bare (S-427-Req-2): a stage, an aisle.
                if feat is None and drawn and not tried_stage:
                    feat = _stage(grid, ask, axes)
                    stage = feat is not None
                if feat is None and drawn and ask.aisle > 0 and not tried_aisle:
                    sides = _aisle(grid, ask, doors, axes)
                if feat is None and not sides and drawn:
                    feat = _dais(grid, ask, form, rng, axes, DAIS_LAST, DAIS_LEAST_H * body_height)
            if sides:
                out.features += sides
                aisled = True
                if ask.poi:
                    # Its POI stands on the walkway's floor, at its end furthest from the doors.
                    at = _walkway_head(grid)
                    if at is None:
                        fx, fy = _door_side(grid)
                        at = _open_floor_near(grid, (grid.x0 + grid.x1) / 2 + fx * (grid.x1 - grid.x0) / 2,
                                              (grid.y0 + grid.y1) / 2 + fy * (grid.y1 - grid.y0) / 2)
                    if at is None:
                        out.dropped.append(f"{ask.poi} POI at aisle")
                    else:
                        out.pois.append(POI(ask.poi, at[0], at[1], grid.z0 + _lift_at(room, *at)))
                continue
            if feat is None:
                out.dropped.append(f"{ask.kind} at {ask.at}")
                continue
            out.features.append(feat)
            # A stage's middle is its floor's (its plan's corners crowd along a wandering wall).
            mx, my = _middle(feat.plan) if stage else np.array(feat.plan).mean(axis=0)
            dais_at = (float(mx), float(my), feat.height, len(out.features) - 1)
            if ask.poi:
                out.pois.append(POI(ask.poi, float(mx), float(my), grid.z0 + feat.height,
                                    feature=len(out.features) - 1))
            continue
        if aisled and ask.at == "on_dais" and not ask.poi:
            # A block with no POI of its own (a throne's plinth) would stand in the walkway,
            # before what the walkway leads to (S-426 task 6).
            continue
        side = ask.side_h * body_height
        placed = 0
        if ask.at == "on_dais" and dais_at is None and (aisled or dais_room is not None):
            # A room the layout drew no dais room (S-426), or whose dais found no floor, keeps
            # what stood on its dais (a shrine's altar), at the far end on its floor; so does a
            # room whose dais is a sunken aisle's sides (S-427): a throne at the walkway's head.
            ask = replace(ask, at="far_end")
        if ask.at == "on_dais":
            spots = [] if dais_at is None else [(dais_at[0], dais_at[1])]
        else:
            spots = _spots(grid, ask, count, rng)
            if ask.kind == PILLAR and ask.at == "ring":
                spots = _turned_ring(grid, spots, side)
        for x, y in spots:
            if placed >= count:
                break
            if ask.kind == PILLAR and column != form:
                # A rough outline draws its corners: from the stream apart, so the room's
                # own draws stay where they were.
                plan = solid_plan(column, x, y, side, bare_rng)
            else:
                plan = solid_plan(form, x, y, side, rng)
            if ask.at == "on_dais":
                # A dais's floor is its own: it stands on the top, and rises from there.
                base = dais_at[2]
                height = base + (ask.height_h * body_height or body_height)
                out.features.append(Feature(ask.kind, plan, height=round(height, 3)))
                placed += 1
                # The dais's POI stood at its centre, now inside this solid: it stands on the
                # dais top in front of it, toward the steps (step 103).
                dais = out.features[dais_at[3]]
                out.pois = [_before_solid(p, dais, plan, dais_at[:2]) if p.feature == dais_at[3] else p
                            for p in out.pois]
                if ask.poi:
                    # Its own POI (a shrine's altar) stands there too: on the dais top, in
                    # front of it (step 111).
                    at = POI(ask.poi, dais_at[0], dais_at[1], grid.z0 + base, feature=len(out.features) - 1)
                    out.pois.append(_before_solid(at, dais, plan, dais_at[:2]))
                continue
            # Nothing stands on a POI already placed, with a body's room round it (step 103).
            if _covers_poi(plan, out.pois):
                continue
            cells = grid.footprint(plan)
            if grid.hides_a_door(plan) or not grid.clear_for(cells) or not grid.doors_stay_joined(cells):
                continue
            if ask.kind == PILLAR and (cells & grid.walkway).any():
                continue
            height = 0.0 if ask.kind == PILLAR or not ask.height_h else \
                _local_lift(room, plan) + ask.height_h * body_height
            if ask.kind != PILLAR and height <= 0:
                height = _local_lift(room, plan) + body_height
            grid.taken |= cells
            out.features.append(Feature(ask.kind, plan, height=round(height, 3)))
            placed += 1
            if ask.poi:
                # A solid's top isn't floor: its POI stands on open floor beside it.
                beside = _open_floor_near(grid, x, y)
                if beside is None:
                    out.dropped.append(f"{ask.poi} POI at {ask.at}")
                else:
                    out.pois.append(POI(ask.poi, beside[0], beside[1], grid.z0 + _lift_at(room, *beside),
                                        feature=len(out.features) - 1))
        if placed < count and ask.at not in ("scatter", "corners", "rows", "along_wall"):
            out.dropped.append(f"{count - placed} {ask.kind} at {ask.at}")
    carve()
    out.features += cuts
    out.dropped += cut_drops
    if break_up:
        more = _break_up(grid, column, bare_rng, out, rocks)
        out.features += more
        out.bare_pillars = len(more)
    if natural:
        _wear_to_rock(room, out, doors, slots, lava, body_height)
        if room.semantic_type == FALLEN_IN:
            _fall_in(room, out, doors, slots, lava, body_height, tall or room.height, fall_rng)
        held = RoomGrid(room, doors, [], body_height, lava)     # its slots: ``_hold_up``
        held.keep, held.walkway = grid.keep.copy(), grid.walkway
        _hold_up(room, held, out, slots, lava, tall or room.height, hold_rng)
    return out


# ---------------------------------------------------------------------------
# Recipes as data (rules/rooms/layouts.toml)
# ---------------------------------------------------------------------------

LAYOUTS_FILE = Path(__file__).resolve().parent.parent / "rules" / "rooms" / "layouts.toml"
AS_MANY_AS_FIT = 24
POI_PURPOSES: Tuple[str, ...] = ("boss", "treasure", "altar", "guard", "ambush", "view")
_NUMBERS = {"side_h": (0.5, 8.0), "height_h": (0.0, 4.0), "spacing_h": (2.0, 30.0), "radius": (0.05, 0.5),
            "share": (0.05, 0.5), "chance": (0.0, 1.0), "stage": (0.0, 1.0), "aisle": (0.0, 1.0)}


@dataclass(frozen=True)
class RoomLayouts:
    types: Dict[str, Tuple[Ask, ...]]
    kinds: Dict[str, Tuple[Ask, ...]]
    default: Tuple[Ask, ...]
    clutter: Tuple[Ask, ...] = ()       # lines every room takes after its own

    def recipe_for(self, semantic_type: str, kind: str) -> Tuple[str, Tuple[Ask, ...]]:
        """(which recipe, its lines): the room type's, else the kind's, else the default."""
        if semantic_type in self.types:
            return f"type:{semantic_type}", self.types[semantic_type] + self.clutter
        if kind in self.kinds:
            return f"kind:{kind}", self.kinds[kind] + self.clutter
        return "default", self.default + self.clutter


def _asks(chk, raw, where: str) -> Tuple[Ask, ...]:
    tbl = chk.table(raw, "recipes", where, "{ features = [ { kind = \"pillar\", at = \"rows\" } ] }")
    if tbl is None:
        return ()
    chk.keys(tbl, where, ("features",), required=("features",))
    lines = chk.array(tbl.get("features", []), where, "features", "[ { kind = \"pillar\", at = \"rows\" } ]") or []
    allowed = ("kind", "at", "count", "poi", "by", "from", "themes") + tuple(_NUMBERS)
    out = []
    for i, line in enumerate(lines):
        p = f"features[{i}]."
        t = chk.table(line, where, f"features[{i}]", "{ kind = \"pillar\", at = \"rows\" }")
        if t is None:
            continue
        chk.keys(t, where, allowed, required=("kind", "at"), prefix=p)
        kind, at = t.get("kind"), t.get("at")
        if kind is not None and kind not in FEATURE_KINDS:
            chk.fail(where, p + "kind", kind, _one_of(FEATURE_KINDS))
        if at is not None and at not in ARRANGEMENTS:
            chk.fail(where, p + "at", at, _one_of(ARRANGEMENTS))
        # Rows and walls fill their length unless a recipe says how many.
        count = t.get("count", AS_MANY_AS_FIT if at in ("rows", "along_wall") else 1)
        if isinstance(count, int) and not isinstance(count, bool):
            count = [count, count]
        if not (isinstance(count, list) and len(count) == 2 and all(isinstance(c, int) for c in count)
                and 0 <= count[0] <= count[1] <= 24):
            chk.fail(where, p + "count", t.get("count"), "a number or [low, high], from 0 to 24")
            count = [1, 1]
        values = {}
        for key, (lo, hi) in _NUMBERS.items():
            if key in t:
                if not _is_number(t[key]) or not lo <= t[key] <= hi:
                    chk.fail(where, p + key, t[key], f"a number from {lo} to {hi}")
                else:
                    values[key] = float(t[key])
        poi = t.get("poi", "")
        if poi and poi not in POI_PURPOSES:
            chk.fail(where, p + "poi", poi, _one_of(POI_PURPOSES))
        by = t.get("by", STRUCTURE)
        if by not in READ_BY:
            chk.fail(where, p + "by", by, _one_of(READ_BY))
        least = t.get("from", 0)
        if not isinstance(least, int) or isinstance(least, bool) or not 0 <= least <= 10:
            chk.fail(where, p + "from", least, "a whole number from 0 to 10")
            least = 0
        themes = t.get("themes", [])
        if not (isinstance(themes, list) and all(isinstance(x, str) for x in themes)):
            chk.fail(where, p + "themes", themes, "a list of theme names")
            themes = []
        if kind in FEATURE_KINDS and at in ARRANGEMENTS:
            out.append(Ask(kind, at, count=tuple(count), poi=poi, by=by, at_least=least,
                           themes=tuple(themes), **values))
    return tuple(out)


def load_layouts(path=LAYOUTS_FILE) -> RoomLayouts:
    """Load and check the recipes; raises ``RuleSetError`` with every failure."""
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk)
    chk.raise_if_failed()
    chk.keys(data, "top level", ("default", "kinds", "types", "clutter"), required=("default", "types"))
    kinds = {}
    for name, raw in (data.get("kinds") or {}).items():
        if name not in ROOM_KINDS:
            chk.fail("kinds", name, "an unknown kind", _one_of(ROOM_KINDS), raw=True)
        kinds[name] = _asks(chk, raw, f"kinds.{name}")
    types = {}
    for name, raw in (data.get("types") or {}).items():
        if name not in ROOM_TYPES:
            chk.fail("types", name, "an unknown room type", _one_of(sorted(ROOM_TYPES)), raw=True)
        types[name] = _asks(chk, raw, f"types.{name}")
    for name in sorted(set(ROOM_TYPES) - set(types)):
        chk.fail("types", name, "nothing", "a recipe for every room type (features = [] is one)", raw=True)
    default = _asks(chk, data.get("default", {}), "default")
    clutter = _asks(chk, data["clutter"], "clutter") if "clutter" in data else ()
    chk.raise_if_failed()
    return RoomLayouts(types, kinds, default, clutter)


def _dais_line_odds(asks: Sequence[Ask]) -> float:
    """How likely a recipe's lines put up a dais at all: its likeliest dais line's chance."""
    return max((a.chance for a in asks if a.kind == DAIS), default=0.0)


def dais_odds(kind: str, theme: str = "", themed: bool = True, any_theme: bool = False,
              layouts: Optional["RoomLayouts"] = None) -> float:
    """The odds a room of graph ``kind`` is drawn a dais room before its size (S-426-Req-1):
    the mean, over the recipes the room may take once it's typed, of each one's likeliest dais
    line. A themed room takes a type of its ``theme``'s for its kind (``semantics.kind_types``),
    else one of the theme's role types or its arc; ``any_theme`` (a District's room, whose
    Purpose is drawn later) reads every theme; an unthemed room takes its kind's recipe, or the
    default. A dais room is typed to one of those with a dais line (``semantics._dais_typed``)
    and takes it (``place``), and no other room takes one: a room that puts up a dais is always
    one drawn as a dais room, and every dais room puts one up (S-427-Req-2), so a dais stays the
    mark of the zone's few important rooms."""
    from .semantics import ARCHETYPES, DEFAULT_ARCHETYPE, kind_types
    layouts = layouts or load_layouts()
    recipes = [layouts.recipe_for("", kind or "")[1]]
    if themed:
        names = list(ARCHETYPES) if any_theme else [theme if theme in ARCHETYPES else DEFAULT_ARCHETYPE]
        types: List[str] = []
        for name in names:
            arch = ARCHETYPES[name]
            kmap = kind_types(name)
            types += kmap[kind] if kind in kmap else \
                [arch.entrance_type, arch.climax_type, arch.hub_type, *arch.arc]
        recipes = [layouts.recipe_for(t, kind or "")[1] for t in types]
    return sum(_dais_line_odds(r) for r in recipes) / len(recipes) if recipes else 0.0


# ---------------------------------------------------------------------------
# Standing them in a build
# ---------------------------------------------------------------------------

#: Features control -> (scale on a line's chance, scale on its count).
DENSITIES: Dict[str, Tuple[float, float]] = {"none": (0.0, 0.0), "sparse": (0.5, 0.5), "normal": (1.0, 1.0),
                                             "dense": (1.5, 1.5)}
DEFAULT_DENSITY = "normal"
AS_WRITTEN = 5       # the value of a Scale at which a recipe stands as written
STRUCTURE, CLUTTER = "structure", "clutter"
READ_BY: Tuple[str, ...] = (STRUCTURE, CLUTTER)
#: The form a solid takes in each wall style's complex.
FORM_OF_COMPLEX: Dict[str, str] = {"grid": "square", "facet": "cut", "voronoi": "rough"}
#: Prop hints that name structure a Feature now stands for.
STRUCTURAL: Dict[str, Tuple[str, ...]] = {DAIS: ("dais", "platform"), PILLAR: ("pillar",),
                                          PLINTH: ("altar", "slab", "forge", "sarcophag", "pedestal")}


def _scaled(asks: Sequence[Ask], density: str, scales: Optional[Mapping[str, int]] = None) -> List[Ask]:
    """The recipe for this room: a value of ``AS_WRITTEN`` on a line's Scale is the line as
    written, 0 nothing, 10 twice as much. A line under its threshold isn't there at all."""
    chance, count = DENSITIES[density]
    out = []
    for a in asks:
        value = (scales or {}).get(a.by, AS_WRITTEN)
        if value < a.at_least:
            continue
        k = value / AS_WRITTEN
        lo, hi = a.count
        out.append(replace(a, chance=min(1.0, a.chance * chance * k),
                           count=(int(round(lo * count * k)) if lo > 1 else lo,
                                  max(1, int(round(hi * count * k))) if hi else 0)))
    return out


STEEP_DEG = 35.0        # a POI's floor is no steeper than this; the gate stands on up to 40


def _steep_floor(grid: RoomGrid) -> np.ndarray:
    """Cells on a relief floor too steep to stand on. The mesh fans each Outline Cell from
    its middle (``geometry.add_outline_room``), and a thin fan triangle can climb past the
    gate's 40 degrees though no edge of the Cell does (district-looks task 5: a boss POI on
    such a wedge by a cave wall couldn't be reached)."""
    steep = np.zeros(grid.gx.shape, bool)
    o = grid.room.outline
    if o is None or not o.lift or not any(o.lift):
        return steep
    least = math.cos(math.radians(STEEP_DEG))
    for cell in o.cells:
        pts = [(o.verts[i][0], o.verts[i][1], o.lift_at(i)) for i in cell]
        mid = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
        for a, b in zip(pts, pts[1:] + pts[:1]):
            tri = np.array((mid, a, b))
            n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            norm = float(np.linalg.norm(n))
            if norm < 1e-9 or abs(n[2]) / norm >= least:
                continue
            (ax, ay), (bx, by), (cx, cy) = tri[0, :2], tri[1, :2], tri[2, :2]
            d0 = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d0) < 1e-9:
                continue
            l0 = ((by - cy) * (grid.gx - cx) + (cx - bx) * (grid.gy - cy)) / d0
            l1 = ((cy - ay) * (grid.gx - cx) + (ax - cx) * (grid.gy - cy)) / d0
            steep |= (l0 >= 0) & (l1 >= 0) & (l0 + l1 <= 1)
    return steep


def _floor_poi(grid: RoomGrid, purpose: str, taken: Sequence[Feature]) -> Optional[POI]:
    """A POI on open floor, as far from the doors as the room allows: a body's radius from
    Features and, where the room has such floor, from the outline's own walls (``by_wall``).
    Farthest from the doors is often the tip of an acute outline corner, where a body has no
    floor to stand on (step 25 task 5: a boss 1.2 u from such a tip, shut off by its own
    Dressing)."""
    solid = grid.taken.copy()
    for f in taken:
        solid |= grid.footprint(f.plan)
    free = grid.floor & ~binary_dilation(solid, iterations=max(1, int(math.ceil(BODY_RADIUS / CELL))))
    free &= ~_steep_floor(grid)
    if (free & ~grid.by_wall).any():
        free &= ~grid.by_wall
    cand = np.argwhere(free)
    if len(cand) == 0:
        return None
    door_x = np.array([grid.xs[c[0]] for c in grid.door_cells] or [(grid.x0 + grid.x1) / 2])
    door_y = np.array([grid.ys[c[1]] for c in grid.door_cells] or [(grid.y0 + grid.y1) / 2])
    d = np.min(np.hypot(grid.xs[cand[:, 0]][:, None] - door_x, grid.ys[cand[:, 1]][:, None] - door_y), axis=1)
    x, y = grid.xs[cand[int(d.argmax()), 0]], grid.ys[cand[int(d.argmax()), 1]]
    return POI(purpose, float(x), float(y), grid.z0 + _lift_at(grid.room, x, y))


def _is_natural(material: str) -> bool:
    """Whether ``material``'s picture is raw rock, earth or ice (``recipes.NATURAL``)."""
    recipe = resolve_recipe(material)
    return recipe is not None and recipe.family in NATURAL


def _stone_wall(room) -> str:
    """The wall whose stone ``room`` is built of: its ``wall_base`` where it has one (bones
    stand on the dungeon's stone), else its wall."""
    return room.wall_base or room.wall_material


def rubble_material(room) -> str:
    """The material a fallen rock in ``room`` wears (S-500-Req-13): the wall where that is
    natural, else the rock wall of the set the room's stone belongs to, so it is not papered
    with that wall's courses."""
    stone = _stone_wall(room)
    if _is_natural(room.wall_material) or not stone.endswith("_wall"):
        return room.wall_material
    return stone if _is_natural(stone) else f"{stone[:-len('wall')]}rock_wall"


def _add_rubble_material(spec, room) -> None:
    """Name in the spec the material ``room``'s fallen rocks wear, in the colour and shader of
    the wall its set was taken from. Nothing is added where the room has no boulder, or where
    the spec has the material already."""
    name = rubble_material(room)
    if name in spec.materials or not any(f.kind == BOULDER for f in room.features):
        return
    stone = spec.materials[_stone_wall(room)]
    spec.add_material(name, f"{name}.dds", shader=stone.shader, color=stone.color,
                      description="rough cave rock wall")    # its words as a hewn room has them


def _headroom_lift(spec, room, rocks: Sequence[Feature], body_height: float) -> float:
    """A boulder or a block left out of ``room`` may have stood it taller. Without it
    the room keeps its plain height, except where its raised floor would then leave less than
    its race's headroom: there it keeps as much of the lost height as the headroom needs,
    and no less than a roof's step, so no hair of wall shows over a passage (S-493-Req-8)."""
    from .semantics import ROOF_STEP_LEAST, pillar_lift
    from .wall_styles import MIN_HEAD, MIN_HEAD_H
    raised = max(room.outline.lift, default=0.0) if room.outline is not None and room.outline.lift else 0.0
    short = max(MIN_HEAD_H * body_height, MIN_HEAD) + raised - room.height
    if short <= 0:
        return 0.0
    with_rocks = replace(room, features=room.features + list(rocks))
    return min(max(short, ROOF_STEP_LEAST), pillar_lift(spec, with_rocks, room.height))


def apply_features(spec, complex_name: str, seed: int, density: str = DEFAULT_DENSITY,
                   extra_doors=None) -> None:
    """Stand each room's recipe in it, last, after its walls. Each room draws from its own
    stream, so this moves nothing about the layout, and ``none`` adds nothing at all.
    ``layout.rooms`` records what each room took and what it dropped."""
    from .geometry import _bridge_slots, room_doors
    from .semantics import _below_limit, body_height, lava_slots, pillar_lift, plain_height, room_race

    layouts = load_layouts()
    records = spec.layout["rooms"]
    spec.layout["features"] = density
    # A room stood taller for its pillars (step 436) is dressed again from its plain height.
    for room in spec.rooms:
        record = records.get(room.id)
        if record is not None and "pillar_lift" in record:
            room.height = plain_height(room, record)
            del record["pillar_lift"]
    if density == "none":
        return
    deepest = max((r.graph_depth for r in spec.rooms if r.role == "deadend"), default=-1)
    for room in spec.rooms:
        record = records.setdefault(room.id, {})
        form = FORM_OF_COMPLEX[record.get("complex", complex_name)]
        name, asks = layouts.recipe_for(room.semantic_type, record.get("kind", room.kind))
        rng = random.Random(f"{seed}:{room.id}:features")
        height = body_height(room_race(spec, room))     # its District's race, else the zone's
        doors = room_doors(room, spec, (extra_doors or {}).get(room.id))
        # A lava pool's box is taken like a Bridge slot: nothing stands in the lava (step 246).
        slots = _bridge_slots(room, spec) + lava_slots(room, spec)
        lava = lava_rims(room, spec)        # and its floor stops at the rim: the Spine goes round
        # A room with a floor feature pool (step 328: a basin, a fissure) takes no other cut.
        cut_ok = not any(f not in ("lava", "flood") for f in pool_forms(room, spec))
        placed = place(room, doors, slots, _scaled(asks, density, record.get("scales")), height, form, rng,
                       lava, below=lambda box, room=room: _below_limit(spec, room, box),
                       theme=room.room_theme or spec.dungeon_theme or "", cut_ok=cut_ok,
                       axes=basin_axes(room, spec),
                       dais_room=((bool(record["dais_room"]), float(record.get("dais_odds", 1.0)))
                                  if "dais_room" in record else None),
                       break_up=(record.get("scales") or {}).get(STRUCTURE, AS_WRITTEN) > 0,
                       natural=_is_natural(room.wall_material),
                       rocks=(record.get("scales") or {}).get(CLUTTER, AS_WRITTEN) >= AS_WRITTEN,
                       tall=_most_height(spec, room, height))
        if _is_natural(room.wall_material):
            _fill_empty(spec, room, placed, doors, slots, lava, height,
                        random.Random(f"{seed}:{room.id}:fill"))
        room.features, room.pois = placed.features, placed.pois
        _add_rubble_material(spec, room)
        want = []
        if room.role == "climax" and not any(p.purpose == "boss" for p in room.pois):
            want.append("boss")
        if room.role == "deadend" and room.graph_depth == deepest and deepest >= 0 \
                and not any(p.purpose == "treasure" for p in room.pois):
            want.append("treasure")
        # A fresh grid only for a room that still wants a POI (the climax, the deepest dead
        # end): building one per room cost seconds on a giant zone (step 35 task 14).
        grid = RoomGrid(room, doors, slots, height, lava) if want else None
        for purpose in want:
            poi = _floor_poi(grid, purpose, room.features)
            if poi is not None:
                room.pois.append(poi)
        _rest_on_mounds(room)
        kinds = {f.kind for f in room.features}
        room.prop_hints = [h for h in room.prop_hints
                           if not any(w in h for k in kinds for w in STRUCTURAL.get(k, ()))]
        record.update(room_layout=name, features=[f.kind for f in room.features], dropped=placed.dropped,
                      pois=[{"purpose": p.purpose, "x": round(p.x, 1), "y": round(p.y, 1), "z": round(p.z, 1),
                             "feature": p.feature} for p in room.pois])
        record.pop("bare_pillars", None)
        if placed.bare_pillars:
            record["bare_pillars"] = placed.bare_pillars
        # Any pillar: the room stands taller, so the pillars hold up a roof (S-436-Req-1).
        lift = pillar_lift(spec, room, room.height)
        if lift <= 0 and placed.left_solids:
            lift = _headroom_lift(spec, room, placed.left_solids, height)
        lift = max(lift, _heap_lift(spec, room, height))
        if lift > 0:
            plain = room.height
            room.height = plain + lift
            record["pillar_lift"] = [plain, room.height]


__all__ = ["ARRANGEMENTS", "Ask", "DENSITIES", "DEFAULT_DENSITY", "FORM_OF_COMPLEX", "apply_features", "BOULDER", "LAYOUTS_FILE", "PILLAR", "PLINTH", "POI_PURPOSES", "Placed",
           "RoomGrid", "RoomLayouts", "lava_rims", "load_layouts", "place"]


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="room_recipes", title="Room recipes (Features)", form="room_recipes", order=60,
    files=lambda: [LAYOUTS_FILE],
    check=lambda folder, name: load_layouts(folder / name),
    names=lambda: {"feature_kind": tuple(FEATURE_KINDS), "arrangement": tuple(ARRANGEMENTS),
                   "poi": tuple(POI_PURPOSES)},
    keys={"kind": "feature_kind", "at": "arrangement", "poi": "poi"},
)
