"""Room shapes as data (roadmap step 398, S-398-Req-1): the templates in ``rules/shapes/``.

A template is a union of simple parts in the Box's unit coordinates (u across, v up the page,
the Box's centre at 0 and its sides at -1 and 1). Each part is a core, a point, a segment or a
rectangle, with a reach along u and v: its field is 0 on the core and 1 a reach off it, measured
round (an ellipse or a capsule), as a diamond, or square (a rectangle). The template's field is
the least of its parts'. ``outline.draw_outline`` joins a room's Cells to its floor in the
field's order. A hewn room is the parts' outline (each part as a polygon, ``Part.polygon``) with
its square corners cut by the template's ``facet`` shares (step 400), or, where ``facet.outline``
is ``box`` (today's five), the Box with its corners cut by them. Stage A's
contract (``generators/outline_contract.py``) holds every template.

A template is placed on its Box by a ``Placement``: a flip across u and v, then a quarter turn.
Today a room draws the flip at random when the template has ``mirror`` and turns it a quarter
when its ``turn`` is ``long_side`` and the Box is deeper than wide (``Placement.today``); stage C
of step 394's shape path will choose both so the template's ports face its links. Parts stay
axis-aligned under both, so a turned template is the same kind of data.

Any number in a part may be a band, ``[low, high]`` (step 402, S-402-Req-3): a room draws each
band on its own (``ShapeTemplate.drawn``), so a dog bone's two ends can come out different
sizes. ``outline.draw_outline`` draws them from a stream of the room's own (its random state,
read without advancing it), so a template with no bands draws exactly as before and a banded
one keeps every other draw the room makes. ``ShapeTemplate.corners`` yields each band at its
ends, for the contract's tests.

The guide to the file is its own header and ``docs/TOPOLOGY_RULES.md``, "Shape templates".
"""

from __future__ import annotations

import itertools
import math
import random
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Mapping, Optional, Sequence, Tuple, Union

import numpy as np


SHAPES_DIR = Path(__file__).resolve().parent.parent / "rules" / "shapes"
KINDS: Tuple[str, ...] = ("ellipse", "diamond", "capsule", "rect")
TURNS: Tuple[str, ...] = ("none", "long_side")
#: What a hewn (facet) room cuts its corners from: the parts' outline (a T stays a T), or the
#: Box (today's five, whose drawn shares step 398 kept).
FACET_OUTLINES: Tuple[str, ...] = ("parts", "box")
#: The sides of a round part's polygon (``Part.polygon``): an octagon, low poly.
ROUND_SIDES = 8
#: Names a template can't take: the plain Box (``wall_styles.RECT``) and the wall style's pick.
RESERVED: Tuple[str, ...] = ("rect", "auto")
#: The narrowest a part may be drawn, in H: the corridor's width (``semantics.CORRIDOR_WIDTH_H``,
#: 3 H) plus the contract's clearance (``outline_contract.CLEAR_H``, the ``narrow`` rule's 1 H).
#: A number here, since ``semantics`` imports the Outline; a test holds the sum.
MIN_WIDTH_H = 4.0
#: How far a core may lie from the Box's centre, and the largest reach, in Box units.
CORE_LIMIT = 1.0
REACH_LIMIT = (0.05, 10.0)
#: The shortest side a room's Box is drawn with, in H (``semantics.ROOM_SIDE_LIMIT``' low end; a
#: number here for the same reason as ``MIN_WIDTH_H``, and a test holds it): the loader reads a
#: part's ``min_width_h`` on a Box this small, where a Box unit is half of it.
SIDE_MIN_H = 8.0
#: The longest (``semantics.ROOM_SIDE_LIMIT``'s high end, held by the same test).
SIDE_MAX_H = 26.0
#: What a shape must measure as built to read (S-433): a template's ``reads`` names some of
#: one family's, each (low, high, what it holds). ``reading`` measures them.
READS: Dict[str, Tuple[float, float, str]] = {
    "waist": (0.1, 0.9, "a dog bone's waist across, over its narrower end's, at most"),
    "stem": (0.1, 0.9, "a T's stem across, over its bar's length, at most"),
    "bar": (0.1, 0.9, "a T's bar deep, over the Box across it, at most"),
    "leaves": (2.0, 6.0, "a clover's leaves, at least"),
    "pinch": (0.1, 0.95, "a clover's floor between two leaves, from its middle, over the nearer "
                         "leaf's reach, at most"),
    "leaf_out": (0.1, 1.0, "the share of each leaf's floor beyond the middle (the circle through "
                           "the wider of its two pinches), at least"),
}
#: The least share of the Box a shape that reads covers with its parts (S-433): a room's
#: floor is at least ``outline.FILL_FLOOR`` (0.65, a test holds the two), and a room grown
#: past its parts to reach it filled a T's shoulder; this leaves a margin.
READ_FILL = 0.68
_FAMILY = {"waist": "bone", "stem": "tee", "bar": "tee", "leaves": "clover", "pinch": "clover",
           "leaf_out": "clover"}
Band = Tuple[float, float]
#: A part's number as written: a number, or a band drawn per room.
Num = Union[float, Band]

_ROUND, _DIAMOND, _SQUARE = 0, 1, 2
_NORM = {"ellipse": _ROUND, "capsule": _ROUND, "diamond": _DIAMOND, "rect": _SQUARE}


@dataclass(frozen=True)
class Part:
    kind: str
    core: Tuple[float, float, float, float]     # u0, v0, u1, v1: a point, a segment or a rectangle
    reach: Tuple[float, float]                  # where the field reaches 1, along u and along v
    min_width_h: float
    #: The part's numbers as written (``_PART_KEYS`` order, flattened), when any is a band;
    #: ``core`` and ``reach`` are then each band's middle, until a room draws it (``drawn``).
    bands: Tuple[Num, ...] = ()

    @property
    def banded(self) -> bool:
        return any(isinstance(x, tuple) for x in self.bands)

    def drawn(self, pick: Callable[[Band], float]) -> "Part":
        """The part with each band drawn by ``pick``, on its own, in the order written; a
        capsule's two ends written alike along an axis draw it once, so its segment stays on
        that axis."""
        if not self.banded:
            return self
        nums = [pick(x) if isinstance(x, tuple) else float(x) for x in self.bands]
        if self.kind == "capsule":
            for k in (0, 1):
                if self.bands[k] == self.bands[k + 2]:
                    nums[k + 2] = nums[k]
        return _built(self.kind, nums, self.min_width_h)

    def ends(self) -> Iterator["Part"]:
        """The part at every corner of its bands: each band at its low end and at its high
        (a capsule's shared band counted once)."""
        n = sum(isinstance(x, tuple) for x in self.bands)
        for pick in itertools.product((0, 1), repeat=n):
            it = iter(pick)
            # ``drawn`` asks once per band as written; a shared one's second ask is overridden.
            got = self.drawn(lambda band: band[next(it)])
            yield got

    def width_h(self, side_h: Tuple[float, float] = (SIDE_MIN_H, SIDE_MIN_H)) -> float:
        """The part's narrowest width across the Box (cut to it), in H, on a Box ``side_h``
        (along u, along v) in H: by default the smallest Box (``SIDE_MIN_H`` a side)."""
        u0, v0, u1, v1 = self.core
        across = [(min(hi + r, CORE_LIMIT) - max(lo - r, -CORE_LIMIT)) * side / 2
                  for lo, hi, r, side in ((u0, u1, self.reach[0], side_h[0]), (v0, v1, self.reach[1], side_h[1]))]
        return min(across)

    def field(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        """The part's field at (u, v), in the template's frame."""
        u0, v0, u1, v1 = self.core
        du = np.maximum(np.maximum(u0 - u, u - u1), 0.0) * (1.0 / self.reach[0])
        dv = np.maximum(np.maximum(v0 - v, v - v1), 0.0) * (1.0 / self.reach[1])
        norm = _NORM[self.kind]
        if norm == _ROUND:
            return hypot(du, dv)
        if norm == _DIAMOND:
            return du + dv
        return np.maximum(du, dv)

    def polygon(self) -> List[Tuple[float, float]]:
        """Where the part's field is 1 or less, as a convex polygon in the template's frame,
        counter-clockwise: the core's corners pushed out by the reach, round as an octagon
        (``ROUND_SIDES``, low poly), a diamond by its tips, a rectangle by its corners."""
        u0, v0, u1, v1 = self.core
        ru, rv = self.reach
        norm = _NORM[self.kind]
        if norm == _ROUND:
            offs = [(ru * math.cos(a), rv * math.sin(a))
                    for a in (2 * math.pi * k / ROUND_SIDES for k in range(ROUND_SIDES))]
        elif norm == _DIAMOND:
            offs = [(ru, 0.0), (0.0, rv), (-ru, 0.0), (0.0, -rv)]
        else:
            offs = [(ru, rv), (-ru, rv), (-ru, -rv), (ru, -rv)]
        return convex_hull([(cu + ou, cv + ov) for cu in (u0, u1) for cv in (v0, v1) for ou, ov in offs])


def convex_hull(pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """The convex hull of ``pts``, counter-clockwise, with no point in line (Andrew's chain)."""
    pts = sorted({(round(float(x), 12) + 0.0, round(float(y), 12) + 0.0) for x, y in pts})
    if len(pts) < 3:
        return pts

    def chain(seq):
        out: List[Tuple[float, float]] = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 1e-12:
                out.pop()
            out.append(p)
        return out[:-1]

    return chain(pts) + chain(pts[::-1])


@dataclass(frozen=True)
class Placement:
    """How a template lies on its Box: flipped across u (``flip_u`` -1) and v, then turned
    ``quarter`` quarter turns anticlockwise."""
    quarter: int = 0
    flip_u: int = 1
    flip_v: int = 1

    @classmethod
    def today(cls, template: "ShapeTemplate", wide: bool, su: int, sv: int) -> "Placement":
        """Today's placement: the room's random flip if the template mirrors, and a quarter
        turn when it runs along the long side of a Box deeper than wide."""
        turn = 1 if template.turn == "long_side" and not wide else 0
        return cls(turn, su, sv) if template.mirror else cls(turn)

    def to_template(self, u: np.ndarray, v: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Box coordinates to the template's own: the flip, then the turn undone."""
        u, v = u * self.flip_u if self.flip_u != 1 else u, v * self.flip_v if self.flip_v != 1 else v
        for _ in range(self.quarter % 4):
            u, v = v, -u
        return u, v

    def to_box(self, u: float, v: float) -> Tuple[float, float]:
        """The template's coordinates to the Box's: ``to_template`` undone."""
        for _ in range(self.quarter % 4):
            u, v = -v, u
        return u * self.flip_u, v * self.flip_v


@dataclass(frozen=True)
class ShapeTemplate:
    name: str
    description: str
    parts: Tuple[Part, ...]
    turn: str = "none"
    mirror: bool = False
    facet_cut: Band = (0.20, 0.32)
    facet_bite: Optional[Band] = None
    #: What a hewn room cuts its corners from (``FACET_OUTLINES``): ``parts``, the parts'
    #: outline in the Box; ``box``, the Box itself (today's five, step 398's shares).
    facet_outline: str = "parts"
    #: The smallest Box the shape reads in (S-433), (short side, long side) in H; None for
    #: any Box of the layout's (``SIDE_MIN_H`` a side). A room with a smaller Box draws
    #: another shape (``wall_styles``), and the parts' ``min_width_h`` hold on this Box.
    min_side_h: Optional[Band] = None
    #: What the shape must measure as built to read as itself (S-433, ``READS``): its rules'
    #: numbers by name, and ``reading`` measures a floor against them.
    reads: Tuple[Tuple[str, float], ...] = ()

    @property
    def banded(self) -> bool:
        """Has any part a band (S-402-Req-3)?"""
        return any(p.banded for p in self.parts)

    def drawn(self, rng: random.Random) -> "ShapeTemplate":
        """The template as one room draws it: every band, part by part in the order written,
        drawn on its own from ``rng``. A template with none is itself."""
        if not self.banded:
            return self
        return replace(self, parts=tuple(p.drawn(lambda band: rng.uniform(*band)) for p in self.parts))

    def corners(self) -> Iterator["ShapeTemplate"]:
        """The template at every corner of its bands (each band at its low end and its high,
        in every combination): the draws the contract's tests walk. Itself alone with none."""
        for parts in itertools.product(*[list(dict.fromkeys(p.ends())) for p in self.parts]):
            yield replace(self, parts=tuple(parts))

    def side_h(self) -> Tuple[float, float]:
        """The smallest Box it is drawn on, in H, along the template's u and v: a template
        turned to the long side has its long side along u."""
        if self.min_side_h is None:
            return (SIDE_MIN_H, SIDE_MIN_H)
        short, long = self.min_side_h
        return (long, short) if self.turn == "long_side" else (short, short)

    def fits_box(self, w_h: float, d_h: float) -> bool:
        """Does a Box ``w_h`` by ``d_h`` (in H) take the shape (``min_side_h``)?"""
        if self.min_side_h is None:
            return True
        short, long = self.min_side_h
        return min(w_h, d_h) >= short - 1e-9 and max(w_h, d_h) >= long - 1e-9

    def rule(self, key: str) -> Optional[float]:
        return dict(self.reads).get(key)

    def ideal_mask(self, placement: Placement = Placement(), n: int = 96) -> np.ndarray:
        """Where its parts' polygons (``outline``, what a room is cut from) lie on the Box, on an
        ``n`` by ``n`` grid, axis 0 along the Box's u."""
        c = (np.arange(n) + 0.5) / n * 2 - 1
        u, v = (a.ravel() for a in np.meshgrid(c, c, indexing="ij"))
        return self.on_parts(u, v, placement).reshape(n, n)

    def on_parts(self, u: np.ndarray, v: np.ndarray, placement: Placement = Placement(),
                 pad: float = 0.0) -> np.ndarray:
        """Which Box points (u, v) lie in a part's polygon (``outline``), or within ``pad`` Box
        units of one: the floor a room is cut from, which lies inside the parts' field's 1."""
        u, v = np.asarray(u, np.float64).ravel(), np.asarray(v, np.float64).ravel()
        inside = np.zeros(u.shape, bool)
        for poly in self.outline(placement):
            p = np.asarray(poly)
            q = np.roll(p, -1, axis=0)
            run = np.hypot(q[:, 0] - p[:, 0], q[:, 1] - p[:, 1])[:, None]
            cross = ((q[:, 0] - p[:, 0])[:, None] * (v - p[:, 1][:, None])
                     - (q[:, 1] - p[:, 1])[:, None] * (u - p[:, 0][:, None]))
            inside |= (cross >= -pad * run).all(axis=0)
        return inside

    def share(self, placement: Placement = Placement()) -> float:
        """The share of the Box its parts' polygons cover (``ideal_mask``)."""
        return float(self.ideal_mask(placement).mean())

    def outline(self, placement: Placement = Placement()) -> List[List[Tuple[float, float]]]:
        """Each part's polygon (``Part.polygon``) laid on the Box by ``placement``, in Box
        units, counter-clockwise; not yet cut to the Box's sides."""
        return [convex_hull([placement.to_box(u, v) for u, v in part.polygon()])    # a flip turns
                for part in self.parts]                                              # the winding

    def field(self, u: np.ndarray, v: np.ndarray, placement: Placement = Placement()) -> np.ndarray:
        """The template's field at the Box points (u, v): 0 on a part's core, about 1 at the
        Box's side for today's shapes. Cells join a room's floor in this order."""
        tu, tv = placement.to_template(np.asarray(u, np.float64), np.asarray(v, np.float64))
        out = self.parts[0].field(tu, tv)
        for part in self.parts[1:]:
            out = np.minimum(out, part.field(tu, tv))
        return out


# ---------------------------------------------------------------------------
# Reading a floor as its shape (S-433)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Reading:
    """What a floor measures against its template's ``reads``: the numbers by rule name, and
    why it doesn't read (empty when it does)."""
    measured: Tuple[Tuple[str, float], ...]
    why: str = ""

    @property
    def holds(self) -> bool:
        return not self.why

    def __getitem__(self, key: str) -> float:
        return dict(self.measured)[key]


#: A clover's leaves are told apart where the floor between two, from the middle, dips under
#: this share of the nearer one's reach; a shallower dip is one leaf's wobble.
LEAF_DIP = 0.85
_RAYS = 180


def _clover_rays(mask: np.ndarray) -> np.ndarray:
    """How far the floor reaches from the Box's middle along each of ``_RAYS`` rays, in Box
    units (to the first wall met), smoothed over 10 degrees."""
    nx, ny = mask.shape
    t = 2 * np.pi * np.arange(_RAYS) / _RAYS
    s = np.linspace(0.0, 1.5, 151)
    u, v = np.cos(t)[:, None] * s, np.sin(t)[:, None] * s
    inside = (np.abs(u) < 1) & (np.abs(v) < 1)
    iu = np.clip(((u + 1) / 2 * nx).astype(int), 0, nx - 1)
    iv = np.clip(((v + 1) / 2 * ny).astype(int), 0, ny - 1)
    floor = inside & mask[iu, iv]
    floor[:, 0] = True
    first_wall = np.where(~floor.all(axis=1), np.argmin(floor, axis=1), len(s))
    r = s[first_wall - 1]
    k = 5
    return np.convolve(np.r_[r[-k:], r, r[:k]], np.ones(k) / k, "same")[k:-k]


def _clover(mask: np.ndarray, rules: Mapping[str, float]) -> Reading:
    r = _clover_rays(mask)
    n = len(r)
    peaks = [i for i in range(n) if r[i] >= r[i - 1] and r[i] > r[(i + 1) % n]]

    def valley(a: int, b: int) -> int:
        span = [(a + j) % n for j in range((b - a) % n + 1)]
        return min(span, key=lambda j: r[j])

    # Two leaves with no dip worth the name between them are one.
    merged = True
    while merged and len(peaks) > 1:
        merged = False
        pairs = list(zip(peaks, peaks[1:] + peaks[:1]))[: len(peaks) if len(peaks) > 2 else 1]
        for a, b in pairs:
            if r[valley(a, b)] >= LEAF_DIP * min(r[a], r[b]):
                peaks.remove(a if r[a] < r[b] else b)
                merged = True
                break
    if len(peaks) < 2:
        got: Tuple[Tuple[str, float], ...] = (("leaves", 1.0), ("pinch", 1.0), ("leaf_out", 0.0))
    else:
        pairs = list(zip(peaks, peaks[1:] + peaks[:1]))
        valleys = [valley(a, b) for a, b in pairs]
        pinch = max(r[w] / min(r[a], r[b]) for w, (a, b) in zip(valleys, pairs))
        outs = []
        for w0, w1 in zip(valleys[-1:] + valleys[:-1], valleys):
            rc = max(r[w0], r[w1])      # the leaf's middle: the circle through its wider pinch
            span = [(w0 + j) % n for j in range((w1 - w0) % n + 1)]
            rr = r[span] ** 2
            outs.append(float(np.maximum(rr - rc * rc, 0).sum() / max(rr.sum(), 1e-9)))
        got = (("leaves", float(len(peaks))), ("pinch", float(pinch)), ("leaf_out", min(outs)))
    m = dict(got)
    why = []
    if "leaves" in rules and m["leaves"] < rules["leaves"]:
        why.append(f"{m['leaves']:g} leaves, under {rules['leaves']:g}")
    if "pinch" in rules and m["pinch"] > rules["pinch"]:
        why.append(f"a pinch {m['pinch']:.2f} of the leaf's reach, over {rules['pinch']:g}")
    if "leaf_out" in rules and m["leaf_out"] < rules["leaf_out"]:
        why.append(f"a leaf {m['leaf_out']:.2f} beyond the middle, under {rules['leaf_out']:g}")
    return Reading(got, "; ".join(why))


def reading(shape: "ShapeTemplate", mask: np.ndarray, w: float, d: float) -> Reading:
    """How the floor ``mask`` (a grid over the Box, axis 0 along x) of a room drawn as ``shape``
    in a Box ``w`` by ``d`` measures against the shape's ``reads`` (S-433). A template turned to
    the long side is read with u along it; a T's bar is found at whichever long side is wider,
    a clover's leaves round the Box's middle. A template with no ``reads`` holds."""
    rules = dict(shape.reads)
    if not rules:
        return Reading(())
    mask = np.asarray(mask, bool)
    if shape.turn == "long_side" and d > w:
        mask, w, d = mask.T, d, w
    nx, ny = mask.shape
    fam = _FAMILY[next(iter(rules))]
    if fam == "bone":
        across = mask.sum(axis=1) * (d / ny)
        a, b = int(round(nx * 0.3)), int(round(nx * 0.7))
        ends = min(across[:a].max(), across[b:].max())
        waist = float(across[a:b].min() / ends) if ends > 0 else 1.0
        bad = waist > rules["waist"]
        return Reading((("waist", waist),), f"a waist {waist:.2f} of the narrower end, over "
                       f"{rules['waist']:g}" if bad else "")
    if fam == "tee":
        along = mask.sum(axis=0) * (w / nx)
        q = max(1, ny // 4)
        if along[:q].mean() > along[-q:].mean():
            along = along[::-1]             # the bar at high v
        bar = float(along[ny // 2:].max())
        stem_rows = along[:max(1, int(round(ny * 0.35)))]
        stem = float(stem_rows.max() / bar) if bar > 0 else 1.0
        deep = float((along >= 0.75 * bar).sum() / ny)
        why = []
        if along[:max(1, ny // 10)].max() <= 0:
            why.append("no stem to the far wall")
        if "stem" in rules and stem > rules["stem"]:
            why.append(f"a stem {stem:.2f} of the bar, over {rules['stem']:g}")
        if "bar" in rules and deep > rules["bar"]:
            why.append(f"a bar {deep:.2f} of the Box deep, over {rules['bar']:g}")
        return Reading((("stem", stem), ("bar", deep)), "; ".join(why))
    return _clover(mask, rules)


# ---------------------------------------------------------------------------
# A round field, exactly as ``math.hypot``
# ---------------------------------------------------------------------------

_SPLIT = 134217729.0    # 2 ** 27 + 1: Veltkamp's split of a double into two halves


def _two_prod(a: np.ndarray, b: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """a * b as a rounded product and its exact error (Dekker)."""
    p = a * b
    ah = a * _SPLIT
    ah = ah - (ah - a)
    al = a - ah
    bh = b * _SPLIT
    bh = bh - (bh - b)
    bl = b - bh
    return p, ((ah * bh - p) + ah * bl + al * bh) + al * bl


def _fast_sum(a: np.ndarray, b: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    x = a + b
    return x, b - (x - a)


def hypot(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """``math.hypot`` over arrays, to the last bit: CPython's ``vector_norm`` (scale to the
    larger's exponent, square and sum without loss, one corrected square root). ``np.hypot``
    differs from it in the last place for about one point in six, and the Cells' order would
    then change where two of them tie, so a room drawn from the template would move."""
    x = np.abs(np.asarray(x, np.float64))
    y = np.abs(np.asarray(y, np.float64))
    m = np.maximum(x, y)
    scale = np.ldexp(1.0, -np.frexp(m)[1])
    csum, f1, f2 = np.ones_like(m), np.zeros_like(m), np.zeros_like(m)
    for c in (x, y):
        c = c * scale
        hi, lo = _two_prod(c, c)
        csum, s_lo = _fast_sum(csum, hi)
        f1, f2 = f1 + lo, f2 + s_lo
    with np.errstate(invalid="ignore", divide="ignore"):
        h = np.sqrt(csum - 1.0 + (f1 + f2))
        hi, lo = _two_prod(-h, h)
        csum, s_lo = _fast_sum(csum, hi)
        f1, f2 = f1 + lo, f2 + s_lo
        h = h + (csum - 1.0 + (f1 + f2)) / (2.0 * h)
        out = h / scale
    return np.where(m == 0, 0.0, out)


# ---------------------------------------------------------------------------
# Reading and checking
# ---------------------------------------------------------------------------
# ``topology.ruleset``'s checker is imported where it's used: that module reaches the Outline
# (through ``ai`` and ``zone_spec``), which reads the templates as it loads.

def _num(chk: _Checker, v, where: str, key: str, lo: float, hi: float) -> Optional[Num]:
    """One of a part's numbers: a number from ``lo`` to ``hi``, or a band ``[low, high]`` of
    them, low <= high (S-402-Req-3)."""
    from .topology.ruleset import _is_number    # here: it imports the Outline
    if _is_number(v) and lo <= v <= hi:
        return float(v)
    if isinstance(v, list) and len(v) == 2 and all(_is_number(x) and lo <= x <= hi for x in v):
        if v[0] > v[1]:
            chk.fail(where, key, v, "a band [low, high] with low <= high")
            return None
        return (float(v[0]), float(v[1]))
    chk.fail(where, key, v if v is not None else "nothing",
             f"a number from {lo} to {hi}, or a band [low, high] of them")
    return None


def _pair(chk: _Checker, tbl: Mapping, key: str, where: str, lo: float, hi: float) -> Optional[Tuple[Num, Num]]:
    v = tbl.get(key)
    if not (isinstance(v, list) and len(v) == 2):
        chk.fail(where, key, v if v is not None else "nothing",
                 f"[u, v], each from {lo} to {hi} or a band [low, high] of them")
        return None
    a, b = _num(chk, v[0], where, key, lo, hi), _num(chk, v[1], where, key, lo, hi)
    return None if a is None or b is None else (a, b)


def _share_band(chk: _Checker, tbl: Mapping, key: str, where: str) -> Optional[Band]:
    from .topology.ruleset import _is_number, _one_of, _type_name    # here: it imports the Outline
    v = tbl.get(key)
    if not (isinstance(v, list) and len(v) == 2 and all(_is_number(x) for x in v) and 0 < v[0] <= v[1] < 0.6):
        chk.fail(where, key, v if v is not None else "nothing", "[low, high], 0 < low <= high < 0.6")
        return None
    return (float(v[0]), float(v[1]))


def _reads(chk: _Checker, raw, name: str) -> Optional[Tuple[Tuple[str, float], ...]]:
    """A template's ``reads`` (S-433): each a rule of ``READS``, within its range; one shape's
    rules only (a dog bone's, a T's or a clover's)."""
    from .topology.ruleset import _is_number, _one_of    # here: it imports the Outline
    tbl = chk.table(raw, name, "reads", "{ waist = 0.5 }")
    if tbl is None:
        return None
    out = []
    for key, v in tbl.items():
        if key not in READS:
            chk.fail(f"{name}.reads", key, v, _one_of(tuple(READS)))
            return None
        lo, hi, _what = READS[key]
        if not (_is_number(v) and lo <= v <= hi):
            chk.fail(f"{name}.reads", key, v, f"a number from {lo:g} to {hi:g}")
            return None
        out.append((key, float(v)))
    if len({_FAMILY[k] for k, _v in out}) > 1:
        chk.fail(name, "reads", dict(out), "one shape's rules: " + "; ".join(
            f"{fam}: {', '.join(k for k in READS if _FAMILY[k] == fam)}" for fam in sorted(set(_FAMILY.values()))))
        return None
    return tuple(out)


_PART_KEYS = {"ellipse": ("at", "radii"), "diamond": ("at", "radii"), "capsule": ("from", "to", "radius"),
              "rect": ("from", "to", "reach")}


def _mid(x: Num) -> float:
    return (x[0] + x[1]) / 2 if isinstance(x, tuple) else x


def _built(kind: str, nums: Sequence[Num], width: float, bands: Tuple[Num, ...] = ()) -> Part:
    """A part from its numbers in ``_PART_KEYS`` order, flattened (a band at its middle)."""
    n = [_mid(x) for x in nums]
    if kind in ("ellipse", "diamond"):
        core, reach = (n[0], n[1], n[0], n[1]), (n[2], n[3])
    else:
        core = (min(n[0], n[2]), min(n[1], n[3]), max(n[0], n[2]), max(n[1], n[3]))
        reach = (n[4], n[4]) if kind == "capsule" else (n[4], n[5])
    return Part(kind, core, reach, width, bands)


def _written(pair) -> list:
    return [list(x) if isinstance(x, tuple) else x for x in pair]


def _part(chk: _Checker, raw, where: str, side_h: Tuple[float, float] = (SIDE_MIN_H, SIDE_MIN_H)
          ) -> Optional[Part]:
    from .topology.ruleset import _is_number, _one_of, _type_name    # here: it imports the Outline
    tbl = chk.table(raw, where, "parts", '{ kind = "ellipse", at = [0, 0], radii = [1, 1], min_width_h = 4 }')
    if tbl is None:
        return None
    kind = tbl.get("kind")
    if kind not in KINDS:
        chk.fail(where, "kind", kind if kind is not None else "nothing", _one_of(KINDS))
        return None
    chk.keys(tbl, where, ("kind", "min_width_h") + _PART_KEYS[kind], required=("kind", "min_width_h") + _PART_KEYS[kind])
    width = tbl.get("min_width_h")
    width_ok = _is_number(width) and MIN_WIDTH_H <= width <= 40
    if not width_ok:
        chk.fail(where, "min_width_h", width if _is_number(width) else _type_name(width),
                 f"a number from {MIN_WIDTH_H:g} (the corridor's 3 H and 1 H clear) to 40", raw=not _is_number(width))
    lo, hi = -CORE_LIMIT, CORE_LIMIT
    if kind in ("ellipse", "diamond"):
        at, radii = _pair(chk, tbl, "at", where, lo, hi), _pair(chk, tbl, "radii", where, *REACH_LIMIT)
        if at is None or radii is None:
            return None
        nums: Tuple[Num, ...] = at + radii
    else:
        a, b = _pair(chk, tbl, "from", where, lo, hi), _pair(chk, tbl, "to", where, lo, hi)
        if kind == "capsule":
            r = _num(chk, tbl.get("radius"), where, "radius", *REACH_LIMIT)
            reach = None if r is None else (r,)
        else:
            reach = _pair(chk, tbl, "reach", where, *REACH_LIMIT)
        if a is None or b is None or reach is None:
            return None
        if kind == "capsule" and a[0] != b[0] and a[1] != b[1]:
            chk.fail(where, "to", _written(b), f"a point in line with from {_written(a)} along u or v (a "
                     "capsule's segment runs along an axis, so a turned template keeps its kind; a band "
                     "both ends give alike is drawn once)")
            return None
        nums = a + b + reach
    if not width_ok:
        return None
    bands = nums if any(isinstance(x, tuple) for x in nums) else ()
    part = _built(kind, nums, float(width), bands)
    # The narrowest it is drawn, at every end of its bands, on the smallest Box it is drawn on
    # (S-402-Req-3; the template's ``min_side_h``, S-433).
    narrow = min(p.width_h(side_h) for p in part.ends())
    if narrow < width - 1e-9:
        at = "at the low end of its bands" if bands else "as written"
        on = (f"{SIDE_MIN_H:g} H a side" if side_h == (SIDE_MIN_H, SIDE_MIN_H)
              else f"{side_h[0]:g} by {side_h[1]:g} H along u and v")
        chk.fail(where, "min_width_h", width, f"a part at least that wide: {at} it is {narrow:.3g} H "
                 f"across, cut to the smallest Box ({on})", raw=True)
        return None
    return part


def _template(chk: _Checker, name: str, raw) -> Optional[ShapeTemplate]:
    from .topology.ruleset import _is_number, _one_of, _type_name    # here: it imports the Outline
    tbl = chk.table(raw, "top level", name, '[name] with description, parts, facet')
    if tbl is None:
        return None
    if name in RESERVED:
        chk.fail("top level", name, "a template", f"another name: {', '.join(RESERVED)} are taken", raw=True)
    chk.keys(tbl, name, ("description", "turn", "mirror", "min_side_h", "reads", "parts", "facet"),
             required=("description", "parts", "facet"))
    desc = chk.text(tbl, "description", name, required=False)
    turn = tbl.get("turn", "none")
    if turn not in TURNS:
        chk.fail(name, "turn", turn, _one_of(TURNS))
    mirror = tbl.get("mirror", False)
    if not isinstance(mirror, bool):
        chk.fail(name, "mirror", _type_name(mirror), "true or false", raw=True)
    min_side = tbl.get("min_side_h")
    side_ok = min_side is None or (isinstance(min_side, list) and len(min_side) == 2
                                   and all(_is_number(x) for x in min_side)
                                   and SIDE_MIN_H <= min_side[0] <= min_side[1] <= SIDE_MAX_H)
    if not side_ok:
        chk.fail(name, "min_side_h", min_side, f"[short, long] in H, {SIDE_MIN_H:g} <= short <= long "
                 f"<= {SIDE_MAX_H:g}")
    min_side = (float(min_side[0]), float(min_side[1])) if side_ok and min_side is not None else None
    reads = _reads(chk, tbl.get("reads", {}), name)
    probe = ShapeTemplate(name, "", (), turn if turn in TURNS else "none", min_side_h=min_side)
    arr = chk.array(tbl.get("parts", []), name, "parts", '[{ kind = "ellipse", ... }]') or []
    if not arr and "parts" in tbl:
        chk.fail(name, "parts", "an empty array", "at least one part", raw=True)
    parts = [_part(chk, p, f"{name}.parts[{i}]", probe.side_h()) for i, p in enumerate(arr)]
    facet = chk.table(tbl.get("facet", {}), name, "facet", "{ cut = [0.2, 0.32] }") or {}
    chk.keys(facet, f"{name}.facet", ("cut", "bite", "outline"), required=("cut",))
    cut = _share_band(chk, facet, "cut", f"{name}.facet") if "cut" in facet else None
    bite = _share_band(chk, facet, "bite", f"{name}.facet") if "bite" in facet else None
    outline = facet.get("outline", FACET_OUTLINES[0])
    if outline not in FACET_OUTLINES:
        chk.fail(f"{name}.facet", "outline", outline, _one_of(FACET_OUTLINES))
    if (not parts or any(p is None for p in parts) or cut is None or outline not in FACET_OUTLINES
            or not side_ok or reads is None):
        return None
    out = ShapeTemplate(name, desc, tuple(parts), turn if turn in TURNS else "none",
                        mirror if isinstance(mirror, bool) else False, cut, bite, outline, min_side, reads)
    # The parts must read as the shape themselves (S-433): their polygons, on the unit Box, at
    # every corner of their bands, measure what ``reads`` asks and cover ``READ_FILL`` of it.
    for corner in out.corners() if reads else ():
        mask = corner.ideal_mask(n=64)
        got = reading(corner, mask, 1.0, 1.0)
        if not got.holds:
            chk.fail(name, "reads", dict(reads), f"parts that read so at every end of their bands: "
                     f"{got.why}", raw=True)
            break
        if mask.mean() < READ_FILL:
            chk.fail(name, "parts", f"{mask.mean():.3f} of the Box", f"parts covering at least {READ_FILL:g} "
                     "of it at every end of their bands (the floor's 0.65 and a margin)", raw=True)
            break
    return out


def load_file(path: Union[str, Path]) -> Dict[str, ShapeTemplate]:
    """One rule file's templates, in its order; raises ``RuleSetError`` with every failure."""
    from .topology.ruleset import _Checker, _read_toml
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk)
    chk.raise_if_failed()
    out: Dict[str, ShapeTemplate] = {}
    for name, raw in data.items():
        t = _template(chk, name, raw)
        if t is not None:
            out[name] = t
    if not data:
        chk.fail("top level", "templates", "none", "at least one [template]", raw=True)
    chk.raise_if_failed()
    return out


def load_templates(folder: Union[str, Path] = SHAPES_DIR) -> Dict[str, ShapeTemplate]:
    """Every template in ``folder``'s rule files (by file name, then each file's order); raises
    with all of their failures, and on a name two files give."""
    from .topology.ruleset import CheckError, RuleSetError
    out: Dict[str, ShapeTemplate] = {}
    errors = []
    for p in sorted(Path(folder).glob("*.toml")):
        try:
            for name, t in load_file(p).items():
                if name in out:
                    errors.append(CheckError(p.name, "top level", name, "a template already named",
                                             "a name no other file gives"))
                out[name] = t
        except RuleSetError as exc:
            errors.extend(exc.errors)
    if errors:
        raise RuleSetError(errors)
    if not out:
        raise RuleSetError([CheckError(str(folder), "folder", "*.toml", "no templates", "at least one")])
    return out


_TEMPLATES: Optional[Dict[str, ShapeTemplate]] = None


def templates() -> Dict[str, ShapeTemplate]:
    """The rules' templates (``SHAPES_DIR``'s), read once."""
    global _TEMPLATES
    if _TEMPLATES is None:
        _TEMPLATES = load_templates(SHAPES_DIR)
    return _TEMPLATES


def names(folder: Union[str, Path, None] = None) -> Tuple[str, ...]:
    """The templates' names in ``folder`` (``SHAPES_DIR``), in ``load_templates``' order, read
    without checking them: for the topology rules' shape list (``topology.graph.SHAPES``),
    which loads before the checker it would need (S-400-Req-2). ``templates`` checks them."""
    out: List[str] = []
    for p in sorted(Path(SHAPES_DIR if folder is None else folder).glob("*.toml")):
        try:
            with open(p, "rb") as f:
                data = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError):
            continue        # ``templates`` names the fault
        out += [n for n in data if isinstance(data[n], dict) and n not in out]
    return tuple(out)


def template(shape: Union[str, ShapeTemplate]) -> ShapeTemplate:
    """The template a shape names (a template passes through)."""
    if isinstance(shape, ShapeTemplate):
        return shape
    found = templates().get(shape)
    if found is None:
        raise ValueError(f"shape {shape!r}: expected one of {tuple(templates())}")
    return found


__all__: Sequence[str] = ("FACET_OUTLINES", "KINDS", "MIN_WIDTH_H", "Part", "Placement", "READS", "Reading",
                          "SHAPES_DIR", "SIDE_MAX_H", "SIDE_MIN_H", "reading",
                          "ShapeTemplate", "convex_hull", "hypot", "load_file", "load_templates", "names",
                          "template", "templates")


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="shapes", title="Shape templates", order=50,
    files=lambda: sorted(Path(SHAPES_DIR).glob("*.toml")),
    check=lambda folder, name: load_templates(folder),
    names=lambda: {"shape": tuple(names())},
    keys={"shape": "shape", "shapes": "shape", "template": "shape"},
    hints={
        "*": {"help": "A room shape: a union of simple parts in the room's own unit coordinates"},
        # Help for each field: the editor's tooltips.
        "*.parts": {"help": "The simple parts the shape is the union of"},
        "*.parts[].kind": {"values": ["ellipse", "diamond", "capsule", "rect"], "help": "Part shape: ellipse, diamond, capsule (round about a segment) or rect"},
        "*.parts[].at": {"help": "[u, v] centre of an ellipse or diamond, -1 to 1 (Box units: the room's centre is 0 and its sides are -1 and 1)"},
        "*.parts[].radii": {"help": "[ru, rv] how far the part reaches each way, 0.05 to 10 Box units"},
        "*.parts[].from": {"help": "One end of a capsule's segment or a rect's corner; a capsule's ends line up along u or v"},
        "*.parts[].to": {"help": "The other end of a capsule's segment or a rect's corner"},
        "*.parts[].radius": {"help": "A capsule's reach from its segment, 0.05 to 10 Box units"},
        "*.parts[].min_width_h": {"help": "The narrowest the part may be drawn, in H (the race's body height), 4 to 40"},
        "*.facet": {"help": "How a hewn room's corners are cut"},
        "*.facet.cut": {"help": "[low, high] share of each side cut off every corner, 0 to under 0.6"},
        "*.facet.bite": {"help": "[low, high] extra cut at one random corner, 0 to under 0.6"},
        "*.facet.outline": {"values": ["parts", "box"], "help": "Cut the parts' outline, or the Box's four corners"},
        "*.turn": {"values": ["none", "long_side"], "help": "How the shape may be turned to fit its Box"},
        "*.reads": {"help": "Checks that the drawn shape still reads as this shape"},
        "*.reads.waist": {"help": "A dog bone's waist width over its narrower end's, at most (0.1 to 0.9)"},
        "*.reads.stem": {"help": "A T's stem width over its bar's length, at most (0.1 to 0.9)"},
        "*.reads.bar": {"help": "A T's bar depth over the Box across it, at most (0.1 to 0.9)"},
        "*.reads.leaves": {"help": "The fewest leaves a clover must show (2 to 6)"},
        "*.reads.pinch": {"help": "The floor between two clover leaves over the nearer leaf's reach, at most (0.1 to 0.95)"},
        "*.reads.leaf_out": {"help": "The share of each leaf's floor beyond the middle, at least (0.1 to 1)"},
    },
)
