"""
generators/wilderness/matrix.py
-------------------------------
The Design_Matrix IR: the governing 2D terrain layout for a wilderness zone.

This is roadmap step 1's central data model. Intent resolves to a matrix of
typed *terrain* cells; graph-replacement refines terrain regions; the Noise_Pass
+ Erosion synthesize a heightfield *subordinate* to this matrix. The matrix
owns LAYOUT — where the river runs, where a cliff is, which perimeter edges are
mountain vs zoneline — not surface detail.

Crucially, the matrix carries ONLY frozen-Z constraints and typed cells —
NEVER a per-cell surface height. Per-cell surface height is the job of the
Noise_Pass / Erosion (wave 3); Z is up (EverQuest convention, Req 14.3). This
keeps the layout inspectable and property-testable BEFORE any geometry exists
(Req 2.5) — the design's guard against "a room graph in a grass skin."

See the design's "Component: the Design_Matrix IR" section for the exact shapes.
"""

from __future__ import annotations

import copy
import math
import random
from dataclasses import dataclass, field, replace
from typing import Any, Dict, List, Optional, Tuple

from ai.themes import themes as _theme_files

try:  # numpy is a hard dependency of the terrain path; the matrix is plain data.
    import numpy as np
except Exception:  # pragma: no cover - numpy is pinned in requirements.txt
    np = None  # type: ignore

# ---------------------------------------------------------------------------
# Typed vocabularies (v1 sets)
# ---------------------------------------------------------------------------
# Python's typing.Literal is the design's declared type for these, but the v1
# membership also has to be checkable at runtime (construction post-conditions,
# property tests), so each Literal is mirrored by a frozenset of its members.

try:
    from typing import Literal

    NodeType = Literal[
        "plains", "river", "cliff", "mountain_rim", "lava", "zoneline_gap", "water"
    ]  # Req 2.2 — the v1 Node_Type set
    IntentTag = Literal["playable", "scenic"]  # Req 2.3
    EdgeType = Literal["mountain", "river", "zoneline", "vista"]  # Req 3; vista S-326
except Exception:  # pragma: no cover - Literal exists on every supported Python
    NodeType = str  # type: ignore
    IntentTag = str  # type: ignore
    EdgeType = str  # type: ignore

#: Runtime-checkable membership for the Literal vocabularies above.
NODE_TYPES: frozenset = frozenset(
    {"plains", "river", "cliff", "mountain_rim", "lava", "zoneline_gap", "water"}
)
INTENT_TAGS: frozenset = frozenset({"playable", "scenic"})
EDGE_TYPES: frozenset = frozenset({"mountain", "river", "zoneline", "vista"})

#: How deep a ``vista`` edge's scenery runs into the zone, in matrix cells (S-326): the
#: Karanas plain past its invisible wall. Stock's sides stand with the ground going on
#: past them as scenery, a median 76% of the walkable ground inside (North Karana 71%,
#: about 1100 u of grass past its west and east walls); the S-324 design asks 600 to
#: 1200 u. Four cells build 640 u (``built_cell_size``). A small zone keeps at least
#: half its cells across for play (:func:`vista_cells`).
VISTA_CELLS: int = 4


def vista_cells(n: int) -> int:
    """How many cells deep a ``vista`` edge's scenery runs on a side ``n`` cells across:
    :data:`VISTA_CELLS`, fewer on a small zone so both sides' scenery leaves at least
    half the cells, and at least the perimeter ring."""
    return max(1, min(VISTA_CELLS, n // 4))


# ---------------------------------------------------------------------------
# Cell
# ---------------------------------------------------------------------------
@dataclass
class MatrixCell:
    """One coarse matrix cell.

    Carries exactly one terrain ``node_type`` and exactly one ``intent`` tag
    (Property 1). Frozen cells (river channel, ``zoneline_gap`` floor,
    ``mountain_rim`` ridge target) are masked out of the Noise_Pass (Req 8.2):
    their terrain is set by ``frozen_z``, a single Z CONSTRAINT — not a
    synthesized surface height. ``edge_segment`` identifies which declared
    Edge_Connection a perimeter cell belongs to (``None`` for interior cells).

    ``relief`` is a SOFT base-height offset for a non-frozen cell (a
    :class:`Landform`): positive raises the ground, negative sinks it. Like the
    cliff step it is a target the Noise_Pass, erosion and the walkability relax
    shape freely — not a surface height. It is serialized only when non-zero,
    so matrices without a Landform are unchanged.
    """

    node_type: NodeType
    intent: IntentTag
    frozen: bool = False
    frozen_z: Optional[float] = None
    edge_segment: Optional[int] = None
    relief: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        d = {
            "node_type": self.node_type,
            "intent": self.intent,
            "frozen": self.frozen,
            "frozen_z": self.frozen_z,
            "edge_segment": self.edge_segment,
        }
        if self.relief:
            d["relief"] = self.relief
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MatrixCell":
        return cls(
            node_type=data["node_type"],
            intent=data["intent"],
            frozen=bool(data.get("frozen", False)),
            frozen_z=data.get("frozen_z"),
            edge_segment=data.get("edge_segment"),
            relief=float(data.get("relief", 0.0)),
        )


# ---------------------------------------------------------------------------
# Rim / Edge_Connection
# ---------------------------------------------------------------------------
@dataclass
class EdgeConnection:
    """One user-declared Rim segment (Req 3.1).

    N segments are supported; the four-side N/E/S/W default (Req 3.2) is simply
    ``N=4`` with one segment per side. An undeclared perimeter edge defaults to
    ``"mountain"`` during construction (Req 3.3) — that default is applied by
    the matrix builder (task 2.3), not stored here.
    """

    side: str  # "N" | "E" | "S" | "W" (or a segment span)
    edge_type: EdgeType  # undeclared perimeter -> "mountain" (Req 3.3)

    def to_dict(self) -> Dict[str, Any]:
        return {"side": self.side, "edge_type": self.edge_type}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EdgeConnection":
        return cls(side=data["side"], edge_type=data["edge_type"])


# ---------------------------------------------------------------------------
# POI anchors
# ---------------------------------------------------------------------------
@dataclass
class POIAnchor:
    """A named point of interest in world XY.

    v1 carries Spawn (``is_spawn=True``) and optional spawn clearings. Z is
    sampled from the built surface downstream — the anchor itself holds only XY,
    never a surface height (Z is up; the matrix never stores per-point height).
    """

    name: str
    x: float
    y: float
    is_spawn: bool = False
    intent: IntentTag = "playable"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "is_spawn": self.is_spawn,
            "intent": self.intent,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "POIAnchor":
        return cls(
            name=data["name"],
            x=float(data["x"]),
            y=float(data["y"]),
            is_spawn=bool(data.get("is_spawn", False)),
            intent=data.get("intent", "playable"),
        )


# ---------------------------------------------------------------------------
# Landform (outdoor dungeon, step 5 task 3)
# ---------------------------------------------------------------------------
#: Landform kinds and the sign their relief must carry. A hill is ground a
#: dungeon is dug into (Runnyeye); a pit is a sunken bowl the way in drops
#: through (Blackburrow). Later archetypes add kinds here; synth only ever sees
#: plains cells with a relief offset, so a new kind needs no synth change.
LANDFORM_KINDS: Dict[str, int] = {"hill": 1, "pit": -1}


@dataclass(frozen=True)
class Landform:
    """One raised or sunken region of plains, asked of the matrix by an
    outdoor dungeon.

    ``radius`` is the footprint held at full ``relief`` (the area the dungeon
    needs); ``flank`` is the margin outside it over which the relief tapers to
    nothing. ``approach`` is the side Spawn sits on, facing the Landform; it
    is kept open (no cliff or lava). As a request, ``approach`` may be ``None``
    (the seed picks) and ``centre`` is ignored; the matrix stores the placed
    Landform with both resolved.

    ``scarp`` (a hill only, step 35 task 12): the hill ends on its approach side in a
    sheer face over level ground, the way a stock cliff opening's host does
    (:func:`_place_scarp`). As a request, ``None`` lets the seed draw it
    (``SCARP_SHARE``); the placed Landform says whether it was drawn and fitted.

    ``face`` (step 36 task 2): the least height the scarp's face stands over its foot, for
    a race whose cliff opening is taller than the crown's face (``crown - SCARP_DROP``)
    holds; 0 is the crown's face alone. Read from the plan's race, as the host's size is
    (``outdoor_dungeon.host_for``).
    """

    kind: str
    radius: float
    relief: float
    flank: float
    approach: Optional[str] = None
    centre: Tuple[float, float] = (0.0, 0.0)
    scarp: Optional[bool] = False
    face: float = 0.0

    def __post_init__(self):
        sign = LANDFORM_KINDS.get(self.kind)
        if sign is None:
            raise ValueError(f"unknown landform kind {self.kind!r}")
        if self.relief * sign <= 0:
            raise ValueError(f"a {self.kind} needs relief of sign {sign:+d}")
        if self.radius <= 0 or self.flank < 0:
            raise ValueError("landform radius must be > 0 and flank >= 0")
        if self.approach is not None and self.approach not in DEFAULT_SIDES:
            raise ValueError(f"approach must be one of {DEFAULT_SIDES}")

    def relief_at(self, x: float, y: float) -> float:
        """Target relief at world XY: full inside ``radius``, a smoothstep down
        to zero across ``flank``, zero beyond."""
        d = math.hypot(x - self.centre[0], y - self.centre[1])
        if d <= self.radius:
            return self.relief
        if self.flank <= 0 or d >= self.radius + self.flank:
            return 0.0
        t = 1.0 - (d - self.radius) / self.flank
        return self.relief * t * t * (3.0 - 2.0 * t)

    def to_dict(self) -> Dict[str, Any]:
        d = {"kind": self.kind, "radius": self.radius, "relief": self.relief,
             "flank": self.flank, "approach": self.approach,
             "centre": list(self.centre)}
        # Recorded only when not the default (no scarp), so records without one keep
        # their bytes.
        if self.scarp is not False:
            d["scarp"] = self.scarp
            # Likewise the face: only a scarp's, and only when the race asks one taller.
            if self.face:
                d["face"] = self.face
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Landform":
        scarp = data.get("scarp", False)
        return cls(kind=data["kind"], radius=float(data["radius"]),
                   relief=float(data["relief"]), flank=float(data["flank"]),
                   approach=data.get("approach"),
                   centre=tuple(float(v) for v in data.get("centre", (0.0, 0.0))),
                   scarp=None if scarp is None else bool(scarp),
                   face=float(data.get("face", 0.0)))


#: The outdoor dungeon's default Host_Hill (design finding 4): a footprint of
#: 250 u radius at 120 u of relief, tapering over a 300 u flank — in a 1200 u
#: zone that leaves an open approach on one side and runs into the rim on the
#: other. A 200 u flank came within 0.3 u of the walkable step on the built
#: field (41 seeds x 4 edge sets); 300 u leaves ~2 u of margin.
#: Its scarp is the area's draw (step 35 task 12): ``None``, so each seed draws it.
DEFAULT_HOST_HILL = Landform(kind="hill", radius=250.0, relief=120.0, flank=300.0,
                             scarp=None)
#: How often a host hill draws a scarp (step 35 task 12, archive decision 2): stock rock
#: interiors whose widest way in is a cliff opening against those whose widest is a mouth,
#: 46 / (85 + 46). The two kinds the outdoor dungeon builds; sinkholes and ravines (23, 9)
#: would need ground the hill doesn't have, so they are left out of the share.
SCARP_SHARE: float = 46.0 / (85.0 + 46.0)
#: Synth's coarse height target for a ``cliff`` cell is this plus the cell's relief
#: (``synth._coarse_height_targets``).
SCARP_STEP: float = 120.0
#: The scarp's target over the hill's relief: erosion wears its top down to about the
#: crown behind it (default hill: 101-108 u against the crown's 101-108).
SCARP_RISE: float = 20.0
#: The scarp's frozen top under the crown behind it (each lane's own), so its top blends
#: back into the hill at a walkable slope.
SCARP_DROP: float = 10.0
#: The most relief the foot's cells may keep: the face stands where the flank has run out.
SCARP_FOOT: float = 2.0
#: The least relief, as a share of the hill's, of the crown behind a lane of the face.
SCARP_CROWN: float = 0.75
#: The farthest the scarp's face builds from the centre: the first cell edge at or past
#: ``radius`` plus this many flanks (step 36 task 1).
SCARP_REACH: float = 1.0
#: The steepest the hill behind a race's taller face rises to it (step 36 task 2), in u
#: per u of a matrix cell: the default hill's flank is at most 0.6 (smoothstep 1.5 x
#: 120 / 300), the walk agent's cap 0.84.
SCARP_BACK_GRADE: float = 0.4
#: The outdoor dungeon's zone size (Open question 2 answer): step 5's, the zone the default
#: hill backs onto the Rim in. A host's zone keeps that Rim behind its hill and grows to keep
#: the entrance gap in front (``host_zone_size``; the default hill's is 1800 u, step 42).
OUTDOOR_DUNGEON_ZONE_SIZE: float = 1200.0

#: A host sized to what it holds (step 35 task 4, archive decision 2: stock rock
#: interiors with a host of their own sit p50 48 u (never under 16) inside its edge, the
#: host p50 1.8 times the interior's side).
HOST_MARGIN: float = 48.0
HOST_MARGIN_MIN: float = 16.0
HOST_SIDE_RATIO: float = 1.8


def host_hill(interior_side: float, base: Landform = DEFAULT_HOST_HILL) -> Landform:
    """The Host_Hill for a dungeon whose footprint is ``interior_side`` across: the hill
    region (its disc out to half relief, ``radius + flank / 2``, the Envelope's footprint)
    is that side plus ``HOST_MARGIN`` each side and at least ``HOST_SIDE_RATIO`` times it.
    Never smaller than ``base`` (the default hill, which the default zone holds); the
    relief and flank are ``base``'s, so the flank stays as walkable as the default's."""
    side = max(0.0, float(interior_side))
    across = max(side + 2.0 * max(HOST_MARGIN, HOST_MARGIN_MIN), HOST_SIDE_RATIO * side)
    radius = max(base.radius, across / 2.0 - base.flank / 2.0)
    return base if radius == base.radius else replace(base, radius=radius)


#: The least open ground between an outdoor dungeon's way in and the Rim's foot on its
#: approach side, in built u (step 42 task 2): stock's outdoor dungeons' p50 gap straight
#: out from a way in to the walkable edge (``scripts/entrance_gap_survey.py``,
#: ``styles/outdoor.json`` ``entrance_gap``; p10/p50/p90 64/352/934).
ENTRANCE_GAP: float = 352.0
#: Where the Spawn stands: about this far out from the way in, along the approach (step 42
#: task 2): stock's outdoor dungeons' p50 straight-line walk from the safe point to a way in
#: (p10/p50/p90 177/708/948), as far as the approach holds it.
SPAWN_WALK: float = 708.0
def flat_reach(landform: Landform) -> float:
    """How far from the Landform's centre its relief stays over ``SCARP_FOOT``: out past
    this the ground is level (the smoothstep's root over the flank)."""
    target = SCARP_FOOT / abs(landform.relief)
    if target >= 1.0 or landform.flank <= 0:
        return landform.radius
    lo, hi = 0.0, 1.0                      # t in [0, 1]: relief share t^2 (3 - 2t)
    for _ in range(50):
        mid = (lo + hi) / 2.0
        if mid * mid * (3.0 - 2.0 * mid) < target:
            lo = mid
        else:
            hi = mid
    return landform.radius + landform.flank * (1.0 - hi)


def gap_cells(cell_size: Optional[float] = None) -> int:
    """The level matrix cells kept between the Rim and the hill on the approach side: the
    entrance gap (``ENTRANCE_GAP``, built u) in cells as they build (``built_cell_size``)."""
    cell_size = DEFAULT_CELL_SIZE if cell_size is None else cell_size
    return int(math.ceil(ENTRANCE_GAP / built_cell_size(cell_size) - 1e-9))


#: The default zone's hill, a cell toward its back (``_place_landform``), runs this far
#: past the matrix's far edge (its reach less the half zone less the shift): the most any
#: host's back may, so the Rim behind it is the default's.
def _back_overrun(cell_size: Optional[float] = None) -> float:
    h = DEFAULT_HOST_HILL
    cell_size = DEFAULT_CELL_SIZE if cell_size is None else cell_size
    return h.radius + h.flank + cell_size - OUTDOOR_DUNGEON_ZONE_SIZE / 2.0


def approach_shift(landform: Landform, cells: int, base: float,
                   cell_size: Optional[float] = None) -> float:
    """How far a Landform's centre sits back from the zone's middle, away from its approach,
    on a zone ``cells`` matrix cells along the approach: ``base`` (a cell when backed by a
    mountain, else none) when the ``gap_cells`` cells in from the Rim on the approach are
    level there; else back to the cap, where its back runs past the matrix's far edge as far
    as the default's does (``_back_overrun``), so the Rim behind it is the default's and the
    zone's spare ground is all in front (step 42 task 2). In whole cells, as ``base`` is, so
    the hill sits on the grid as it did a cell back (the scarp's face falls on the same row
    of it); ``host_zone_size`` makes the zone long enough that the cap keeps the gap."""
    cell_size = DEFAULT_CELL_SIZE if cell_size is None else cell_size
    half = 0.5 * cells * cell_size
    need = (gap_cells(cell_size) + 0.5) * cell_size + flat_reach(landform) - half
    cap = half + _back_overrun(cell_size) - (landform.radius + landform.flank)
    if need <= base + 1e-6:
        return base
    # Moved for the gap, it goes as far back as the cap: its back on the Rim as the
    # default's is, the whole of the zone's spare ground in front of it.
    return max(base, math.floor(cap / cell_size + 1e-9) * cell_size)


def _gap_held(landform: Landform, cells: int, cell_size: float, backed: bool = True) -> bool:
    """Does a zone ``cells`` matrix cells along the approach keep ``landform``'s entrance
    gap (``approach_shift`` reaching what it needs within its cap)? Unbacked, the hill
    stays centred (``_place_landform``), so the half zone alone must hold it."""
    half = 0.5 * cells * cell_size
    need = (gap_cells(cell_size) + 0.5) * cell_size + flat_reach(landform) - half
    if not backed:
        return need <= 1e-6
    return approach_shift(landform, cells, 0.0, cell_size) >= need - 1e-6


def _backed_sides(edges: List["EdgeConnection"]) -> List[str]:
    """The approach sides a Landform backs onto a mountain from, on the resolved Rim
    ``edges``: those whose opposite side is a ``mountain`` (an undeclared side is)."""
    kinds = {ec.side: ec.edge_type for ec in edges}
    return [sd for sd in DEFAULT_SIDES if kinds.get(_OPPOSITE[sd], "mountain") == "mountain"]


def _approach_backed(landform: Landform, edges: Any) -> bool:
    """Is ``landform``'s approach backed by a mountain on the Rim ``edges`` (a list of
    ``EdgeConnection`` or a side -> edge type mapping, as a spec records them; None is the
    all-mountain default)? As ``_place_landform`` picks it: a pinned approach is backed
    when its opposite is a mountain; an unpinned one is drawn from the backed sides, so it
    is unbacked only when there are none."""
    if isinstance(edges, dict):
        edges = [EdgeConnection(side=s, edge_type=t) for s, t in edges.items()]
    backed = _backed_sides(_resolve_edges(list(edges or [])))
    return landform.approach in backed if landform.approach is not None else bool(backed)


def host_zone_size(landform: Landform, cell_size: Optional[float] = None,
                   edges: Any = None) -> float:
    """The least outdoor-dungeon zone that holds ``landform`` as the default zone holds
    the default hill: ``OUTDOOR_DUNGEON_ZONE_SIZE`` grown by what the hill's reach
    (``radius + flank``) grew either side, so the Rim behind it is the default's, and
    grown again until the open approach in front of it keeps the entrance gap
    (``approach_shift``: ``gap_cells`` level cells inside the Rim, with its back no further
    past the far edge than the default's; step 42 task 2); an even number of matrix cells,
    so the zone stays centred on a cell corner as the default's is.

    On Rim ``edges`` that leave the approach unbacked (no mountain behind the hill: every
    side an exit, or a pinned approach whose opposite is one), the hill stays centred, so
    the zone grows until the half zone in front of it keeps the gap (step 66 task 2,
    P-7-49). ``edges`` None is the all-mountain default: always backed."""
    cell_size = DEFAULT_CELL_SIZE if cell_size is None else cell_size
    base = DEFAULT_HOST_HILL.radius + DEFAULT_HOST_HILL.flank
    grow = max(0.0, landform.radius + landform.flank - base)
    size = OUTDOOR_DUNGEON_ZONE_SIZE + 2.0 * grow
    cells = math.ceil(size / cell_size - 1e-9)
    cells += cells % 2
    backed = _approach_backed(landform, edges)
    while not _gap_held(landform, cells, cell_size, backed):
        cells += 2
    return float(cells) * cell_size


# ---------------------------------------------------------------------------
# The Design_Matrix
# ---------------------------------------------------------------------------
@dataclass
class DesignMatrix:
    """The governing 2D terrain IR.

    ``cells`` is an ``np.ndarray`` of shape ``(nx, ny)`` and ``dtype=object``
    holding :class:`MatrixCell` instances — a cell ``(i, j)`` covers world XY
    ``[origin_x + i*cell_size, origin_x + (i+1)*cell_size) x [origin_y + j*...)``.
    The matrix is the XY authoring face: it carries frozen-Z CONSTRAINTS only
    (on the cells), never a per-cell surface height. ``water_level`` is the
    single Water_Level plane (Req 13); ``spawn`` is the matrix cell holding
    Spawn (the reachability root); ``edges`` is the Rim as N perimeter segments
    (Req 3.1); ``intent_overrides`` maps a cell coordinate to a user-overridden
    Intent_Tag (Req 4.1).
    """

    cells: Any  # np.ndarray (nx, ny) dtype=object -> MatrixCell
    cell_size: float
    origin: Tuple[float, float]
    water_level: float
    biome: str  # v1: "plains"
    edges: List[EdgeConnection] = field(default_factory=list)
    spawn: Tuple[int, int] = (0, 0)
    intent_overrides: Dict[Tuple[int, int], IntentTag] = field(default_factory=dict)
    #: The placed Landform, if one was asked for (cells carry its relief).
    landform: Optional[Landform] = None

    # -- grid shape helpers -------------------------------------------------
    @property
    def nx(self) -> int:
        """Number of cells along X."""
        return int(self.cells.shape[0])

    @property
    def ny(self) -> int:
        """Number of cells along Y."""
        return int(self.cells.shape[1])

    @property
    def shape(self) -> Tuple[int, int]:
        return (self.nx, self.ny)

    def cell(self, i: int, j: int) -> MatrixCell:
        """The :class:`MatrixCell` at matrix coordinate ``(i, j)``."""
        return self.cells[i, j]

    def landform_cells(self) -> List[Tuple[int, int]]:
        """The cells a Landform raised or sank (non-zero relief)."""
        return [(i, j) for i in range(self.nx) for j in range(self.ny)
                if self.cells[i, j].relief]

    def cell_world_center(self, i: int, j: int) -> Tuple[float, float]:
        """World XY of the centre of cell ``(i, j)`` (Z is up; no height here)."""
        ox, oy = self.origin
        return (
            ox + (i + 0.5) * self.cell_size,
            oy + (j + 0.5) * self.cell_size,
        )

    # -- serialization to / from plain data (Req 2.5) ----------------------
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to plain JSON-able data with NO heightfield built.

        The cell grid flattens to a nested list of per-cell dicts. Nothing in
        the output is a surface height: cells carry at most a ``frozen_z``
        CONSTRAINT. This is the inspectable, property-testable form the matrix
        is validated in before any geometry exists (Req 2.5).
        """
        nx, ny = self.shape
        grid = [[self.cells[i, j].to_dict() for j in range(ny)] for i in range(nx)]
        out = {
            "shape": [nx, ny],
            "cell_size": self.cell_size,
            "origin": list(self.origin),
            "water_level": self.water_level,
            "biome": self.biome,
            "edges": [e.to_dict() for e in self.edges],
            "spawn": list(self.spawn),
            # JSON has no tuple keys — emit overrides as a list of records.
            "intent_overrides": [
                {"cell": [i, j], "intent": tag}
                for (i, j), tag in self.intent_overrides.items()
            ],
            "cells": grid,
        }
        if self.landform is not None:
            out["landform"] = self.landform.to_dict()
        return out

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DesignMatrix":
        """Reconstruct a :class:`DesignMatrix` from :meth:`to_dict` output."""
        if np is None:  # pragma: no cover - numpy is pinned
            raise RuntimeError("numpy is required to rebuild a DesignMatrix grid")
        nx, ny = int(data["shape"][0]), int(data["shape"][1])
        grid = np.empty((nx, ny), dtype=object)
        for i in range(nx):
            for j in range(ny):
                grid[i, j] = MatrixCell.from_dict(data["cells"][i][j])
        overrides: Dict[Tuple[int, int], IntentTag] = {}
        for rec in data.get("intent_overrides", []):
            ci, cj = int(rec["cell"][0]), int(rec["cell"][1])
            overrides[(ci, cj)] = rec["intent"]
        return cls(
            cells=grid,
            cell_size=float(data["cell_size"]),
            origin=(float(data["origin"][0]), float(data["origin"][1])),
            water_level=float(data["water_level"]),
            biome=data["biome"],
            edges=[EdgeConnection.from_dict(e) for e in data.get("edges", [])],
            spawn=(int(data["spawn"][0]), int(data["spawn"][1])),
            intent_overrides=overrides,
            landform=(Landform.from_dict(data["landform"])
                      if data.get("landform") else None),
        )


# ---------------------------------------------------------------------------
# Terrain-first construction (task 2.3)
# ---------------------------------------------------------------------------
#
# ``build_matrix`` realizes the design's terrain-first construction order
# (design: "Terrain-first construction order (R2.4 / R2.6 / R2.7)"). It leads
# with a plains interior, derives terrain regions WITHIN it, then tags the
# perimeter as Rim per each Edge_Connection — the deliberate opposite of the
# rejected rooms-first drape. The result is a plain-data ``DesignMatrix`` that
# is inspectable/property-testable before a single triangle exists (R2.5).
#
# Open Decision — matrix resolution (recorded for task 8.3 re-tuning):
#   A wilderness zone footprint of ~2400 world units square at ``cell_size``
#   150 u/cell gives a 16x16 matrix (16 cells/side). That sits in the design's
#   ~150-250 u/cell, ~12-20 cells/side band (design "Grid resolution and
#   world-frame mapping"). 150 u was chosen as the lower-coarse end: it keeps
#   the matrix cheap to rewrite and property-test while leaving the interior
#   (14x14 = 196 cells after the 1-cell perimeter ring) wide enough to host a
#   generous plains basin plus a river/cliff/lava region without any one region
#   swallowing the interior (Property 2). The TER upsample (wave 3) stays at the
#   terrain core's ~40-50 u/cell, which is WHY the upsample must preserve sharp
#   edges (R9). Re-tuned against the upsample + the 3D pass in task 8.3.

#: Default zone footprint (world units, square) and matrix cell size. A
#: 2400 u zone at 150 u/cell -> 16x16 matrix. See the Open Decision note above.
DEFAULT_ZONE_SIZE: float = 2400.0
DEFAULT_CELL_SIZE: float = 150.0

#: The plan's Size words, smallest first (``ai.schema.ZonePlan.size``).
SIZES: Tuple[str, ...] = ("small", "medium", "large", "huge")

#: A wilderness's width by Size (step 35 task 6, archive decision 2): stock open
#: Classic-PoP outdoor zones' width p10-p25-p50-p75-p90, 4054/4803/7120/10451/13899 u.
WILDERNESS_SIZE_BANDS: Dict[str, Tuple[float, float]] = {
    "small": (4000.0, 4800.0),
    "medium": (4800.0, 7100.0),
    "large": (7100.0, 10500.0),
    "huge": (10500.0, 13900.0),
}
#: How often stock falls in each band (15/25/25/15 of the 80% between p10 and p90): an
#: unset Size draws its band by these, so unset widths spread as stock's do.
WILDERNESS_SIZE_WEIGHTS: Dict[str, float] = {"small": 15.0, "medium": 25.0,
                                             "large": 25.0, "huge": 15.0}
#: Width over depth as stock has it: the 62 open zones' aspect at p0, p5, ..., p100
#: (``scripts/stock_outdoor_area.py``; p10/p50/p90 1.02/1.21/1.96). A draw reads it as a
#: quantile function, linear between the points.
WILDERNESS_ASPECT_QUANTILES: Tuple[float, ...] = (
    1.0, 1.01, 1.02, 1.03, 1.06, 1.08, 1.11, 1.13, 1.16, 1.19, 1.21,
    1.24, 1.29, 1.32, 1.39, 1.51, 1.57, 1.68, 1.96, 2.23, 2.6)
#: The aspects a drawn zone can have (stock's least and greatest).
ASPECT_RANGE: Tuple[float, float] = (WILDERNESS_ASPECT_QUANTILES[0],
                                     WILDERNESS_ASPECT_QUANTILES[-1])


def draw_aspect(rng, quantiles: Tuple[float, ...] = WILDERNESS_ASPECT_QUANTILES) -> float:
    """An aspect drawn from ``quantiles`` (evenly spaced, p0 to p100) as an inverse CDF."""
    q = np.asarray(quantiles, dtype=np.float64)
    return float(np.interp(rng.random(), np.linspace(0.0, 1.0, len(q)), q))

#: An outdoor dungeon's zone by Size (archive decision 2: 5 stock zones, 793-3804 u, p50
#: 1234, aspect 1.03-1.60): medium keeps ``OUTDOOR_DUNGEON_ZONE_SIZE``. The zone is never
#: smaller than the host it holds (``host_zone_size``, decision 4).
OUTDOOR_DUNGEON_SIZES: Dict[str, float] = {"small": 800.0, "medium": 1200.0,
                                           "large": 1700.0, "huge": 2500.0}
#: The 5 stock outdoor dungeons' aspect, sorted (``scripts/stock_outdoor_area.py``): read
#: as p0, p25, ..., p100 of a quantile function, as ``WILDERNESS_ASPECT_QUANTILES`` is.
OUTDOOR_DUNGEON_ASPECT_QUANTILES: Tuple[float, ...] = (1.028, 1.037, 1.428, 1.495, 1.6)

ZoneSize = Any  # a float (square) or a (width, depth) pair, in world units


def _even_cells(size: float, cell_size: float) -> int:
    cells = math.ceil(size / cell_size - 1e-9)
    return cells + cells % 2


def built_cell_size(cell_size: float = DEFAULT_CELL_SIZE) -> float:
    """The side a matrix cell builds at: synth tiles a cell into ``factor x factor`` fine
    cells of the TER resolution (``factor = round(cell_size / resolution)``), so a 150 u
    cell builds as 4 x 40 = 160 u. The Size draws count cells in this, so the drawn width
    and depth are the built terrain's."""
    from generators.wilderness.synth import DEFAULT_TER_RESOLUTION  # synth imports matrix
    factor = max(1, int(round(cell_size / DEFAULT_TER_RESOLUTION)))
    return float(factor * DEFAULT_TER_RESOLUTION)


def built_extent(zone_size: "ZoneSize" = None,
                 cell_size: float = DEFAULT_CELL_SIZE) -> Tuple[float, float]:
    """The ``(width, depth)`` a zone size builds at: ``build_matrix``'s cell counts times
    ``built_cell_size``."""
    built = built_cell_size(cell_size)
    return tuple(float(max(3, int(round(v / cell_size))) * built)  # type: ignore[return-value]
                 for v in zone_extent(zone_size))


def _in_range_ceiling(size: str, cell_size: float = DEFAULT_CELL_SIZE) -> int:
    """The longest side, in matrix cells, ``draw_outdoor_zone_extent`` gives at ``size`` a
    host within stock's range (up to the huge Size's side), on any seed: the biggest such
    host's floor and the stretch two cells past it, or the Size's own side at stock's least
    aspect, whichever is longer."""
    built = built_cell_size(cell_size)
    side = OUTDOOR_DUNGEON_SIZES[size]
    lift = 2 * SIZES.index(size)
    n_huge = _even_cells(OUTDOOR_DUNGEON_SIZES["huge"], built)
    top = _even_cells(OUTDOOR_DUNGEON_SIZES["huge"], cell_size) + lift
    cap = max(n_huge, top + 2) if lift else n_huge
    return max(_even_cells(side, built),
               _even_cells(side / OUTDOOR_DUNGEON_ASPECT_QUANTILES[0], built), top, cap)


def draw_outdoor_zone_extent(size: str, host_size: float, seed: int,
                             cell_size: float = DEFAULT_CELL_SIZE) -> Tuple[float, float]:
    """An outdoor dungeon's zone ``(width, depth)`` (X, Y) for the plan's Size (step 35
    Req 2), either way round. The Size's side (``OUTDOOR_DUNGEON_SIZES``; unset draws one
    of the four evenly, as the 5 stock zones fall about one to a quartile) and an aspect
    drawn from stock's (``OUTDOOR_DUNGEON_ASPECT_QUANTILES``) give the shorter side, the
    side over the aspect but never under ``host_size`` (``host_zone_size``: the zone holds
    its host, archive decision 4); the longer is that times the aspect, never under the
    Size's side, and lengthened by the aspect only as far as the huge Size's side: a host
    bigger than that (a giant or dragon dungeon, past stock's largest) keeps its zone
    square rather than grow terrain for the aspect alone. Each Size above small stands two
    cells over the one below at every host, so zone size grows with the host. Both
    are even numbers of matrix cells (the nearest, the shorter rounded up), so the zone stays
    centred on a cell corner as the default's is. The Size's side is the built terrain's
    (cells of ``built_cell_size``); ``host_size`` is in matrix cells, as the host is placed.
    Returned in matrix units (cells times ``cell_size``), as ``build_matrix`` reads a zone
    size; ``built_extent`` gives what it builds at. From its own stream of ``seed``."""
    rng = np.random.default_rng([int(seed) & 0xFFFFFFFF, 357])
    if size not in OUTDOOR_DUNGEON_SIZES:
        size = SIZES[int(rng.integers(0, len(SIZES)))]
    built = built_cell_size(cell_size)
    side = OUTDOOR_DUNGEON_SIZES[size]
    aspect = draw_aspect(rng, OUTDOOR_DUNGEON_ASPECT_QUANTILES)
    n_huge = _even_cells(OUTDOOR_DUNGEON_SIZES["huge"], built)
    # A host within stock's range still lets each Size differ (step 66 task 2, P-7-50): the
    # entrance gap grew the least human host's zone to 1800 u (step 42), over the small,
    # medium and large Sizes' own sides, so the host's floor took them all. Each Size
    # above the smallest now stands two cells (one each side) over the one below it, and
    # its aspect lengthens it to two cells past that, or the huge Size's side.
    lift = 2 * SIZES.index(size)
    if host_size <= OUTDOOR_DUNGEON_SIZES["huge"] + 1e-6:
        n_floor = _even_cells(host_size, cell_size) + lift
        n_short = max(_even_cells(side / aspect, built), n_floor)
        cap = max(n_huge, n_floor + 2) if lift else n_huge
        stretched = min(2 * int(round(n_short * aspect / 2.0)), cap)
        n_long = max(_even_cells(side, built), stretched, n_short)
    else:
        # A host past stock's largest keeps a square zone: its aspect grows no terrain (step
        # 35). That square is never under the longest side an in-range host's zone can have
        # at this Size (step 72 task 1, P-7-55: a human 12 host's huge zone, 3000 by 3300 u,
        # outgrew a human 30 host's 2700 u), so a bigger host never gets a smaller zone.
        n_short = n_long = max(_even_cells(host_size, cell_size),
                               _in_range_ceiling(size, cell_size))
    sides = (n_long, n_short) if rng.random() < 0.5 else (n_short, n_long)
    return (float(sides[0] * cell_size), float(sides[1] * cell_size))


def zone_extent(zone_size: ZoneSize = None) -> Tuple[float, float]:
    """``(width, depth)`` of a zone size: a number is a square, a pair is (X, Y).
    ``None`` / 0 is the wilderness default."""
    if not zone_size:
        return (DEFAULT_ZONE_SIZE, DEFAULT_ZONE_SIZE)
    if isinstance(zone_size, (int, float)):
        return (float(zone_size), float(zone_size))
    w, d = zone_size
    return (float(w), float(d))


def zone_size_value(zone_size: ZoneSize) -> Any:
    """The zone size as a spec payload or World recipe records it: a float when square
    (so square zones keep their records), else ``[width, depth]``."""
    w, d = zone_extent(zone_size)
    return w if w == d else [w, d]


def draw_zone_extent(size: str, seed: int,
                     cell_size: float = DEFAULT_CELL_SIZE) -> Tuple[float, float]:
    """A wilderness's ``(width, depth)`` (X, Y) for the plan's Size (step 35 Req 2): the
    longer side drawn in the Size's band (``WILDERNESS_SIZE_BANDS``; an unset or unknown
    Size draws the band by ``WILDERNESS_SIZE_WEIGHTS``), the shorter that over an aspect
    drawn from stock's (``WILDERNESS_ASPECT_QUANTILES``), either way round. Each side is
    snapped to whole matrix cells that keep the band and the aspect range, counted at the
    side a cell builds at (``built_cell_size``, 160 u), so the band holds the built
    terrain's width. Returned in matrix units (cells times ``cell_size``), as
    ``build_matrix`` reads a zone size; ``built_extent`` gives what it builds at. From its
    own stream of ``seed``, so the matrix's draws are untouched."""
    built = built_cell_size(cell_size)
    rng = np.random.default_rng([int(seed) & 0xFFFFFFFF, 356])
    if size not in WILDERNESS_SIZE_BANDS:
        w = np.array([WILDERNESS_SIZE_WEIGHTS[s] for s in SIZES])
        size = SIZES[int(rng.choice(len(SIZES), p=w / w.sum()))]
    lo, hi = WILDERNESS_SIZE_BANDS[size]
    long_side = float(rng.uniform(lo, hi))
    aspect = draw_aspect(rng)
    n_long = min(max(round(long_side / built), math.ceil(lo / built - 1e-9)),
                 math.floor(hi / built + 1e-9))
    n_short = min(max(round(n_long / aspect), math.ceil(n_long / ASPECT_RANGE[1] - 1e-9)),
                  n_long)
    sides = (n_long, n_short) if rng.random() < 0.5 else (n_short, n_long)
    return (float(sides[0] * cell_size), float(sides[1] * cell_size))

#: Default visual Water_Level plane Z (R13). Water is visual-only in v1; this is
#: only the plane height the shoreline/river read against, never a per-cell
#: surface height on the matrix.
DEFAULT_WATER_LEVEL: float = 0.0

#: Frozen-Z ridge target for a ``mountain_rim`` cell (a single Z CONSTRAINT, not
#: a synthesized height — the Noise_Pass/Erosion builds the actual ridge surface
#: subordinate to this in wave 3). Chosen well above the interior so the
#: upsampled edge reads as an impassable ridge (R3.4).
MOUNTAIN_RIM_Z: float = 400.0

#: Frozen-Z floor for a ``zoneline_gap`` cell: a flat walkable gap level with the
#: interior ground (R3.6 / R8.4). Zero == the interior plains reference plane.
ZONELINE_GAP_Z: float = 0.0

#: The four default perimeter sides, in declaration order (R3.2).
DEFAULT_SIDES: Tuple[str, str, str, str] = ("N", "E", "S", "W")


def _rng(seed: int):
    """A deterministic numpy ``Generator`` for ``seed`` (same seed -> same
    matrix, Req 16). numpy's PCG64 is reproducible across runs/platforms."""
    if np is None:  # pragma: no cover - numpy is pinned
        raise RuntimeError("numpy is required to build a DesignMatrix")
    return np.random.default_rng(int(seed) & 0xFFFFFFFF)


def _side_for_perimeter_cell(i: int, j: int, nx: int, ny: int) -> Optional[str]:
    """Which side ("N"/"E"/"S"/"W") a perimeter cell belongs to, or ``None`` if
    the cell is interior. Corners are assigned to a side deterministically (the
    larger-extent axis wins; ties go to the vertical side) so every perimeter
    cell has exactly one owning Edge_Connection (Property 4)."""
    on_w = i == 0
    on_e = i == nx - 1
    on_s = j == 0
    on_n = j == ny - 1
    if not (on_w or on_e or on_s or on_n):
        return None
    # Corner: pick the side whose edge the cell is "more" on. Distance to each
    # owning edge is 0 for both at a corner, so fall back to a fixed priority
    # (N, S take the horizontal corners; E, W own only their non-corner spans).
    if on_n:
        return "N"
    if on_s:
        return "S"
    if on_e:
        return "E"
    return "W"


def _resolve_edges(edges: Optional[List[EdgeConnection]]) -> List[EdgeConnection]:
    """Resolve the declared Edge_Connections into a full four-side Rim.

    The data model supports N segments (R3.1); v1's construction realizes the
    four-side N/E/S/W default (R3.2). Any side the caller did NOT declare
    defaults to an impassable ``mountain`` Rim (R3.3). Passing ``None`` or an
    empty list yields the all-``mountain`` default bowl.

    Declared sides win over the default; the returned list has exactly one
    segment per side in ``DEFAULT_SIDES`` order, so ``edge_segment`` indices on
    the cells line up with this list.
    """
    declared: Dict[str, EdgeType] = {}
    for e in edges or []:
        # A declared side overrides the default; last declaration of a side wins.
        declared[e.side] = e.edge_type
    types: Dict[str, EdgeType] = {
        side: declared.get(side, "mountain") for side in DEFAULT_SIDES
    }

    # Keep the river Rim a single contiguous perimeter run so boundary water is
    # always ONE connected region (R2.7 / Property 3). Adjacent river sides join
    # at their shared corner; a single river side is trivially connected. But
    # rivers on OPPOSITE sides (N&S or E&W) with NO river on a perpendicular
    # side cannot be joined along the boundary, and an interior channel joining
    # them would bisect the playable interior and strand a perpendicular
    # zoneline (an unsatisfiable bowl). In that degenerate case demote one of
    # the two opposite rivers to the safe default `mountain` Rim (R3.3), so the
    # bowl stays sealed, water stays one region, and the interior stays
    # reachable. Deterministic: the second side in DEFAULT_SIDES order is demoted.
    def _is_river(side: str) -> bool:
        return types[side] == "river"

    for a, b, perp in (("N", "S", ("E", "W")), ("E", "W", ("N", "S"))):
        if _is_river(a) and _is_river(b) and not any(_is_river(p) for p in perp):
            types[b] = "mountain"  # demote the later side deterministically

    return [EdgeConnection(side=side, edge_type=types[side]) for side in DEFAULT_SIDES]


def _perimeter_cells_for_side(side: str, nx: int, ny: int) -> List[Tuple[int, int]]:
    """Every perimeter cell owned by ``side`` (consistent with
    :func:`_side_for_perimeter_cell`)."""
    cells: List[Tuple[int, int]] = []
    for i in range(nx):
        for j in range(ny):
            if i in (0, nx - 1) or j in (0, ny - 1):
                if _side_for_perimeter_cell(i, j, nx, ny) == side:
                    cells.append((i, j))
    return cells


def _single_water_region(cells: Any, nx: int, ny: int) -> bool:
    """Whether all ``water`` cells form exactly one 4-connected region
    (Property 3). Returns ``True`` when there are no ``water`` cells."""
    coords = [
        (i, j)
        for i in range(nx)
        for j in range(ny)
        if cells[i, j].node_type == "water"
    ]
    if not coords:
        return True
    water = set(coords)
    seen = {coords[0]}
    stack = [coords[0]]
    while stack:
        ci, cj = stack.pop()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (ci + di, cj + dj)
            if nb in water and nb not in seen:
                seen.add(nb)
                stack.append(nb)
    return len(seen) == len(water)


def _water_components(cells: Any, nx: int, ny: int) -> List[List[Tuple[int, int]]]:
    """All 4-connected ``water`` components as lists of coords."""
    water = {
        (i, j)
        for i in range(nx)
        for j in range(ny)
        if cells[i, j].node_type == "water"
    }
    comps: List[List[Tuple[int, int]]] = []
    seen: set = set()
    for start in water:
        if start in seen:
            continue
        comp = [start]
        seen.add(start)
        stack = [start]
        while stack:
            ci, cj = stack.pop()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (ci + di, cj + dj)
                if nb in water and nb not in seen:
                    seen.add(nb)
                    comp.append(nb)
                    stack.append(nb)
        comps.append(comp)
    return comps


def _playable_reachable_from_spawn(cells: Any, nx: int, ny: int, spawn: Tuple[int, int]) -> set:
    """Cells reachable from Spawn through non-barrier cells. Barriers are the
    scenic blockers (``mountain_rim``/``water``/``lava``/``cliff``); playable
    ``plains``/``zoneline_gap`` are passable. Mirrors the matrix-level
    reachability the task-3 Property-5 test asserts."""
    barrier = {"mountain_rim", "water", "lava", "cliff"}
    seen = {spawn}
    stack = [spawn]
    while stack:
        ci, cj = stack.pop()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = ci + di, cj + dj
            if 0 <= ni < nx and 0 <= nj < ny and (ni, nj) not in seen:
                if cells[ni, nj].node_type not in barrier:
                    seen.add((ni, nj))
                    stack.append((ni, nj))
    return seen


class StrandedAreaError(ValueError):
    """The area can't be built: some playable cells aren't reachable from Spawn
    (Property 5). The message lists the first of them."""


def _stranded_playable(
    cells: Any, nx: int, ny: int, spawn: Tuple[int, int]
) -> List[Tuple[int, int]]:
    """Playable cells NOT reachable from Spawn (Property 5); empty when the
    whole playable area is one region with Spawn."""
    reach = _playable_reachable_from_spawn(cells, nx, ny, spawn)
    return [
        (i, j)
        for i in range(nx)
        for j in range(ny)
        if cells[i, j].intent == "playable" and (i, j) not in reach
    ]


def _vista_band(cells: Any, nx: int, ny: int, edges: List[EdgeConnection],
                keep: set) -> None:
    """Run each ``vista`` edge's scenery :func:`vista_cells` deep (S-326): the plains
    cells of that side's inner rings, along its span, turn scenic and take the edge's
    segment, so the bowl's band for the edge is the whole scenery the wall stands in
    front of. Other kinds (a cliff, the lava, water) keep theirs, scenic already;
    Spawn's ring and a Landform's cells (``keep``) stay playable. In place."""
    for seg_idx, ec in enumerate(edges):
        if ec.edge_type != "vista":
            continue
        across = nx if ec.side in ("E", "W") else ny
        depth = vista_cells(across)
        for (i, j) in _perimeter_cells_for_side(ec.side, nx, ny):
            di, dj = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0)}[ec.side]
            for k in range(1, depth):
                a, b = i + k * di, j + k * dj
                if not (0 < a < nx - 1 and 0 < b < ny - 1) or (a, b) in keep:
                    continue
                c = cells[a, b]
                if c.node_type == "plains" and c.intent == "playable":
                    c.intent = "scenic"
                    c.edge_segment = seg_idx


def _ring1_cycle(nx: int, ny: int) -> List[Tuple[int, int]]:
    """The ring of cells one step inside the perimeter (index 1 .. n-2 on each
    side), as a cyclic clockwise walk. This is the corridor water channels hug
    so they connect boundary river edges WITHOUT cutting the central basin —
    the key to holding Property 3 (one water region) and Property 5 (reachable
    interior) at once. Requires ``nx, ny >= 3``."""
    lo_x, hi_x = 1, nx - 2
    lo_y, hi_y = 1, ny - 2
    if hi_x < lo_x or hi_y < lo_y:
        return []
    ring: List[Tuple[int, int]] = []
    for i in range(lo_x, hi_x + 1):
        ring.append((i, hi_y))          # top edge, W->E
    for j in range(hi_y - 1, lo_y - 1, -1):
        ring.append((hi_x, j))          # right edge, N->S
    for i in range(hi_x - 1, lo_x - 1, -1):
        ring.append((i, lo_y))          # bottom edge, E->W
    for j in range(lo_y + 1, hi_y):
        ring.append((lo_x, j))          # left edge, S->N
    return ring


def _unify_water(
    cells: Any,
    nx: int,
    ny: int,
    water_level: float,
) -> None:
    """Make all ``water`` cells one 4-connected region (R2.7, Property 3).

    River edges can sit on non-adjacent perimeter sides, producing disjoint
    boundary water strips. To unify them WITHOUT walling off the interior, this
    connects them by carving water along the ring one cell inside the perimeter
    (:func:`_ring1_cycle`): a boundary-hugging channel that stays against the
    Rim, so the central basin remains an open, Spawn-reachable plain (holding
    Property 5) while all water becomes one region (holding Property 3).

    The shorter arc of the ring between each pair of water-touching segments is
    carved; a ``zoneline_gap`` on the ring is never overwritten (it is a
    declared off-map exit) — if a gap blocks an arc, the other arc is used.
    """
    comps = _water_components(cells, nx, ny)
    if len(comps) <= 1:
        return

    ring = _ring1_cycle(nx, ny)
    if not ring:
        return
    R = len(ring)

    def _ring_neighbour_of_water() -> List[int]:
        """Ring positions adjacent (4-connectivity) to an existing water cell —
        the hook points where boundary water meets the ring."""
        hooks: List[int] = []
        for k, (i, j) in enumerate(ring):
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                if 0 <= ni < nx and 0 <= nj < ny and cells[ni, nj].node_type == "water":
                    hooks.append(k)
                    break
        return hooks

    def _adjacent_to_zoneline(i: int, j: int) -> bool:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < nx and 0 <= nj < ny and cells[ni, nj].node_type == "zoneline_gap":
                return True
        return False

    def _carve_ring(k: int) -> bool:
        i, j = ring[k]
        c = cells[i, j]
        if c.node_type == "zoneline_gap":
            return False  # never overwrite a declared exit
        if _adjacent_to_zoneline(i, j):
            return False  # keep the passage from a zoneline gap into the interior
        c.node_type = "water"
        c.intent = "scenic"
        c.frozen = True
        c.frozen_z = water_level
        return True

    hooks = sorted(set(_ring_neighbour_of_water()))
    if len(hooks) < 2:
        return

    def _water_component_of_hook(k: int) -> Optional[int]:
        """Index of the water component the ring cell at ``k`` touches (or
        ``None``). Recomputed against the live cell grid each call."""
        i, j = ring[k]
        for ci, comp in enumerate(comps):
            cset = set(comp)
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + di, j + dj) in cset:
                    return ci
        return None

    # Greedy minimal join: walk the ring's gaps between consecutive hooks
    # (shortest first) and carve an arc only when it links two DIFFERENT water
    # components, until all components are one. This connects the strips with
    # the fewest carved cells, keeping the interior plains-led (Property 2)
    # while making water one region (Property 3).

    # Candidate arcs: between each pair of consecutive hooks (cyclically), the
    # run of ring cells strictly between them, with its length.
    arcs: List[Tuple[int, int, int, List[int]]] = []  # (length, hook_a, hook_b, cells)
    for idx in range(len(hooks)):
        a = hooks[idx]
        b = hooks[(idx + 1) % len(hooks)]
        # Carve INCLUSIVE of both hook endpoints: the hook ring cells are the
        # bridges that touch the boundary water, so they must themselves become
        # water for the arc to actually join the two strips.
        if b > a:
            between = list(range(a, b + 1))
        else:  # wrap
            between = list(range(a, R)) + list(range(0, b + 1))
        arcs.append((len(between), a, b, between))
    arcs.sort(key=lambda t: t[0])

    # Union-find over components.
    parent = {ci: ci for ci in range(len(comps))}

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _union(x: int, y: int) -> None:
        parent[_find(x)] = _find(y)

    remaining = len(comps)
    for _len, a, b, between in arcs:
        if remaining <= 1:
            break
        ca = _water_component_of_hook(a)
        cb = _water_component_of_hook(b)
        if ca is None or cb is None:
            continue
        if _find(ca) == _find(cb):
            continue
        # Carve this arc; if every cell carved (no zoneline block interrupted
        # it), the two components are now joined.
        ok = all(_carve_ring(k) for k in between) if between else True
        if ok:
            _union(ca, cb)
            remaining -= 1

    # NOTE: ``_resolve_edges`` demotes the one degenerate declaration (two
    # opposite river sides with no perpendicular river) to a single-side /
    # adjacent-run river Rim, so the boundary water here is always joinable
    # along the ring — no straggling second component can survive the greedy
    # join. The construction post-condition (``_assert_construction_invariants``)
    # proves water ended up a single region regardless.


#: The dungeon themes whose area carries the lava patch (archive decision 3): those whose
#: file says ``lava = true`` (``rules/themes/<name>.toml``, read by ``ai.themes``).
LAVA_THEMES = frozenset(t.name for t in _theme_files() if t.lava)


def wants_lava(elemental_tint: Optional[str] = None,
               dungeon_theme: Optional[str] = None) -> bool:
    """Does a plan's theme call for the interior lava patch? Its element is
    lava, or its dungeon theme is a lava one (step 35 Req 3, archive
    decision 3)."""
    return (elemental_tint or "") == "lava" or (dungeon_theme or "") in LAVA_THEMES


def build_matrix(
    intent: Any,
    edges: Optional[List[EdgeConnection]] = None,
    seed: int = 0,
    *,
    zone_size: ZoneSize = DEFAULT_ZONE_SIZE,
    cell_size: float = DEFAULT_CELL_SIZE,
    water_level: float = DEFAULT_WATER_LEVEL,
    intent_overrides: Optional[Dict[Tuple[int, int], IntentTag]] = None,
    landform: Optional[Landform] = None,
    lava: bool = False,
) -> DesignMatrix:
    """Construct a plains-Karana :class:`DesignMatrix`, terrain-first.

    ``zone_size`` is a square's side or a ``(width, depth)`` pair (X, Y; step 35 task 6:
    a wilderness's from the plan's Size, ``draw_zone_extent``).

    ``lava`` draws the interior lava patch (step 35 task 2): only a plan whose
    theme calls for it (:func:`wants_lava`) asks; off, the patch's cell stays
    plains and nothing else changes (the patch is the matrix stream's last draw).

    ``intent`` is the resolved wilderness intent (a
    ``generators.wilderness.biome_resolve.WildernessIntent``): its ``biome``
    (always ``plains`` in v1) is carried onto the matrix, and any biome-fallback
    substitution it recorded is preserved through construction (Property 17 —
    the substitution lives on the intent object and is asserted there; the
    matrix only needs to not drop the intent's biome). A plain biome string is
    also accepted for convenience.

    ``edges`` is the declared Rim as a list of :class:`EdgeConnection` segments
    (R3.1); undeclared sides default to impassable ``mountain`` (R3.3). ``None``
    or ``[]`` yields the all-``mountain`` default four-side bowl (R3.2).

    ``seed`` makes construction deterministic (same seed -> same matrix, Req
    16). ``intent_overrides`` maps a cell coordinate to a user-overridden
    Intent_Tag (R4.1, Property 6); it is applied LAST, after default tagging.

    ``landform`` (outdoor dungeons) asks for one raised or sunken region of
    plains: Spawn moves to the ``approach`` side, the Landform is centred one
    cell beyond the zone's middle away from it (when a mountain backs it), interior plains cells take its
    relief, and the cliff band and lava patch keep off the Landform and the
    approach. Without one, construction is exactly as before.

    The construction follows the design's terrain-first order exactly:

    1. Fill the interior with ``plains`` and place **Spawn** near interior
       center (R2.4).
    2. Derive terrain regions *within* the plains interior — a boundary-adjacent
       ``river``, a ``cliff`` scenic framing band, and an interior ``lava``
       hazard patch — seeded from ``seed`` so the interior leads with plains and
       no region swallows it (R2.4, Property 2).
    3. Tag every perimeter cell as Rim per its Edge_Connection: ``mountain`` ->
       ``mountain_rim`` frozen to a ridge target, ``river`` -> boundary
       ``water`` + sealing edge, ``zoneline`` -> ``zoneline_gap`` held flat
       (R2.6, R3.2, R3.3, Property 4).
    4. Assign a default Intent_Tag to every region — plains interior + Spawn
       ground ``playable``; Rim / distant mountains / deep water ``scenic``
       (R2.3).
    5. Enforce the single-connected-``water``-region invariant as a construction
       post-condition (R2.7, Property 3).

    The matrix carries only typed cells + frozen-Z CONSTRAINTS — never a
    per-cell surface height (Z is up; the Noise_Pass/Erosion builds height in
    wave 3; R2.5, R14.3).
    """
    if np is None:  # pragma: no cover - numpy is pinned
        raise RuntimeError("numpy is required to build a DesignMatrix")

    rng = _rng(seed)

    # Biome: accept either a WildernessIntent (has a ``biome`` attribute) or a
    # bare string. The substitution record stays on the intent object (Property
    # 17); the matrix just must not lose the resolved biome.
    biome = getattr(intent, "biome", intent)
    if not isinstance(biome, str):
        biome = "plains"

    # --- grid shape ------------------------------------------------------
    # Cells per side (>=3 so an interior ring exists); a (width, depth) pair is X by Y.
    width, depth = zone_extent(zone_size)
    nx = max(3, int(round(width / cell_size)))
    ny = max(3, int(round(depth / cell_size)))
    # Centre the zone footprint on the world origin so Spawn lands near (0,0).
    origin = (-0.5 * nx * cell_size, -0.5 * ny * cell_size)

    cells = np.empty((nx, ny), dtype=object)

    # --- step 1: plains interior + Spawn near centre ---------------------
    for i in range(nx):
        for j in range(ny):
            cells[i, j] = MatrixCell(node_type="plains", intent="playable")

    spawn = (nx // 2, ny // 2)

    # Interior cells are everything off the 1-cell perimeter ring.
    interior = [
        (i, j)
        for i in range(1, nx - 1)
        for j in range(1, ny - 1)
    ]

    resolved_edges = _resolve_edges(edges)

    # --- step 3 (perimeter Rim) is applied first so interior-region deriv can
    #     see which sides are river (to keep water one region), but the cell
    #     TYPES are set here; interior region derivation (step 2) runs after on
    #     interior cells only. ---------------------------------------------
    for seg_idx, ec in enumerate(resolved_edges):
        for (i, j) in _perimeter_cells_for_side(ec.side, nx, ny):
            cell = cells[i, j]
            cell.edge_segment = seg_idx
            if ec.edge_type == "mountain":
                cell.node_type = "mountain_rim"
                cell.intent = "scenic"
                cell.frozen = True
                cell.frozen_z = MOUNTAIN_RIM_Z
            elif ec.edge_type == "river":
                # Boundary-hugging visual water edge (R3.5). The Invisible_Wall
                # that actually seals it is a wave-5 sidecar record; on the
                # matrix the edge is a scenic water cell at Water_Level.
                cell.node_type = "water"
                cell.intent = "scenic"
                cell.frozen = True
                cell.frozen_z = water_level
            elif ec.edge_type == "zoneline":
                # Flat walkable gap leading off-map (R3.6). Playable + frozen
                # flat so it reads as the deliberate leak, reachable from Spawn.
                cell.node_type = "zoneline_gap"
                cell.intent = "playable"
                cell.frozen = True
                cell.frozen_z = ZONELINE_GAP_Z
            elif ec.edge_type == "vista":
                # S-326: the plain runs on past an invisible wall as scenery. Its
                # ground is plains (shaped as the interior is, never frozen), scenic:
                # the wall, not the land, seals it. The band runs ``vista_cells``
                # deep (:func:`_vista_band`, after the interior is derived).
                cell.node_type = "plains"
                cell.intent = "scenic"

    # Cells the cliff band and lava patch must keep off (a Landform and its
    # approach). Empty without a Landform, so those draws are unchanged. Placed
    # after the Rim is tagged: the Landform backs onto a mountain side and
    # keeps clear of zonelines and water.
    reserved: set = set()
    if landform is not None:
        landform, spawn, reserved = _place_landform(
            landform, rng, cells, interior, nx, ny, cell_size, origin,
            resolved_edges, seed)

    # --- step 2: derive terrain regions WITHIN the plains interior -------
    # The interior stays plains-LED: each derived region is bounded to a small
    # fraction of the interior so no one region swallows it (Property 2). All
    # placement is seeded from ``seed`` for determinism.

    def _interior_only(coords):
        return [(i, j) for (i, j) in coords if (i, j) in set(interior)]

    # Keep Spawn and its immediate ring clear of hazards/regions so Spawn ground
    # stays playable plains.
    spawn_clear = {
        (spawn[0] + di, spawn[1] + dj)
        for di in (-1, 0, 1)
        for dj in (-1, 0, 1)
    }

    # (a) A cliff scenic framing band: a short run of cells one ring inside a
    #     randomly chosen non-river/non-zoneline interior edge. Scenic framing,
    #     not a wall across the interior.
    if nx >= 5 and ny >= 5:
        cliff_side = DEFAULT_SIDES[int(rng.integers(0, 4))]
        cliff_len = max(1, min(nx, ny) // 3)
        cliff_cells: List[Tuple[int, int]] = []
        if cliff_side == "N":
            row = ny - 2
            start = 1 + int(rng.integers(0, max(1, (nx - 2) - cliff_len)))
            cliff_cells = [(start + k, row) for k in range(cliff_len)]
        elif cliff_side == "S":
            row = 1
            start = 1 + int(rng.integers(0, max(1, (nx - 2) - cliff_len)))
            cliff_cells = [(start + k, row) for k in range(cliff_len)]
        elif cliff_side == "E":
            col = nx - 2
            start = 1 + int(rng.integers(0, max(1, (ny - 2) - cliff_len)))
            cliff_cells = [(col, start + k) for k in range(cliff_len)]
        else:  # W
            col = 1
            start = 1 + int(rng.integers(0, max(1, (ny - 2) - cliff_len)))
            cliff_cells = [(col, start + k) for k in range(cliff_len)]
        band = [c for c in _interior_only(cliff_cells)
                if c not in spawn_clear and c not in reserved]
        for c in band:
            cells[c].node_type, cells[c].intent = "cliff", "scenic"
        # The band can seal Spawn in: on the ring in front of a scarp (step 35 task 15,
        # seed 1 at giant 12), its cells either side of the reserved scarp foot close the
        # strip between the scarp and the Rim. Then each band cell is laid in turn and one
        # that would strand playable ground is left plains. A barrier only ever shrinks
        # what Spawn reaches, so a band that strands nothing is laid whole, as before.
        if band and _stranded_playable(cells, nx, ny, spawn):
            for c in band:
                cells[c].node_type, cells[c].intent = "plains", "playable"
            for c in band:
                cells[c].node_type, cells[c].intent = "cliff", "scenic"
                if _stranded_playable(cells, nx, ny, spawn):
                    cells[c].node_type, cells[c].intent = "plains", "playable"

    # (b) A small interior lava hazard patch, offset from Spawn so it never
    #     strands the spawn ground. A compact 1-2 cell patch, not a barrier.
    #     Only when the plan's theme calls for lava (``lava``).
    if lava and len(interior) >= 9:
        # Pick an interior cell away from Spawn and not already special.
        candidates = [
            (i, j)
            for (i, j) in interior
            if (i, j) not in spawn_clear
            and (i, j) not in reserved
            and cells[i, j].node_type == "plains"
        ]
        if candidates:
            # The drawn cell can close off a pocket: a lava cell beside the
            # cliff band's end, next to a ring corner, seals that corner cell
            # in against the Rim (Property 5). Walk on from the drawn index to
            # the first candidate that strands nothing, so unaffected seeds
            # keep the exact cell they always drew.
            k0 = int(rng.integers(0, len(candidates)))
            for step in range(len(candidates)):
                li, lj = candidates[(k0 + step) % len(candidates)]
                cells[li, lj].node_type = "lava"
                cells[li, lj].intent = "scenic"
                if not _stranded_playable(cells, nx, ny, spawn):
                    break
                cells[li, lj].node_type = "plains"
                cells[li, lj].intent = "playable"

    # --- step 5: single-connected-water post-condition (Property 3) ------
    # River edges put water on the perimeter. Distinct river sides (adjacent
    # sides meet only diagonally at a corner; opposite sides not at all) would
    # otherwise split water into multiple 4-connected regions. Unify them into
    # ONE region: keep the component touching the first water cell as the
    # anchor, and link every other water component to it by carving a short,
    # straight interior ``water`` channel (an L of two axis-aligned runs) to the
    # anchor's nearest water cell. This is the minimal connector that satisfies
    # R2.7 for any river-edge declaration; richer interior tributaries are a
    # wave-2/fast-follow concern, not this construction's job.
    _unify_water(cells, nx, ny, water_level)

    # S-326: a vista edge's scenery band, inward from its perimeter ring.
    _vista_band(cells, nx, ny, resolved_edges, spawn_clear | reserved | {spawn})

    # Property 5 post-condition: every playable cell reachable from Spawn.
    # Checked here, BEFORE user overrides, because an override may tag a
    # barrier cell playable on purpose (Property 6).
    stranded = _stranded_playable(cells, nx, ny, spawn)
    if stranded:
        raise StrandedAreaError(
            f"playable cells unreachable from Spawn {spawn}: {stranded[:10]}"
        )

    # --- step 4 already applied inline (intent set per region). Apply any
    #     user intent overrides LAST (R4.1, Property 6). -------------------
    overrides: Dict[Tuple[int, int], IntentTag] = {}
    if intent_overrides:
        for (i, j), tag in intent_overrides.items():
            if 0 <= i < nx and 0 <= j < ny and tag in INTENT_TAGS:
                cells[i, j].intent = tag
                overrides[(i, j)] = tag

    matrix = DesignMatrix(
        cells=cells,
        cell_size=float(cell_size),
        origin=origin,
        water_level=float(water_level),
        biome=biome,
        edges=resolved_edges,
        spawn=spawn,
        intent_overrides=overrides,
        landform=landform,
    )

    # --- construction post-conditions ------------------------------------
    # These make the terrain-first invariants true BY CONSTRUCTION (the task 3
    # property tests, authored concurrently, prove them over the input space).
    _assert_construction_invariants(matrix)
    return matrix


#: Unit step (di, dj) from the zone's middle toward each side.
_SIDE_STEP: Dict[str, Tuple[int, int]] = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}


_OPPOSITE: Dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}
#: Frozen flat cell types a Landform's relief must taper away from.
_LANDFORM_CLEAR_TYPES = frozenset({"zoneline_gap", "water", "river"})


def _place_scarp(placed: Landform, cells, interior, nx: int, ny: int, cell_size: float,
                 origin: Tuple[float, float], spawn: Tuple[int, int], reserved: set) -> bool:
    """Give a placed hill its scarp (step 35 task 12): a sheer face on its approach side
    over level ground, as stock cliff openings' hosts have (``scripts/stock_outdoor_area.py``:
    the ground 24-96 u out level with the opening's floor, p50 within 9 u; the rock 24 u in
    p10/p50 90/177 u over it). Returns whether it was placed.

    The scarp's cells are a row across the approach, as far as ``radius`` either side of
    the centre and only where the hill behind is near its full relief (``SCARP_CROWN``).
    They stand on the first matrix cell edge past ``radius + flank / 2`` from the centre
    (the Envelope's footprint) whose cells in front (the foot) the flank has run out over
    (relief at most ``SCARP_FOOT``), but never where it builds past the hill's reach
    (``SCARP_REACH``, step 36 task 1): there the flank still standing in front of them is
    cut away to the level ground (relief 0). The row between the crown and them, if any,
    is raised to the crown's relief (a spur of the crown). They become ``cliff`` cells
    (scenic, so the walkability relax and smoothing leave them steep), frozen at the crown's
    relief behind them less ``SCARP_DROP``, so no erosion slumps the face and its top meets
    the crown. The foot is frozen flat at its own level, so the ground in front is level.
    Not placed (nothing changed) unless every one of those cells is interior plains and
    every playable cell stays reachable from Spawn."""
    if placed.kind != "hill":
        return False
    di, dj = _SIDE_STEP[placed.approach]
    axis, sign = (0, di) if di else (1, dj)
    across = 1 - axis

    def edge_at(reach: float, size: float) -> int:
        """The row whose outer edge is the first at or past ``reach`` from the centre, with
        rows ``size`` apart from the origin."""
        x = (placed.centre[axis] + sign * reach - origin[axis]) / size
        return int(math.ceil(x - 1e-9)) - 1 if sign > 0 else int(math.floor(x + 1e-9))

    # The row out to the footprint's edge (the Envelope's, ``radius + flank / 2``), as the
    # matrix reads the hill's relief, and the farthest the face may stand where it BUILDS
    # (step 36 task 1): the first edge at or past the hill's reach (``radius + flank``, where
    # a Mouth's flank meets the open ground). Synth lays cell k's edge at ``origin + k *
    # built_cell_size`` (160 u), not ``k * cell_size``, so a row builds 10 u a cell further
    # from the origin than the matrix puts it: on an east or north approach of a big host the
    # face stood a cell or more past the reach (giant 12 seed 1, 381 u past the footprint's
    # edge against the west's 61-156 u). A footprint row already past the cap starts at the
    # row that builds there.
    built = built_cell_size(cell_size)
    fp = placed.radius + placed.flank / 2.0
    cap = edge_at(placed.radius + SCARP_REACH * placed.flank, built)
    edge = edge_at(fp, cell_size)
    if (edge - cap) * sign > 0:
        edge = edge_at(fp, built)
    lo = placed.centre[across] - placed.radius
    hi = placed.centre[across] + placed.radius
    inner = set(interior)

    def at(run: int, lane: int) -> Tuple[int, int]:
        return (run, lane) if axis == 0 else (lane, run)

    def plains(c) -> bool:
        return c in inner and cells[c].node_type == "plains" and c != spawn

    # Behind the face, the hill at its full relief: there the scarp's top meets the crown.
    behind = edge - sign
    mid = int((placed.centre[across] - origin[across]) // cell_size)
    first = edge                                    # the spur's first row
    lanes = [k for k in range((nx, ny)[across])
             if lo <= origin[across] + (k + 0.5) * cell_size <= hi
             and at(behind, k) in inner
             and cells[at(behind, k)].relief >= SCARP_CROWN * placed.relief]
    if not lanes:
        return False
    # The face: from the footprint's edge out to the first row whose foot the flank has run
    # out over (relief at most ``SCARP_FOOT``), never past ``cap``; then stepped in, as far
    # as the spur's first row, until its foot stands inside the Rim.
    back = edge
    while (back - cap) * sign < 0 and not all(
            at(back + sign, k) in inner and cells[at(back + sign, k)].relief <= SCARP_FOOT
            for k in lanes):
        back += sign
    while (back - first) * sign > 0 and at(back + sign, mid) not in inner:
        back -= sign
    # In front of the face, the flank is cut away down to the level ground: each lane's
    # cells out to where the flank has run out (relief at most ``SCARP_FOOT``).
    front = []
    run = back + sign
    while True:
        row = [at(run, k) for k in lanes]
        if not all(c in inner and cells[c].node_type == "plains" for c in row):
            return False
        front.append(row)
        if all(cells[c].relief <= SCARP_FOOT for c in row):
            break
        run += sign
    spur = [at(r, k) for r in range(first, back, sign) for k in lanes]
    cliff = [at(back, k) for k in lanes]
    feet = front[0]
    cut = [c for row in front for c in row if c != spawn and cells[c].relief > SCARP_FOOT]
    if not all(plains(c) for c in spur + cliff):
        return False
    crown = {k: cells[at(behind, k)].relief for k in lanes}
    # The face's top: the crown's less SCARP_DROP, or the race's face where that is taller
    # (``placed.face``, step 36 task 2); then the hill behind rises to it (:func:`_scarp_back`).
    tops = {k: max(crown[k] - SCARP_DROP, ZONELINE_GAP_Z + placed.face) for k in lanes}
    risen = _scarp_back(cells, inner, spawn, cell_size, back, sign, lanes, at,
                        {k: (crown[k], tops[k] + SCARP_DROP) for k in lanes},
                        {c: crown[c[across]] for c in spur})
    saved = {c: copy.copy(cells[c]) for c in spur + cliff + feet + cut + list(risen)}
    for c in spur:
        cells[c].relief = crown[c[across]]
    for c, relief in risen.items():
        cells[c].relief = relief
    for c in cut:
        cells[c].relief = 0.0
    for c in cliff:
        cells[c].node_type, cells[c].intent = "cliff", "scenic"
        cells[c].relief = placed.relief + SCARP_RISE - SCARP_STEP
        cells[c].frozen, cells[c].frozen_z = True, tops[c[across]]
    for c in feet:
        cells[c].frozen, cells[c].frozen_z = True, ZONELINE_GAP_Z + cells[c].relief
    if _stranded_playable(cells, nx, ny, spawn):
        for c, cell in saved.items():
            cells[c] = cell
        return False
    reserved.update(spur + cliff + feet + cut + list(risen))
    return True


def _scarp_back(cells, inner: set, spawn, cell_size: float, back: int, sign: int,
                lanes: List[int], at, rise: Dict[int, Tuple[float, float]],
                spur: Dict[Tuple[int, int], float]) -> Dict[Tuple[int, int], float]:
    """The hill behind a face taller than its crown (step 36 task 2), as a cuesta's back:
    each lane's rows behind the face rise from the crown to the face's top over as many rows
    as keep each row's rise within ``SCARP_BACK_GRADE`` of a cell, the row next to the face
    at its top plus ``SCARP_DROP`` (as the crown stands to the default face). No cell is
    left more than that grade over a plains neighbour, so the lanes' ends ease down to the
    flank beside them. Returns the raised cells' relief (none when the face is the crown's).

    ``rise`` is each lane's (crown, the row next to the face); ``spur`` the spur's cells'
    relief (the crown's: they are raised to it)."""
    step = SCARP_BACK_GRADE * cell_size
    face = {at(back, k) for k in lanes}
    most = max(top - low for low, top in rise.values())
    if most <= 1e-9:
        return {}
    n = int(math.ceil(most / step - 1e-9))

    def ground(c) -> bool:
        return c in inner and cells[c].node_type == "plains" and c != spawn

    def base(c) -> float:
        return spur.get(c, cells[c].relief)

    want = {}
    for j in range(1, n + 1):
        for k in lanes:
            c = at(back - j * sign, k)
            low, top = rise[k]
            if not ground(c):
                continue
            target = low + (top - low) * (n + 1 - j) / n
            if target > base(c) + 1e-9:
                want[c] = target
    # Each raised cell at most a grade over every plains neighbour (the face's cells are
    # cliff, not plains, and stand apart).
    changed = True
    while changed:
        changed = False
        for c in want:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (c[0] + di, c[1] + dj)
                if not ground(nb) or nb in face:
                    continue
                cap = max(base(c), want.get(nb, base(nb)) + step)
                if want[c] > cap + 1e-9:
                    want[c] = cap
                    changed = True
    return {c: v for c, v in want.items() if v > base(c) + 1e-9}


def _place_landform(landform: Landform, rng, cells, interior, nx: int, ny: int,
                    cell_size: float, origin: Tuple[float, float],
                    edges: List[EdgeConnection], seed: int = 0):
    """Place ``landform`` on the matrix: pick the approach side (if unset),
    centre the Landform one cell beyond the middle away from it, put Spawn on
    the approach side's inner ring, and give interior plains cells their
    relief. Returns the placed Landform, Spawn, and the reserved cells (the
    Landform's cells plus the straight run from Spawn to it).

    Unless the approach is pinned, it is drawn from the sides whose OPPOSITE
    side is a mountain, so the Landform backs onto the Rim ridge (any side if
    none is; an unbacked Landform stays centred). Relief tapers to nothing within a flank of a zoneline, water or
    river cell: those are frozen flat, and a Landform running into one would
    leave a step no one can walk."""
    backed = _backed_sides(edges)
    side = landform.approach
    if side is None:
        pool = backed or list(DEFAULT_SIDES)
        side = pool[int(rng.integers(0, len(pool)))]
    di, dj = _SIDE_STEP[side]
    # Backed by a mountain: shift a cell toward it, widening the approach.
    # Otherwise stay centred, as far from every exit as the zone allows. Backed, it goes
    # back as far as keeps the entrance gap level in front of it (step 42 task 2); unbacked,
    # the ground behind is an exit it must not run into, so it stays centred.
    run_cells = nx if di else ny
    shift = (approach_shift(landform, run_cells, cell_size, cell_size) if side in backed
             else 0.0)
    centre = (-di * shift, -dj * shift)
    placed = replace(landform, approach=side, centre=centre)

    # Spawn: on the approach, about ``SPAWN_WALK`` out from where the level ground meets
    # the hill (the way in's foot), never on the Rim's ring (step 42 task 2).
    half = 0.5 * run_cells * cell_size
    foot = half + shift - flat_reach(placed)          # from the approach's matrix edge
    built = built_cell_size(cell_size)
    ring = int(math.floor(foot / cell_size - SPAWN_WALK / built))
    ring = min(max(1, ring), max(1, run_cells // 2 - 1))
    mid_i, mid_j = nx // 2, ny // 2
    if di:
        spawn = (ring if di < 0 else nx - 1 - ring, mid_j)
    else:
        spawn = (mid_i, ring if dj < 0 else ny - 1 - ring)

    clear = [(i, j) for i in range(nx) for j in range(ny)
             if cells[i, j].node_type in _LANDFORM_CLEAR_TYPES]
    reserved = set()
    for (i, j) in interior:
        x = origin[0] + (i + 0.5) * cell_size
        y = origin[1] + (j + 0.5) * cell_size
        r = placed.relief_at(x, y)
        if r and clear:
            near = min(math.hypot(i - ci, j - cj) for ci, cj in clear) * cell_size
            r *= min(1.0, max(0.0, (near - cell_size) / max(placed.flank, cell_size)))
        if r and cells[i, j].node_type == "plains" and (i, j) != spawn:
            cells[i, j].relief = r
            reserved.add((i, j))
    # The scarp (step 35 task 12): drawn on its own stream, so the matrix's draws after
    # this one are the same with or without it.
    scarp = placed.scarp
    if scarp is None:
        scarp = random.Random(f"scarp:{int(seed)}").random() < SCARP_SHARE
    if scarp:
        scarp = _place_scarp(placed, cells, interior, nx, ny, cell_size, origin, spawn,
                             reserved)
    # A hill with no scarp has no face to keep (its record is as before).
    placed = replace(placed, scarp=bool(scarp), face=placed.face if scarp else 0.0)
    # The approach: Spawn's column (or row) from Spawn to the Landform, and
    # one cell either side of it.
    ci, cj = spawn
    for k in range(max(nx, ny)):
        i, j = ci - di * k, cj - dj * k
        if not (0 < i < nx - 1 and 0 < j < ny - 1):
            break
        for w in (-1, 0, 1):
            reserved.add((i + w * abs(dj), j + w * abs(di)))
    # The entrance gap (step 42 task 2): the ``gap_cells`` rows in from the Rim on the
    # approach side, all the way across, so no cliff band or lava stands in front of the
    # way in wherever on the hill's face or flank it opens.
    for k in range(1, gap_cells(cell_size) + 1):
        for w in range(1, (ny if di else nx) - 1):
            if di:
                reserved.add((k if di < 0 else nx - 1 - k, w))
            else:
                reserved.add((w, k if dj < 0 else ny - 1 - k))
    return placed, spawn, reserved


def _assert_construction_invariants(matrix: DesignMatrix) -> None:
    """Post-conditions enforced at construction time (defensive; the task-3
    property tests are the real proof over the input space).

    Checks: every cell has a valid Node_Type + Intent_Tag (Property 1); every
    perimeter cell is Rim-typed and carries an ``edge_segment`` (Property 4);
    water is a single region (Property 3). Raises ``ValueError`` on violation so
    a construction bug surfaces loudly rather than producing a silent bad matrix.
    """
    nx, ny = matrix.shape
    rim_types = {"mountain_rim", "water", "zoneline_gap"}
    seg_type = {k: e.edge_type for k, e in enumerate(matrix.edges)}
    for i in range(nx):
        for j in range(ny):
            c = matrix.cells[i, j]
            if c.node_type not in NODE_TYPES:
                raise ValueError(f"cell ({i},{j}) has invalid node_type {c.node_type!r}")
            if c.intent not in INTENT_TAGS:
                raise ValueError(f"cell ({i},{j}) has invalid intent {c.intent!r}")
            is_perimeter = i in (0, nx - 1) or j in (0, ny - 1)
            if is_perimeter:
                if c.edge_segment is None:
                    raise ValueError(f"perimeter cell ({i},{j}) has no edge_segment")
                if seg_type.get(c.edge_segment) == "vista":
                    if c.node_type != "plains" or c.intent != "scenic":
                        raise ValueError(
                            f"perimeter cell ({i},{j}) of a vista edge is "
                            f"{c.node_type!r}/{c.intent!r}, not scenic plains")
                elif c.node_type not in rim_types:
                    raise ValueError(
                        f"perimeter cell ({i},{j}) node_type {c.node_type!r} is not a Rim type"
                    )
    if not _single_water_region(matrix.cells, nx, ny):
        raise ValueError("water cells do not form a single connected region")
