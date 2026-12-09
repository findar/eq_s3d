"""
generators/eqmap.py
-------------------
EverQuest in-client map files (``maps/<name>.txt``): the coordinate
convention, the Grounding_Check that proves it against stock RoF2 zones, the
record formatter, the parser and the writer (M2 Requirements 4, 5.2, 6).

The map convention is **negate + swap**: map ``(mx, my, mz) = (-y, -x, z)``,
measured against the stock maps of the Reference_Zones (design research
finding 2). It is its own inverse, so ``map_to_world`` is the same formula.

``build_map_file`` turns an outline into one layer per depth band, with the
``Entrance`` / ``Boss`` labels in the band that holds their room's floor.

The grammar (stock files, design research finding 1)::

    L x1, y1, z1, x2, y2, z2, r, g, b
    P x, y, z, r, g, b, size, text

We write the single-space form, 4 decimals, CR LF; the parser accepts any
spacing after commas, integer or decimal coordinates, CR LF or LF and blank
lines, and skips (with its 1-based line number) anything malformed.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Optional

import numpy as np

from core.paths import OutputRoot
from core.pfs import PfsArchive
from core.ter import TerFile

if TYPE_CHECKING:
    from generators.mapgeom import OutlineSet
    from generators.zone_spec import ZoneSpec

# ---------------------------------------------------------------------------
# Convention
# ---------------------------------------------------------------------------

# name -> (swap, sx, sy). A candidate maps map (mx, my) back to world as
# (a, b) = (my, mx) if swap else (mx, my); world (x, y) = (sx * a, sy * b).
CANDIDATES: dict[str, tuple[bool, int, int]] = {
    f"{'swap' if swap else 'keep'}_{'neg' if sx < 0 else 'pos'}_{'neg' if sy < 0 else 'pos'}":
        (swap, sx, sy)
    for swap in (False, True) for sx in (1, -1) for sy in (1, -1)
}
MAP_CONVENTION = "swap_neg_neg"                 # pinned by the Grounding_Check test
REFERENCE_ZONES = ("tutoriala", "bazaar")       # fast default-run zone, slow thorough zone

# A Floor_Face has a unit geometric normal with n_z >= cos 40 deg (glossary).
FLOOR_MIN_NZ = math.cos(math.radians(40.0))
# Wall edges are sampled at no more than this spacing for the Grounding_Check.
SAMPLE_SPACING = 1.0


def world_to_map(x: float, y: float, z: float) -> tuple[float, float, float]:
    """World (TER) coordinates -> EQ map coordinates: ``(-y, -x, z)``."""
    return (-y, -x, z)


def map_to_world(mx: float, my: float, mz: float) -> tuple[float, float, float]:
    """EQ map coordinates -> world: ``(-my, -mx, mz)`` (the same involution)."""
    return (-my, -mx, mz)


def candidate_to_world(name: str, mx: float, my: float) -> tuple[float, float]:
    """Map ``(mx, my)`` back to world XY under candidate ``name``."""
    swap, sx, sy = CANDIDATES[name]
    a, b = (my, mx) if swap else (mx, my)
    return (sx * a, sy * b)


def candidate_to_map(name: str, x: float, y: float) -> tuple[float, float]:
    """World XY -> map ``(mx, my)`` under candidate ``name`` (inverse of
    :func:`candidate_to_world`)."""
    swap, sx, sy = CANDIDATES[name]
    a, b = sx * x, sy * y
    return (b, a) if swap else (a, b)


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

def _check_colour(r: int, g: int, b: int) -> None:
    for c in (r, g, b):
        if isinstance(c, bool) or not isinstance(c, int) or not 0 <= c <= 255:
            raise ValueError(f"colour channel {c!r} is not an int in 0-255")


def _check_finite(*vals: float) -> None:
    for v in vals:
        if not math.isfinite(v):
            raise ValueError(f"coordinate {v!r} is not finite")


@dataclass(frozen=True)
class MapLine:
    x1: float
    y1: float
    z1: float
    x2: float
    y2: float
    z2: float
    r: int
    g: int
    b: int

    def __post_init__(self) -> None:
        _check_finite(self.x1, self.y1, self.z1, self.x2, self.y2, self.z2)
        _check_colour(self.r, self.g, self.b)


@dataclass(frozen=True)
class MapLabel:
    x: float
    y: float
    z: float
    r: int
    g: int
    b: int
    size: int
    text: str

    def __post_init__(self) -> None:
        _check_finite(self.x, self.y, self.z)
        _check_colour(self.r, self.g, self.b)
        if self.size not in (1, 2, 3) or isinstance(self.size, bool):
            raise ValueError(f"label size {self.size!r} not in {{1, 2, 3}}")
        if not self.text:
            raise ValueError("label text is empty")
        # Printable ASCII only: no newline (it would split the record) and no
        # other control character (the parser strips surrounding whitespace).
        if any(not 32 <= ord(ch) <= 126 for ch in self.text):
            raise ValueError(f"label text {self.text!r} is not printable ASCII")


@dataclass
class MapLayer:
    index: int                    # 0 = <name>.txt, 1..3 = <name>_N.txt
    lines: list[MapLine] = field(default_factory=list)
    labels: list[MapLabel] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not 0 <= self.index <= 3:
            raise ValueError(f"layer index {self.index} not in 0-3")


_SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]+$")


@dataclass
class MapFile:
    name: str                     # Build_Name
    layers: list[MapLayer]        # 1..4, coordinates already in map convention

    def __post_init__(self) -> None:
        if not _SAFE_NAME.match(self.name) or self.name in (".", ".."):
            raise ValueError(f"map name {self.name!r} is not a plain file stem")
        if not 1 <= len(self.layers) <= 4:
            raise ValueError(f"{len(self.layers)} layers; expected 1-4")
        idx = [l.index for l in self.layers]
        if len(set(idx)) != len(idx) or 0 not in idx:
            raise ValueError(f"layer indices {idx} must be distinct and include 0")

    def filename(self, index: int) -> str:
        return f"{self.name}.txt" if index == 0 else f"{self.name}_{index}.txt"


@dataclass
class ParseResult:
    layer: MapLayer
    skipped: list[int]            # 1-based line numbers of malformed lines
    # 1-based line numbers of well-formed ``P`` records with empty text. Stock
    # kael.txt ships one; there is nothing to show, so it is dropped without
    # counting as malformed (Req 6.4: stock files parse with zero skipped).
    empty_labels: list[int] = field(default_factory=list)

    @property
    def skipped_count(self) -> int:
        return len(self.skipped)


@dataclass
class GroundingResult:
    medians_3d: dict[str, float]
    medians_xy: dict[str, float]
    chosen: str
    ratio: float                  # chosen / runner-up (3D)
    endpoints: int


# ---------------------------------------------------------------------------
# Format
# ---------------------------------------------------------------------------

def _fmt(v: float) -> str:
    s = f"{v:.4f}"
    return "0.0000" if s == "-0.0000" else s


def format_map_layer(layer: MapLayer) -> str:
    """The layer as map-file text: ``L`` records then ``P`` records, single
    spaces, 4 decimals, every line terminated by CR LF."""
    out: list[str] = []
    for l in layer.lines:
        out.append(
            f"L {_fmt(l.x1)}, {_fmt(l.y1)}, {_fmt(l.z1)}, "
            f"{_fmt(l.x2)}, {_fmt(l.y2)}, {_fmt(l.z2)}, {l.r}, {l.g}, {l.b}"
        )
    for p in layer.labels:
        out.append(
            f"P {_fmt(p.x)}, {_fmt(p.y)}, {_fmt(p.z)}, "
            f"{p.r}, {p.g}, {p.b}, {p.size}, {p.text.replace(' ', '_')}"
        )
    return "".join(s + "\r\n" for s in out)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

# Line colour by band offset from the Main_Band (DepthBand.offset), walls and
# ledges alike (Decision 6): black for the Main_Band, stock-map shades above
# and below.
BAND_COLOURS: dict[int, tuple[int, int, int]] = {
    0: (0, 0, 0),
    +1: (150, 100, 0), +2: (127, 64, 0), +3: (100, 50, 0),
    -1: (0, 0, 240), -2: (0, 0, 127), -3: (0, 127, 0),
}
ENTRANCE_COLOUR = (0, 160, 0)
BOSS_COLOUR = (200, 0, 0)
LABEL_SIZE = 2
LABEL_LIFT = 2.0              # labels sit this far above the room's floor


def _map_point(x: float, y: float, z: float) -> tuple[float, float, float]:
    # ``+ 0.0`` turns -0.0 into 0.0 so equal inputs give equal records.
    return tuple(v + 0.0 for v in world_to_map(x, y, z))


# ---------------------------------------------------------------------------
# Sites (wilderness POIs step 10)
# ---------------------------------------------------------------------------

SITE_COLOUR = (160, 82, 45)   # sienna: Footprint lines and Site labels


@dataclass(frozen=True)
class SiteFootprint:
    """One placed Structure's Footprint: the plan hull of its collidable
    triangles as placed in the ZON (what the Footprint gate judged), at the
    ground height of its ZON object."""
    name: str                                  # ZON object (site_NNNN)
    z: float
    points: tuple[tuple[float, float], ...]    # world plan hull, counter-clockwise


@dataclass(frozen=True)
class SiteLabel:
    """One Site's label at its centre: ``"<Inhabitant> <kind>"``."""
    text: str
    x: float
    y: float
    z: float


ZONELINE_COLOUR = (0, 160, 220)   # sky blue: a zone line drawn at its wall (S-326)
ZONELINE_TEXT = "Zone line"


@dataclass(frozen=True)
class ZoneLineMark:
    """One zone line as the maps draw it (S-326): the stretch of its invisible wall the
    gap's ``ATP`` gate spans, at the gap's ground height."""
    wall: str                                  # the wall's id (wall_<side>_<seg>)
    x0: float
    y0: float
    x1: float
    y1: float
    z: float


@dataclass(frozen=True)
class SiteMarks:
    """What the maps draw for a build's Sites (both the EQ map and the SVG), and its zone
    lines at their walls (S-326)."""
    footprints: tuple[SiteFootprint, ...] = ()
    labels: tuple[SiteLabel, ...] = ()
    zonelines: tuple[ZoneLineMark, ...] = ()

    def __bool__(self) -> bool:
        return bool(self.footprints or self.labels or self.zonelines)


def zoneline_marks(sidecar: dict) -> tuple[ZoneLineMark, ...]:
    """Each zone line at its wall (S-326), from the sidecar: every ``invisible_walls`` entry
    of ``edge_type`` ``zoneline``, cut to the span along it of the zone line's region (its
    ``region_intent`` box on the same side), at the median ground height under that span."""
    walls = [w for w in sidecar.get("invisible_walls") or [] if w.get("edge_type") == "zoneline"]
    boxes = {r["region_id"]: r for r in sidecar.get("region_intent") or []
             if r.get("kind") == "zoneline"}
    out = []
    for w in walls:
        pts = np.asarray(w["points"], dtype=np.float64)
        if len(pts) < 2:
            continue
        along = 1 if abs(pts[-1, 0] - pts[0, 0]) < abs(pts[-1, 1] - pts[0, 1]) else 0
        lo, hi = pts[:, along].min(), pts[:, along].max()
        box = next((b for rid, b in sorted(boxes.items())
                    if rid.split("_")[1:2] == [w["side"]]), None)
        if box is not None:
            lo = max(lo, float(box["min_xy"][along]))
            hi = min(hi, float(box["max_xy"][along]))
            if hi <= lo:
                continue
        under = pts[(pts[:, along] >= lo) & (pts[:, along] <= hi)]
        z = float(np.median((under if len(under) else pts)[:, 2]))
        at = float(pts[0, 1 - along])
        (x0, y0), (x1, y1) = (((at, lo), (at, hi)) if along == 1 else ((lo, at), (hi, at)))
        out.append(ZoneLineMark(w["id"], x0, y0, x1, y1, z))
    return tuple(out)


def site_marks(eqg_path: Path | str, sidecar: dict) -> Optional[SiteMarks]:
    """The Sites of a built zone, from what the build wrote: Footprints from
    the ``.eqg`` (each ``site_*`` ZON object's collidable triangles, placed by
    ``analyzer.footprints.placed_from_zon``), labels from the sidecar's
    ``sites`` block. ``None`` when the build has no Sites."""
    from types import SimpleNamespace

    from analyzer.footprints import _hull, placed_from_zon, world_triangles
    from core.zon import ZonFile

    zonelines = zoneline_marks(sidecar)
    block = sidecar.get("sites") or {}
    sites = block.get("sites") or []
    if not sites:
        return SiteMarks(zonelines=zonelines) if zonelines else None
    labels = tuple(SiteLabel(f"{s['inhabitant'].capitalize()} {s['kind']}",
                             float(s["x"]), float(s["y"]), float(s["z"])) for s in sites)
    arc = PfsArchive.from_file(Path(eqg_path))
    zon_name = next(f for f in arc.list_files() if f.lower().endswith(".zon"))
    zon = ZonFile.from_bytes(arc.get(zon_name))
    objs = [o for o in zon.objects if o.name.lower().startswith("site_")]
    wanted = {zon.models[o.model_id] for o in objs}
    models = {f: TerFile.from_bytes(arc.get(f), name=f) for f in wanted}
    footprints = []
    for p in placed_from_zon(SimpleNamespace(objects=objs, models=zon.models), models):
        tri = world_triangles(p)
        if not len(tri):
            continue
        hull = _hull(tri[..., :2].reshape(-1, 2))
        footprints.append(SiteFootprint(p.name, float(p.z),
                                        tuple((float(x), float(y)) for x, y in hull)))
    return SiteMarks(tuple(footprints), labels, zonelines)


# ---------------------------------------------------------------------------
# Props (room-decor step 11, Req 10.4)
# ---------------------------------------------------------------------------

PROP_COLOUR = (120, 80, 150)  # muted purple: floor Props' Footprint lines
#: How far (u) a ZON object may sit from its sidecar row and still be that Prop
#: (the ZON stores float32; the sidecar rounds to 3 decimals).
PROP_MATCH = 0.05


@dataclass(frozen=True)
class PropFootprint:
    """One floor Prop's Footprint: the plan hull of its model's triangles as
    placed in the ZON, at the height of its ZON object."""
    name: str                                  # ZON object (decor_NNNN)
    kind: str
    z: float
    points: tuple[tuple[float, float], ...]    # world plan hull, counter-clockwise


@dataclass(frozen=True)
class PropMarks:
    """What the maps draw for a build's Props: floor Props' Footprints, and
    every Prop's plan position and Mount (the web map's dots)."""
    footprints: tuple[PropFootprint, ...] = ()
    points: tuple[tuple[float, float, float, str], ...] = ()   # (x, y, z, mount)

    def __bool__(self) -> bool:
        return bool(self.footprints or self.points)


def _sidecar_props(sidecar: dict) -> list:
    rows = []
    for room in sidecar.get("rooms") or []:
        rows.extend(room.get("props") or [])
    for corridor in sidecar.get("corridors") or []:
        rows.extend(corridor.get("props") or [])   # corridor lights (world-sockets task 14)
    for site in (sidecar.get("sites") or {}).get("sites") or []:
        rows.extend(site.get("props") or [])   # Site Props (task 20)
    return rows


def prop_marks(eqg_path: Path | str, sidecar: dict) -> Optional[PropMarks]:
    """The Props of a built zone, from what the build wrote: each ``decor_*``
    ZON object in the ``.eqg``, its Mount and kind from the sidecar row at its
    position (rooms' ``props``). Floor Props get a Footprint, the plan hull of
    their model's triangles placed as the client places them. ``None`` when
    the build has no Props."""
    from types import SimpleNamespace

    import numpy as np

    from analyzer.footprints import _hull, placed_from_zon, world_triangles
    from core.zon import ZonFile

    rows = _sidecar_props(sidecar)
    if not rows:
        return None
    at = np.array([[float(r["x"]), float(r["y"]), float(r["z"])] for r in rows], dtype=np.float64)
    arc = PfsArchive.from_file(Path(eqg_path))
    zon_name = next(f for f in arc.list_files() if f.lower().endswith(".zon"))
    zon = ZonFile.from_bytes(arc.get(zon_name))
    objs = [o for o in zon.objects if o.name.lower().startswith("decor_")]
    if not objs:
        return None
    wanted = {zon.models[o.model_id] for o in objs}
    models = {f: TerFile.from_bytes(arc.get(f), name=f) for f in wanted}
    footprints, points = [], []
    for p in placed_from_zon(SimpleNamespace(objects=objs, models=zon.models), models):
        d = np.abs(at - (p.x, p.y, p.z)).max(axis=1)
        k = int(d.argmin())
        if d[k] > PROP_MATCH:
            continue                                  # not a Prop the sidecar lists
        row = rows[k]
        mount = str(row.get("mount", ""))
        points.append((float(p.x), float(p.y), float(p.z), mount))
        if mount != "floor":
            continue
        tri = world_triangles(p, _triangles(p.model))
        if not len(tri):
            continue
        hull = _hull(tri[..., :2].reshape(-1, 2))
        if len(hull) < 3:
            continue
        footprints.append(PropFootprint(p.name, str(row.get("kind", "")), float(p.z),
                                        tuple((float(x), float(y)) for x, y in hull)))
    return PropMarks(tuple(footprints), tuple(points))


# ---------------------------------------------------------------------------
# Stairs (step 90, S-90-Req-1)
# ---------------------------------------------------------------------------

STAIR_COLOUR = (0, 110, 140)  # teal: one label per stair, naming its shape
STAIR_LABEL_SIZE = 1          # smaller than Entrance / Boss
#: How each stair shape (``builder.stair_shape``) reads in the client's map
#: window: stock labels are capitalised words joined by ``_`` (``to_Icewell_Keep``).
STAIR_TEXT = {"straight": "Stair", "switchback": "Switchback", "tower": "Stair_tower",
              "spiral": "Spiral_stair", "water_column": "Water_column", "pit": "Pit_ramp", "ladder": "Ladder"}


@dataclass(frozen=True)
class StairMark:
    """One stair's map point: its shape (``builder.stair_shape``) at its
    stairwell's centre (a Switchback, spiral or water column), else its carry
    leg's middle (a straight stair), else the corridor's; at the height
    halfway up it (``z``). ``z_lo`` / ``z_hi`` are its foot and head heights
    (the layers it crosses, step 102); ``flights`` / ``landings`` are
    ``stair_shape``'s."""
    corridor: str
    shape: str
    x: float
    y: float
    z: float
    z_lo: float = 0.0
    z_hi: float = 0.0
    flights: int = 0
    landings: int = 0


def stair_marks(spec: "ZoneSpec") -> list[StairMark]:
    """Every stair of ``spec`` in corridor order: the one stair finder both
    maps use (the layered map's Stairs layer, ``mapview._stair_labels``, and
    the client map, ``build_map_file``)."""
    from generators.builder import stair_shape
    from generators.geometry import stair_layout

    rooms = {r.id: r for r in spec.rooms}
    out = []
    for c in spec.corridors:
        shape = stair_shape(c, rooms)
        if shape is None:
            continue
        name, _risers, flights, landings = shape
        lay = stair_layout(c, rooms) if c.steps < 0 else None
        if lay is not None and lay.stairwell is not None and name != "straight":
            x0, y0, x1, y1 = lay.stairwell
            x, y = (x0 + x1) / 2, (y0 + y1) / 2
        elif lay is not None:
            x, y = (lay.start[0] + lay.end[0]) / 2, (lay.start[1] + lay.end[1]) / 2
        else:
            x, y = (c.from_x + c.to_x) / 2, (c.from_y + c.to_y) / 2
        lo, hi = sorted((float(c.from_z), float(c.to_z)))
        out.append(StairMark(c.id, name, float(x), float(y), (c.from_z + c.to_z) / 2,
                             lo, hi, int(flights), int(landings)))
    return out


def stair_layers(mark: StairMark, bands) -> list[tuple[int, float]]:
    """``(band index, label height)`` for every depth band ``mark``'s run
    crosses (step 102, S-102-Req-1), in band order: a band crosses when some
    height in ``[z_lo, z_hi]`` is in it (``DepthBand.contains``). The height
    is the middle of the run's part in that band, so a stair inside one band
    keeps its mid height. Empty when no band holds any of it."""
    out = []
    for b in bands:
        if b.z_lo <= mark.z_hi and mark.z_lo < b.z_hi:
            lo, hi = max(mark.z_lo, b.z_lo), min(mark.z_hi, b.z_hi)
            out.append((b.index, (lo + hi) / 2))
    return out


# ---------------------------------------------------------------------------
# Zone-in (step 364, S-364-Req-1)
# ---------------------------------------------------------------------------

#: Stock maps mark a zone line with a black, size 3 label of capitalised words joined by
#: ``_`` (230 of the 241 ``to_<Zone>`` labels in the RoF2 install's maps). A generated
#: zone has no neighbour to name, so its zone-in reads ``Zone_in``.
ZONE_IN_COLOUR = (0, 0, 0)
ZONE_IN_SIZE = 3
ZONE_IN_TEXT = "Zone_in"


@dataclass(frozen=True)
class ZoneInMark:
    """The zone-in (step 346's safe point, at the entryway's dead end) as both maps mark it:
    its plan point and its floor's height (the safe point stands 5 u over it)."""
    corridor: str
    x: float
    y: float
    floor: float


def zone_in_mark(spec: "ZoneSpec") -> Optional[ZoneInMark]:
    """The zone-in both maps mark (the layered map's Way in layer, ``mapview._zone_in_marks``,
    and the client map, ``build_map_file``): the spec's safe point, where it has an entryway
    (step 346); None for a zone without one (a city, an outdoor dungeon, a wilderness)."""
    from generators.layout import entryway_of
    cor = entryway_of(spec)
    if cor is None:
        return None
    x, y, z = (float(v) for v in spec.safe_point)
    return ZoneInMark(cor.id, x, y, z - 5.0)


def _band_of(bands, z: float) -> int:
    return next((b.index for b in bands if b.contains(z)), 0)


def build_map_file(outline: "OutlineSet", spec: "ZoneSpec", name: str,
                   sites: Optional[SiteMarks] = None,
                   props: Optional[PropMarks] = None) -> MapFile:
    """The EQ map of ``outline``: layer ``band.index`` per depth band (0 =
    Main_Band), one ``L`` per consecutive polyline point pair in the band's
    colour, plus an ``Entrance`` label for the entrance room and a ``Boss``
    label per climax room, each in the band holding its room's floor.

    ``sites`` (wilderness / outdoor dungeon) adds each Structure's Footprint
    as a closed loop of ``L`` lines and a label at each Site, in
    ``SITE_COLOUR``, in the band holding their ground, and each zone line (S-326) as a
    line along its wall over the gate's span with a ``Zone line`` label, in
    ``ZONELINE_COLOUR``.

    ``props`` (room-decor Req 10.4) adds each floor Prop's Footprint as a
    closed loop of ``L`` lines in ``PROP_COLOUR``, in the band holding it.

    A hidden wall (step 329) gets its room's wall line straight across its doorway (both of a
    back door's, step 340), in the colour of the band holding its floor, so the map keeps the
    secret.

    Every stair (step 90) gets a label naming its shape (``STAIR_TEXT``) in
    ``STAIR_COLOUR``, size ``STAIR_LABEL_SIZE``, at its ``stair_marks`` point,
    in every band its run crosses (step 102, ``stair_layers``), each lifted
    ``LABEL_LIFT`` over the middle of the run's part in that band (else one
    label at its mid height in the Main_Band).

    The zone-in (step 364, ``zone_in_mark``) gets a ``Zone_in`` label at the safe point, as
    stock maps mark their zone lines (``ZONE_IN_COLOUR``, size ``ZONE_IN_SIZE``), lifted
    ``LABEL_LIFT`` over the entryway's floor in the band holding it."""
    bands = sorted(outline.bands, key=lambda b: b.index)
    layers = {b.index: MapLayer(b.index) for b in bands}
    colour = {b.index: BAND_COLOURS[b.offset] for b in bands}
    for pl in outline.polylines:
        layer = layers[pl.band]
        r, g, b = colour[pl.band]
        for p, q in zip(pl.points, pl.points[1:]):
            layer.lines.append(MapLine(*_map_point(*p), *_map_point(*q), r, g, b))

    for room in spec.rooms:
        if room.role == "entrance":
            text, rgb = "Entrance", ENTRANCE_COLOUR
        elif room.role == "climax":
            text, rgb = "Boss", BOSS_COLOUR
        else:
            continue
        z = room.floor_z
        band = next((b.index for b in bands if b.contains(z)), 0)
        x, y, mz = _map_point(room.center_x, room.center_y, z + LABEL_LIFT)
        layers[band].labels.append(MapLabel(x, y, mz, *rgb, LABEL_SIZE, text))

    main = next((b.index for b in bands if b.offset == 0), bands[0].index)
    # A hidden wall (step 329) keeps its secret: the wall's line runs straight across its
    # doorway, as stock's maps draw it across 113 of 120 walkable panels (the S-325 survey).
    # A back door's two panels (step 340, ``hidden_ends``) each keep theirs.
    from generators.geometry import hidden_ends, hidden_line
    for cor in spec.corridors:
        for end in hidden_ends(cor):
            line = hidden_line(cor, spec, end)
            if line is None:
                continue
            (ax, ay), (bx, by), floor, _top = line
            index = _band_of(bands, floor)
            layer = layers.get(index, layers[main])
            r, g, b = colour.get(index, colour[main])
            layer.lines.append(MapLine(*_map_point(ax, ay, floor), *_map_point(bx, by, floor), r, g, b))
    for st in stair_marks(spec):
        for index, z in stair_layers(st, bands) or [(main, st.z)]:
            x, y, mz = _map_point(st.x, st.y, z + LABEL_LIFT)
            layers[index].labels.append(MapLabel(x, y, mz, *STAIR_COLOUR, STAIR_LABEL_SIZE,
                                                 STAIR_TEXT[st.shape]))
    zone_in = zone_in_mark(spec)
    if zone_in is not None:
        index = _band_of(bands, zone_in.floor)
        x, y, mz = _map_point(zone_in.x, zone_in.y, zone_in.floor + LABEL_LIFT)
        layers.get(index, layers[main]).labels.append(
            MapLabel(x, y, mz, *ZONE_IN_COLOUR, ZONE_IN_SIZE, ZONE_IN_TEXT))

    if sites:
        main = next((b.index for b in bands if b.offset == 0), bands[0].index)
        for fp in sites.footprints:
            layer = layers.get(_band_of(bands, fp.z), layers[main])
            pts = list(fp.points)
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                layer.lines.append(MapLine(*_map_point(x0, y0, fp.z),
                                           *_map_point(x1, y1, fp.z), *SITE_COLOUR))
        for lab in sites.labels:
            layer = layers.get(_band_of(bands, lab.z), layers[main])
            x, y, mz = _map_point(lab.x, lab.y, lab.z + LABEL_LIFT)
            layer.labels.append(MapLabel(x, y, mz, *SITE_COLOUR, LABEL_SIZE, lab.text))
        for zl in sites.zonelines:
            layer = layers.get(_band_of(bands, zl.z), layers[main])
            layer.lines.append(MapLine(*_map_point(zl.x0, zl.y0, zl.z),
                                       *_map_point(zl.x1, zl.y1, zl.z), *ZONELINE_COLOUR))
            x, y, mz = _map_point(0.5 * (zl.x0 + zl.x1), 0.5 * (zl.y0 + zl.y1), zl.z + LABEL_LIFT)
            layer.labels.append(MapLabel(x, y, mz, *ZONELINE_COLOUR, LABEL_SIZE, ZONELINE_TEXT))
    if props:
        main = next((b.index for b in bands if b.offset == 0), bands[0].index)
        for fp in props.footprints:
            layer = layers.get(_band_of(bands, fp.z), layers[main])
            pts = list(fp.points)
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                layer.lines.append(MapLine(*_map_point(x0, y0, fp.z),
                                           *_map_point(x1, y1, fp.z), *PROP_COLOUR))
    return MapFile(name, [layers[b.index] for b in bands])


# ---------------------------------------------------------------------------
# Parse
# ---------------------------------------------------------------------------

_FLOAT = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$")
_INT = re.compile(r"^[+-]?\d+$")


def _num(s: str) -> float:
    s = s.strip()
    if not _FLOAT.match(s):
        raise ValueError(f"not a number: {s!r}")
    return float(s)


def _int(s: str) -> int:
    s = s.strip()
    if not _INT.match(s):
        raise ValueError(f"not an integer: {s!r}")
    return int(s)


def _parse_record(line: str) -> MapLine | MapLabel | None:
    kind, rest = line[0], line[1:]
    if kind == "L":
        f = rest.split(",")
        if len(f) != 9:
            raise ValueError(f"L record has {len(f)} fields")
        return MapLine(*(_num(v) for v in f[:6]), *(_int(v) for v in f[6:]))
    if kind == "P":
        f = rest.split(",", 7)
        if len(f) != 8:
            raise ValueError(f"P record has {len(f)} fields")
        nums = [_num(v) for v in f[:3]] + [_int(v) for v in f[3:7]]
        text = f[7].strip()
        if not text:
            MapLabel(*nums, "_")    # still validate colour and size
            return None
        return MapLabel(*nums, text)
    raise ValueError(f"unknown record {kind!r}")


def parse_map_layer(text: str, index: int = 0) -> ParseResult:
    """Parse map-file text into a layer. Never raises on content: a malformed
    non-blank line is skipped and its 1-based number recorded. A well-formed
    label with empty text is dropped and listed in ``empty_labels``."""
    layer = MapLayer(index)
    skipped: list[int] = []
    empty: list[int] = []
    for n, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        try:
            rec = _parse_record(line)
        except ValueError:
            skipped.append(n)
            continue
        if rec is None:
            empty.append(n)
            continue
        (layer.lines if isinstance(rec, MapLine) else layer.labels).append(rec)
    return ParseResult(layer, skipped, empty)


# ---------------------------------------------------------------------------
# Write
# ---------------------------------------------------------------------------

def write_map_files(mf: MapFile, maps_dir: Path, root: OutputRoot) -> list[Path]:
    """Write each layer of ``mf`` into ``maps_dir`` (confined to ``root``) as
    ASCII; return the written paths in layer order."""
    paths = []
    for layer in sorted(mf.layers, key=lambda l: l.index):
        data = format_map_layer(layer).encode("ascii")
        paths.append(root.write_bytes(str(Path(maps_dir) / mf.filename(layer.index)), data))
    return paths


# ---------------------------------------------------------------------------
# Grounding_Check
# ---------------------------------------------------------------------------

def _triangles(ter: TerFile) -> np.ndarray:
    """Every triangle of ``ter`` (F, 3, 3), read as whole columns (``TerFile.column``)."""
    v = np.stack([ter.column(c) for c in ("x", "y", "z")], axis=1).reshape(-1, 3)
    f = np.stack([ter.column(c) for c in ("v1", "v2", "v3")], axis=1).reshape(-1, 3)
    return v[f]


def _wall_samples(ter: TerFile, spacing: float = SAMPLE_SPACING) -> np.ndarray:
    """Points every <= ``spacing`` u along the edges of the TER's
    non-Floor_Faces (degenerate faces skipped)."""
    tri = _triangles(ter)
    if len(tri) == 0:
        return np.zeros((0, 3))
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ok = ln > 1e-12
    nz = np.zeros(len(tri))
    nz[ok] = n[ok, 2] / ln[ok]
    walls = tri[ok & (nz < FLOOR_MIN_NZ)]
    if len(walls) == 0:
        return np.zeros((0, 3))
    a = np.concatenate([walls[:, 0], walls[:, 1], walls[:, 2]])
    b = np.concatenate([walls[:, 1], walls[:, 2], walls[:, 0]])
    # Shared edges sample twice; harmless for a nearest-point query.
    counts = np.ceil(np.linalg.norm(b - a, axis=1) / spacing).astype(np.int64) + 1
    seg = np.repeat(np.arange(len(a)), counts)
    starts = np.cumsum(counts) - counts
    t = (np.arange(counts.sum()) - np.repeat(starts, counts)) / np.repeat(np.maximum(counts - 1, 1), counts)
    return a[seg] + (b[seg] - a[seg]) * t[:, None]


def ground_convention(ter: TerFile, layer: MapLayer) -> GroundingResult:
    """Score the 8 sign/swap candidates: median 3D (and XY) distance from the
    layer's line endpoints, converted back to world with each candidate and Z
    unchanged, to the nearest sampled non-Floor_Face edge of ``ter``."""
    from scipy.spatial import cKDTree

    walls = _wall_samples(ter)
    if len(walls) == 0:
        raise ValueError("TER has no non-Floor_Face to ground against")
    ends = [(l.x1, l.y1, l.z1) for l in layer.lines if (l.x1, l.y1, l.z1) != (l.x2, l.y2, l.z2)]
    ends += [(l.x2, l.y2, l.z2) for l in layer.lines if (l.x1, l.y1, l.z1) != (l.x2, l.y2, l.z2)]
    if not ends:
        raise ValueError("map layer has no non-degenerate line to ground with")
    e = np.array(ends, dtype=np.float64)
    tree3, tree2 = cKDTree(walls), cKDTree(walls[:, :2])

    med3: dict[str, float] = {}
    medxy: dict[str, float] = {}
    for name, (swap, sx, sy) in CANDIDATES.items():
        a, b = (e[:, 1], e[:, 0]) if swap else (e[:, 0], e[:, 1])
        pts = np.column_stack([sx * a, sy * b, e[:, 2]])
        med3[name] = float(np.median(tree3.query(pts)[0]))
        medxy[name] = float(np.median(tree2.query(pts[:, :2])[0]))

    best, runner = sorted(med3, key=med3.__getitem__)[:2]
    if med3[runner] > 0:
        ratio = med3[best] / med3[runner]
    else:
        ratio = 1.0  # two candidates tie at zero: no separation at all
    return GroundingResult(med3, medxy, best, ratio, len(ends))


def _read_ter(eqg_bytes: bytes, zone: str) -> TerFile:
    arc = PfsArchive.from_bytes(eqg_bytes)
    data = arc.get(f"ter_{zone}.ter") or arc.get(f"{zone}.ter")
    if data is None:
        ters = arc.get_by_extension("ter")
        if not ters:
            raise ValueError(f"no .ter in {zone}.eqg")
        data = ters[0].data
    return TerFile.from_bytes(data, name=zone)


def load_reference(eq_path: Path, zone: str) -> tuple[TerFile, MapLayer]:
    """Read a Reference_Zone's TER and stock map (layer 0) from the EQ
    install through read-only handles; nothing under ``eq_path`` is written.
    Raises ``FileNotFoundError`` when either file is missing."""
    eq_path = Path(eq_path)
    with open(eq_path / f"{zone}.eqg", "rb") as fh:
        eqg = fh.read()
    with open(eq_path / "maps" / f"{zone}.txt", "rb") as fh:
        text = fh.read().decode("latin-1")
    return _read_ter(eqg, zone), parse_map_layer(text).layer
