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


# Step 378 (S-378-Req-1): on the layered map of a zone of two or more Districts each room is
# filled with its District's colour (the key's swatch), over the plain room fill the Districts
# layer's toggle brings back; the role colours give way to the role's label. Every label over
# the zone then carries a halo of the map's background, so it reads on any fill.
_DISTRICT_ROOM_OPACITY = "0.35"
_PLAIN_LABEL = "#e8eef2"
_HALO = 'paint-order="stroke" stroke="#0f0f16" stroke-width="3" stroke-linejoin="round" '


def _district_room_attrs(colour: str) -> str:
    """A District's room fill (and the key's swatch for it): its colour, half seen."""
    return (f'fill="{colour}" fill-opacity="{_DISTRICT_ROOM_OPACITY}" stroke="{colour}" '
            f'stroke-width="1.5"')


def _district_rooms(spec: ZoneSpec, px, py, scale) -> List[str]:
    """Each District's rooms filled with its colour (step 378), the lower rooms first so a
    room stacked over another reads on top (step 78: the upper owns the spot)."""
    rooms_by_id = {r.id: r for r in spec.rooms}
    mine = [(rooms_by_id[rid], d.id) for d in spec.districts for rid in d.room_ids if rid in rooms_by_id]
    out: List[str] = []
    for r, did in sorted(mine, key=lambda m: m[0].floor_z):
        out += _room_ring(r, px, py, scale, f'class="district-room" data-district="{did}" '
                          f'data-room="{_esc(r.id)}" ' + _district_room_attrs(_district_fill(did)), fill=None)
    return out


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


def _districts_group(spec: ZoneSpec, px, py) -> str:
    """One region per District (``mapgeom.district_regions``: its rooms and its own
    corridors, grown a little, with the other Districts' rooms cut out, so it never covers
    them), a light fill per District id (districts spec Req 6.2), its name ("District 2 —
    tomb") its tooltip. Only drawn for a zone of two or more Districts. The map writes no
    name over them: the key names each beside its colour (step 375, S-375-Req-2)."""
    from .mapgeom import district_regions
    regions = district_regions(district_pieces(spec))
    parts = ['<g id="districts">']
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


def _room_ring(r, px, py, scale, attrs: str, fill: Optional[str] = "none") -> List[str]:
    """``r``'s footprint again, unfilled, with ``attrs`` (a Races or Mixed rooms mark), or
    with ``fill=None`` filled as ``attrs`` says (a District's room fill, step 378)."""
    paint = f'fill="{fill}" ' if fill is not None else ""
    if r.outline is not None:
        return ['<polygon points="'
                + " ".join(f"{px(r.outline.verts[i][0]):.1f},{py(r.outline.verts[i][1]):.1f}" for i in loop)
                + f'" {paint}{attrs}/>' for loop in r.outline.wall_loops()]
    rw, rh = r.width * scale, r.depth * scale
    return [f'<rect x="{px(r.center_x) - rw / 2:.1f}" y="{py(r.center_y) - rh / 2:.1f}" '
            f'width="{rw:.1f}" height="{rh:.1f}" rx="4" {paint}{attrs}/>']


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
    ``top`` down: each line's x, baseline and box (``text_box``, as the drawn label's). A
    boss's star sits just right of the line before it (its depth number), not a line of its
    own."""
    out = []
    y, x = top, round(x, 1)
    for fs, attrs, text in lines:
        if text == _STAR and out:
            # A boss's star rides just right of the line before it (its depth number).
            half = text_box({**attrs, "x": "0", "y": "0", "text-anchor": "middle"}, text)[2]
            sx, base = round(out[-1][2][2] + 1 + half, 1), out[-1][1]
            out.append((sx, base, text_box({**attrs, "x": f"{sx:.1f}", "y": f"{base:.1f}",
                                            "text-anchor": "middle"}, text)))
            continue
        base = round(y + 0.8 * fs, 1)
        box = text_box({**attrs, "x": f"{x:.1f}", "y": f"{base:.1f}", "text-anchor": "middle"}, text)
        out.append((x, base, box))
        y = box[3] + _LINE_GAP
    return out


_STAR = "\u2605"


def _block_height(lines) -> float:
    rows = [fs for fs, _a, t in lines if t != _STAR]
    return sum(1.05 * fs for fs in rows) + _LINE_GAP * max(0, len(rows) - 1)


def _block_width(lines) -> float:
    boxes = [b for _x, _b, b in _label_spot_boxes(lines, 0.0, 0.0)]
    return max((max(-b[0], b[2]) * 2 for b in boxes), default=0.0)


def _area(a, b) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


# How far (pixels) from its room a block of labels may go: first near, then far.
_NEAR, _FAR = 10.0, 70.0
# The passes (reach, first tier, last tier + 1) for a room's role, id and race tag that don't
# fit inside it (step 378 task 5; its type and mixed tags stay inside it or drop): near, then
# far (a block that far is drawn with a leader line to its room), the role kept; only then
# does the role drop, near, then far; then the race tag too (its room's ring still shows the
# race), anywhere on the map (a room id goes a long way off, with its leader, rather than on
# another label).
_HEAD_PASSES = ((_NEAR, 0, 3), (_FAR, 2, 3), (_NEAR, 3, _TIERS), (_FAR, 3, _TIERS), (math.inf, _TIERS - 1, _TIERS))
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


# Step 378 task 5: two labels side by side keep a space between them, so a depth number and a
# role never read as one word ("10hub"). Every box a label must stay clear of is widened by
# it on both sides; labels stacked one over another keep their ``_LINE_GAP``.
_WORD_GAP = 4.0


def _spaced(box) -> Tuple[float, float, float, float]:
    """``box`` widened by ``_WORD_GAP`` each side: what a label beside it must not cover."""
    return (box[0] - _WORD_GAP, box[1], box[2] + _WORD_GAP, box[3])


def _rect_loops(box) -> List[List[Tuple[float, float]]]:
    """A room's box as its region (a room with no Outline is drawn as its box)."""
    x0, y0, x1, y1 = box
    return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]


def boxes_inside(boxes, loops) -> np.ndarray:
    """Whether each box (x0, y0, x1, y1, pixels) lies inside the region ``loops`` (step 378
    task 5): its four corners inside, and no corner of the region inside the box (a notch)."""
    b = np.asarray(boxes, dtype=float).reshape(-1, 4)
    if not len(b):
        return np.zeros(0, dtype=bool)
    X = np.concatenate([b[:, 0], b[:, 2], b[:, 2], b[:, 0]])
    Y = np.concatenate([b[:, 1], b[:, 1], b[:, 3], b[:, 3]])
    ok = _region_inside(X, Y, loops).reshape(4, -1).all(axis=0)
    v = np.concatenate([np.asarray(loop, dtype=float).reshape(-1, 2) for loop in loops])
    notch = ((v[None, :, 0] > b[:, None, 0]) & (v[None, :, 0] < b[:, None, 2])
             & (v[None, :, 1] > b[:, None, 1]) & (v[None, :, 1] < b[:, None, 3])).any(axis=1)
    return ok & ~notch


# How far in (pixels) a label set inside its room keeps from the room's walls.
_INSET = 1.5


def _inside_spot(seq, box, loops, taken, w: float, h: float, top: float = -math.inf,
                 bottom: float = math.inf):
    """The clear spot for the block ``seq`` inside its room (step 378 task 5): of the spots one
    pixel apart whose every line lies inside the room ``loops`` (``_INSET`` in from its walls),
    between ``top`` and ``bottom``, and covers none of ``taken``, the one whose centre is
    nearest the room's. None when none is."""
    x0, y0, x1, y1 = box
    rel = np.asarray([b for _x, _b, b in _label_spot_boxes(seq, 0.0, 0.0)], dtype=float)
    bx0, by0, bx1, by1 = rel[:, 0].min(), rel[:, 1].min(), rel[:, 2].max(), rel[:, 3].max()
    lo, hi = max(y0 + _INSET, top), min(y1 - _INSET, bottom)
    if bx1 - bx0 > x1 - x0 - 2 * _INSET or by1 - by0 > hi - lo:
        return None
    gx = np.arange(np.ceil(x0 + _INSET - bx0), np.floor(x1 - _INSET - bx1) + 1e-9, 1.0)
    gy = np.arange(np.ceil(lo - by0), np.floor(hi - by1) + 1e-9, 1.0)
    X, Y = np.meshgrid(gx, gy)
    X, Y = X.ravel(), Y.ravel()
    ok = (X + bx0 >= 0) & (Y + by0 >= 0) & (X + bx1 <= w) & (Y + by1 <= h)
    near = np.asarray([o for o in taken if _overlaps(o, box)], dtype=float).reshape(-1, 4)
    for r in rel:
        if not ok.any():
            return None
        i = np.flatnonzero(ok)
        bx = np.stack([X[i] + r[0] - _INSET, Y[i] + r[1] - _INSET, X[i] + r[2] + _INSET, Y[i] + r[3] + _INSET], axis=1)
        ok[i] = boxes_inside(bx, loops)
        if len(near):
            i = np.flatnonzero(ok)
            ok[i] = ~(((X[i] + r[0])[:, None] < near[None, :, 2]) & (near[None, :, 0] < (X[i] + r[2])[:, None])
                      & ((Y[i] + r[1])[:, None] < near[None, :, 3]) & (near[None, :, 1] < (Y[i] + r[3])[:, None])
                      ).any(axis=1)
    idx = np.flatnonzero(ok)
    if not len(idx):
        return None
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ccx, ccy = X[idx] + (bx0 + bx1) / 2, Y[idx] + (by0 + by1) / 2
    for i in idx[np.lexsort((X[idx], Y[idx], (ccx - cx) ** 2 + (ccy - cy) ** 2))]:
        spot = _label_spot_boxes(seq, float(X[i]), float(Y[i]))      # as drawn, checked again
        if _cover(spot, taken, w, h) == 0.0 and _spot_inside(spot, loops):
            return spot
    return None


def _spot_inside(spot, loops) -> bool:
    return bool(boxes_inside([(b[0] - _INSET, b[1] - _INSET, b[2] + _INSET, b[3] + _INSET)
                              for _x, _b, b in spot], loops).all())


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
    each, see above) over and under the depth label, its region (pixels), its depth label
    and star as ``_room_label_lines`` sets them, empty when they joined the block), the
    smallest room first (it has the fewest spots; a big room holds its own labels). A room's
    labels stack as one block, one line each, so none covers another. A spot is clear when
    its boxes stay on the map and cover no box already placed, widened by ``_WORD_GAP``
    (``obstacles``: every depth label, the map's other labels, the legend; then each room's
    placed labels).

    Step 378 task 5: the block goes inside its own room when it fits (``_inside_block``),
    its tags in full, then shortened. Else its type and mixed tags stay inside it or drop,
    one by one (``_inside_tags``), and its role, id and race tag go inside if they still fit,
    else just beside it, off the other rooms where they can be (``_outside_block``); the way
    that keeps more tags wins, with as many the one with the role and id inside. Returns,
    per room, [(its label, x, baseline, box)]; a depth label (and star) among them moved
    with the block, and is drawn there."""
    taken = [_spaced(o) for o in obstacles]
    placed = []
    walls = [r[0] for r in rooms]
    for k, (box, depth_box, above, below, loops, fixed) in enumerate(rooms):
        own = [_spaced(f[-1]) for f in fixed]
        state = (taken, [o for o in taken if o not in own], depth_box)
        mid = [(f[0], float(f[1]["font-size"]), f[1], (f[2],) * _TIERS) for f in fixed]
        room = (box, loops, w, h)
        found = None
        for tier in (0, 1):                     # the whole block inside, its tags in full, then short
            found = _inside_block(_rows(above, tier), _rows(below, tier), mid, room, state)
            if found:
                break
        if found is None:
            # A race tag stays with the role and id (its room's last tag to drop, step 155).
            tags = [ln for ln in below if ln[0] != "races"]
            races = [ln for ln in below if ln[0] == "races"]
            head = _inside_block(_rows(above, 2), _rows(races, 2), mid, room, state)
            ways = []
            if head:
                ways.append(_join(head, _inside_tags(tags, room, _after(head, mid, state))))
            if not ways or len(ways[0][0]) < len(head[0]) + len(tags):
                inner = _inside_tags(tags, room, state, mid)
                after = _after(inner, mid, state)
                # Just beside the room and off every other room, where it can be.
                ways.append(_join(_outside_block(above, races, room, (after[0] + walls[:k] + walls[k + 1:],)
                                                 + after[1:], passes=_HEAD_PASSES[:1], fallback=False)
                                  or _outside_block(above, races, room, after), inner))
            found = max(ways, key=lambda way: sum(any(ln is t for t in tags) for ln, _t in way[0]))
        lines, spot, _moved = found
        taken = _after(found, mid, state)[0]
        placed.append([(ln, t, x, base, b) for (ln, t), (x, base, b) in zip(lines, spot)])
    return placed


def _rows(lines, tier: int):
    """A room's ``lines`` at ``tier``: (line, its text) of those the tier keeps."""
    return [(ln, ln[3][tier]) for ln in lines if ln[3][tier] is not None]


def _seq(rows):
    return [(ln[1], ln[2], t) for ln, t in rows]


def _join(a, b):
    return a[0] + b[0], a[1] + b[1], a[2] or b[2]


def _after(found, mid, state):
    """The placing ``state`` (boxes taken, the same less the room's own depth label, the
    depth label's box) once ``found`` (lines, spot, whether the depth label moved with them)
    is placed."""
    taken, free, depth_box = state
    lines, spot, moved = found
    if moved:
        taken, free = free, free
        depth_box = next(b for (ln, _t), (_x, _base, b) in zip(lines, spot) if ln is mid[0])
    new = [_spaced(b) for _x, _base, b in spot]
    return taken + new, free + new, depth_box


def _around_depth(ups, downs, depth_box):
    """The block stacked round its depth label: ``ups`` over it, ``downs`` under it."""
    cx = (depth_box[0] + depth_box[2]) / 2
    return (_label_spot_boxes(ups, cx, depth_box[1] - _LINE_GAP - _block_height(ups))
            + _label_spot_boxes(downs, cx, depth_box[3] + _LINE_GAP))


def _inside_block(up, down, mid, room, state):
    """(lines, spot, moved) for the rows ``up`` (over the depth label) and ``down`` (under it)
    set inside the room (step 378 task 5), clear of the boxes taken: round the depth label
    where it is; else, the depth label (and star, ``mid``) moving with them, the inside spot
    nearest the room's centre (``_inside_spot``); else, for rows only over it or only under
    it, the depth label staying, the inside spot nearest the room's centre still over it (or
    under it), so a room's labels read top down in one order. None when they don't fit."""
    box, loops, w, h = room
    taken, free, depth_box = state
    lines = up + down
    if not lines:
        return [], [], False
    stack = _around_depth(_seq(up), _seq(down), depth_box)
    if _cover(stack, taken, w, h) == 0.0 and _spot_inside(stack, loops):
        return lines, stack, False
    if mid:
        rows = up + _rows(mid, 0) + down
        spot = _inside_spot(_seq(rows), box, loops, free, w, h)
        if spot is not None:
            return rows, spot, True
    if up and down:
        return None
    spot = (_inside_spot(_seq(up), box, loops, taken, w, h, bottom=depth_box[1] - _LINE_GAP) if up else
            _inside_spot(_seq(down), box, loops, taken, w, h, top=depth_box[3] + _LINE_GAP))
    return (lines, spot, False) if spot is not None else None


def _inside_tags(below, room, state, mid=()):
    """A room's tags (the lines under its depth label) set inside it (step 378 task 5): all
    of them in full, else shortened, else one at a time (in full, else shortened), dropping
    any with no room."""
    for tier in (0, 1):
        got = _inside_block([], _rows(below, tier), list(mid), room, state)
        if got:
            return got
    found = ([], [], False)
    for ln in below:
        for tier in (0, 1):
            if ln[3][tier] is None:
                continue
            got = _inside_block([], [(ln, ln[3][tier])], [], room, _after(found, mid, state))
            if got:
                found = _join(found, got)
                break
    return found


def _outside_block(above, races, room, state, passes=_HEAD_PASSES, fallback=True):
    """(lines, spot, moved) for a room's role and id (its lines over the depth label) and race
    tag where they don't fit inside it: the first clear spot round its depth label, else
    within reach of it (``_grid_spot``), as ``passes`` orders the reaches and tiers (the
    role kept while the block can go far, the race tag last to drop); else, with
    ``fallback``, of the spots round the depth label and just over, under, right and left of
    the room at every tier, the one covering least (else None)."""
    box, _loops, w, h = room
    taken, _free, depth_box = state
    x0, y0, x1, y1 = box
    tiers = []
    for tier in range(_TIERS):
        up, down = _rows(above, tier), _rows(races, tier)
        tiers.append((up + down, _seq(up + down), _around_depth(_seq(up), _seq(down), depth_box)))
    for reach, first, last in passes:
        for lines, seq, stack in tiers[first:last]:
            if not lines or (reach == _NEAR and _cover(stack, taken, w, h) == 0.0):
                return lines, stack, False
            spot = _grid_spot(seq, box, taken, reach, w, h)
            if spot is not None:
                return lines, spot, False
    if not fallback:
        return None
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
                best = (cover, (lines, spot, False))
    return best[1]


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
    taken = [_spaced(o) for o in obstacles]
    for rid in order:
        lab = room_labels[rid]
        fixed = lab["fixed"]
        x0, y0, x1, y1 = lab["box"]
        ax, ay = fixed[0][3], fixed[0][4] - 4.0          # the number's middle, at the centre
        boxes = [f[-1] for f in fixed]
        if not any(_overlaps(b, o) for b in boxes for o in taken) and \
                all(b[0] >= 0 and b[1] >= 0 and b[2] <= w and b[3] <= h for b in boxes):
            taken += [_spaced(b) for b in boxes]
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
        taken += [_spaced(m[-1]) for m in moved]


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
    the labels over it, those under it, its region, its depth label and star). A depth number
    that joined its block (step 160, ``_place_depth_numbers``) is one of its lines, between
    those over and under it (a boss's star just right of it), never dropped; the block's
    spots round it then centre on the room's centre."""
    loops = lab.get("loops") or _rect_loops(lab["box"])
    if not lab.get("joined"):
        return lab["box"], lab["depth"], lab["above"], lab["below"], loops, lab["fixed"]
    x0, y0, x1, y1 = lab["box"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    mid = [(layer, float(attrs["font-size"]), attrs, (text,) * _TIERS)
           for layer, attrs, text, _x, _y, _anchor, _b in lab["fixed"]]
    return lab["box"], (cx, cy, cx, cy), lab["above"] + mid, lab["below"], loops, []


def _emit_room_labels(spec: ZoneSpec, room_labels: dict, lay: dict, legend_box, extra: Sequence[str],
                      w: float, h: float) -> None:
    """Place every room's labels (``_place_room_labels``, the smallest room first, kept off
    the map's other labels, the legend and every depth label) and add them to their layers,
    in the rooms' order, with a leader line to a block set far off. A depth number that
    joined its block (step 160) is placed with it (``_label_block``)."""
    order = sorted((r for r in spec.rooms if r.id in room_labels),
                   key=lambda r: (r.width * r.depth))
    obstacles = label_boxes([m for key in lay for m in lay[key]] + list(extra))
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
        fixed = room_labels[r.id]["fixed"]
        moved = any(ln[2] is fixed[0][1] for ln, *_rest in spots[r.id])    # with its block (step 378)
        for layer, attrs, text, x, y, anchor, _b in ([] if room_labels[r.id].get("joined") or moved
                                                     else fixed):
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

    def head(w: float, h: float) -> List[str]:
        # The layered map's key can grow it (step 375): written again once it is placed.
        return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
                f'viewBox="0 0 {w:.0f} {h:.0f}"{frame_attrs(padding - min_x * scale, padding + max_y * scale, scale)}>',
                f'<rect x="0" y="0" width="{w:.0f}" height="{h:.0f}" fill="#0f0f16"/>']

    parts += head(w, h)

    # ---- True outline (under every schematic annotation) ----
    if outline is not None:
        parts.append(_outline_group(outline, px, py))

    # ---- District hulls (after the outline, under the corridors and rooms) ----
    has_districts = len(spec.districts) >= 2
    # (The layered map's are its Districts layer; the key names them, step 375.)
    if has_districts:
        put("districts", _districts_group(spec, px, py))
    # Step 378: the layered map fills each room with its District's colour (on the Districts
    # layer, over the plain fill), so the role colours give way to the role's label.
    district_rooms = layered and has_districts
    if district_rooms:
        lay["districts"] += _district_rooms(spec, px, py, scale)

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
        role = "standard" if district_rooms else r.role
        fill = _ROLE_FILL.get(role, _ROLE_FILL["standard"])
        stroke = _ROLE_STROKE.get(role, _ROLE_STROKE["standard"])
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
            room_labels[r.id] = _room_label_lines(r, cx, cy, (x, y, x + rw, y + rh),
                                                  _PLAIN_LABEL if district_rooms else stroke,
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
        rows = _layered_legend_rows(
            has_outline=outline is not None, has_gates=bool(spec.gates), has_doors=has_doors,
            has_sites=bool(sites),
            has_props=bool(lay["props"]), districts=districts, has_drops=bool(drops),
            races=sorted(set(races)), links=sorted({k for ks in kinds.values() for k in ks}), has_mixed=bool(mixed),
            has_stairs=bool(lay["stairs"]), has_hidden=bool(lay["hidden"]),
            has_one_way=any('class="hidden-way"' in m for m in lay["hidden"]), has_zone_in=zone_in)
        # The key first (step 375, S-375-Req-1): in a corner clear of every room, corridor and
        # label drawn so far, else beside the zone, the map grown to hold it. The labels placed
        # after (depth numbers, the rooms' other labels, the zone-in) keep clear of it.
        bw, bh = _legend_size(rows)
        marks, segs = _key_obstacles(spec, px, py, scale, outline, ways_in, sites, drops)
        fixed_labels = label_boxes([m for key in lay for m in lay[key]] + [scale_bar, note])
        room_text = [f[-1] for labels in room_labels.values() for f in labels["fixed"]]
        spot = _key_spot(bw, bh, w, h, marks + fixed_labels + room_text, segs)
        if spot is None:
            kx, ky, w, h = _key_margin(bw, bh, w, h, marks + fixed_labels, segs)
        else:
            kx, ky = spot
        legend, legend_box = _layered_legend(rows, kx, ky)
        # What the labels keep clear of: the key and its gap.
        key_room = (legend_box[0] - _KEY_GAP, legend_box[1] - _KEY_GAP,
                    legend_box[2] + _KEY_GAP, legend_box[3] + _KEY_GAP)
        # The rooms' depth numbers first (step 160), each inside its own room, clear of the
        # map's other labels, the legend and each other.
        by_size = [r.id for r in sorted(spec.rooms, key=lambda r: r.width * r.depth)]
        _place_depth_numbers(by_size, room_labels, fixed_labels + [key_room], w, h)
        _emit_room_labels(spec, room_labels, lay, key_room, [scale_bar, note], w, h)
        # The zone-in last (step 364), its label clear of every label placed above.
        if zone_in:
            taken = label_boxes([m for key in lay for m in lay[key]] + [scale_bar, note])
            lay["entrance"] += _zone_in_marks(spec, px, py, taken + [key_room], w, h)
        # A label that found no clear spot but over the key (none has yet): the key goes
        # beside the zone instead, clear of every label as placed.
        every_label = label_boxes([m for key in lay for m in lay[key]] + [scale_bar, note])
        # ... and the leader lines from labels set far off, and the zone-in's ring.
        drawn = "".join(m for key in lay for m in lay[key])
        leaders = [[float(a[k]) for k in ("x1", "y1", "x2", "y2")] + [1.0]
                   for a in (dict(_ATTR_RE.findall(m.group(1)))
                             for m in re.finditer(r'<line class="label-leader"([^>]*)/>', drawn))]
        rings = [(float(a["cx"]) - 6, float(a["cy"]) - 6, float(a["cx"]) + 6, float(a["cy"]) + 6)
                 for a in (dict(_ATTR_RE.findall(m.group(1)))
                           for m in re.finditer(r'<g class="zone-in"[^>]*><circle([^>]*)/>', drawn))]
        segs = np.vstack([segs, np.asarray(leaders, dtype=float).reshape(-1, 5)])
        if not _key_clear(legend_box, marks + every_label + rings, segs):
            kx, ky, w, h = _key_margin(bw, bh, w, h, marks + every_label + rings, segs)
            legend, legend_box = _layered_legend(rows, kx, ky)
        parts[:2] = head(w, h)
        # In MAP_LAYERS order, so the later ones read over the earlier.
        for key, label, on in MAP_LAYERS:
            if lay[key]:
                body = "".join(lay[key])
                if district_rooms:      # step 378: every label reads on any District's fill
                    body = body.replace("<text ", "<text " + _HALO)
                parts.append(_layer_group(key, label, on, body))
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


def _layered_legend_rows(*, has_outline: bool = True, has_gates: bool, has_doors: bool, has_sites: bool,
                         has_props: bool, districts: List[Tuple[str, str]], has_drops: bool, races: List[str],
                         links: List[str], has_mixed: bool,
                         has_stairs: bool = False,
                         has_hidden: bool = False,
                         has_one_way: bool = False,
                         has_zone_in: bool = False) -> List[Tuple[str, str, str]]:
    """The layered map's key rows, (layer, swatch markup, label) each: ``base`` rows (room
    roles, walls) always show (walls and ledges only ``has_outline``; the room roles only
    without Districts, step 378). Each District is named here, beside a swatch drawn as its
    rooms are (step 375, S-375-Req-2: the map itself no longer names them; step 378)."""
    rows: List[Tuple[str, str, str]] = []           # (layer, swatch markup, label)

    def box(colour: str) -> str:
        return f'<rect x="0" y="0" width="10" height="10" rx="2" fill="{colour}"/>'

    def line(stroke: str, sw: float, dash: str = "") -> str:
        return f'<line x1="0" y1="5" x2="10" y2="5" stroke="{stroke}" stroke-width="{sw}"{dash}/>'

    # A districted map fills its rooms by District (step 378): no role colours to key.
    for colour, label in (() if districts else (("#2e7d32", "entrance"), ("#1565c0", "hub"),
                                                ("#8e24aa", "climax"), ("#8d6e63", "dead end"))):
        rows.append(("base", box(colour), label))
    if has_outline:
        rows.append(("base", line(_BAND_STROKE[0], 2), "wall"))
        rows.append(("base", line(_BAND_STROKE[0], 2, ' stroke-dasharray="4 3"'), "ledge"))
    # Each District's swatch is drawn as its rooms are (step 378): the plain room fill, its
    # region's tint, its room fill, so the swatch and the rooms show one colour.
    plain = f'<rect x="0" y="0" width="10" height="10" rx="2" fill="{_ROLE_FILL["standard"]}" ' \
            f'fill-opacity="{"0.3" if has_outline else "0.82"}"/>'
    for colour, label in districts:
        rows.append(("districts", plain + f'<rect x="0" y="0" width="10" height="10" rx="2" fill="{colour}" '
                     f'fill-opacity="0.12"/><rect class="district-swatch" x="0" y="0" width="10" height="10" '
                     f'rx="2" {_district_room_attrs(colour)}/>', label))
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
    return rows


def _legend_size(rows) -> Tuple[float, float]:
    """The key's box (width, height, pixels) for ``rows``: 16 px a row, about 6 px a
    character of its longest label (10 px sans), never under 118 wide."""
    return float(max(118, 30 + 6 * max(len(label) for _, _, label in rows))), float(len(rows) * 16 + 8)


def _layered_legend(rows, bx: float, by: float) -> Tuple[str, Tuple[float, float, float, float]]:
    """The layered map's key, its box's top left at (``bx``, ``by``; whole pixels): one
    ``<g class="legend-row" data-layer=KEY>`` per row, placed by ``transform`` (row ``i`` at
    ``16 i`` under the box's top, plus 8), so the map dialog can drop the rows of a hidden
    layer and restack the rest from the box's top. The box (``legend-box``) fits every row;
    the dialog resizes it to the rows it keeps (never larger). Returns the markup and that box
    (x0, y0, x1, y1), which every label keeps clear of."""
    bw, bh = _legend_size(rows)
    bx, by = float(round(bx)), float(round(by))
    lx, ly = bx + 8, by + 8
    parts = ['<g id="legend" font-family="sans-serif" font-size="10" fill="#cdd6db">',
             f'<rect class="legend-box" x="{bx:.0f}" y="{by:.0f}" width="{bw:.0f}" '
             f'height="{bh:.0f}" rx="4" fill="#0a0a12" fill-opacity="0.75" stroke="#2a2a38"/>']
    for i, (layer, swatch, label) in enumerate(rows):
        parts.append(f'<g class="legend-row" data-layer="{layer}" transform="translate({lx:.0f} {ly + i * 16:.0f})">'
                     f'{swatch}<text x="16" y="9">{_esc(label)}</text></g>')
    parts.append("</g>")
    return "".join(parts), (bx, by, bx + bw, by + bh)


# The key's clearance (step 375, S-375-Req-1): pixels kept between it and anything it must
# not cover, and between it and the map's edges (8 at the sides, 6 at the top and bottom, as
# the key has always sat top right).
_KEY_GAP = 4.0
_KEY_SIDE, _KEY_END = 8.0, 6.0


def _segments_hit(segs: np.ndarray, box) -> bool:
    """Whether any segment (rows x1, y1, x2, y2, half width) comes within its half width of
    ``box`` (x0, y0, x1, y1): the box grown by it, clipped against each (Liang-Barsky)."""
    if not len(segs):
        return False
    x1, y1, x2, y2, hw = segs.T
    bx0, by0, bx1, by1 = box[0] - hw, box[1] - hw, box[2] + hw, box[3] + hw
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = np.zeros(len(segs)), np.ones(len(segs))
    ok = np.ones(len(segs), dtype=bool)
    for p, q in ((-dx, x1 - bx0), (dx, bx1 - x1), (-dy, y1 - by0), (dy, by1 - y1)):
        flat = p == 0
        ok &= ~(flat & (q < 0))
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(flat, 0.0, q / np.where(flat, 1.0, p))
        t0 = np.where(~flat & (p < 0), np.maximum(t0, r), t0)
        t1 = np.where(~flat & (p > 0), np.minimum(t1, r), t1)
    return bool((ok & (t0 <= t1)).any())


def _key_clear(box, boxes, segs) -> bool:
    """Whether the key's ``box``, grown by ``_KEY_GAP``, covers none of ``boxes`` and comes
    near none of ``segs`` (``_segments_hit``)."""
    g = (box[0] - _KEY_GAP, box[1] - _KEY_GAP, box[2] + _KEY_GAP, box[3] + _KEY_GAP)
    o = np.asarray(boxes, dtype=float).reshape(-1, 4)
    if ((g[0] < o[:, 2]) & (o[:, 0] < g[2]) & (g[1] < o[:, 3]) & (o[:, 1] < g[3])).any():
        return False
    return not _segments_hit(segs, g)


# How far apart (pixels) the spots the key tries along the map's edges are.
_KEY_STEP = 8.0


def _key_spot(bw: float, bh: float, w: float, h: float, boxes, segs) -> Optional[Tuple[float, float]]:
    """Where the key goes on a ``w`` by ``h`` map (step 375, S-375-Req-1): the first corner,
    top right (where it always sat), top left, bottom right, bottom left, whose box clears
    every room, corridor and label (``boxes``, ``segs``: ``_key_clear``); else the first spot
    ``_KEY_STEP`` apart along the right edge, the left, the top and the bottom (each from its
    top or right end) that does. None when none is."""
    x0, x1 = _KEY_SIDE, float(round(w - bw - _KEY_SIDE))
    y0, y1 = _KEY_END, float(round(h - bh - _KEY_END))
    if x1 < x0 or y1 < y0:
        return None
    down = [y0 + _KEY_STEP * i for i in range(1, int((y1 - y0) // _KEY_STEP) + 1)]
    left = [x1 - _KEY_STEP * i for i in range(1, int((x1 - x0) // _KEY_STEP) + 1)]
    spots = ([(x1, y0), (x0, y0), (x1, y1), (x0, y1)] + [(x1, y) for y in down] + [(x0, y) for y in down]
             + [(x, y0) for x in left] + [(x, y1) for x in left])
    for bx, by in spots:
        if _key_clear((bx, by, bx + bw, by + bh), boxes, segs):
            return float(bx), float(by)
    return None


def _key_obstacles(spec: ZoneSpec, px, py, scale: float, outline, ways_in, sites, drops):
    """What the layered map's key must not cover but its labels (step 375): each room's box
    (the box round its walls), the gates' and drops' marks, as boxes; and, as segments with a
    half width, each corridor along its built route at its full width (and, without walls,
    the straight line the map draws it as), the traced walls, the ways in, and the Sites'
    Footprints. Returns (boxes, segments array (x1, y1, x2, y2, half width))."""
    boxes: List[Tuple[float, float, float, float]] = []
    segs: List[Tuple[float, float, float, float, float]] = []

    def path(points, hw: float) -> None:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            segs.append((ax, ay, bx, by, hw))

    rooms_by_id = {r.id: r for r in spec.rooms}
    for r in spec.rooms:
        pts = [(px(x), py(y)) for loop in _room_loops(r) for x, y in loop]
        boxes.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)))
    for c in spec.corridors:
        cw = c.width * scale
        route = [(px(x), py(y)) for x, y in corridor_path(c, rooms_by_id, tunnel_for(c, spec))]
        # Its real width, or the widest line a layer draws along it (a Threshold's).
        path(route, max(cw / 2, (max(1.0, cw * 0.25) * 2.5 + 1) / 2))
        if outline is None:
            path([(px(c.from_x), py(c.from_y)), (px(c.to_x), py(c.to_y))], (max(2.0, cw) * 1.5 + 2) / 2)
    if outline is not None:
        for pl in outline.polylines:
            path([(px(x), py(y)) for x, y, _z in pl.points], 1.5)
    for way in ways_in:
        path([(px(way["apron_centre"][0]), py(way["apron_centre"][1])),
              (px(way["mouth"]["centre"][0]), py(way["mouth"]["centre"][1]))], 16.0)
    if sites:
        for fp in sites.footprints:
            pts = [(px(p[0]), py(p[1])) for p in fp.points]
            path(pts + pts[:1], 1.5)
        for lab in sites.labels:
            boxes.append((px(lab.x) - 6, py(lab.y) - 6, px(lab.x) + 6, py(lab.y) + 6))
    for g in spec.gates:
        for x, y in ((g.lock_x, g.lock_y), (g.key_x, g.key_y)):
            boxes.append((px(x) - 7, py(y) - 7, px(x) + 7, py(y) + 7))
        path([(px(g.key_x), py(g.key_y)), (px(g.lock_x), py(g.lock_y))], 0.6)
    for c in drops:
        for x, y in ((c.from_x, c.from_y), (c.to_x, c.to_y)):
            boxes.append((px(x) - 6, py(y) - 6, px(x) + 6, py(y) + 6))
    return boxes, np.asarray(segs, dtype=float).reshape(-1, 5)


def _key_margin(bw: float, bh: float, w: float, h: float, boxes, segs) -> Tuple[float, float, float, float]:
    """The key's spot outside the drawn zone, and the map's size grown to hold it (step 375):
    right of everything drawn (``boxes``, ``segs``), at the top. Returns (x, y, w, h)."""
    right = max([b[2] for b in boxes] + ([float((np.maximum(segs[:, 0], segs[:, 2]) + segs[:, 4]).max())]
                                         if len(segs) else []), default=0.0)
    bx = float(math.ceil(right + _KEY_GAP + 1))
    return bx, _KEY_END, max(w, bx + bw + _KEY_SIDE), max(h, _KEY_END * 2 + bh)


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
