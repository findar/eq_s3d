"""
generators/mapview.py
----------------------
Render a top-down 2D map of a ZoneSpec as a standalone SVG string.

This is a schematic floor-plan — rooms, corridors, and lock/key gates viewed
from directly above (the XY plane, Z ignored) — not a render of the 3D mesh.
It's cheap (no 3D, no extra dependencies) and gives an at-a-glance read of the
generated layout: where the entrance is, how rooms branch, where the climax
and any locked doors sit.

North is +Y. The SVG Y axis points down, so we flip Y when projecting so the
map reads with north up.

Given an `OutlineSet` (the real walls and ledges traced from the mesh by
`generators.mapgeom.extract_outline`), the map draws it first, under every
schematic annotation, and lightens the schematic so the true walls read
through. Without one (and not told the trace failed: `outline_missing`), the
output is byte-for-byte the plain schematic
(frozen in `tests/reference_mapview.py`).
"""

from __future__ import annotations

import copy
import html
import math
import re
from typing import TYPE_CHECKING, List, Optional, Sequence, Tuple

import numpy as np

from .routing import built_line, corridor_route, tunnel_for, winding_legs
from .zone_spec import ZoneSpec

if TYPE_CHECKING:
    from .eqmap import PropMarks, SiteMarks
    from .mapgeom import OutlineSet


def corridor_path(c, rooms_by_id, rules=None) -> List[Tuple[float, float]]:
    """A corridor's centreline in plan: its route's waypoints, a winding leg (step 23,
    ``routing.winding_legs``) along its tunnel between its bend squares. Without a winding
    leg it is the route's waypoints, as it always was. A route line (step 25,
    ``CorridorSpec.path``, or an angled corridor's line: ``routing.built_line``) is the
    whole centreline, opening to opening, and wins over any winding leg. ``rules`` is the zone's tunnel (``routing.tunnel_for``); None is the stock
    one, right only for a zone whose Winding is 1."""
    line = built_line(c, rooms_by_id, rules)
    if line:
        return line
    route = corridor_route(c, rooms_by_id)
    wps = list(route.waypoints)
    lines = winding_legs(c, rooms_by_id, rules) if any(c.wind) else [None] * (len(wps) - 1)
    if not any(line is not None for line in lines):
        return wps
    out = [wps[0]]
    for k, line in enumerate(lines):
        for p in (line or []) + [wps[k + 1]]:
            if p != out[-1]:
                out.append(p)
    return out


_FEATURE_FILL = {"dais": "#8a7a4a", "pillar": "#c8ccd0", "plinth": "#b07a4c", "boulder": "#8a8f94"}


def _esc(s: str) -> str:
    """Minimal XML-escape for text drawn into the SVG."""
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


# Role → fill colour for room boxes.
_ROLE_FILL = {
    "entrance": "#2e7d32",   # green — the safe start
    "hub": "#1565c0",        # blue — crossroads
    "climax": "#8e24aa",     # purple — boss chamber
    "deadend": "#8d6e63",    # brown — reward nook
    "standard": "#455a64",   # slate — ordinary room
}
_ROLE_STROKE = {
    "entrance": "#66bb6a",
    "hub": "#42a5f5",
    "climax": "#ce93d8",
    "deadend": "#bcaaa4",
    "standard": "#78909c",
}

# Outline stroke by depth-band offset from the Main_Band. The Main_Band is a
# light grey (the EQ map's black would vanish on this background); the others
# are the in-game map's band colours (design "EQ map layers", BAND_COLOURS).
_BAND_STROKE = {
    0: "#d7dee2",
    +1: "#966400", +2: "#7f4000", +3: "#643200",
    -1: "#0000f0", -2: "#00007f", -3: "#007f00",
}


def _outline_group(outline: "OutlineSet", px, py) -> str:
    """One `<path>` per outline polyline: walls solid, ledges dashed."""
    offsets = {b.index: b.offset for b in outline.bands}
    parts = ['<g id="outline" fill="none" stroke-linecap="round" '
             'stroke-linejoin="round">']
    for pl in outline.polylines:
        d = " ".join(f'{"M" if i == 0 else "L"} {px(p[0]):.1f} {py(p[1]):.1f}'
                     for i, p in enumerate(pl.points))
        stroke = _BAND_STROKE.get(offsets.get(pl.band, 0), _BAND_STROKE[0])
        if pl.kind == "ledge":
            style = 'stroke-width="1.5" stroke-dasharray="6 4"'
        else:
            style = 'stroke-width="2"'
        parts.append(f'<path d="{d}" stroke="{stroke}" {style}/>')
    parts.append("</g>")
    return "".join(parts)


_SITE_STROKE = "#d08850"
_ZONELINE_STROKE = "#00a0dc"


def _sites_group(sites: "SiteMarks", px, py) -> str:
    """Each Structure's Footprint as an outline, each Site as a marker and label, each zone
    line (S-326) as a thick line along its wall."""
    parts = ['<g id="sites">']
    for fp in sites.footprints:
        pts = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in fp.points)
        parts.append(f'<polygon class="site-footprint" points="{pts}" fill="{_SITE_STROKE}" '
                     f'fill-opacity="0.25" stroke="{_SITE_STROKE}" stroke-width="1.2"/>')
    for lab in sites.labels:
        cx, cy = px(lab.x), py(lab.y)
        parts.append(f'<circle class="site" cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{_SITE_STROKE}" '
                     f'stroke="#0f0f16"><title>{_esc(lab.text)}</title></circle>')
        parts.append(f'<text class="site-label" x="{cx:.1f}" y="{cy - 8:.1f}" fill="#f0c090" '
                     f'font-size="10" font-family="sans-serif" text-anchor="middle">{_esc(lab.text)}</text>')
    for zl in sites.zonelines:                 # S-326: each zone line at its wall
        parts.append(f'<line class="zoneline" x1="{px(zl.x0):.1f}" y1="{py(zl.y0):.1f}" '
                     f'x2="{px(zl.x1):.1f}" y2="{py(zl.y1):.1f}" stroke="{_ZONELINE_STROKE}" '
                     f'stroke-width="4"><title>zone line ({_esc(zl.wall)})</title></line>')
    parts.append("</g>")
    return "".join(parts)


_PROP_FILL = "#b48ad8"


def _props_group(props: "PropMarks", px, py) -> str:
    """Each floor Prop's Footprint as a small filled outline (its kind as the
    tooltip), every other Prop (wall, raised, ceiling) as a dot."""
    parts = ['<g id="props">']
    for fp in props.footprints:
        pts = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in fp.points)
        parts.append(f'<polygon class="prop-footprint" points="{pts}" fill="{_PROP_FILL}" '
                     f'fill-opacity="0.55" stroke="{_PROP_FILL}" stroke-width="0.8">'
                     f'<title>{_esc(fp.kind)}</title></polygon>')
    for x, y, _z, mount in props.points:
        if mount == "floor":
            continue
        parts.append(f'<circle class="prop" cx="{px(x):.1f}" cy="{py(y):.1f}" r="1.8" '
                     f'fill="{_PROP_FILL}"><title>{_esc(mount)}</title></circle>')
    parts.append("</g>")
    return "".join(parts)


# District hull colours by District id (districts spec Req 6.2): light fills so the
# rooms read through. A fourth District, should one ever exist, wraps round.
_DISTRICT_FILL = ("#4fc3f7", "#ffb74d", "#aed581", "#f48fb1")
_THRESHOLD_STROKE = "#e0c068"


def _district_fill(did: int) -> str:
    return _DISTRICT_FILL[did % len(_DISTRICT_FILL)]


def plain_words(name: str) -> str:
    """A schema name in plain words ("corrupted_sanctum" -> "corrupted sanctum"): the one
    rule (step 48, P-1-23). The map's District names use it, and the server's lists route
    (``/api/controls`` ``words``) sends the page every listed name through it, so the page
    shows each name the way the map prints it."""
    return name.replace("_", " ")


def district_label(did: int, purpose: str) -> str:
    """How the map and the page name a District: 1-based, with its Purpose in plain words
    ("District 1 — corrupted sanctum"; the page's ``districtLabel``)."""
    return f"District {did + 1}" + (f" — {plain_words(purpose)}" if purpose else "")


def _room_loops(r) -> List[List[Tuple[float, float]]]:
    """A room's footprint as closed loops: its Outline's walls when shaped, else its Box."""
    if r.outline is not None and r.outline.verts:
        return [[(float(r.outline.verts[i][0]), float(r.outline.verts[i][1])) for i in loop]
                for loop in r.outline.wall_loops()]
    hw, hd = r.width / 2, r.depth / 2
    return [[(r.center_x - hw, r.center_y - hd), (r.center_x + hw, r.center_y - hd),
             (r.center_x + hw, r.center_y + hd), (r.center_x - hw, r.center_y + hd)]]


# A District label's box (13 px bold sans with a 3 px halo): about 8 px a character, 12 px
# above its baseline and 4 below. The legend is kept clear of it by ``_place_label``.
_LABEL_CHAR = 8.0
_LABEL_UP, _LABEL_DOWN, _LABEL_GAP = 12.0, 4.0, 4.0


# The forms a District label tries, in turn, to sit on its own region (step 303,
# S-303-Req-1): its font size (pixels) and lines. Full size on one line, a smaller size,
# then two lines ("District 2" over its Purpose), full size and smaller.
_LABEL_SIZE = 13.0
_LABEL_FORMS = ((13.0, 1), (11.0, 1), (13.0, 2), (11.0, 2))
_LINE_LEAD = 1.15          # a two-line label's second baseline, in ems under its first


def district_label_lines(text: str, lines: int = 1) -> List[str]:
    """A District label's text on ``lines`` lines (step 303): two lines split it at its dash
    ("District 2" over "tomb"); a name without one stays on one line."""
    if lines == 2 and " — " in text:
        return text.split(" — ", 1)
    return [text]


def district_label_box(x: float, y: float, text: str, size: float = _LABEL_SIZE,
                       lines: int = 1) -> Tuple[float, float, float, float]:
    """The box (x0, y0, x1, y1, pixels) a District label drawn at ``(x, y)`` (centred, its
    first baseline at ``y``) covers, at font ``size`` on ``lines`` lines (step 303;
    ``district_label_lines``)."""
    k = size / _LABEL_SIZE
    rows = district_label_lines(text, lines)
    half = _LABEL_CHAR * k * max(len(r) for r in rows) / 2 + 2
    return (x - half, y - _LABEL_UP * k, x + half, y + _LABEL_DOWN * k + (len(rows) - 1) * _LINE_LEAD * size)


def district_label_box_of(attrs: dict, body: str) -> Tuple[float, float, float, float]:
    """The box of a drawn District label, from its ``<text>``'s attributes and markup: its
    size, its name (``aria-label``) and its lines (one per ``<tspan>``)."""
    name = html.unescape(attrs.get("aria-label") or re.sub(r"<[^>]+>", "", body))
    return district_label_box(float(attrs["x"]), float(attrs["y"]), name,
                              float(attrs.get("font-size", _LABEL_SIZE)), max(1, body.count("<tspan")))


def _overlaps(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


_TEXT_RE = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S)
_ATTR_RE = re.compile(r'([\w-]+)="([^"]*)"')


def text_box(attrs: dict, text: str) -> Tuple[float, float, float, float]:
    """The box (x0, y0, x1, y1, pixels) any other map label covers, from its own attributes
    (step 152): 0.6 em a character (0.62 bold), 0.8 em above its baseline and 0.25 below,
    set from its ``text-anchor``."""
    fs = float(attrs.get("font-size", 10))
    width = fs * (0.62 if attrs.get("font-weight") == "bold" else 0.6) * len(text)
    x, y = float(attrs["x"]), float(attrs["y"])
    anchor = attrs.get("text-anchor", "start")
    x0 = x - width / 2 if anchor == "middle" else x - width if anchor == "end" else x
    return (x0, y - 0.8 * fs, x0 + width, y + 0.25 * fs)


def label_boxes(markup: Sequence[str]) -> List[Tuple[float, float, float, float]]:
    """The box of every label (``<text>``) in ``markup`` (``text_box``; a ``<title>`` in one
    is its tooltip, not drawn)."""
    out = []
    for m in _TEXT_RE.finditer("".join(markup)):
        body = re.sub(r"<title>.*?</title>", "", m.group(2), flags=re.S)
        text = html.unescape(re.sub(r"<[^>]+>", "", body))
        out.append(text_box(dict(_ATTR_RE.findall(m.group(1))), text))
    return out


# The spacing (pixels) of the spots a crowded label tries (``_free_spot``).
_SPOT_STEP = 4.0
# Finer (step 303) for the spots on its own region, which are few: a small region's
# clear spot can be narrower than ``_SPOT_STEP``.
_REGION_STEP = 1.0


def _region_edges(loops) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The edges (x1, y1, x2, y2 arrays) of the region ``loops``, every loop closed."""
    pts = [np.asarray(loop, dtype=float).reshape(-1, 2) for loop in loops]
    a = np.concatenate(pts) if pts else np.zeros((0, 2))
    b = np.concatenate([np.roll(p, -1, axis=0) for p in pts]) if pts else np.zeros((0, 2))
    return a[:, 0], a[:, 1], b[:, 0], b[:, 1]


def _region_inside(X, Y, loops) -> np.ndarray:
    """Whether each point ``(X[i], Y[i])`` is inside the region ``loops`` (pixels, even-odd).

    Step 353 (S-353-Req-1): by scanline, one row per distinct ``Y`` (a search grid has few):
    the edges' crossings of that row, sorted, and each point's count of crossings to its
    right by binary search, so the cost is rows x edges plus points x log(edges), not points
    x edges. The crossings are the same sums as the even-odd test point by point."""
    X, Y = np.asarray(X, dtype=float), np.asarray(Y, dtype=float)
    x1, y1, x2, y2 = _region_edges(loops)
    if not len(X) or not len(x1):
        return np.zeros(len(X), dtype=bool)
    rows, row_of = np.unique(Y, return_inverse=True)
    ry = rows[:, None]
    cross = (y1[None] > ry) != (y2[None] > ry)
    with np.errstate(divide="ignore", invalid="ignore"):
        xs = x1[None] + (ry - y1[None]) * (x2 - x1)[None] / (y2 - y1)[None]
    order = np.argsort(row_of, kind="stable")
    starts = np.searchsorted(row_of[order], np.arange(len(rows) + 1))
    inside = np.zeros(len(X), dtype=bool)
    for k in range(len(rows)):                                     # a row at a time, not a point
        hits = np.sort(xs[k][cross[k]])
        i = order[starts[k]:starts[k + 1]]
        # Crossings right of the point (px < xs): all less those at or left of it.
        inside[i] = ((len(hits) - np.searchsorted(hits, X[i], side="right")) % 2).astype(bool)
    return inside


def _region_distance(X, Y, loops) -> np.ndarray:
    """How far (pixels) each point ``(X[i], Y[i])`` is from the region ``loops`` (pixels,
    even-odd): 0 inside it (``_region_inside``), else the distance to its nearest edge."""
    X, Y = np.asarray(X, dtype=float), np.asarray(Y, dtype=float)
    out = np.zeros(len(X))
    outside = np.flatnonzero(~_region_inside(X, Y, loops))
    x1, y1, x2, y2 = (e[None] for e in _region_edges(loops))
    dx, dy = x2 - x1, y2 - y1
    ll = np.maximum(dx * dx + dy * dy, 1e-12)
    step = max(1, 2_000_000 // max(1, x1.shape[1]))               # in chunks, to bound the memory
    for k in range(0, len(outside), step):
        i = outside[k:k + step]
        px, py = X[i][:, None], Y[i][:, None]
        t = np.clip(((px - x1) * dx + (py - y1) * dy) / ll, 0.0, 1.0)
        out[i] = np.hypot(px - (x1 + t * dx), py - (y1 + t * dy)).min(axis=1) if x1.shape[1] else np.inf
    return out


def _free_spot(x: float, y: float, text: str, obstacles, loops, w: float, h: float,
               size: float = _LABEL_SIZE, lines: int = 1, on_region: bool = False
               ) -> Optional[Tuple[float, float]]:
    """Where a crowded District label goes (step 152, S-152-Req-1): of the spots on a grid
    ``_SPOT_STEP`` apart through ``(x, y)`` whose label box lies on the ``w`` by ``h`` map and
    covers none of ``obstacles``, one on its own region (``loops``, pixels: the box's centre,
    or the point just under its box that a label over the region's top edge has, inside
    it) nearest ``(x, y)``; where none is, the one nearest the region, unless ``on_region``
    (step 303). None when no such spot is clear. The label is drawn at font ``size`` on
    ``lines`` lines (``district_label_box``)."""
    s = _REGION_STEP if on_region else _SPOT_STEP
    x, y = round(x, 1), round(y, 1)                   # as the label is written, so it stays clear
    _x0, up, half, down = district_label_box(0.0, 0.0, text, size, lines)
    up = -up
    lo_x, hi_x, lo_y, hi_y = half, w - half, up, h - down
    if on_region:                                     # only spots whose centre or under-point can be on it
        pts = [p for loop in loops for p in loop]
        lo_x, hi_x = max(lo_x, min(p[0] for p in pts)), min(hi_x, max(p[0] for p in pts))
        lo_y = max(lo_y, min(p[1] for p in pts) - down - 4.0)
        hi_y = min(hi_y, max(p[1] for p in pts) + (up - down) / 2)
    kx = np.arange(np.ceil((lo_x - x) / s), np.floor((hi_x - x) / s) + 1)
    ky = np.arange(np.ceil((lo_y - y) / s), np.floor((hi_y - y) / s) + 1)
    if not len(kx) or not len(ky):
        return None
    X, Y = np.meshgrid(x + kx * s, y + ky * s)
    X, Y = X.ravel(), Y.ravel()
    if obstacles:
        o = np.asarray(obstacles, dtype=float)
        clear = np.ones(len(X), dtype=bool)
        for k in range(0, len(o), 64):                # in chunks, to bound the memory
            c = o[k:k + 64]
            clear &= ~((X[:, None] - half < c[None, :, 2]) & (c[None, :, 0] < X[:, None] + half)
                       & (Y[:, None] - up < c[None, :, 3])
                       & (c[None, :, 1] < Y[:, None] + down)).any(axis=1)
        X, Y = X[clear], Y[clear]
    if not len(X):
        return None
    centre = (up - down) / 2                           # a label box's centre is this far over its baseline
    on = _region_inside(X, Y - centre, loops) | _region_inside(X, Y + down + 4.0, loops)
    if on_region or on.any():
        # On its region a spot is 0 off it: only the spots on it are in the running, and no
        # distance is needed (step 353).
        X, Y = X[on], Y[on]
        if not len(X):
            return None
        off = np.zeros(len(X))
    else:
        off = np.minimum(_region_distance(X, Y - centre, loops), _region_distance(X, Y + down + 4.0, loops))
    best = np.lexsort((X, Y, (X - x) ** 2 + (Y - y) ** 2, off))[0]
    return float(X[best]), float(Y[best])


def _on_region(x: float, y: float, text: str, loops, size: float = _LABEL_SIZE, lines: int = 1) -> bool:
    """Whether a District label drawn at ``(x, y)`` sits on its region ``loops`` (pixels), as
    ``_free_spot`` judges it: its box's centre, or the point just under its box, inside."""
    b = district_label_box(x, y, text, size, lines)
    return bool(_region_distance(np.array([(b[0] + b[2]) / 2, x]), np.array([(b[1] + b[3]) / 2, b[3] + 4.0]),
                                 loops).min() <= 0.0)


def _place_label(x: float, y: float, text: str, region_bottom: float, w: float,
                 avoid: Optional[Tuple[float, float, float, float]],
                 taken: Sequence[Tuple[float, float, float, float]] = (),
                 others: Sequence[Tuple[float, float, float, float]] = (),
                 region: Optional[Sequence[Sequence[Tuple[float, float]]]] = None,
                 h: float = float("inf"),
                 yielding: Sequence[Tuple[float, float, float, float]] = ()
                 ) -> Tuple[float, float, Tuple[float, int]]:
    """Where a District label goes (step 32 task 3, step 45), and its form (font size and
    lines: full size on one line, but where step 303 fits it smaller): over its region's top edge,
    kept inside the map's width. Where that would cover the legend (``avoid``, its box): just
    under the legend while that is still above the region's bottom, else just left of the
    legend, else (a legend too wide for the label to fit beside it) just under the legend
    anyway, which never covers it.

    ``taken`` (step 48, P-4-6): the boxes of the labels already placed. A label that would
    cover one of them, or the legend, moves to the nearest spot just beside one of those
    boxes (under, over, left or right of it, inside the map's width) that covers none
    (``_clear_of``).

    ``others`` (step 152, S-152-Req-1): the boxes of the map's other labels (room ids, stairs,
    tags, drop heights...; ``label_boxes``), kept clear the same way. Given ``region`` (the
    label's own region's loops, pixels) and the map's height ``h``, a label that would cover
    any of these takes the nearest clear spot on its own region, where none fits the clear
    spot nearest its region (``_free_spot``), and only where the map has no clear spot one
    just beside a box. Since step 303 the spot over the region's top edge is kept only when
    it is on the region (``_on_region``): kept inside the map's width, it can leave it.

    Step 303 (S-303-Req-1): before it leaves its region, a crowded label tries each of
    ``_LABEL_FORMS`` in turn (full size, smaller, then on two lines) and takes the first
    that has a clear spot on its own region, the nearest; only where none has one does it
    go, full size, to the clear spot nearest its region.

    ``yielding`` (step 309, S-309-Req-1): the boxes of lesser labels that may give up their
    spot (the rooms' depth numbers, which move elsewhere in their room after, or join their
    room's label block). They are kept clear like ``others`` while any form has a clear spot
    on the region; only where none has does the label try the forms again over them, before
    it leaves its region."""
    half = district_label_box(0.0, 0.0, text)[2]

    def inside(x: float) -> float:
        return min(max(x, half + 2), w - half - 2)

    x, y = _legend_clear(inside(x), y, text, region_bottom, avoid, inside, half)
    full = (_LABEL_SIZE, 1)
    fixed = ([avoid] if avoid is not None else []) + list(taken) + list(others)
    obstacles = fixed + list(yielding)
    if (not any(_overlaps(district_label_box(x, y, text), o) for o in obstacles)
            and (region is None or _on_region(x, y, text, region))):
        return x, y, full
    if region is not None:
        # Step 303 (S-303-Req-1): the first form that has a clear spot on its own region;
        # step 309: then the same over the labels that yield.
        for keep in ((obstacles, fixed) if yielding else (obstacles,)):
            for size, lines in _LABEL_FORMS:
                if lines > 1 and len(district_label_lines(text, lines)) == 1:
                    continue
                spot = _free_spot(x, y, text, keep, region, w, h, size, lines, on_region=True)
                if spot is not None:
                    return spot[0], spot[1], (size, lines)
        spot = _free_spot(x, y, text, obstacles, region, w, h)
        if spot is not None:
            return spot[0], spot[1], full
    return (*_clear_of(x, y, text, obstacles, inside, half), full)


def _legend_clear(x: float, y: float, text: str, region_bottom: float,
                  avoid: Optional[Tuple[float, float, float, float]], inside, half: float
                  ) -> Tuple[float, float]:
    """A label's spot kept off the legend's box ``avoid`` (``_place_label``, step 45)."""
    if avoid is None or not _overlaps(district_label_box(x, y, text), avoid):
        return x, y
    below = avoid[3] + _LABEL_UP + _LABEL_GAP
    if below <= region_bottom:
        return x, below
    left = inside(avoid[0] - _LABEL_GAP - half)
    if not _overlaps(district_label_box(left, y, text), avoid):
        return left, y
    return x, below


def _clear_of(x: float, y: float, text: str, obstacles: Sequence[Tuple[float, float, float, float]],
              inside, half: float) -> Tuple[float, float]:
    """The spot nearest ``(x, y)`` whose label box covers none of ``obstacles``: under, over,
    left or right of one of them (kept inside the map's width, its top on the map), else
    (none clear) moved down past every box it meets until it meets none, which always ends:
    each move goes below a box, and there are finitely many."""
    def clear(cx: float, cy: float) -> bool:
        b = district_label_box(cx, cy, text)
        return b[1] >= 0 and not any(_overlaps(b, o) for o in obstacles)

    spots = []
    for o in obstacles:
        spots += [(x, o[3] + _LABEL_UP + _LABEL_GAP), (x, o[1] - _LABEL_DOWN - _LABEL_GAP),
                  (inside(o[0] - _LABEL_GAP - half), y), (inside(o[2] + _LABEL_GAP + half), y)]
    spots = [s for s in spots if clear(*s)]
    if spots:
        return min(spots, key=lambda s: ((s[0] - x) ** 2 + (s[1] - y) ** 2, s[1], s[0]))
    while True:
        b = district_label_box(x, y, text)
        hit = [o for o in obstacles if _overlaps(b, o)]
        if not hit:
            return x, y
        y = max(o[3] for o in hit) + _LABEL_UP + _LABEL_GAP


def _district_leader(box, loops) -> Optional[Tuple[float, float, float, float]]:
    """A leader line (x1, y1, x2, y2, pixels) from a District label set off its region
    (step 309, S-309-Req-1) to the region ``loops``: from the region's point nearest the
    label's box centre to the box's point nearest that, so the label reads as the region's.
    None when the box already meets the region there."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    best = None
    for loop in loops:
        for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1]):
            dx, dy = x2 - x1, y2 - y1
            t = min(1.0, max(0.0, ((cx - x1) * dx + (cy - y1) * dy) / max(dx * dx + dy * dy, 1e-12)))
            qx, qy = x1 + t * dx, y1 + t * dy
            d = (qx - cx) ** 2 + (qy - cy) ** 2
            if best is None or d < best[0]:
                best = (d, qx, qy)
    if best is None:
        return None
    _d, qx, qy = best
    ex, ey = min(max(qx, box[0]), box[2]), min(max(qy, box[1]), box[3])
    if (ex - qx) ** 2 + (ey - qy) ** 2 < 4.0:
        return None
    return ex, ey, qx, qy


def _region_path(region, px, py) -> str:
    return " ".join("M " + " L ".join(f"{px(x):.1f} {py(y):.1f}" for x, y in loop) + " Z"
                    for loop in region.loops)


def district_pieces(spec: ZoneSpec) -> dict:
    """What each District owns on the map (``mapgeom.DistrictPiece`` by District id): its
    rooms' footprints, the corridors between two of its rooms, along their built routes,
    and its rooms' floor heights (step 78: the upper of two stacked Districts owns the spot)."""
    from .mapgeom import DistrictPiece
    rooms_by_id = {r.id: r for r in spec.rooms}
    pieces = {}
    for d in spec.districts:
        mine = [rooms_by_id[rid] for rid in d.room_ids if rid in rooms_by_id]
        ids = {r.id for r in mine}
        cors = tuple((tuple(corridor_path(c, rooms_by_id, tunnel_for(c, spec))), float(c.width))
                     for c in spec.corridors if c.from_room in ids and c.to_room in ids)
        if mine:
            pieces[d.id] = DistrictPiece(tuple(tuple(_room_loops(r)) for r in mine), cors,
                                         tuple(float(r.floor_z) for r in mine))
    return pieces


def _districts_group(spec: ZoneSpec, px, py, labelled: bool = False, w: float = 0.0,
                     avoid: Optional[Tuple[float, float, float, float]] = None,
                     others: Sequence[Tuple[float, float, float, float]] = (),
                     h: float = float("inf"),
                     yielding: Sequence[Tuple[float, float, float, float]] = ()) -> str:
    """One region per District (``mapgeom.district_regions``: its rooms and its own
    corridors, grown a little, with the other Districts' rooms cut out, so it never covers
    them), a light fill per District id (districts spec Req 6.2). Only drawn for a zone of two
    or more Districts. ``labelled`` (the layered map) also names each District ("District 2 —
    tomb") over its region's top edge, kept clear of the legend's box ``avoid`` and of the
    labels placed before it, in a map ``w`` wide (``_place_label``). ``others`` (step 152): the
    boxes of the map's other labels, which the District labels keep off too, each moving
    inside its own region where it fits, on a map ``h`` tall. ``yielding`` (step 309): the
    boxes of lesser labels a crowded District label may take the spot of (``_place_label``)."""
    from .mapgeom import district_regions
    regions = district_regions(district_pieces(spec))
    parts = ['<g id="districts">']
    labels: List[str] = []
    taken: List[Tuple[float, float, float, float]] = []     # the labels placed so far
    for d in spec.districts:
        region = regions.get(d.id)
        if region is None:
            continue
        colour = _district_fill(d.id)
        name = _esc(district_label(d.id, d.purpose))
        parts.append(f'<path class="district" data-district="{d.id}" d="{_region_path(region, px, py)}" '
                     f'fill="{colour}" fill-opacity="0.12" fill-rule="evenodd" stroke="{colour}" '
                     f'stroke-opacity="0.6" stroke-width="1.5" stroke-dasharray="8 4" '
                     f'stroke-linejoin="round"><title>{name}</title></path>')
        if labelled:
            text = district_label(d.id, d.purpose)
            lx = px(region.top[0])
            ly = max(12.0, py(region.top[1]) - 6)
            bottom = max(py(y) for loop in region.loops for _x, y in loop)
            loops = [[(px(x), py(y)) for x, y in loop] for loop in region.loops]
            lx, ly, (size, nlines) = _place_label(lx, ly, text, bottom, w, avoid, taken, others, loops, h, yielding)
            lx, ly = round(lx, 1), round(ly, 1)
            box = district_label_box(lx, ly, text, size, nlines)
            taken.append(box)
            leader = None if _on_region(lx, ly, text, loops, size, nlines) else _district_leader(box, loops)
            if leader is not None:
                # Step 309: a label still off its region points to it.
                labels.append(f'<line class="district-leader" data-district="{d.id}" x1="{leader[0]:.1f}" '
                              f'y1="{leader[1]:.1f}" x2="{leader[2]:.1f}" y2="{leader[3]:.1f}" stroke="{colour}" '
                              f'stroke-opacity="0.8" stroke-width="1.2"/>')
            rows = district_label_lines(text, nlines)
            dy = f' dy="{_LINE_LEAD * size:.2f}"'
            body = name if len(rows) == 1 else "".join(
                f'<tspan x="{lx:.1f}"{dy if i else ""}>{_esc(row)}</tspan>' for i, row in enumerate(rows))
            labels.append(f'<text class="district-label" data-district="{d.id}" x="{lx:.1f}" y="{ly:.1f}" '
                          f'fill="{colour}" font-size="{size:g}" font-weight="bold" font-family="sans-serif" '
                          f'text-anchor="middle" stroke="#0f0f16" stroke-width="3" paint-order="stroke" '
                          f'aria-label="{name}">{body}</text>')
    parts += labels
    parts.append("</g>")
    return "".join(parts)


def frame_attrs(a: float, b: float, s: float) -> str:
    """The map's world-to-pixel frame as attributes on the root ``<svg>``: world (x, y)
    is drawn at ``u = a + s·x``, ``v = b − s·y``. Nothing drawn reads them; the page
    places Sockets by them (`web/src/sockets.ts`)."""
    return f' data-frame-a="{float(a)!r}" data-frame-b="{float(b)!r}" data-frame-s="{float(s)!r}"'


# Map layers (district races task 18): what the viewer's map dialog shows and hides. Each is
# one ``<g class="map-layer" data-layer=KEY>`` on the traced map (an outline given); the walls,
# corridors and room fills are the base, always drawn. (key, checkbox label, on by default).
MAP_LAYERS: Tuple[Tuple[str, str, bool], ...] = (
    ("districts", "Districts", True),
    ("races", "Races", True),
    ("links", "Links and drops", True),
    ("hidden", "Hidden walls", True),
    ("stairs", "Stairs", True),
    ("mixed", "Mixed rooms", False),
    ("gates", "Gates and pacing", False),
    ("types", "Room types", False),
    ("ids", "Room IDs", True),
    ("props", "Props and features", False),
    ("sites", "Sites", True),
    ("entrance", "Way in", True),
)
# The EQ export view: what the in-client ``maps/*.txt`` carries, drawn from the same
# ``eqmap.build_map_file`` the pipeline writes, hidden until the dialog's preset shows it alone.
EQ_LAYER = ("eq", "EQ export view")
# The note a layered map without walls carries (``render_map_svg``'s ``outline_missing``).
OUTLINE_MISSING = "Outline missing: the walls could not be traced"
_EQ_PAPER = "#e8e1cc"

# A race's colour on the Races layer (its rooms' rings and tags, its corridors' lines).
_RACE_COLOUR = {
    "default": "#cfd8dc", "giant": "#7986cb", "goblin": "#d4e157", "kobold": "#ff8a65",
    "froglok": "#4db6ac", "lizardman": "#81c784", "gnoll": "#bcaaa4", "sarnak": "#ba68c8",
    "troll": "#66bb6a", "ogre": "#e57373", "dragon": "#ef5350",
}
_MIXED_STROKE = "#f06292"
_LINK_STROKE = {"threshold": _THRESHOLD_STROKE, "breach": "#4dd0e1", "return": "#81c784"}


def race_colour(race: str) -> str:
    return _RACE_COLOUR.get((race or "default").lower(), "#e0e0e0")


def link_kinds(spec: ZoneSpec) -> dict:
    """Each corridor joining two Districts: corridor id -> its kinds, drawn in order:
    ``("threshold",)``, ``("breach",)``, ``("return",)``, or ``("threshold", "return")`` for
    a Threshold that is also a return (step 120). A return is the corridor the layout
    recorded as a drop's flush way back (``CorridorSpec.drop_return``, set by
    ``layout._add_return`` and ``layout._mark_returns``), never inferred."""
    rooms = {r.id: r for r in spec.rooms}
    out = {}
    for c in spec.corridors:
        a, b = rooms.get(c.from_room), rooms.get(c.to_room)
        if a is None or b is None or a.district == b.district:
            continue
        first = ("threshold" if c.threshold else "return" if c.drop_return else "breach",)
        out[c.id] = first + (("return",) if c.threshold and c.drop_return else ())
    return out


def mixed_rooms(spec: ZoneSpec) -> dict:
    """Host rooms an intruder's breaches enter (district races Req 9): room id -> the
    intruder's race, the lower intruder id's for a room two intruders breach (as
    ``builder._spill_hosts`` gives the decor its spill). Empty for a zone without intrusion."""
    from .semantics import room_race
    from .transitions import breach_hosts
    rooms = {r.id: r for r in spec.rooms}
    cors = {c.id: c for c in spec.corridors}
    best = {}
    for cid, host in breach_hosts(spec, rooms).items():
        c = cors[cid]
        them = rooms[c.to_room if c.from_room == host else c.from_room]
        if host not in best or them.district < best[host][0]:
            best[host] = (them.district, room_race(spec, them) or "default")
    return {rid: race for rid, (_d, race) in best.items()}


def _room_ring(r, px, py, scale, attrs: str) -> List[str]:
    """``r``'s footprint again, unfilled, with ``attrs`` (a Races or Mixed rooms mark)."""
    if r.outline is not None:
        return ['<polygon points="'
                + " ".join(f"{px(r.outline.verts[i][0]):.1f},{py(r.outline.verts[i][1]):.1f}" for i in loop)
                + f'" fill="none" {attrs}/>' for loop in r.outline.wall_loops()]
    rw, rh = r.width * scale, r.depth * scale
    return [f'<rect x="{px(r.center_x) - rw / 2:.1f}" y="{py(r.center_y) - rh / 2:.1f}" '
            f'width="{rw:.1f}" height="{rh:.1f}" rx="4" fill="none" {attrs}/>']


# A room's labels on the layered map (step 155, S-155-Req-1). Each is (layer, font size,
# attributes, its text at each tier); a tier's text None drops it. Tier 0 is every
# label in full; tier 1 shortens the minor tags (a room type to its last word, a mixed tag
# to "+race"); tier 2 drops them; tier 3 also drops the role; tier 4 also the race tag (its
# room's ring still shows the race). The room id always stays.
_TIERS = 5
_LINE_GAP = 1.0           # pixels between two stacked labels' boxes
_BLOCK_GAP = 2.0          # pixels between a room's edge and a block set beside it


def _short_type(sem: str) -> str:
    return sem.rsplit("_", 1)[-1]


def _label_spot_boxes(lines, x: float, top: float):
    """``lines`` ((font size, attrs, text), top to bottom) stacked centred on ``x`` from
    ``top`` down: each line's x, baseline and box (``text_box``, as the drawn label's)."""
    out = []
    y, x = top, round(x, 1)
    for fs, attrs, text in lines:
        base = round(y + 0.8 * fs, 1)
        box = text_box({**attrs, "x": f"{x:.1f}", "y": f"{base:.1f}", "text-anchor": "middle"}, text)
        out.append((x, base, box))
        y = box[3] + _LINE_GAP
    return out


def _block_height(lines) -> float:
    return sum(1.05 * fs for fs, _a, _t in lines) + _LINE_GAP * max(0, len(lines) - 1)


def _block_width(lines) -> float:
    return max((text_box({**a, "x": "0", "y": "0", "text-anchor": "middle"}, t)[2] * 2
                for _fs, a, t in lines), default=0.0)


def _area(a, b) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


# How far (pixels) from its room a block of labels may go: first near, then far.
_NEAR, _FAR = 10.0, 70.0
# The passes (reach, first tier, last tier + 1): every tier but the last near; then far, its
# minor tags dropped (a block that far is drawn with a leader line to its room); only then
# does a race tag drop (its room's ring still shows the race), near, then far, then anywhere
# on the map (a room id goes a long way off, with its leader, rather than on another label).
_PASSES = ((_NEAR, 0, _TIERS - 1), (_FAR, 2, _TIERS - 1), (_NEAR, _TIERS - 1, _TIERS), (_FAR, _TIERS - 1, _TIERS),
           (math.inf, _TIERS - 1, _TIERS))
_LEADER = "#9fb2bd"
_GRID = 3.0


def _cover(spot, taken, w: float, h: float) -> float:
    """How much of ``spot``'s boxes covers ``taken`` (square pixels; off the map counts 1e6)."""
    cover = 0.0
    for _x, _base, b in spot:
        if b[0] < 0 or b[1] < 0 or b[2] > w or b[3] > h:
            cover += 1e6
        cover += sum(_area(b, o) for o in taken if _overlaps(b, o))
    return cover


def _grid_spot(seq, box, taken, reach: float, w: float, h: float):
    """The clear spot for the block ``seq`` (stacked, ``_label_spot_boxes``) nearest the room
    ``box``: of the spots ``_GRID`` apart whose block lies on the map, at most ``reach`` from
    the room and covering none of ``taken``, the one nearest the room, then nearest its
    centre. None when none is clear."""
    x0, y0, x1, y1 = box
    reach = min(reach, w + h)                   # anywhere on the map, at most
    rel = np.asarray([b for _x, _b, b in _label_spot_boxes(seq, 0.0, 0.0)], dtype=float)
    bx0, by0, bx1, by1 = rel[:, 0].min(), rel[:, 1].min(), rel[:, 2].max(), rel[:, 3].max()
    gx = np.arange(x0 - reach - bx1, x1 + reach - bx0 + 1e-9, _GRID)
    gy = np.arange(y0 - reach - by1, y1 + reach - by0 + 1e-9, _GRID)
    X, Y = np.meshgrid(np.round(gx, 1), np.round(gy, 1))
    X, Y = X.ravel(), Y.ravel()
    # On the map, and within reach of the room (the block's box to the room's box).
    dx = np.maximum(0.0, np.maximum(x0 - (X + bx1), (X + bx0) - x1))
    dy = np.maximum(0.0, np.maximum(y0 - (Y + by1), (Y + by0) - y1))
    ok = ((X + bx0 >= 0) & (Y + by0 >= 0) & (X + bx1 <= w) & (Y + by1 <= h)
          & (np.hypot(dx, dy) <= reach))
    window = (x0 - reach - (bx1 - bx0), y0 - reach - (by1 - by0), x1 + reach + (bx1 - bx0),
              y1 + reach + (by1 - by0))
    near = np.asarray([o for o in taken if _overlaps(o, window)], dtype=float).reshape(-1, 4)
    idx = np.flatnonzero(ok)
    if not len(idx):
        return None
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ccx, ccy = X[idx] + (bx0 + bx1) / 2, Y[idx] + (by0 + by1) / 2
    ranked = idx[np.lexsort((X[idx], Y[idx], (ccx - cx) ** 2 + (ccy - cy) ** 2, np.hypot(dx, dy)[idx]))]
    # Nearest first, a chunk at a time (step 353): the first clear spot ends the search, so a
    # block with room near its room never tests the whole map's spots against every box.
    for k in range(0, len(ranked), 1024):
        chunk = ranked[k:k + 1024]
        clear = np.ones(len(chunk), dtype=bool)
        cX, cY = X[chunk], Y[chunk]
        for r in rel:
            if not len(near):
                break
            clear &= ~(((cX + r[0])[:, None] < near[None, :, 2]) & (near[None, :, 0] < (cX + r[2])[:, None])
                       & ((cY + r[1])[:, None] < near[None, :, 3]) & (near[None, :, 1] < (cY + r[3])[:, None])
                       ).any(axis=1)
        for i in chunk[clear]:
            spot = _label_spot_boxes(seq, float(X[i]), float(Y[i]))  # as drawn, checked again
            if _cover(spot, taken, w, h) == 0.0:
                return spot
    return None


def _place_room_labels(rooms, obstacles, w: float, h: float):
    """Where each room's labels go on the layered map (step 155, S-155-Req-1). ``rooms``:
    (room box (x0, y0, x1, y1, pixels), its depth label's box, its labels (``_TIERS`` texts
    each, see above) over and under the depth label), the smallest room first (it has the
    fewest spots; a big room holds its own labels). A room's
    labels stack as one block, one line each, so none covers another. A spot is clear when
    its boxes stay on the map and cover no box already placed (``obstacles``: every depth
    label, the map's other labels, the legend; then each room's placed labels). The first
    clear of: around its depth label (at the room's centre, or moved inside the room: step 160), else the block's
    clear spot within ``_NEAR`` of the room nearest it (``_grid_spot``), tier by tier (so a
    tiny room's minor tags shorten, then drop, before its labels go far), as ``_PASSES``
    orders the reaches and tiers; else, of the spots around the depth label and just over, under, right and left
    of the room at every tier, the one covering least. Returns, per room, [(its label, x,
    baseline, box)]."""
    taken = list(obstacles)
    placed = []
    for box, depth_box, above, below in rooms:
        x0, y0, x1, y1 = box
        cx = (depth_box[0] + depth_box[2]) / 2
        tiers = []
        for tier in range(_TIERS):
            up = [(ln, ln[3][tier]) for ln in above if ln[3][tier] is not None]
            down = [(ln, ln[3][tier]) for ln in below if ln[3][tier] is not None]
            ups = [(ln[1], ln[2], t) for ln, t in up]
            downs = [(ln[1], ln[2], t) for ln, t in down]
            # Around the depth label: the upper ones over it, the lower under it.
            stack = (_label_spot_boxes(ups, cx, depth_box[1] - _LINE_GAP - _block_height(ups))
                     + _label_spot_boxes(downs, cx, depth_box[3] + _LINE_GAP))
            tiers.append((up + down, ups + downs, stack))
        found = None
        for reach, first, last in _PASSES:
            for lines, seq, stack in tiers[first:last]:
                if not lines or (reach == _NEAR and _cover(stack, taken, w, h) == 0.0):
                    found = (lines, stack)
                    break
                spot = _grid_spot(seq, box, taken, reach, w, h)
                if spot is not None:
                    found = (lines, spot)
                    break
            if found:
                break
        if found is None:
            best = None
            for lines, seq, stack in tiers:
                bh, bw = _block_height(seq), _block_width(seq)
                mid = (y0 + y1) / 2 - bh / 2
                for spot in (stack,
                             _label_spot_boxes(seq, (x0 + x1) / 2, y0 - _BLOCK_GAP - bh),     # over
                             _label_spot_boxes(seq, (x0 + x1) / 2, y1 + _BLOCK_GAP),          # under
                             _label_spot_boxes(seq, x1 + _BLOCK_GAP + bw / 2, mid),           # right
                             _label_spot_boxes(seq, x0 - _BLOCK_GAP - bw / 2, mid)):          # left
                    cover = _cover(spot, taken, w, h)
                    if best is None or cover < best[0]:
                        best = (cover, (lines, spot))
            found = best[1]
        lines, spot = found
        out = []
        for (ln, t), (x, base, b) in zip(lines, spot):
            taken.append(b)
            out.append((ln, t, x, base, b))
        placed.append(out)
    return placed


# How far apart (pixels) the spots a depth number tries inside its room are (step 160).
_DEPTH_STEP = 1.0


def _place_depth_numbers(order, room_labels: dict, obstacles, w: float, h: float) -> None:
    """Move each room's depth number (and a boss's star with it) where its centre is taken
    (step 160, S-160-Req-1). Smallest room first (it has the fewest spots), each takes, of
    the spots ``_DEPTH_STEP`` apart whose point (``x``, baseline less 4, where the number's
    middle is) lies inside its own room (its walls' loops, else its box), the one nearest its
    room's centre whose boxes stay on the map and cover none of ``obstacles`` (the map's other
    labels, the legend) or of the depth numbers placed before it. Where none is clear (a tiny
    room among others), it joins its room's label block instead (``joined``), which
    ``_place_room_labels`` sets clear of every label. ``room_labels`` (``_room_label_lines``)
    is updated in place."""
    taken = list(obstacles)
    for rid in order:
        lab = room_labels[rid]
        fixed = lab["fixed"]
        x0, y0, x1, y1 = lab["box"]
        ax, ay = fixed[0][3], fixed[0][4] - 4.0          # the number's middle, at the centre
        boxes = [f[-1] for f in fixed]
        if not any(_overlaps(b, o) for b in boxes for o in taken) and \
                all(b[0] >= 0 and b[1] >= 0 and b[2] <= w and b[3] <= h for b in boxes):
            taken += boxes
            continue
        # Candidate middles inside the room, kept 0.1 px in so the written (rounded) one is too.
        gx = np.arange(np.ceil((x0 + 0.1) / _DEPTH_STEP), np.floor((x1 - 0.1) / _DEPTH_STEP) + 1) * _DEPTH_STEP
        gy = np.arange(np.ceil((y0 + 0.1) / _DEPTH_STEP), np.floor((y1 - 0.1) / _DEPTH_STEP) + 1) * _DEPTH_STEP
        X, Y = np.meshgrid(np.round(gx, 1), np.round(gy, 1))
        X, Y = np.append(X.ravel(), ax), np.append(Y.ravel(), ay)
        if lab.get("loops"):
            inside = _region_distance(X, Y, lab["loops"]) == 0.0
            inside[-1] = True                             # its centre stays a choice
            X, Y = X[inside], Y[inside]
        rel = np.asarray([(b[0] - ax, b[1] - ay, b[2] - ax, b[3] - ay) for b in boxes], dtype=float)
        window = (x0 + rel[:, 0].min(), y0 + rel[:, 1].min(), x1 + rel[:, 2].max(), y1 + rel[:, 3].max())
        near = np.asarray([o for o in taken if _overlaps(o, window)], dtype=float).reshape(-1, 4)
        ranked = np.lexsort((X, Y, (X - ax) ** 2 + (Y - ay) ** 2))
        moved = None
        for k in range(0, len(ranked), 2048):          # nearest first, in chunks to bound the memory
            idx = ranked[k:k + 2048]
            ok = np.ones(len(idx), dtype=bool)
            for r in rel:
                bx0, by0, bx1, by1 = X[idx] + r[0], Y[idx] + r[1], X[idx] + r[2], Y[idx] + r[3]
                ok &= (bx0 >= 0) & (by0 >= 0) & (bx1 <= w) & (by1 <= h)
                if len(near):
                    ok &= ~((bx0[:, None] < near[None, :, 2]) & (near[None, :, 0] < bx1[:, None])
                            & (by0[:, None] < near[None, :, 3]) & (near[None, :, 1] < by1[:, None])).any(axis=1)
            for i in idx[ok]:
                dx, dy = round(float(X[i]) - ax, 1), round(float(Y[i]) - ay, 1)
                spot = []
                for layer, attrs, text, fx, fy, anchor, _b in fixed:
                    nx, ny = round(fx + dx, 1), round(fy + dy, 1)
                    nb = text_box({**attrs, "x": f"{nx:.1f}", "y": f"{ny:.1f}", "text-anchor": anchor}, text)
                    spot.append((layer, attrs, text, nx, ny, anchor, nb))
                if not any(_overlaps(m[-1], o) for m in spot for o in near) and                         all(b[0] >= 0 and b[1] >= 0 and b[2] <= w and b[3] <= h for *_m, b in spot):
                    moved = spot      # as drawn, checked again
                    break
            if moved is not None:
                break
        if moved is None:
            # A room too small to hold it clear: it joins its room's label block (between the
            # labels over it and those under it, as it reads at the room's centre), which
            # ``_place_room_labels`` sets clear, with a leader line when far.
            lab["joined"] = True
            continue
        lab["fixed"] = moved
        lab["depth"] = moved[0][-1]
        taken += [m[-1] for m in moved]


def _room_label_lines(r, cx: float, cy: float, box, stroke: str, role: bool) -> dict:
    """A room's labels on the layered map (step 155): its depth number at its centre (and a
    boss's star just right of it; step 160 moves both inside the room where the centre is
    taken, ``_place_depth_numbers``), the role and room id to stack over it, the room type
    under it (the race and mixed tags join it, ``render_map_svg``)."""
    depth = {"data-room": r.id, "fill": "#e8eef2", "font-size": "12", "font-family": "monospace"}
    x, y = round(cx, 1), round(cy + 4, 1)
    text = str(r.graph_depth)
    dbox = text_box({**depth, "x": f"{x:.1f}", "y": f"{y:.1f}", "text-anchor": "middle"}, text)
    fixed = [("gates", depth, text, x, y, "middle", dbox)]
    if getattr(r, "boss", False):
        star = {"data-room": r.id, "fill": "#ffd24a", "font-size": "13", "font-family": "sans-serif"}
        sx = round(dbox[2] + 1, 1)
        fixed.append(("gates", star, "\u2605", sx, y, "start",
                      text_box({**star, "x": f"{sx:.1f}", "y": f"{y:.1f}"}, "\u2605")))
    above = []
    if role:
        above.append(("gates", 11.0, {"data-room": r.id, "fill": stroke, "font-size": "11",
                                      "font-family": "sans-serif"}, (r.role,) * 3 + (None, None)))
    above.append(("ids", 9.0, {"data-room": r.id, "fill": "#9fb2bd", "font-size": "9",
                               "font-family": "monospace"}, (r.id,) * _TIERS))
    below = []
    sem = getattr(r, "semantic_type", "")
    if sem:
        below.append(("types", 9.0, {"data-room": r.id, "fill": "#b0bec5", "font-size": "9",
                                     "font-family": "sans-serif"}, (sem, _short_type(sem), None, None, None)))
    return {"box": box, "depth": dbox, "fixed": fixed, "above": above, "below": below}


def _text_el(attrs: dict, text: str, x: float, y: float, anchor: str) -> str:
    head = [k for k in ("class", "data-room") if k in attrs]
    rest = " ".join(f'{k}="{_esc(v)}"' for k, v in attrs.items() if k not in head)
    pre = "".join(f' {k}="{_esc(attrs[k])}"' for k in head)
    body = _esc(text).encode("ascii", "xmlcharrefreplace").decode("ascii")   # the star as &#9733;
    return f'<text{pre} x="{x:.1f}" y="{y:.1f}" {rest} text-anchor="{anchor}">{body}</text>'


def _label_block(lab: dict):
    """A room's labels as ``_place_room_labels`` takes them: (room box, its depth label's box,
    the labels over it, those under it). A depth number that joined its block (step 160,
    ``_place_depth_numbers``) is one of its lines, between those over and under it (a boss's
    star the line under it), never dropped; the block's spots round it then centre on the
    room's centre."""
    if not lab.get("joined"):
        return lab["box"], lab["depth"], lab["above"], lab["below"]
    x0, y0, x1, y1 = lab["box"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    mid = [(layer, float(attrs["font-size"]), attrs, (text,) * _TIERS)
           for layer, attrs, text, _x, _y, _anchor, _b in lab["fixed"]]
    return lab["box"], (cx, cy, cx, cy), lab["above"] + mid, lab["below"]


def _emit_room_labels(spec: ZoneSpec, room_labels: dict, lay: dict, legend_box, extra: Sequence[str],
                      w: float, h: float) -> None:
    """Place every room's labels (``_place_room_labels``, the smallest room first, kept off
    the map's other labels, the District labels, the legend and every depth label) and add
    them to their layers, in the rooms' order, with a leader line to a block set far off. A
    depth number that joined its block (step 160) is placed with it (``_label_block``)."""
    order = sorted((r for r in spec.rooms if r.id in room_labels),
                   key=lambda r: (r.width * r.depth))
    obstacles = label_boxes([m for key in lay if key != "districts" for m in lay[key]] + list(extra))
    for m in _TEXT_RE.finditer("".join(lay["districts"])):      # a District label: its own box
        a = dict(_ATTR_RE.findall(m.group(1)))
        if a.get("class") == "district-label":
            obstacles.append(district_label_box_of(a, m.group(2)))
    if legend_box is not None:
        obstacles.append(legend_box)
    for r in spec.rooms:
        if r.id in room_labels and not room_labels[r.id].get("joined"):
            obstacles += [f[-1] for f in room_labels[r.id]["fixed"]]
    rooms = [_label_block(room_labels[r.id]) for r in order]
    spots = dict(zip((r.id for r in order), _place_room_labels(rooms, obstacles, w, h)))
    for r in spec.rooms:
        if r.id not in room_labels:
            continue
        for layer, attrs, text, x, y, anchor, _b in ([] if room_labels[r.id].get("joined")
                                                     else room_labels[r.id]["fixed"]):
            lay[layer].append(_text_el(attrs, text, x, y, anchor))
        for (layer, _fs, attrs, _texts), text, x, y, _b in spots[r.id]:
            lay[layer].append(_text_el(attrs, text, x, y, "middle"))
        boxes = [b for *_rest, b in spots[r.id]]
        if not boxes:
            continue
        # A block set far from its room: a thin leader line from the room to it.
        x0, y0, x1, y1 = room_labels[r.id]["box"]
        bx0, by0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        bx1, by1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        ax, ay = min(max((bx0 + bx1) / 2, x0), x1), min(max((by0 + by1) / 2, y0), y1)
        ex, ey = min(max(ax, bx0), bx1), min(max(ay, by0), by1)
        if ((ex - ax) ** 2 + (ey - ay) ** 2) ** 0.5 > _NEAR:
            lay["ids"].append(f'<line class="label-leader" data-room="{_esc(r.id)}" x1="{ax:.1f}" y1="{ay:.1f}" '
                              f'x2="{ex:.1f}" y2="{ey:.1f}" stroke="{_LEADER}" stroke-opacity="0.6" '
                              f'stroke-width="0.8"/>')


def _layer_group(key: str, label: str, on: bool, body: str, hidden: bool = False) -> str:
    return (f'<g id="layer-{key}" class="map-layer" data-layer="{key}" data-label="{_esc(label)}" '
            f'data-default="{int(on)}"' + (' display="none"' if hidden else "") + f'>{body}</g>')


def _eq_group(outline: "OutlineSet", spec: ZoneSpec, sites, props, px, py, w: float, h: float) -> str:
    """The EQ export view: every ``L`` line and ``P`` label ``eqmap.build_map_file`` writes for
    this outline, taken back to world (``map_to_world``) and drawn in its own colour on a light
    sheet (the Main_Band's lines are black), one ``<path>`` per file layer and colour. Hidden
    (``display="none"``) until the dialog shows it. Empty when the map file can't be built."""
    from .eqmap import build_map_file, map_to_world
    try:
        mf = build_map_file(outline, spec, "map", sites=sites, props=props)
    except Exception:
        return ""
    parts = [f'<rect class="eq-paper" x="0" y="0" width="{w:.0f}" height="{h:.0f}" fill="{_EQ_PAPER}"/>']
    for layer in mf.layers:
        by_colour: dict = {}
        for ln in layer.lines:
            x1, y1, _ = map_to_world(ln.x1, ln.y1, ln.z1)
            x2, y2, _ = map_to_world(ln.x2, ln.y2, ln.z2)
            by_colour.setdefault((ln.r, ln.g, ln.b), []).append(
                f"M {px(x1):.1f} {py(y1):.1f} L {px(x2):.1f} {py(y2):.1f}")
        for (r, g, b), segs in by_colour.items():
            parts.append(f'<path class="eq-line" data-eq-layer="{layer.index}" d="{" ".join(segs)}" '
                         f'fill="none" stroke="rgb({r},{g},{b})" stroke-width="1.5" stroke-linecap="round"/>')
        for lab in layer.labels:
            x, y, _ = map_to_world(lab.x, lab.y, lab.z)
            rgb = f"rgb({lab.r},{lab.g},{lab.b})"
            parts.append(f'<circle class="eq-mark" cx="{px(x):.1f}" cy="{py(y):.1f}" r="2" fill="{rgb}"/>')
            parts.append(f'<text class="eq-label" data-eq-layer="{layer.index}" x="{px(x) + 4:.1f}" '
                         f'y="{py(y) + 4:.1f}" fill="{rgb}" font-size="11" '
                         f'font-family="sans-serif" font-weight="bold">{_esc(lab.text)}</text>')
    key, label = EQ_LAYER
    return _layer_group(key, label, False, "".join(parts), hidden=True)


def render_map_svg(spec: ZoneSpec, size: int = 720, padding: int = 40,
                   outline: Optional["OutlineSet"] = None,
                   sites: Optional["SiteMarks"] = None,
                   props: Optional["PropMarks"] = None, outline_missing: bool = False) -> str:
    """
    Build an SVG top-down map of the zone. `size` is the max pixel dimension;
    the map preserves the zone's aspect ratio and is centred in a square-ish
    canvas. Returns the SVG document as a string.

    `outline` (optional) is the traced wall/ledge outline of the built mesh.
    When given, it is drawn directly over the background, corridors follow
    their `corridor_route` waypoints, room fills are lightened, the legend
    gains `wall`/`ledge`, and the frame also covers `outline.bounds`.

    With an outline the map is also LAYERED (district races task 18): the
    walls, corridors and room fills are drawn at the top level, every other
    mark in one ``<g class="map-layer" data-layer=KEY data-label=...
    data-default=0|1>`` per ``MAP_LAYERS`` entry that has anything to draw,
    then the EQ export view (``EQ_LAYER``, hidden). The viewer's map dialog
    shows and hides them; each legend row is a ``<g class="legend-row"
    data-layer=KEY>`` it restacks. Without an outline the map is the plain
    schematic it always was (frozen in `tests/reference_mapview.py`).

    `sites` (optional, `generators.eqmap.SiteMarks`) draws each Structure's
    Footprint and a marker and label at each Site, over the outline; the
    legend gains `site`. Without it the output is unchanged.

    `outline_missing` (step 45, P-4-3): the build's outline trace failed. With
    no outline the map is then still LAYERED, over the plain schematic's
    corridors and rooms (no walls, no EQ export view), and says so in a note
    (``<text class="outline-missing">``). Off, a map without an outline is the
    plain schematic.

    `props` (optional, `generators.eqmap.PropMarks`, room-decor Req 10.4)
    draws each floor Prop's Footprint and a dot at every other Prop, over the
    rooms; the legend gains `prop`. Without it the output is unchanged.
    """
    # ---- Gather world-space extents from rooms + corridors ----
    xs: List[float] = []
    ys: List[float] = []
    for r in spec.rooms:
        xs += [r.center_x - r.width / 2, r.center_x + r.width / 2]
        ys += [r.center_y - r.depth / 2, r.center_y + r.depth / 2]
    for c in spec.corridors:
        xs += [c.from_x, c.to_x]
        ys += [c.from_y, c.to_y]
    ways_in = _ways_in(spec)
    for way in ways_in:
        xs += [way["apron_centre"][0], way["mouth"]["centre"][0]]
        ys += [way["apron_centre"][1], way["mouth"]["centre"][1]]
    if outline is not None:
        bx0, by0, _, bx1, by1, _ = outline.bounds
        xs += [bx0, bx1]
        ys += [by0, by1]
    if sites:
        for fp in sites.footprints:
            xs += [p[0] for p in fp.points]
            ys += [p[1] for p in fp.points]
        xs += [lab.x for lab in sites.labels]
        ys += [lab.y for lab in sites.labels]

    if not xs or not ys:
        return _empty_svg(size)

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(max_x - min_x, 1.0)
    span_y = max(max_y - min_y, 1.0)

    inner = size - 2 * padding
    scale = inner / max(span_x, span_y)
    w = span_x * scale + 2 * padding
    h = span_y * scale + 2 * padding

    def px(x: float) -> float:
        return padding + (x - min_x) * scale

    def py(y: float) -> float:
        # Flip Y so north (+Y) is up in the image.
        return padding + (max_y - y) * scale

    # Layered (an outline given): each mark goes to its layer's list, drawn after the base.
    # Plain: straight into ``parts``, in the order the frozen schematic draws it.
    layered = outline is not None or outline_missing
    lay = {key: [] for key, _label, _on in MAP_LAYERS}
    parts: List[str] = []

    def put(layer: str, s: str) -> None:
        (lay[layer] if layered else parts).append(s)

    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
        f'viewBox="0 0 {w:.0f} {h:.0f}"{frame_attrs(padding - min_x * scale, padding + max_y * scale, scale)}>'
    )
    parts.append(f'<rect x="0" y="0" width="{w:.0f}" height="{h:.0f}" fill="#0f0f16"/>')

    # ---- True outline (under every schematic annotation) ----
    if outline is not None:
        parts.append(_outline_group(outline, px, py))

    # ---- District hulls (after the outline, under the corridors and rooms) ----
    has_districts = len(spec.districts) >= 2
    # (The layered map's are drawn with the legend, which their labels keep clear of.)
    if has_districts and not layered:
        parts.append(_districts_group(spec, px, py))

    rooms_by_id = {r.id: r for r in spec.rooms}
    # ---- Corridors (drawn first, under the rooms) ----
    if outline is None:
        for c in spec.corridors:
            x1, y1 = px(c.from_x), py(c.from_y)
            x2, y2 = px(c.to_x), py(c.to_y)
            cw = max(2.0, c.width * scale)
            if c.threshold:
                # A Threshold (the one corridor joining two Districts): heavier.
                parts.append(
                    f'<line class="threshold" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" '
                    f'y2="{y2:.1f}" stroke="{_THRESHOLD_STROKE}" stroke-width="{cw * 1.5 + 2:.1f}" '
                    f'stroke-linecap="round"/>'
                )
                continue
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#5c6b73" stroke-width="{cw:.1f}" stroke-linecap="round"/>'
            )
    else:
        # Over a real outline, a corridor is a thin centreline along the route
        # the geometry builder actually cut (straight / Z / L / U, each winding
        # leg along its tunnel), not a chord. A Threshold keeps its class but is
        # drawn as any corridor is: the Links layer marks it.
        for c in spec.corridors:
            line = corridor_path(c, rooms_by_id, tunnel_for(c, spec))
            pts = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in line)
            cw = max(1.0, c.width * scale * 0.25)
            cls = 'class="threshold" ' if c.threshold else ""
            parts.append(
                f'<polyline {cls}points="{pts}" fill="none" stroke="#5c6b73" '
                f'stroke-opacity="0.45" stroke-width="{cw:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
    room_opacity = "0.82" if outline is None else "0.3"

    # ---- Rooms ----
    label_rooms = {"entrance", "hub", "climax", "deadend"}
    room_labels: dict = {}
    for r in spec.rooms:
        rw = r.width * scale
        rh = r.depth * scale
        x = px(r.center_x) - rw / 2
        y = py(r.center_y) - rh / 2
        fill = _ROLE_FILL.get(r.role, _ROLE_FILL["standard"])
        stroke = _ROLE_STROKE.get(r.role, _ROLE_STROKE["standard"])
        if r.outline is not None:
            # A shaped room: its real walls, not its Box (step 8).
            for loop in r.outline.wall_loops():
                pts = " ".join(f"{px(r.outline.verts[i][0]):.1f},{py(r.outline.verts[i][1]):.1f}"
                               for i in loop)
                parts.append(
                    f'<polygon points="{pts}" fill="{fill}" fill-opacity="{room_opacity}" '
                    f'stroke="{stroke}" stroke-width="1.5"/>'
                )
        else:
            parts.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{rw:.1f}" height="{rh:.1f}" '
                f'rx="4" fill="{fill}" fill-opacity="{room_opacity}" stroke="{stroke}" '
                f'stroke-width="1.5"/>'
            )
        # What stands in it, and its points of interest (step 9).
        for f in sorted(r.features, key=lambda f: f.kind != "dais"):
            pts = " ".join(f"{px(p[0]):.1f},{py(p[1]):.1f}" for p in f.plan)
            colour = _FEATURE_FILL.get(f.kind, "#6d6d6d")
            put("props", f'<polygon class="feature" points="{pts}" fill="{colour}" fill-opacity="0.9"/>')
        for poi in r.pois:
            put("props", f'<circle class="poi" cx="{px(poi.x):.1f}" cy="{py(poi.y):.1f}" r="4" fill="#4aa3ff" '
                         f'stroke="#0f0f16"><title>{_esc(poi.purpose)}</title></circle>')
        # Depth number in the room centre
        cx, cy = px(r.center_x), py(r.center_y)
        if layered:
            # One block per room, stacked so none covers another (step 155): placed below.
            room_labels[r.id] = _room_label_lines(r, cx, cy, (x, y, x + rw, y + rh), stroke,
                                                  r.role in label_rooms)
            if r.outline is not None:
                room_labels[r.id]["loops"] = [[(px(r.outline.verts[i][0]), py(r.outline.verts[i][1])) for i in loop]
                                              for loop in r.outline.wall_loops()]
            continue
        put("gates",
            f'<text x="{cx:.1f}" y="{cy + 4:.1f}" fill="#e8eef2" font-size="12" '
            f'font-family="monospace" text-anchor="middle">{r.graph_depth}</text>'
        )
        # Room id in the box's top-left corner so the map matches the 3D view —
        # a human can point at a room in either and know exactly which room_N it
        # is. Small monospace, slightly dimmed to sit under the depth number.
        put("ids",
            f'<text x="{x + 3:.1f}" y="{y + 11:.1f}" fill="#9fb2bd" font-size="9" '
            f'font-family="monospace" text-anchor="start">{_esc(r.id)}</text>'
        )
        # Semantic type label below the room (content layer). Falls back to the
        # pacing role label for un-themed zones so existing behaviour is kept.
        sem = getattr(r, "semantic_type", "")
        if sem:
            put("types",
                f'<text x="{cx:.1f}" y="{y + rh + 11:.1f}" fill="#b0bec5" '
                f'font-size="9" font-family="sans-serif" text-anchor="middle">'
                f'{_esc(sem)}</text>'
            )
        if r.role in label_rooms:
            put("gates",
                f'<text x="{cx:.1f}" y="{y - 4:.1f}" fill="{stroke}" font-size="11" '
                f'font-family="sans-serif" text-anchor="middle">{r.role}</text>'
            )
        # Boss marker (content layer): a small star glyph in the top-right.
        if getattr(r, "boss", False):
            put("gates",
                f'<text x="{x + rw - 3:.1f}" y="{y + 11:.1f}" fill="#ffd24a" '
                f'font-size="13" font-family="sans-serif" text-anchor="end">&#9733;</text>'
            )

    # ---- Races, links between Districts, mixed rooms (the layered map only) ----
    races: List[str] = []
    kinds: dict = {}
    mixed: dict = {}
    if layered:
        if any(d.race for d in spec.districts or ()):
            from .semantics import corridor_race, room_race
            for r in spec.rooms:
                race = room_race(spec, r) or "default"
                races.append(race)
                colour = race_colour(race)
                lay["races"] += _room_ring(r, px, py, scale,
                                           f'class="race-ring" data-race="{_esc(race)}" stroke="{colour}" '
                                           f'stroke-width="2.5" stroke-opacity="0.9"')
                room_labels[r.id]["below"].insert(0, (
                    "races", 10.0, {"class": "race-tag", "data-room": r.id, "fill": colour, "font-size": "10",
                                    "font-family": "sans-serif", "font-weight": "bold"}, (race,) * (_TIERS - 1) + (None,)))
            for c in spec.corridors:
                race = corridor_race(spec, c, rooms_by_id) or "default"
                races.append(race)
                pts = " ".join(f"{px(x):.1f},{py(y):.1f}"
                               for x, y in corridor_path(c, rooms_by_id, tunnel_for(c, spec)))
                lay["races"].append(
                    f'<polyline class="race-link" data-race="{_esc(race)}" points="{pts}" fill="none" '
                    f'stroke="{race_colour(race)}" stroke-opacity="0.85" '
                    f'stroke-width="{max(1.5, c.width * scale * 0.25):.1f}" stroke-linecap="round" '
                    f'stroke-linejoin="round"><title>{_esc(c.id)}: {_esc(race)}</title></polyline>')
        if has_districts:
            kinds = link_kinds(spec)
            for c in spec.corridors:
                if c.id not in kinds:
                    continue
                pts = " ".join(f"{px(x):.1f},{py(y):.1f}"
                               for x, y in corridor_path(c, rooms_by_id, tunnel_for(c, spec)))
                cw = max(1.0, c.width * scale * 0.25)
                for n, kind in enumerate(kinds[c.id]):
                    # A Threshold that is also a return (step 120): its dashed return line
                    # rides on the Threshold's, narrower, so both read.
                    width = cw * 2.5 + 1 if n == 0 else cw * 1.2 + 1
                    dash = ' stroke-dasharray="6 4"' if kind == "return" else ""
                    lay["links"].append(
                        f'<polyline class="link link-{kind}" points="{pts}" fill="none" '
                        f'stroke="{_LINK_STROKE[kind]}" stroke-opacity="0.9" stroke-width="{width:.1f}" '
                        f'stroke-linecap="round" stroke-linejoin="round"{dash}>'
                        f'<title>{kind} ({_esc(c.id)})</title></polyline>')
            mixed = mixed_rooms(spec)
            for r in spec.rooms:
                race = mixed.get(r.id)
                if race is None:
                    continue
                lay["mixed"] += _room_ring(r, px, py, scale,
                                           f'class="mixed-ring" stroke="{_MIXED_STROKE}" '
                                           f'stroke-width="2" stroke-dasharray="5 4"')
                below = room_labels[r.id]["below"]
                below.insert(1 if below and below[0][0] == "races" else 0, (
                    "mixed", 9.0, {"class": "mixed-tag", "data-room": r.id, "fill": _MIXED_STROKE,
                                   "font-size": "9", "font-family": "sans-serif"},
                    (f"mixed: {race}", f"+{race}", None, None, None)))

    # ---- Drops (district races step 31): a down-pointing mark at each drop's lower end ----
    drops = [c for c in spec.corridors if getattr(c, "drop", 0)]
    if drops:
        from .geometry import drop_end
        for c in drops:
            end = drop_end(c, rooms_by_id)
            if end is None:
                continue
            dx, dy = (px(c.to_x), py(c.to_y)) if end == "to" else (px(c.from_x), py(c.from_y))
            put("links",
                f'<path class="drop" d="M {dx - 6:.1f} {dy - 5:.1f} L {dx + 6:.1f} {dy - 5:.1f} '
                f'L {dx:.1f} {dy + 6:.1f} Z" fill="{_DROP_FILL}" stroke="#0f0f16" stroke-width="1">'
                f'<title>drop {c.drop:.0f} u ({c.id})</title></path>'
            )
            if layered:
                lay["links"].append(
                    f'<text class="drop-height" x="{dx + 8:.1f}" y="{dy + 4:.1f}" fill="{_DROP_FILL}" '
                    f'font-size="10" font-family="sans-serif" font-weight="bold">{c.drop:.0f} u</text>')

    # ---- Hidden walls (step 329): a dashed line across each doorway, an arrow on a one-way
    # one the way it is walked or found (the layered map only; the in-game map hides them) ----
    if layered:
        lay["hidden"] += _hidden_marks(spec, px, py)

    # ---- Stairs (step 71): each labelled by its shape (the layered map only) ----
    if layered:
        lay["stairs"] += _stair_labels(spec, px, py)

    # ---- An outdoor dungeon's way in (step 35 task 12): an arrow through it, and its kind ----
    for way in ways_in:
        put("entrance", _way_in_mark(way, px, py))

    # ---- Gates (lock + key + connector) ----
    for g in spec.gates:
        lx, ly = px(g.lock_x), py(g.lock_y)
        kx, ky = px(g.key_x), py(g.key_y)
        # Dashed connector from key to lock
        put("gates",
            f'<line x1="{kx:.1f}" y1="{ky:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" '
            f'stroke="#ffd24a" stroke-width="1.2" stroke-dasharray="6 4" '
            f'stroke-opacity="0.7"/>'
        )
        # Lock — red square
        put("gates",
            f'<rect x="{lx - 6:.1f}" y="{ly - 6:.1f}" width="12" height="12" '
            f'rx="2" fill="#e53935" stroke="#ff8a80" stroke-width="1"/>'
        )
        # Key — gold diamond
        put("gates",
            f'<path d="M {kx:.1f} {ky - 7:.1f} L {kx + 7:.1f} {ky:.1f} '
            f'L {kx:.1f} {ky + 7:.1f} L {kx - 7:.1f} {ky:.1f} Z" '
            f'fill="#ffd24a" stroke="#fff3c4" stroke-width="1"/>'
        )

    # ---- Legend ----
    # Where a door could hang: a bar across the corridor at each Frame (step 9).
    for cor in spec.corridors:
        t = cor.transition
        if t is None or t.form != "frame":
            continue
        hw = cor.width / 2
        x0, y0, x1, y1 = (t.x, t.y - hw, t.x, t.y + hw) if t.along_x else (t.x - hw, t.y, t.x + hw, t.y)
        put("gates", f'<line class="door-spot" x1="{px(x0):.1f}" y1="{py(y0):.1f}" x2="{px(x1):.1f}" '
                     f'y2="{py(y1):.1f}" stroke="{_DOOR_SPOT}" stroke-width="3"><title>door spot</title></line>')

    if props:
        put("props", _props_group(props, px, py))
    if sites:
        put("sites", _sites_group(sites, px, py))

    has_doors = any(c.transition is not None and c.transition.form == "frame" for c in spec.corridors)
    districts = ([(_district_fill(d.id), district_label(d.id, d.purpose)) for d in spec.districts]
                 if has_districts else [])
    scale_bar = _scale_bar(scale, padding, h)
    note = (f'<text class="outline-missing" x="{w - 8:.0f}" y="{h - padding * 0.5:.0f}" '
            f'fill="#ffb74d" font-size="11" font-family="sans-serif" text-anchor="end">'
            f'{OUTLINE_MISSING}</text>') if outline is None and layered else ""
    if layered:
        from .eqmap import zone_in_mark
        zone_in = zone_in_mark(spec) is not None
        legend, legend_box = _layered_legend(
            w, has_outline=outline is not None, has_gates=bool(spec.gates), has_doors=has_doors,
            has_sites=bool(sites),
            has_props=bool(lay["props"]), districts=districts, has_drops=bool(drops),
            races=sorted(set(races)), links=sorted({k for ks in kinds.values() for k in ks}), has_mixed=bool(mixed),
            has_stairs=bool(lay["stairs"]), has_hidden=bool(lay["hidden"]),
            has_one_way=any('class="hidden-way"' in m for m in lay["hidden"]), has_zone_in=zone_in)
        # The rooms' depth numbers first (step 160), each inside its own room, clear of the
        # map's other labels, the legend and each other.
        by_size = [r.id for r in sorted(spec.rooms, key=lambda r: r.width * r.depth)]
        depth_obstacles = label_boxes([m for key in lay if key != "districts" for m in lay[key]]
                                      + [scale_bar, note]) + [b for b in (legend_box,) if b is not None]
        unplaced = copy.deepcopy(room_labels) if has_districts else None
        _place_depth_numbers(by_size, room_labels, depth_obstacles, w, h)
        if has_districts:
            # Every other label on the map (step 152): the layers', the scale bar's, the note's,
            # and the rooms' depth numbers (step 160: placed above), which yield their spot
            # to a District label that has no other on its region (step 309). The rooms'
            # other labels are placed after, round the District labels (step 155).
            others = label_boxes([m for key, _label, _on in MAP_LAYERS if key != "districts"
                                  for m in lay[key]] + [scale_bar, note])
            depths = [f[-1] for labels in room_labels.values() if not labels.get("joined")
                      for f in labels["fixed"]]
            # The map's size as the svg writes it (whole pixels): a label kept inside the
            # unrounded width could stand past the drawn edge (S-327: 290.1 on a 290 map).
            lay["districts"].append(_districts_group(spec, px, py, labelled=True, w=float(f"{w:.0f}"),
                                                     avoid=legend_box, others=others,
                                                     h=float(f"{h:.0f}"), yielding=depths))
            dboxes = [district_label_box_of(dict(_ATTR_RE.findall(m.group(1))), m.group(2))
                      for m in _TEXT_RE.finditer(lay["districts"][-1])
                      if 'class="district-label"' in m.group(1)]
            if any(_overlaps(d, b) for d in dboxes for b in depths):
                # A depth number gave up its spot: every one is placed again round the
                # District labels (in its room, else joining its room's label block).
                room_labels.clear()
                room_labels.update(unplaced)
                _place_depth_numbers(by_size, room_labels, depth_obstacles + dboxes, w, h)
        _emit_room_labels(spec, room_labels, lay, legend_box, [scale_bar, note], w, h)
        # The zone-in last (step 364), its label clear of every label placed above.
        if zone_in:
            taken = label_boxes([m for key in lay if key != "districts" for m in lay[key]] + [scale_bar, note])
            taken += [district_label_box_of(dict(_ATTR_RE.findall(m.group(1))), m.group(2))
                      for m in _TEXT_RE.finditer("".join(lay["districts"]))
                      if 'class="district-label"' in m.group(1)]
            lay["entrance"] += _zone_in_marks(spec, px, py, taken + [legend_box], w, h)
        # In MAP_LAYERS order, so the later ones read over the earlier.
        for key, label, on in MAP_LAYERS:
            if lay[key]:
                parts.append(_layer_group(key, label, on, "".join(lay[key])))
        parts.append(legend)
    else:
        parts.append(_legend(w, h, bool(spec.gates), outline is not None, has_doors, bool(sites),
                             bool(props), districts, has_drops=bool(drops)))

    # ---- Scale bar (world units) ----
    parts.append(scale_bar)
    if outline is not None:
        parts.append(_eq_group(outline, spec, sites, props, px, py, w, h))
    elif layered:
        parts.append(note)

    parts.append("</svg>")
    return "".join(parts)


#: How each stair shape (``builder.stair_shape``) reads on the map.
STAIR_LABEL = {"straight": "stair", "switchback": "switchback", "tower": "stair tower",
               "spiral": "spiral", "water_column": "water column", "pit": "pit ramp",
               "ladder": "ladder"}  # step 308: a ladder corridor is a stair shape too
_STAIR_FILL = "#ffe082"


def _stair_labels(spec: ZoneSpec, px, py) -> List[str]:
    """A label on each stair naming its shape (``builder.stair_shape``, as the Sidecar's
    connector record has it), at its stairwell's centre (a Switchback, spiral or water
    column), else its carry leg's middle (a straight stair), else the corridor's. The
    stairs and points are ``eqmap.stair_marks``', the finder the client map uses too
    (step 102, S-102-Req-1)."""
    from .eqmap import stair_marks
    out = []
    for m in stair_marks(spec):
        name, x, y = m.shape, m.x, m.y
        text = STAIR_LABEL[name]
        how = "swum" if name == "water_column" else f"{m.flights} flights, {m.landings} landings"
        out.append(
            f'<text class="stair" data-kind="{name}" data-corridor="{_esc(m.corridor)}" '
            f'x="{px(x):.1f}" y="{py(y) + 3:.1f}" fill="{_STAIR_FILL}" font-size="9" '
            f'font-family="sans-serif" text-anchor="middle">{_esc(text)}'
            f'<title>{_esc(text)}: {how} ({_esc(m.corridor)})</title></text>')
    return out


_WAY_IN = "#7cfc9a"
#: How each kind of way in reads on the map.
WAY_IN_LABEL = {"mouth": "Mouth", "cliff_opening": "Cliff opening"}


def _ways_in(spec: ZoneSpec) -> List[dict]:
    """An outdoor dungeon's ways in, as its sidecar block records them (none for any other
    zone)."""
    from .outdoor_dungeon import is_outdoor_dungeon, sidecar_block
    if not is_outdoor_dungeon(spec):
        return []
    return sidecar_block(spec)["entrances"]


def _way_in_mark(way: dict, px, py) -> str:
    """A way in: an arrow from the ground in front of it (its Apron centre) to its opening,
    as wide as the opening, labelled with its kind."""
    ax, ay = way["apron_centre"][:2]
    mx, my = way["mouth"]["centre"][:2]
    x0, y0, x1, y1 = px(ax), py(ay), px(mx), py(my)
    dx, dy = x1 - x0, y1 - y0
    n = max((dx * dx + dy * dy) ** 0.5, 1e-9)
    ux, uy = dx / n, dy / n
    half = min(16.0, max(4.0, abs(px(way["mouth"]["width"]) - px(0.0)) / 2.0))
    head = (f"{x1:.1f},{y1:.1f} {x1 - ux * 9 - uy * half:.1f},{y1 - uy * 9 + ux * half:.1f} "
            f"{x1 - ux * 9 + uy * half:.1f},{y1 - uy * 9 - ux * half:.1f}")
    kind = way.get("kind", "mouth")
    label = WAY_IN_LABEL.get(kind, kind)
    return (f'<g class="way-in" data-kind="{_esc(kind)}">'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{_WAY_IN}" '
            f'stroke-width="2"/><polygon points="{head}" fill="{_WAY_IN}" stroke="#0f0f16"/>'
            f'<text x="{x0 - ux * 6:.1f}" y="{y0 - uy * 6 + 4:.1f}" fill="{_WAY_IN}" font-size="11" '
            f'font-family="sans-serif" font-weight="bold" text-anchor="middle">{_esc(label)}</text>'
            f'<title>{_esc(label)}, {way["mouth"]["width"]:.0f} u wide, '
            f'{way["mouth"]["height"]:.0f} u tall</title></g>')


#: The zone-in's label on the layered map (step 364).
ZONE_IN_LABEL = "zone in"
_ZONE_IN_R = 5.0          # the zone-in symbol's radius (pixels)


def _zone_in_marks(spec: ZoneSpec, px, py, taken, w: float, h: float) -> List[str]:
    """The zone-in on the Way in layer (step 364, S-364-Req-1): a ring with a dot at the safe
    point (``eqmap.zone_in_mark``, the point the client map marks too) and a ``zone in`` label
    set clear of ``taken`` (every label already on the map, the legend) and of its own symbol,
    by the room labels' search (``_grid_spot``, step 353): the clear spot nearest the symbol
    within ``_NEAR``, else ``_FAR`` (with a leader line), else anywhere on the map; where none
    is clear, the spot over, under, right or left of it covering least. Nothing for a zone
    without an entryway."""
    from .eqmap import zone_in_mark
    m = zone_in_mark(spec)
    if m is None:
        return []
    x, y, r = round(px(m.x), 1), round(py(m.y), 1), _ZONE_IN_R
    sym = (x - r, y - r, x + r, y + r)
    title = f"<title>zone in: the safe point ({m.x:.0f}, {m.y:.0f}, {m.floor + 5.0:.0f}), {_esc(m.corridor)}</title>"
    out = [f'<g class="zone-in" data-corridor="{_esc(m.corridor)}">'
           f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="{_WAY_IN}" stroke-width="2"/>'
           f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8" fill="{_WAY_IN}"/>{title}</g>']
    attrs = {"class": "zone-in-label", "fill": _WAY_IN, "font-size": "11", "font-family": "sans-serif",
             "font-weight": "bold"}
    seq = [(11.0, attrs, ZONE_IN_LABEL)]
    taken = list(taken) + [sym]
    spot = None
    for reach in (_NEAR, _FAR, math.inf):
        spot = _grid_spot(seq, sym, taken, reach, w, h)
        if spot is not None:
            break
    if spot is None:
        bh, bw = _block_height(seq), _block_width(seq)
        spot = min((_label_spot_boxes(seq, x, sym[1] - _BLOCK_GAP - bh),
                    _label_spot_boxes(seq, x, sym[3] + _BLOCK_GAP),
                    _label_spot_boxes(seq, sym[2] + _BLOCK_GAP + bw / 2, y - bh / 2),
                    _label_spot_boxes(seq, sym[0] - _BLOCK_GAP - bw / 2, y - bh / 2)),
                   key=lambda s: _cover(s, taken, w, h))
    (lx, base, b), = spot
    ex, ey = min(max(x, b[0]), b[2]), min(max(y, b[1]), b[3])
    if ((ex - x) ** 2 + (ey - y) ** 2) ** 0.5 > _NEAR + r:
        out.append(f'<line class="label-leader" x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
                   f'stroke="{_WAY_IN}" stroke-opacity="0.6" stroke-width="0.8"/>')
    out.append(_text_el(attrs, ZONE_IN_LABEL, lx, base, "middle"))
    return out


_DOOR_SPOT = "#e0a458"
_DROP_FILL = "#ff7043"
#: A hidden wall's line on the layered map (step 329).
_HIDDEN_STROKE = "#ffd54f"
#: A one-way hidden wall's line and arrow (step 340), apart from the two-way ones.
_ONE_WAY_STROKE = "#ff4fb8"


def _hidden_marks(spec: ZoneSpec, px, py) -> List[str]:
    """The Hidden walls layer (step 329): each panel (both of a back door's, step 340) a dashed
    line across its doorway with a title naming its corridor, place and way. A one-way one
    (step 340: the user couldn't see it on step 329's map) is drawn in its own colour
    (``_ONE_WAY_STROKE``), wider, with an arrow through its middle the way the player passes
    (``geometry.hidden_records``' ``from``/``to``): into its room where the way goes in, out of
    it where the way comes out."""
    from .geometry import hidden_records
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for rec in hidden_records(spec):
        x0, y0, _z0, x1, y1, _z1 = rec["rect"]
        x0, y0, x1, y1 = px(x0), py(y0), px(x1), py(y1)
        one = "to" in rec
        way = (f'one way, {rec["from"]} to {rec["to"]}' if one else rec["way"].replace("_", " "))
        title = f'hidden wall ({rec["corridor"]}, {rec["room"]}): {rec["place"]}, {way}'
        stroke, width = (_ONE_WAY_STROKE, 4) if one else (_HIDDEN_STROKE, 3)
        out.append(f'<line class="hidden-wall" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                   f'stroke="{stroke}" stroke-width="{width}" stroke-dasharray="3 2" '
                   f'stroke-linecap="round"><title>{_esc(title)}</title></line>')
        if not one:
            continue
        # Across the wall: toward its room's middle where the way goes into it, away from it
        # where the way comes out of it.
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        room = rooms[rec["room"]]
        tx, ty = px(room.center_x), py(room.center_y)
        nx, ny = (0.0, 1.0) if abs(y1 - y0) < abs(x1 - x0) else (1.0, 0.0)
        if ((tx - mx) * nx + (ty - my) * ny < 0) == (rec["room"] == rec["to"]):
            nx, ny = -nx, -ny
        ux, uy = -ny, nx
        tail, tip = (mx - nx * 8, my - ny * 8), (mx + nx * 11, my + ny * 11)
        base = ((mx + nx * 3 + ux * 6, my + ny * 3 + uy * 6), (mx + nx * 3 - ux * 6, my + ny * 3 - uy * 6))
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (tip, *base))
        out.append(f'<line class="hidden-way-shaft" x1="{tail[0]:.1f}" y1="{tail[1]:.1f}" '
                   f'x2="{mx + nx * 3:.1f}" y2="{my + ny * 3:.1f}" stroke="{_ONE_WAY_STROKE}" '
                   f'stroke-width="2.5"><title>{_esc(title)}</title></line>')
        out.append(f'<polygon class="hidden-way" points="{pts}" fill="{_ONE_WAY_STROKE}" stroke="#0f0f16" '
                   f'stroke-width="0.8"><title>{_esc(title)}</title></polygon>')
    return out


def _legend(w: float, h: float, has_gates: bool, has_outline: bool = False, has_doors: bool = False,
            has_sites: bool = False, has_props: bool = False,
            districts: Optional[List[Tuple[str, str]]] = None, has_drops: bool = False) -> str:
    """The key, top right. *districts* ((colour, "District 1 — tomb") in id order, only for a
    zone of two or more Districts) adds a swatch per District and a ``threshold`` line, and
    widens the box to fit; without it the legend is unchanged."""
    items = [
        ("#2e7d32", "entrance"),
        ("#1565c0", "hub"),
        ("#8e24aa", "climax"),
        ("#8d6e63", "dead end"),
    ]
    if has_gates:
        items += [("#e53935", "lock"), ("#ffd24a", "key")]
    if has_doors:
        items.append((_DOOR_SPOT, "door spot"))
    if has_sites:
        items.append((_SITE_STROKE, "site"))
    if has_props:
        items.append((_PROP_FILL, "prop"))
    # Outline entries get a line swatch (solid wall, dashed ledge), not a box.
    # (stroke, width, extra attributes, label)
    lines = ([(_BAND_STROKE[0], 2, "", "wall"), (_BAND_STROKE[0], 2, ' stroke-dasharray="4 3"', "ledge")]
             if has_outline else [])
    if districts:
        items += list(districts)
        lines.append((_THRESHOLD_STROKE, 4, "", "threshold"))
    if has_drops:
        items.append((_DROP_FILL, "drop (one way)"))

    # 118 wide; District labels are longer (about 6 px a character at 10 px sans).
    bw = 118 if not districts else max(118, 30 + 6 * max(len(lab) for _, lab in items))
    lx = w - bw
    ly = 14
    parts = [f'<g font-family="sans-serif" font-size="10" fill="#cdd6db">']
    parts.append(
        f'<rect x="{lx - 8:.0f}" y="{ly - 8:.0f}" width="{bw}" '
        f'height="{(len(items) + len(lines)) * 16 + 8:.0f}" rx="4" fill="#0a0a12" '
        f'fill-opacity="0.75" stroke="#2a2a38"/>'
    )
    for i, (color, label) in enumerate(items):
        yy = ly + i * 16
        parts.append(
            f'<rect x="{lx:.0f}" y="{yy:.0f}" width="10" height="10" rx="2" fill="{color}"/>'
        )
        parts.append(f'<text x="{lx + 16:.0f}" y="{yy + 9:.0f}">{_esc(label)}</text>')
    for j, (stroke, sw, dash, label) in enumerate(lines):
        yy = ly + (len(items) + j) * 16
        parts.append(
            f'<line x1="{lx:.0f}" y1="{yy + 5:.0f}" x2="{lx + 10:.0f}" y2="{yy + 5:.0f}" '
            f'stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        )
        parts.append(f'<text x="{lx + 16:.0f}" y="{yy + 9:.0f}">{label}</text>')
    parts.append("</g>")
    return "".join(parts)


def _layered_legend(w: float, *, has_outline: bool = True, has_gates: bool, has_doors: bool, has_sites: bool, has_props: bool,
                    districts: List[Tuple[str, str]], has_drops: bool, races: List[str],
                    links: List[str], has_mixed: bool,
                    has_stairs: bool = False,
                    has_hidden: bool = False,
                    has_one_way: bool = False,
                    has_zone_in: bool = False) -> Tuple[str, Tuple[float, float, float, float]]:
    """The layered map's key, top right: one ``<g class="legend-row" data-layer=KEY>`` per row,
    placed by ``transform`` (row ``i`` at ``16 i``), so the map dialog can drop the rows of a
    hidden layer and restack the rest; ``base`` rows (room roles, walls) always show (walls
    and ledges only ``has_outline``). The box
    (``legend-box``) fits every row; the dialog resizes it to the rows it keeps (never larger).
    Returns the markup and that box (x0, y0, x1, y1), which the District labels keep clear of."""
    rows: List[Tuple[str, str, str]] = []           # (layer, swatch markup, label)

    def box(colour: str) -> str:
        return f'<rect x="0" y="0" width="10" height="10" rx="2" fill="{colour}"/>'

    def line(stroke: str, sw: float, dash: str = "") -> str:
        return f'<line x1="0" y1="5" x2="10" y2="5" stroke="{stroke}" stroke-width="{sw}"{dash}/>'

    for colour, label in (("#2e7d32", "entrance"), ("#1565c0", "hub"), ("#8e24aa", "climax"),
                          ("#8d6e63", "dead end")):
        rows.append(("base", box(colour), label))
    if has_outline:
        rows.append(("base", line(_BAND_STROKE[0], 2), "wall"))
        rows.append(("base", line(_BAND_STROKE[0], 2, ' stroke-dasharray="4 3"'), "ledge"))
    for colour, label in districts:
        rows.append(("districts", box(colour), label))
    for race in races:
        rows.append(("races", line(race_colour(race), 3), race))
    names = {"threshold": "threshold", "breach": "breach (District link)", "return": "return (way back)"}
    for kind in ("threshold", "breach", "return"):
        if kind in links:
            dash = ' stroke-dasharray="4 3"' if kind == "return" else ""
            rows.append(("links", line(_LINK_STROKE[kind], 4, dash), names[kind]))
    if has_drops:
        rows.append(("links", box(_DROP_FILL), "drop (one way, u)"))
    if has_hidden:      # step 329
        rows.append(("hidden", line(_HIDDEN_STROKE, 3, ' stroke-dasharray="3 2"'), "hidden wall"))
    if has_one_way:     # step 340
        rows.append(("hidden", line(_ONE_WAY_STROKE, 4, ' stroke-dasharray="3 2"'),
                     "one-way hidden wall (arrow: way through)"))
    if has_stairs:      # step 90: each stair is labelled by its shape (``_stair_labels``)
        rows.append(("stairs", box(_STAIR_FILL), "stair (by its shape)"))
    if has_mixed:
        rows.append(("mixed", line(_MIXED_STROKE, 2, ' stroke-dasharray="4 3"'), "mixed room"))
    if has_gates:
        rows += [("gates", box("#e53935"), "lock"), ("gates", box("#ffd24a"), "key")]
    if has_doors:
        rows.append(("gates", box(_DOOR_SPOT), "door spot"))
    if has_props:
        rows.append(("props", box(_PROP_FILL), "prop / feature"))
    if has_sites:
        rows.append(("sites", box(_SITE_STROKE), "site"))
    if has_zone_in:     # step 364: the ring and dot ``_zone_in_marks`` draws
        rows.append(("entrance", f'<circle cx="5" cy="5" r="4" fill="none" stroke="{_WAY_IN}" stroke-width="1.5"/>'
                                 f'<circle cx="5" cy="5" r="1.5" fill="{_WAY_IN}"/>', ZONE_IN_LABEL))

    bw = max(118, 30 + 6 * max(len(label) for _, _, label in rows))
    lx, ly = w - bw, 14
    bx, by, bh = float(f"{lx - 8:.0f}"), float(f"{ly - 8:.0f}"), float(f"{len(rows) * 16 + 8:.0f}")
    parts = ['<g id="legend" font-family="sans-serif" font-size="10" fill="#cdd6db">',
             f'<rect class="legend-box" x="{lx - 8:.0f}" y="{ly - 8:.0f}" width="{bw}" '
             f'height="{len(rows) * 16 + 8:.0f}" rx="4" fill="#0a0a12" fill-opacity="0.75" stroke="#2a2a38"/>']
    for i, (layer, swatch, label) in enumerate(rows):
        parts.append(f'<g class="legend-row" data-layer="{layer}" transform="translate({lx:.0f} {ly + i * 16:.0f})">'
                     f'{swatch}<text x="16" y="9">{_esc(label)}</text></g>')
    parts.append("</g>")
    return "".join(parts), (bx, by, bx + bw, by + bh)


def _scale_bar(scale: float, padding: int, h: float) -> str:
    # Choose a round world length that renders ~80–160px.
    target_px = 120.0
    world = target_px / scale
    # Round to a 1/2/5 ×10^n value.
    import math
    mag = 10 ** math.floor(math.log10(max(world, 1.0)))
    for mult in (1, 2, 5, 10):
        if mult * mag >= world:
            world = mult * mag
            break
    bar_px = world * scale
    x0 = padding
    y0 = h - padding * 0.5
    return (
        f'<g stroke="#9aa7ad" stroke-width="2" fill="#cdd6db" '
        f'font-family="monospace" font-size="10">'
        f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x0 + bar_px:.0f}" y2="{y0:.0f}"/>'
        f'<text x="{x0:.0f}" y="{y0 - 5:.0f}" stroke="none">{world:.0f} u</text>'
        f'</g>'
    )


def _empty_svg(size: int) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 {size} {size}"><rect width="{size}" height="{size}" '
        f'fill="#0f0f16"/><text x="{size // 2}" y="{size // 2}" fill="#667" '
        f'font-family="sans-serif" font-size="14" text-anchor="middle">'
        f'no layout</text></svg>'
    )
