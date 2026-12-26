"""
analyzer/traverse.py
--------------------
Mesh-based traversability validator.

Answers the question the acceptance checklist's section B (Navigability) asks a
human to walk every zone for: *can a player actually walk to every room from
the entrance?* — automatically, on the **real generated mesh** (the TER that
ships in the .eqg), not on the room graph. The room graph is used only as the
oracle for what SHOULD be reachable (every room's floor footprint); the proof
of reachability is a walk across the actual triangles.

Why the mesh and not the graph: the standing lesson in this repo is that the
graph/analysis can report "connected" while the render is broken (misaligned
stairs, cliff ramps, oversized steps all passed the structural tests and were
only caught by eye). EQ collision is per-triangle — the mesh *is* the collision
model — so a mesh walk is faithful to how the client actually moves.

The agent model
---------------
EQ scale: 1 unit ~= 1 foot, a player is ~6 units tall, Z is up. A triangle is
"standable" when its face normal points up steeply enough (slope <= the walkable
cap). Two standable triangles connect if an agent can step between them: they
are horizontally adjacent (share mesh geometry, or their footprints touch) and
the vertical gap between them at the shared boundary is within the max step-up.
This is what catches cliff ramps (slope too steep) and oversized stairs (step
gap too tall) — the exact failures per-triangle/component-count checks miss.

Drops (district races step 31)
------------------------------
A floor edge the agent can walk off and fall from, onto floor more than the step-up
and at most ``max_drop`` below with nothing in the way, is a ONE-WAY link, upper to
lower (:func:`find_drops`). A room passes only if the player can reach it from the
entrance AND go on from it to a climax (step 457, "one way past a point": a forward flood
from the entrance and a backward one from the climax rooms over the reversed links,
``layout.one_way_reach``, the rule the layout keeps its drops by). A zone whose pacing marked
no climax keeps the rule before it: the way back to the entrance (strong connectivity). A
room reached by falling with no way on fails as "trapped" (:data:`TRAPPED`). With no drop the
two floods are today's one undirected flood, so the report is unchanged.

Swims (vertical travel step 38)
-------------------------------
Two floors one body of water joins, where the player can climb out at each end within
the step-up of the water line, are linked both ways (:func:`find_swims`): a flooded
shaft is a way up and down, as in the client. The water is the ZoneSpec's
``RegionSpec(kind="water")`` volumes (:func:`water_volumes`); with none the report is
unchanged.

Climbs (ladders step 308)
-------------------------
A ladder is a marked model, not a ramp: the mesh under it is floor and an upright face. The
two floors at a ladder's foot and top are linked both ways (:func:`find_climbs`), only where
a ZON object whose model starts ``OBJ_LADDER`` stands at the spec's ``LadderSpec``, its length
covering foot to top (its top within stock's overshoot band of the upper floor) and a body's
room of floor at each end. A record alone links nothing. With no ladder the report is
unchanged.

Usage::

    python -m analyzer.traverse output/badseed.eqg
    python -m analyzer.traverse output/badseed.eqg --spec output/badseed.json
    python -m analyzer.traverse badseed              # resolves output/badseed.*
    python -m analyzer.traverse output/badseed.eqg --slope-cap 40 --step-up 3
    python -m analyzer.traverse output/badseed.eqg --max-drop 0     # no one-way drops
"""

from __future__ import annotations

import hashlib
import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from scipy.ndimage import binary_dilation, binary_erosion, label

from analyzer.shipped import FLAG_PASSABLE, ColumnMesh, ShippedMesh, placed_in
from generators.geometry import mouth_strips
from generators.outline import contains_many
from generators.routing import Rect, corridor_route, route_footprint
from generators.semantics import body_height, corridor_race
from generators.shapes.bridges import _bridge_slots, bridge_layout
from generators.shapes.doors import _door_openings, drop_end
from generators.shapes.routes import _waypoint_zs
from generators.shapes.stairs import is_auto_stair, stair_layout
from generators.shapes.tops import _solid_ring, boulder_faces, lid_faces, pillar_faces, plinth_faces
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from scene import Scene

if TYPE_CHECKING:
    from analyzer.footprints import Placed


# ---------------------------------------------------------------------------
# Agent model
# ---------------------------------------------------------------------------

@dataclass
class AgentModel:
    """
    The walking agent, in EQ world units (1u ~= 1 foot; player ~6u tall; Z up).

    walkable_slope_deg
        Maximum surface slope the agent can stand on / climb. 40 deg matches the
        dungeon/cave terrain backend's ``max_walkable_grad = 0.85`` (tan 40 deg
        ~= 0.84). Faces steeper than this are "unwalkable" (cliff ramps).
    max_step_up
        Maximum vertical gap between two otherwise-adjacent walkable surfaces the
        agent can step up/over. EQ's client step tolerance is small relative to
        the ~6u player height; a 15u stair step is plainly impassable, a ~7u step
        is borderline-too-tall. 3.0u is a generous-but-honest climbable gap.
    adjacency_eps
        Horizontal tolerance (world units) for treating two triangle footprints
        as touching when they don't share a mesh edge. Covers T-junctions and the
        seams where a corridor mesh meets a room floor mesh.
    """
    walkable_slope_deg: float = 40.0
    max_step_up: float = 3.0
    adjacency_eps: float = 2.0
    player_height: float = 6.0
    # The deepest fall the gate reads as a one-way link (u, district races decision 2);
    # 0 (or anything up to ``max_step_up``) switches the directed pass off.
    max_drop: float = 80.0

    @property
    def min_up_normal(self) -> float:
        """normal.z threshold: cos(slope) for a standable face."""
        return math.cos(math.radians(self.walkable_slope_deg))

    @property
    def min_tread(self) -> float:
        """Shortest stair tread the agent can stand on: ``adjacency_eps``.

        The walk joins two floor faces whose footprints come within
        ``adjacency_eps`` of each other in XY. A tread shorter than that lets
        the tread below it and the tread above it "touch", so the agent model
        can no longer tell the tread apart from a seam: it is not a place to
        stand, only a crack between two risers. Tied to the agent so a finer
        seam tolerance allows finer treads. (Generated stairs start at a 4 u
        tread, design "Staircases".)
        """
        return self.adjacency_eps


# ---------------------------------------------------------------------------
# Bowl-gate parameters (wilderness; defaulted so the dungeon gate is unchanged)
# ---------------------------------------------------------------------------
#
# The dungeon/city gate asks one question: "is every ROOM reachable from the
# safe point?" — a full-connectivity flood over the whole walk surface. A
# wilderness zone needs two MORE guarantees proved on the same built mesh
# (Requirement 4): reachability among ONLY the playable interior (scenic rim /
# distant mountains are deliberately unreachable and must NOT be required —
# Req 4.1/12.3), and that the Spawn flood does NOT escape the bowl except
# through a declared `zoneline` gap (the Rim-seal check — Req 4.3/4.4).
#
# ``BowlGateParams`` carries exactly those extra inputs, and NOTHING about it
# touches the default path: ``validate(bowl=None)`` runs the identical flood and
# produces the identical ``TraversalReport`` the dungeon gate always has. The
# params are supplied (by wave-4 task 10.2, which implements the invariant on
# top of this plumbing) only for a wilderness build.
#
# --- Off-map / zoneline marker representation (Open Decision, RESOLVED here) ---
#
# The design left open how the "exterior / off-map" marker the Rim-seal check
# floods against is represented on the mesh. The two candidates were:
#
#   (a) SENTINEL FACES — synthesize a thin strip of fake triangles just beyond
#       each non-`zoneline` Rim segment and splice them into the walk surface so
#       the flood can "reach the exterior" as ordinary adjacency.
#   (b) EXTERIOR XY BAND — declare a 2D region (an axis-aligned XY rect per
#       non-`zoneline` segment) sitting OUTSIDE the rim ridge, and after the
#       normal Spawn flood, check whether any REACHED face's centroid XY falls
#       inside that band. No mesh mutation at all.
#
# CHOICE: **(b) exterior XY band.** Why:
#   * It reuses the existing surface and flood UNTOUCHED — ``build_walk_surface``
#     and ``flood_reachable`` run exactly as for a dungeon; the bowl check is a
#     pure post-flood test over ``surf.centroids`` of the reached set. The task's
#     hard rule is "reuse the existing agent + surface builder, do NOT invent a
#     parallel surface builder"; sentinel faces would mean synthesizing geometry
#     and wiring it into the union-find/adjacency — exactly a parallel builder.
#   * Soundness matches the sealing mechanism. A `mountain` segment seals by
#     slope (its rim faces are non-standable, so the flood never climbs the
#     ridge); a `river` segment seals via the Invisible_Wall excluding
#     beyond-edge faces from adjacency. In BOTH cases the walkable floor simply
#     stops before the exterior band — so "did a reached face land in the band?"
#     is a faithful proxy for "did the flood escape the bowl here?" A sentinel
#     face would have to be glued on with the SAME adjacency rules to be
#     faithful anyway, buying nothing over testing the band directly.
#   * It is the cleaner thing for 10.2 to consume: the band is plain data
#     (rects), trivially derived from the matrix perimeter geometry, and the
#     check is a vectorised point-in-rect over the reached centroids. A zoneline
#     gap, by contrast, is asserted reachable-and-leading-off-map by placing its
#     OWN band and requiring a reached face in it — the same primitive, inverted.
#
# So an off-map marker IS an ``OffMapBand`` (an XY rect tagged with the Rim
# segment it guards and whether it is the intended `zoneline` leak). 10.2 floods
# as today, then checks the reached centroids against these bands.


@dataclass
class OffMapBand:
    """An exterior XY region just beyond one Rim segment, for the seal check.

    The band is an axis-aligned rectangle ``(x0, y0, x1, y1)`` in world XY lying
    OUTSIDE the rim ridge of segment ``segment_id``. ``is_zoneline`` marks the
    one intended leak: for a `zoneline` segment the gate REQUIRES a reached face
    in the band (the gap leads off-map, Req 4.5); for every other (`mountain` /
    `river`) segment the gate FORBIDS any reached face in the band (reaching it
    is a bowl-leak, Req 4.4). This is the resolved representation of the off-map
    marker — an exterior band the reachable set is checked against, not a
    sentinel face spliced into the mesh (see the module note above).

    Produced from the matrix perimeter by task 10.2 / the bowl assembler; a
    verdict is computed by :func:`reached_off_map_segments`.
    """
    segment_id: str
    band: Tuple[float, float, float, float]   # (x0, y0, x1, y1) world XY
    is_zoneline: bool = False


@dataclass
class BowlGateParams:
    """The defaulted extra inputs that turn the dungeon gate into the bowl gate.

    Every field defaults to empty/None so that a ``validate`` call that does not
    pass a ``BowlGateParams`` (the dungeon/city path) is byte-for-byte the
    gate it always was — no field here is consulted on that path.

    playable_mask
        The set of standable face indices that count as *playable* interior
        (Spawn ground + playable POI anchors/ground). When supplied, the bowl
        gate (10.2) proves reachability among ONLY these faces, so scenic rim /
        distant-mountain faces are not required to be reachable (Req 4.1, 12.3).
        ``None`` means "no playable restriction" — the whole walk surface, i.e.
        today's full-connectivity semantics.
    off_map_bands
        The exterior XY bands guarding each Rim segment (one per non-`zoneline`
        segment to forbid, plus one per `zoneline` gap to require). Empty means
        the Rim-seal check is not run.
    spawn_point
        The world point the bowl flood seeds from (Spawn). ``None`` falls back to
        the spec's ``safe_point`` — the same seed the dungeon gate already uses —
        so leaving it unset changes nothing.
    """
    playable_mask: Optional[set] = None
    off_map_bands: List[OffMapBand] = field(default_factory=list)
    spawn_point: Optional[Tuple[float, float, float]] = None


def reached_off_map_segments(surf: "WalkSurface", reached: set,
                             bands: List[OffMapBand]) -> Dict[str, bool]:
    """Which off-map bands the Spawn flood landed in — the Rim-seal primitive.

    Pure helper (no verdict, no pass/fail): given a completed reachable set
    (face indices from :func:`flood_reachable`) and the exterior ``bands``,
    returns ``{segment_id: reached_into_band}`` — True iff at least one reached
    standable face has its centroid XY inside that band's rectangle. This is the
    single point-in-rect-over-reached-centroids test the resolved off-map-band
    representation needs; the ACTUAL bowl invariant (task 10.2) interprets the
    result: for a non-`zoneline` segment ``True`` is a bowl-leak naming the
    segment (Req 4.4); for a `zoneline` segment ``True`` is the required,
    intended leak (Req 4.5).

    Separated out here (rather than in 10.2) because it is the mechanical
    consequence of CHOOSING the exterior-XY-band representation, and keeping it
    beside the dataclass lets 10.2's invariant read as plain policy over this
    primitive. It never mutates the surface or the reached set.
    """
    result: Dict[str, bool] = {}
    if not bands:
        return result
    if reached:
        reached_idx = np.fromiter(reached, dtype=np.int64, count=len(reached))
        cen = surf.centroids[reached_idx]
        rx, ry = cen[:, 0], cen[:, 1]
    else:
        rx = ry = np.zeros(0, dtype=np.float64)
    for b in bands:
        x0, y0, x1, y1 = b.band
        if len(rx):
            inside = ((rx >= x0) & (rx <= x1) & (ry >= y0) & (ry <= y1))
            result[b.segment_id] = bool(inside.any())
        else:
            result[b.segment_id] = False
    return result


# ---------------------------------------------------------------------------
# Report structures
# ---------------------------------------------------------------------------

@dataclass
class RoomResult:
    room_id: str
    role: str
    reachable: bool
    floor_faces: int             # standable faces inside the room footprint
    reached_faces: int           # of those, how many are in the reachable set
    reason: str = ""             # why unreachable (empty if reachable)


@dataclass
class CorridorResult:
    """One corridor's floor-continuity verdict (Requirement 5.2).

    A corridor is ``connected`` when a walkable path exists FROM its ``from_room``
    floor TO its ``to_room`` floor *within the corridor's own region* — the route
    footprint (grown by the agent's adjacency tolerance) plus the two rooms'
    footprints, MINUS every other room's footprint. Excluding third-room
    footprints (design decision: the continuity path may not enter a third
    room's footprint) is what turns a corridor that only "reaches" its far room
    by cutting through room C — through C's collidable walls, a path no player
    has — into a reported failure instead of a silent pass.

    ``reason`` is "" when connected, else one of:
      * ``"no floor in from_room"`` — no standable floor face in A's footprint
        within the region.
      * ``"no floor in to_room"``   — likewise for B.
      * ``"gap"``                   — floor at both ends but no walkable path
        between them in the region.
      * ``"crosses room <id>"``     — not connected AND a route leg penetrates a
        third room by more than ``adjacency_eps`` (the far room is only
        reachable through that room).
      * ``"conflicts with corridor <id>"`` — set by the corridor–corridor
        conflict check (design decision 16), independent of the flood above.
    """
    corridor_id: str
    from_room: str
    to_room: str
    connected: bool
    reason: str = ""


@dataclass
class OutlineResult:
    """One shaped room's verdict (step 8, Requirement 3). ``reason`` is "" when it
    passes, else one of:

      * ``"door without a throat at <side> <c0>..<c1>"``
      * ``"throat <rect> does not reach the core"``
      * ``"wall across throat <rect>"``
      * ``"no walkable path from the core to throat <rect>"``
      * ``"no walkable floor in the core"``
      * ``"open seam at (x, y, z)"``
    """
    room_id: str
    ok: bool
    reason: str = ""


@dataclass
class TraversalReport:
    zone_name: str
    agent: AgentModel
    total_rooms: int
    reachable_rooms: int
    rooms: List[RoomResult] = field(default_factory=list)
    # Diagnostics about the mesh as a whole
    total_faces: int = 0
    standable_faces: int = 0
    reachable_faces: int = 0
    seed_face: Optional[int] = None
    notes: List[str] = field(default_factory=list)
    # Corridor floor continuity (Requirement 5.2). Filled only when
    # ``validate(check_corridors=True)`` runs; empty otherwise. ``conflicts`` is
    # the list of corridor-id pairs whose walkable floors cross too close in Z
    # (design decision 12/16).
    corridors: List[CorridorResult] = field(default_factory=list)
    conflicts: List[Tuple[str, str]] = field(default_factory=list)
    checked_corridors: bool = False
    # Shaped rooms' verdicts (step 8); empty when no room has an Outline.
    outlines: List[OutlineResult] = field(default_factory=list)
    # The walk surface ``validate`` built, so the outline extractor can reuse it
    # (M2 Pipeline post-pass). Not serialised; ``None`` on other report paths.
    surface: Optional["WalkSurface"] = field(default=None, repr=False,
                                             compare=False)
    # The room gate's mesh part this report was judged against (``report_with_props``),
    # so a caller can keep it for a later build of the same TER. Not serialised.
    shell: Optional["Shell"] = field(default=None, repr=False, compare=False)

    @property
    def passed(self) -> bool:
        return (self.total_rooms > 0 and self.reachable_rooms == self.total_rooms
                and all(o.ok for o in self.outlines))

    @property
    def corridors_passed(self) -> bool:
        """True when every corridor is connected and no pair conflicts.

        ``True`` when corridors were not checked, so a caller that doesn't ask
        for continuity sees no regression (umbrella Req 4.2 ``passed`` is
        unaffected).
        """
        if not self.checked_corridors:
            return True
        return all(c.connected for c in self.corridors) and not self.conflicts

    def summary(self) -> str:
        lines: List[str] = []
        status = "PASS" if self.passed else "FAIL"
        lines.append(f"[{status}] traversability: {self.zone_name}")
        lines.append(
            f"  agent: slope<={self.agent.walkable_slope_deg:.0f}deg  "
            f"step-up<={self.agent.max_step_up:.1f}u  "
            f"player~{self.agent.player_height:.0f}u"
        )
        lines.append(
            f"  mesh:  {self.total_faces} faces  "
            f"{self.standable_faces} standable  "
            f"{self.reachable_faces} reachable from safe point"
        )
        lines.append(
            f"  rooms: {self.reachable_rooms}/{self.total_rooms} reachable"
        )
        for r in self.rooms:
            mark = "OK " if r.reachable else "XX "
            detail = f"floor_faces={r.floor_faces} reached={r.reached_faces}"
            if r.reachable:
                lines.append(f"    {mark}{r.room_id:<10} [{r.role}] {detail}")
            else:
                lines.append(
                    f"    {mark}{r.room_id:<10} [{r.role}] {detail}  -> {r.reason}"
                )
        if self.checked_corridors:
            n_ok = sum(1 for c in self.corridors if c.connected)
            cstatus = "PASS" if self.corridors_passed else "FAIL"
            lines.append(
                f"  corridors: [{cstatus}] {n_ok}/{len(self.corridors)} continuous"
                + (f", {len(self.conflicts)} conflict(s)" if self.conflicts else "")
            )
            for c in self.corridors:
                if not c.connected:
                    lines.append(
                        f"    XX {c.corridor_id:<10} {c.from_room}->{c.to_room}"
                        f"  -> {c.reason}"
                    )
            for ci, cj in self.conflicts:
                lines.append(f"    !! {ci} conflicts with {cj}")
        for o in self.outlines:
            if not o.ok:
                lines.append(f"    XX outline {o.room_id:<10} -> {o.reason}")
        for n in self.notes:
            lines.append(f"  note: {n}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# What is judged
# ---------------------------------------------------------------------------

def scene_of(zone: "Scene | str | Path") -> Scene:
    """``zone`` itself when it is a scene, as a build's own gate hands over; else the archive at
    that path, read into one for a caller that has only the file."""
    if isinstance(zone, Scene):
        return zone
    from exporters.eq.read import read_scene
    return read_scene(zone)


# ---------------------------------------------------------------------------
# Surface extraction + walkable adjacency
# ---------------------------------------------------------------------------

@dataclass
class WalkSurface:
    """Per-triangle walkable-surface model derived from the TER mesh."""
    verts: np.ndarray             # (V, 3) float
    faces: np.ndarray             # (F, 3) int
    normals: np.ndarray           # (F, 3) geometric face normals (unit)
    centroids: np.ndarray         # (F, 3)
    standable: np.ndarray         # (F,) bool
    adjacency: Dict[int, List[int]]   # standable face -> neighbouring standable faces
    # (F,) int: connected-component root (a standable face index) per standable
    # face; -1 for non-standable faces. Populated by ``build_walk_surface`` from
    # the union-find it keeps while wiring adjacency, so two standable faces are
    # in the same walkable component iff ``component[i] == component[j]``. This
    # is exactly the partition ``flood_reachable`` would recover, exposed once
    # instead of reflooded.
    component: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    # (F,) bool: the face is solid (collidable). A ``FLAG_PASSABLE`` face (a flooded room's
    # water surface) is neither floor nor wall to the client, so the checks that read walls
    # and seams from the mesh skip it. Empty means every face is solid.
    solid: np.ndarray = field(default_factory=lambda: np.zeros(0, bool))


def _solid(surf: "WalkSurface") -> np.ndarray:
    """(F,) bool: which faces are solid (all of them when the surface carries no mask)."""
    solid = getattr(surf, "solid", ())   # a surface from tests/reference_traverse.py has none
    return solid if len(solid) == len(surf.faces) else np.ones(len(surf.faces), bool)


# ---------------------------------------------------------------------------
# XY contact geometry (footprint-proximity adjacency)
# ---------------------------------------------------------------------------
#
# Two standable triangles are walkably adjacent across a mesh seam only when
# their floors ACTUALLY MEET: their XY footprints touch (overlap, or abut within
# adjacency_eps) AND the two floor heights agree where they touch (within
# max_step_up). The old test asked only whether the two XY BOUNDING BOXES came
# within eps on each axis independently, which "touches" triangles that are
# tens of units apart (offset on the other axis) or stacked at different heights
# -- that is the source of the false PASSes. These helpers do the honest test:
# the true minimum XY distance between the two triangles, and each triangle's
# interpolated floor height at the point where they come closest.

#: A point on a triangle's edge is in it to the precision its vertices are stored at: the
#: mesh's float32 (step 415: lizardman seed 67's treasure POI lay exactly on the diagonal two
#: floor triangles share, and at a fixed 1e-9 neither claimed it, so the gate couldn't reach it).
_F32_EPS = float(np.finfo(np.float32).eps)


def _bary_tol(det, mag, per):
    """The barycentric slack for a point on an edge: a float32 rounding of the coordinates
    (``mag``, the largest magnitude) moves a barycentric by about ``mag * eps * per / |det|``
    (``per`` the triangle's XY perimeter, ``det`` twice its signed area); four times that, and
    never under 1e-9."""
    return np.maximum(1e-9, 4.0 * _F32_EPS * mag * per / np.abs(det))


def _point_in_tri_xy(px: float, py: float, tri: np.ndarray) -> bool:
    """Is (px, py) inside triangle ``tri`` (XY projection, inclusive edges)?"""
    ax, ay = tri[0, 0], tri[0, 1]
    bx, by = tri[1, 0], tri[1, 1]
    cx, cy = tri[2, 0], tri[2, 1]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(det) < 1e-12:
        return False
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    tol = 1e-9
    return l1 >= -tol and l2 >= -tol and l3 >= -tol


def _seg_seg_closest_xy(p1, p2, p3, p4):
    """
    Closest pair of points between 2D segments p1p2 and p3p4. Returns
    (distance, mid_xy) where mid_xy is the midpoint of the closest pair.
    """
    p1 = np.asarray(p1, float); p2 = np.asarray(p2, float)
    p3 = np.asarray(p3, float); p4 = np.asarray(p4, float)

    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])

    # Proper intersection -> distance 0 at the crossing point.
    d1, d2 = ccw(p3, p4, p1), ccw(p3, p4, p2)
    d3, d4 = ccw(p1, p2, p3), ccw(p1, p2, p4)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
        den = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0])
        if abs(den) > 1e-12:
            t = ((p1[0] - p3[0]) * (p3[1] - p4[1]) -
                 (p1[1] - p3[1]) * (p3[0] - p4[0])) / den
            ip = p1 + t * (p2 - p1)
            return 0.0, ip
        return 0.0, (p1 + p3) * 0.5

    def pt_seg(p, a, b):
        ab = b - a
        denom = ab.dot(ab)
        t = 0.0 if denom <= 1e-12 else float(np.clip((p - a).dot(ab) / denom, 0.0, 1.0))
        proj = a + t * ab
        return float(np.linalg.norm(p - proj)), proj

    best_d = float("inf")
    best_mid = None
    for p, a, b in ((p1, p3, p4), (p2, p3, p4), (p3, p1, p2), (p4, p1, p2)):
        d, proj = pt_seg(p, a, b)
        if d < best_d:
            best_d = d
            best_mid = (p + proj) * 0.5
    return best_d, best_mid


def _tri_tri_xy_contact(ti: np.ndarray, tj: np.ndarray):
    """
    Minimum XY distance between triangles ``ti`` and ``tj`` and a representative
    contact point. Returns (distance, point_xy). Distance is 0 when they
    genuinely overlap (a vertex of one inside the other, or edges crossing);
    otherwise it is the closest edge-to-edge gap. ``point_xy`` is where they
    come closest -- the spot to compare floor heights at.
    """
    # Containment: a vertex of one triangle inside the other => real overlap.
    for v in ti[:3, :2]:
        if _point_in_tri_xy(v[0], v[1], tj):
            return 0.0, np.asarray(v, float)
    for v in tj[:3, :2]:
        if _point_in_tri_xy(v[0], v[1], ti):
            return 0.0, np.asarray(v, float)

    ei = [(ti[k, :2], ti[(k + 1) % 3, :2]) for k in range(3)]
    ej = [(tj[k, :2], tj[(k + 1) % 3, :2]) for k in range(3)]
    best_d = float("inf")
    best_pt = None
    for a, b in ei:
        for c2, d2 in ej:
            d, mid = _seg_seg_closest_xy(a, b, c2, d2)
            if d < best_d:
                best_d = d
                best_pt = mid
                if best_d == 0.0:
                    return best_d, best_pt
    return best_d, best_pt


#: Slack on the seam-contact limits (``adjacency_eps`` and ``max_step_up``). Both are
#: inclusive, and the contact point and its interpolated heights carry rounding that
#: depends on each face's vertex order: two flat floors exactly 3 u apart compared as
#: 3.0 or 3.0000000000000004, so whether they joined changed with face order. The map
#: outline already allows the same slack (``generators.mapgeom._Z_TOL``).
CONTACT_TOL = 1e-6


def _plane_z_at(tri: np.ndarray, px: float, py: float) -> float:
    """
    Height of the plane through ``tri`` at (px, py), via barycentric
    interpolation on the XY projection. Falls back to the mean vertex Z when the
    triangle is XY-degenerate.
    """
    ax, ay = tri[0, 0], tri[0, 1]
    bx, by = tri[1, 0], tri[1, 1]
    cx, cy = tri[2, 0], tri[2, 1]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(det) < 1e-12:
        return float((tri[0, 2] + tri[1, 2] + tri[2, 2]) / 3.0)
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    return float(l1 * tri[0, 2] + l2 * tri[1, 2] + l3 * tri[2, 2])


# ---- The same three helpers over many pairs at once -------------------------
#
# The seam passes (``build_walk_surface`` and ``_local_adjacency``) ask the contact
# question of thousands of face pairs; one Python call per pair was about half a
# gate run (test-speed task 6). These are the scalar helpers above written over
# arrays: the same float64 operations in the same order, so every distance,
# contact point and height is bitwise the scalar one, and ties go the same way
# (the scalar code keeps the FIRST strict minimum; ``argmin`` returns the first).

def _in_tri_xy_batch(px, py, T, f32: bool = False):
    """``_point_in_tri_xy`` per row: points (N,) against triangles ``T`` (N, 3, >=2).

    ``f32`` widens the edge slack to the float32 rounding of the coordinates
    (``_bary_tol``), for a point looked up on the floor: a point on an edge two
    triangles share is then in at least one. The contact tests keep the scalar test's
    fixed 1e-9, which their parity with ``_tri_tri_xy_contact`` depends on."""
    ax, ay = T[:, 0, 0], T[:, 0, 1]
    bx, by = T[:, 1, 0], T[:, 1, 1]
    cx, cy = T[:, 2, 0], T[:, 2, 1]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    ok = np.abs(det) >= 1e-12
    det = np.where(ok, det, 1.0)
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    tol = 1e-9
    if f32:
        mag = np.abs(px)
        for v in (py, ax, ay, bx, by, cx, cy):
            mag = np.maximum(mag, np.abs(v))
        per = np.hypot(ax - bx, ay - by) + np.hypot(bx - cx, by - cy) + np.hypot(cx - ax, cy - ay)
        tol = _bary_tol(det, mag, per)
    return ok & (l1 >= -tol) & (l2 >= -tol) & (l3 >= -tol)


def _plane_z_at_batch(T, px, py):
    """``_plane_z_at`` per row: triangles ``T`` (N, 3, 3) at points (N,)."""
    ax, ay = T[:, 0, 0], T[:, 0, 1]
    bx, by = T[:, 1, 0], T[:, 1, 1]
    cx, cy = T[:, 2, 0], T[:, 2, 1]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    flat = np.abs(det) < 1e-12
    det = np.where(flat, 1.0, det)
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    z = l1 * T[:, 0, 2] + l2 * T[:, 1, 2] + l3 * T[:, 2, 2]
    return np.where(flat, (T[:, 0, 2] + T[:, 1, 2] + T[:, 2, 2]) / 3.0, z)


def _pt_seg_batch(p, a, b):
    """``_seg_seg_closest_xy``'s ``pt_seg`` per row: (distance, midpoint of p and its
    projection), points ``p`` and segments ``a``-``b`` each (..., 2)."""
    abx, aby = b[..., 0] - a[..., 0], b[..., 1] - a[..., 1]
    denom = abx * abx + aby * aby
    dx, dy = p[..., 0] - a[..., 0], p[..., 1] - a[..., 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.clip((dx * abx + dy * aby) / denom, 0.0, 1.0)
    t = np.where(denom <= 1e-12, 0.0, t)
    projx, projy = a[..., 0] + t * abx, a[..., 1] + t * aby
    ex, ey = p[..., 0] - projx, p[..., 1] - projy
    d = np.sqrt(ex * ex + ey * ey)
    return d, np.stack([(p[..., 0] + projx) * 0.5, (p[..., 1] + projy) * 0.5], axis=-1)


def _seg_seg_closest_xy_batch(p1, p2, p3, p4):
    """``_seg_seg_closest_xy`` per row: (distance (...,), point (..., 2)), segments
    ``p1``-``p2`` and ``p3``-``p4`` (..., 2) (any leading shape, broadcast)."""
    def ccw(a, b, c):
        return (c[..., 1] - a[..., 1]) * (b[..., 0] - a[..., 0]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])

    d1, d2 = ccw(p3, p4, p1), ccw(p3, p4, p2)
    d3, d4 = ccw(p1, p2, p3), ccw(p1, p2, p4)
    proper = ((d1 > 0) != (d2 > 0)) & ((d3 > 0) != (d4 > 0))
    den = ((p1[..., 0] - p2[..., 0]) * (p3[..., 1] - p4[..., 1])
           - (p1[..., 1] - p2[..., 1]) * (p3[..., 0] - p4[..., 0]))
    crossing = np.abs(den) > 1e-12
    with np.errstate(divide="ignore", invalid="ignore"):
        t = ((p1[..., 0] - p3[..., 0]) * (p3[..., 1] - p4[..., 1]) -
             (p1[..., 1] - p3[..., 1]) * (p3[..., 0] - p4[..., 0])) / np.where(crossing, den, 1.0)
    ip = np.where(crossing[..., None], p1 + t[..., None] * (p2 - p1), (p1 + p3) * 0.5)

    cands = [_pt_seg_batch(p1, p3, p4), _pt_seg_batch(p2, p3, p4),
             _pt_seg_batch(p3, p1, p2), _pt_seg_batch(p4, p1, p2)]
    ds = np.stack([c[0] for c in cands], axis=-1)            # (..., 4)
    mids = np.stack([c[1] for c in cands], axis=-2)          # (..., 4, 2)
    k = np.argmin(ds, axis=-1)[..., None]
    d = np.where(proper, 0.0, np.take_along_axis(ds, k, axis=-1)[..., 0])
    pt = np.where(proper[..., None], ip, np.take_along_axis(mids, k[..., None], axis=-2)[..., 0, :])
    return d, pt


def _tri_tri_xy_contact_batch(TI: np.ndarray, TJ: np.ndarray):
    """``_tri_tri_xy_contact`` per row of ``TI``, ``TJ`` (N, 3, 3): (distance (N,),
    point (N, 2)). A vertex inside the other triangle wins first (TI's vertices in
    order, then TJ's); otherwise the nearest of the nine edge pairs, in the scalar
    loop's order (step 122: the nine in one broadcast, TI's edge k by TJ's edge m)."""
    n = len(TI)
    dist = np.full(n, np.inf)
    pt = np.zeros((n, 2))
    todo = np.ones(n, bool)
    for src, other in ((TI, TJ), (TJ, TI)):
        for k in range(3):
            hit = todo & _in_tri_xy_batch(src[:, k, 0], src[:, k, 1], other)
            dist[hit] = 0.0
            pt[hit] = src[hit, k, :2]
            todo &= ~hit
    rest = np.nonzero(todo)[0]
    if len(rest):
        A, B = TI[rest, :, :2], TJ[rest, :, :2]
        nxt = [1, 2, 0]
        d, p = _seg_seg_closest_xy_batch(A[:, :, None, :], A[:, nxt, None, :],
                                         B[:, None, :, :], B[:, None, nxt, :])
        ds = d.reshape(len(rest), 9)                          # (R, 9), k by m
        best = np.argmin(ds, axis=1)
        rows = np.arange(len(rest))
        dist[rest] = ds[rows, best]
        pt[rest] = p.reshape(len(rest), 9, 2)[rows, best]
    return dist, pt


#: How far each way across a seam the wall test reaches into the two floors (u).
SEAM_REACH = 0.5
#: Samples per edge (between its corners) the wall test looks along for where a seam is.
_SEAM_SAMPLES = 7


def _seam_walls(T: np.ndarray, solid: np.ndarray, nz: np.ndarray):
    """The solid walls a seam may not join floors through (step 83): ``(walls (W, 3, 3),
    grid)``, every solid face steeper than 45 deg (``|nz| < 0.7``, as the Feature and
    Transition checks read a wall) and the XY cells each one touches."""
    walls = T[solid & (np.abs(nz) < 0.7)]
    if not len(walls):
        return walls, {}
    return walls, _WallGrid(_cells(walls[:, :, :2].min(axis=1) - 0.01,
                                   walls[:, :, :2].max(axis=1) + 0.01, _WALL_CELL))


def _surface_walls(surf: "WalkSurface"):
    """:func:`_seam_walls` of ``surf``'s solid faces, worked out once per surface (the
    corridor and room checks ask it of many regions)."""
    walls = surf.__dict__.get("_seam_walls")
    if walls is None:
        walls = _seam_walls(surf.verts[surf.faces], _solid(surf), surf.normals[:, 2])
        surf.__dict__["_seam_walls"] = walls
    return walls


def _seam_probe(TI: np.ndarray, TJ: np.ndarray, eps: float):
    """Across each seam ``TI``-``TJ`` (N, 3, 3): (start (N, 2), end (N, 2), ok (N,)), a short
    walk from inside ``TI`` over the seam into ``TJ`` at the middle of where the two touch.
    The points on ``TI``'s edges within ``eps`` of ``TJ`` (its corners, samples along each edge
    and the feet of ``TJ``'s corners) are where they touch; the one nearest their mean is the
    middle, away from a door jamb at either end. The walk starts ``SEAM_REACH`` from it
    toward ``TI``'s centroid and ends as far from ``TJ``'s nearest point toward ``TJ``'s, so
    it crosses a wall standing on the seam (even one on a corner both floors touch). ``ok`` is
    False where no sample is near (an edge-crossing contact): no probe, no wall test."""
    n = len(TI)
    A = TI[:, :, :2]
    # Per edge of TI: its samples, then the feet of TJ's corners on it (step 122: each
    # edge's in one broadcast, the same products and sums as one sample at a time).
    F = (np.arange(_SEAM_SAMPLES + 1) / (_SEAM_SAMPLES + 1))[None, :, None]
    C = TJ[:, :, :2]
    pts = []
    for k in range(3):
        a, b = A[:, k], A[:, (k + 1) % 3]
        ab = b - a
        pts.append(a[:, None, :] + F * ab[:, None, :])
        den = np.maximum(ab[:, 0] * ab[:, 0] + ab[:, 1] * ab[:, 1], 1e-12)[:, None]
        w = C - a[:, None, :]                      # the foot of TJ's corner m on this edge
        t = np.clip((w[:, :, 0] * ab[:, 0:1] + w[:, :, 1] * ab[:, 1:2]) / den, 0.0, 1.0)
        pts.append(a[:, None, :] + t[:, :, None] * ab[:, None, :])
    P = np.concatenate(pts, axis=1)                 # (N, S, 2)
    # Each sample's distance to TJ in XY and TJ's nearest point to it: TJ's terms per
    # row, broadcast over its samples (step 122; the same operations as
    # ``_in_tri_xy_batch`` and the edge feet on TJ repeated per sample).
    px, py = P[:, :, 0], P[:, :, 1]
    ax, ay = TJ[:, 0, 0:1], TJ[:, 0, 1:2]
    bx, by = TJ[:, 1, 0:1], TJ[:, 1, 1:2]
    cx, cy = TJ[:, 2, 0:1], TJ[:, 2, 1:2]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    tri_ok = np.abs(det) >= 1e-12
    det = np.where(tri_ok, det, 1.0)
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    inside = tri_ok & (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
    best_d = np.where(inside, 0.0, np.inf)
    best_m = np.full(best_d.shape, -1)              # the nearest edge of TJ; -1 inside
    feet = []
    for m in range(3):
        a, b = TJ[:, m, :2], TJ[:, (m + 1) % 3, :2]
        ab = b - a
        den = np.maximum(ab[:, 0] * ab[:, 0] + ab[:, 1] * ab[:, 1], 1e-12)[:, None]
        t = np.clip(((px - a[:, 0:1]) * ab[:, 0:1] + (py - a[:, 1:2]) * ab[:, 1:2]) / den, 0.0, 1.0)
        qx = a[:, 0:1] + t * ab[:, 0:1]
        qy = a[:, 1:2] + t * ab[:, 1:2]
        d = np.hypot(px - qx, py - qy)
        better = ~inside & (d < best_d)
        best_d = np.where(better, d, best_d)
        best_m = np.where(better, m, best_m)
        feet.append((qx, qy))
    near = best_d <= eps + CONTACT_TOL
    ok = near.any(axis=1)
    cnt = np.maximum(near.sum(axis=1), 1)
    mean = (P * near[:, :, None]).sum(axis=1) / cnt[:, None]
    dist = np.where(near, np.round(np.hypot(*(P - mean[:, None]).transpose(2, 0, 1)), 9), np.inf)
    # Ties go to the least x, then y, so the pick doesn't hang on the face's vertex order.
    tie = dist == dist.min(axis=1)[:, None]
    for c in (0, 1):
        v = np.where(tie, P[:, :, c], np.inf)
        tie &= v == v.min(axis=1)[:, None]
    pick = np.argmax(tie, axis=1)
    rows = np.arange(n)
    p, m = P[rows, pick], best_m[rows, pick]
    q = p.copy()                                    # TJ's nearest point to it (itself inside)
    for k, (qx, qy) in enumerate(feet):
        on = m == k
        q[on, 0], q[on, 1] = qx[on, pick[on]], qy[on, pick[on]]

    def inward(x, tri):
        """``x`` moved ``SEAM_REACH`` toward ``tri``'s centroid (to it, if nearer)."""
        d = tri[:, :, :2].mean(axis=1) - x
        r = np.hypot(d[:, 0], d[:, 1])
        return x + d * (np.minimum(r, SEAM_REACH) / np.maximum(r, 1e-12))[:, None]

    return inward(p, TI), inward(q, TJ), ok


def _through_wall(TI: np.ndarray, TJ: np.ndarray, eps: float, step: float, walls) -> np.ndarray:
    """(N,) bool: does a solid wall (``walls``, from :func:`_seam_walls`) stand across the
    seam ``TI``-``TJ`` (step 83)? Each way over the seam (:func:`_seam_probe` from ``TI``
    and from ``TJ``) is walked just over a step above each floor (a lip the agent steps
    onto doesn't block, as :func:`find_drops` steps off a ledge); a wall face it crosses,
    its edges included (so a walk past a wall's very end is blocked whatever the face
    order), blocks it. A wall stands between the floors when both ways are blocked: a way
    that is clear is a way across."""
    W, grid = walls
    if not len(TI) or not len(W):
        return np.zeros(len(TI), bool)
    # Each row stands alone, so the way back is walked only where the way over is blocked
    # (step 132: most seams are clear, and the second walk was half this test's time).
    out = _probe_blocked(TI, TJ, eps, step, W, grid)
    k = np.nonzero(out)[0]
    if len(k):
        out[k] = _probe_blocked(TJ[k], TI[k], eps, step, W, grid)
    return out


def _probe_blocked(TI, TJ, eps, step, W, grid) -> np.ndarray:
    """(N,) bool: :func:`_through_wall`'s walk from ``TI`` over to ``TJ`` crosses a wall."""
    out = np.zeros(len(TI), bool)
    s, e, ok = _seam_probe(TI, TJ, eps)
    h = step + 0.5
    S = np.column_stack([s, _plane_z_at_batch(TI, s[:, 0], s[:, 1]) + h])
    E = np.column_stack([e, _plane_z_at_batch(TJ, e[:, 0], e[:, 1]) + h])
    # Each walk against the walls in the grid cells of its start, middle and end: every
    # (walk, wall) once, by walk then wall (step 122: as arrays, the pairs the per-walk
    # set built).
    j = np.nonzero(ok)[0]
    if not len(j):
        return out
    mid = (S[j, :2] + E[j, :2]) / 2
    xy = np.concatenate([S[j, :2], mid, E[j, :2]])
    walk = np.tile(j, 3)
    lo, hi, ids = _grid_lookup(grid, np.floor(xy / _WALL_CELL).astype(np.int64))
    n = hi - lo
    if not n.sum():
        return out
    pk = np.repeat(walk, n)
    pt = ids[np.arange(int(n.sum())) - np.repeat(np.cumsum(n) - n - lo, n)]
    # A wall whose heights miss the walk's (by more than the crossing test's own tolerance)
    # can't be crossed (step 157: most pairs from the grid are walls of another storey).
    zlo, zhi = _wall_heights(grid, W)
    wz_lo = np.minimum(S[:, 2], E[:, 2]) - _APART_MARGIN
    wz_hi = np.maximum(S[:, 2], E[:, 2]) + _APART_MARGIN
    near = (zlo[pt] <= wz_hi[pk]) & (zhi[pt] >= wz_lo[pk])
    pk, pt = pk[near], pt[near]
    code = _sorted_unique(pk * len(W) + pt)
    pk, pt = code // len(W), code % len(W)
    crossed = _seg_tri(S[pk], E[pk], W[pt], edge_tol=1e-9)
    out[pk[crossed]] = True
    return out


#: The wall grid's cell (u), :func:`_seam_walls`'s.
_WALL_CELL = 16.0


class _WallGrid(dict):
    """:func:`_cells`' grid of the seam walls, cell -> wall indices, with the same grid
    as sorted arrays for :func:`_grid_lookup` (built on first use)."""

    csr = None
    heights = None


def _wall_heights(grid, W: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Each wall's lowest and highest Z (W,), kept on a :class:`_WallGrid` (step 157)."""
    got = getattr(grid, "heights", None)
    if got is None or len(got[0]) != len(W):
        got = (_min3(W[:, :, 2]), _max3(W[:, :, 2]))
        if isinstance(grid, _WallGrid):
            grid.heights = got
    return got


def _grid_lookup(grid, cells: np.ndarray):
    """For each cell (N, 2) of ``grid`` (cell -> indices): (start (N,), end (N,), ids), so
    cell k's indices are ``ids[start[k]:end[k]]`` (empty for a cell not in the grid)."""
    def code(x, y):          # one sortable int per cell (cells stay far inside +-2**31)
        return (np.asarray(x, np.int64) << 32) + (np.asarray(y, np.int64) + (1 << 31))

    csr = getattr(grid, "csr", None)
    if csr is None:
        keys = sorted(grid)
        if keys:
            parts = [grid[k] for k in keys]
            size = np.array([len(p) for p in parts], np.int64)
            ids = np.concatenate(parts).astype(np.int64)
            codes = code([k[0] for k in keys], [k[1] for k in keys])
        else:
            codes = size = ids = np.zeros(0, np.int64)
        start = np.cumsum(size) - size
        csr = (codes, start, start + size, ids)
        if isinstance(grid, _WallGrid):
            grid.csr = csr
    codes, start, end, ids = csr
    if not len(codes):
        z = np.zeros(len(cells), np.int64)
        return z, z, ids
    want = code(cells[:, 0], cells[:, 1])
    k = np.minimum(np.searchsorted(codes, want), len(codes) - 1)
    found = codes[k] == want
    return np.where(found, start[k], 0), np.where(found, end[k], 0), ids


def _standing_walls(T: np.ndarray, solid: np.ndarray, nz: np.ndarray, faces: np.ndarray,
                    standable: np.ndarray):
    """The walls that may stand on a floor's uncut ground (S-326): :func:`_seam_walls` of
    the solid steep faces that share no vertex with a standable face. A wall welded to a
    floor rises from that floor's own edge (the mesh folds there, and the step 83 seam test
    reads the floors either side); one that shares none stands free on the ground, as
    stock's invisible sides stand on the terrain running on uncut beneath them."""
    floor_v = np.zeros(int(faces.max()) + 1 if len(faces) else 0, bool)
    floor_v[faces[standable].ravel()] = True
    free = solid & ~floor_v[faces].any(axis=1)
    return _seam_walls(T, free, nz)


def _boxes_near_walls(lo: np.ndarray, hi: np.ndarray, grid) -> np.ndarray:
    """(N,) bool: does the XY box ``lo``..``hi`` (N, 2) touch a cell of the wall ``grid``
    (:func:`_seam_walls`')? A summed-area table over the grid's cells, so each box is O(1)."""
    keys = np.array(sorted(grid), np.int64).reshape(-1, 2)
    if not len(keys) or not len(lo):
        return np.zeros(len(lo), bool)
    k0 = keys.min(axis=0)
    shape = keys.max(axis=0) - k0 + 1
    occ = np.zeros((shape[0] + 1, shape[1] + 1), np.int64)
    occ[keys[:, 0] - k0[0] + 1, keys[:, 1] - k0[1] + 1] = 1
    sat = occ.cumsum(0).cumsum(1)
    c0 = np.clip(np.floor(lo / _WALL_CELL).astype(np.int64) - k0, 0, shape)
    c1 = np.clip(np.floor(hi / _WALL_CELL).astype(np.int64) - k0 + 1, 0, shape)
    c1 = np.maximum(c1, c0)
    n = (sat[c1[:, 0], c1[:, 1]] - sat[c0[:, 0], c1[:, 1]]
         - sat[c1[:, 0], c0[:, 1]] + sat[c0[:, 0], c0[:, 1]])
    return n > 0


def _welds_through_walls(tris: np.ndarray, pi: np.ndarray, pj: np.ndarray, eps: float,
                         step: float, walls) -> np.ndarray:
    """(N,) bool: of the welded floor pairs ``pi``-``pj`` (face indices into ``tris``), the
    ones a standing wall (:func:`_standing_walls`) stands between (S-326): step 83's wall
    test (:func:`_through_wall`) run on the shared edge or corner, where the faces touch.
    Only pairs whose boxes reach a wall's cell are walked."""
    out = np.zeros(len(pi), bool)
    W, grid = walls
    if not len(pi) or not len(W):
        return out
    TI, TJ = tris[pi], tris[pj]
    lo = np.minimum(_min3(TI[:, :, :2]), _min3(TJ[:, :, :2]))
    hi = np.maximum(_max3(TI[:, :, :2]), _max3(TJ[:, :, :2]))
    k = np.nonzero(_boxes_near_walls(lo - SEAM_REACH, hi + SEAM_REACH, grid))[0]
    if len(k):
        out[k] = _through_wall(TI[k], TJ[k], eps, step, walls)
    return out


def _seam_joins(TI: np.ndarray, TJ: np.ndarray, eps: float, step: float,
                walls=None) -> np.ndarray:
    """(N,) bool: do faces ``TI`` and ``TJ`` meet across a seam, by the scalar test the
    seam passes apply to one pair: XY contact within ``eps`` and floors within ``step``
    of each other at the contact point (each limit with ``CONTACT_TOL``), and, given the
    mesh's ``walls`` (:func:`_seam_walls`), no wall standing between them (step 83)."""
    if not len(TI):
        return np.zeros(0, bool)
    # Rows surely apart are rejected before the contact test (step 157): only the rest are
    # tested, each row alone, so their answers are the ones the whole batch gave.
    joins = np.zeros(len(TI), bool)
    rest = np.nonzero(~_seam_apart(TI, TJ, eps, step))[0]
    if not len(rest):
        return joins
    TI, TJ = TI[rest], TJ[rest]
    dist, pt = _tri_tri_xy_contact_batch(TI, TJ)
    zi = _plane_z_at_batch(TI, pt[:, 0], pt[:, 1])
    zj = _plane_z_at_batch(TJ, pt[:, 0], pt[:, 1])
    joins[rest] = (dist <= eps + CONTACT_TOL) & (np.abs(zi - zj) <= step + CONTACT_TOL)
    if walls is not None and joins.any():
        k = np.nonzero(joins[rest])[0]
        joins[rest[k[_through_wall(TI[k], TJ[k], eps, step, walls)]]] = False
    return joins


#: How far past a limit :func:`_seam_apart` keeps a row it bounds (u): the contact test's
#: own tolerances (a corner 1e-9 of a barycentre outside counts as inside) and rounding.
_APART_MARGIN = 1e-3
#: A face's XY determinant (twice its plan area) under this is too thin for
#: :func:`_seam_apart`'s height bound: its plane, read by barycentres, rounds too far.
_APART_MIN_DET = 1e-2


def _seam_apart(TI: np.ndarray, TJ: np.ndarray, eps: float, step: float) -> np.ndarray:
    """(N,) bool: rows of ``TI``, ``TJ`` (N, 3, 3) :func:`_seam_joins` surely rejects, by two
    bounds cheaper than the contact test (step 157). Apart in height: the contact point lies
    in the box of the six corners, and over that box the two faces' planes stay more than
    ``step`` apart (only for faces with a plan, ``_APART_MIN_DET``). Apart in XY (the rows
    left): an edge of either face whose line has the two faces on its two sides more than
    ``eps`` apart, a lower bound on their XY distance. Each bound keeps ``_APART_MARGIN``."""
    A, B = TI[:, :, :2], TJ[:, :, :2]
    # Each face's plane z = z0 + gx * x + gy * y, over the six corners' box.
    lo = np.minimum(_min3(A), _min3(B))
    hi = np.maximum(_max3(A), _max3(B))
    zr = []
    planar = np.ones(len(TI), bool)
    for T in (TI, TJ):
        u, v = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        nz = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        planar &= np.abs(nz) >= _APART_MIN_DET
        nzs = np.where(planar, nz, 1.0)
        gx = -(u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1]) / nzs
        gy = -(u[:, 2] * v[:, 0] - u[:, 0] * v[:, 2]) / nzs
        z0 = T[:, 0, 2] - gx * T[:, 0, 0] - gy * T[:, 0, 1]
        up_x, up_y = gx >= 0.0, gy >= 0.0
        zmax = (z0 + gx * np.where(up_x, hi[:, 0], lo[:, 0])
                + gy * np.where(up_y, hi[:, 1], lo[:, 1]))
        zmin = (z0 + gx * np.where(up_x, lo[:, 0], hi[:, 0])
                + gy * np.where(up_y, lo[:, 1], hi[:, 1]))
        zr.append((zmin, zmax))
    (li, hi_i), (lj, hi_j) = zr
    apart = planar & (np.maximum(lj - hi_i, li - hi_j) > step + CONTACT_TOL + _APART_MARGIN)
    rest = np.nonzero(~apart)[0]
    A, B = A[rest], B[rest]
    gap = np.full(len(rest), -np.inf)
    for P in (A, B):
        for k in range(3):
            e = P[:, (k + 1) % 3] - P[:, k]
            nx, ny = -e[:, 1], e[:, 0]
            ln = np.hypot(nx, ny)
            pa = A[:, :, 0] * nx[:, None] + A[:, :, 1] * ny[:, None]
            pb = B[:, :, 0] * nx[:, None] + B[:, :, 1] * ny[:, None]
            g = np.maximum(_min3(pb) - _max3(pa), _min3(pa) - _max3(pb))
            gap = np.where(ln > 0.0, np.maximum(gap, g / np.where(ln > 0.0, ln, 1.0)), gap)
    apart[rest] = gap > eps + CONTACT_TOL + _APART_MARGIN
    return apart


def _sorted_unique(a: np.ndarray) -> np.ndarray:
    """``np.unique(a)`` for a 1-D int array, by a sort (numpy 2's hashed unique was the
    slower one here)."""
    s = np.sort(a)
    if len(s) < 2:
        return s
    keep = np.empty(len(s), bool)
    keep[0] = True
    np.not_equal(s[1:], s[:-1], out=keep[1:])
    return s[keep]


def _min3(a: np.ndarray) -> np.ndarray:
    """``a.min(axis=1)`` for ``a`` (N, 3, ...): a triangle's three corners, met pairwise
    (step 132: the same values; numpy's reduce over a length-3 middle axis was the slow one)."""
    return np.minimum(np.minimum(a[:, 0], a[:, 1]), a[:, 2])


def _max3(a: np.ndarray) -> np.ndarray:
    """``a.max(axis=1)`` for ``a`` (N, 3, ...), as :func:`_min3`."""
    return np.maximum(np.maximum(a[:, 0], a[:, 1]), a[:, 2])


def _first_index(a: np.ndarray) -> np.ndarray:
    """The index of each distinct value's first occurrence in ``a`` (in value order)."""
    order = np.argsort(a, kind="stable")
    s = a[order]
    return order[np.r_[True, s[1:] != s[:-1]]] if len(s) else order


def _first_seen_rank(a: np.ndarray) -> np.ndarray:
    """Per element of ``a``, the rank of its value by first occurrence: the first value
    met is 0, the next new one 1, and so on (a dict's insertion order, as numbers)."""
    if not len(a):
        return np.zeros(0, np.int64)
    order = np.argsort(a, kind="stable")
    s = a[order]
    new = np.r_[True, s[1:] != s[:-1]]
    label = np.cumsum(new) - 1                    # value's label in sorted order
    first = order[new]                            # each value's first index
    rank = np.empty(len(first), np.int64)
    rank[np.argsort(first, kind="stable")] = np.arange(len(first), dtype=np.int64)
    out = np.empty(len(a), np.int64)
    out[order] = rank[label]
    return out


def _ter_arrays(ter: ColumnMesh) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vertex positions (N, 3) float64, faces (M, 3) int64 and polygon flags (M,) of
    ``ter``, read as whole arrays (``column``, step 52): no Python object per vertex.
    Shapes as the per-object read gave them: an empty mesh's arrays are 1-D and empty. Any
    other mesh-like object is read per object."""
    if hasattr(ter, "column"):
        verts = np.column_stack([ter.column(k) for k in ("x", "y", "z")])
        faces = np.column_stack([ter.column(k) for k in ("v1", "v2", "v3")])
        return (verts if len(verts) else np.array([], dtype=np.float64),
                faces if len(faces) else np.array([], dtype=np.int64), ter.column("flags"))
    verts = np.array([[v.x, v.y, v.z] for v in ter.vertices], dtype=np.float64)
    faces = np.array([[p.v1, p.v2, p.v3] for p in ter.polygons], dtype=np.int64)
    flags = np.array([p.flags for p in ter.polygons], dtype=np.int64)
    return verts, faces, flags


#: A down-facing solid face closer than this over a floor is the lid of a solid resting on
#: it (the floor runs on under a Feature), not a ceiling over it; the Feature checks judge
#: those (u). The Transition check reads overhead the same way.
HEAD_LID = 1.0
#: A ceiling at a player's height is clear: TER heights are float32, so a slab exactly 6 u
#: over a floor reads 5.99999 u (outdoor dungeon seed 16), and the Transition check allows
#: the same 0.01 u under its headroom (u).
HEAD_TOL = 0.01


#: A piece of floor cut from under a low ceiling, or a ceiling's cover over a floor face,
#: smaller than this is a float sliver, not floor (u^2).
HEAD_CUT_AREA = 1e-4


def _plane_xy(tri) -> Tuple[float, float, float]:
    """The plane through ``tri`` (3, 3) as z = g0 + gx * x + gy * y."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    gx, gy = -nx / nz, -ny / nz
    return az - gx * ax - gy * ay, gx, gy


def _clip_poly(poly: list, a: float, b: float, c: float) -> list:
    """The part of the convex polygon ``poly`` (a list of (x, y, z) points, all on one
    plane) where a * x + b * y + c >= 0; z is carried along each cut edge."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp = a * p[0] + b * p[1] + c
        dq = a * q[0] + b * q[1] + c
        if dp >= 0.0:
            out.append(p)
        if (dp > 0.0 and dq < 0.0) or (dp < 0.0 and dq > 0.0):
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]),
                        p[2] + t * (q[2] - p[2])))
    return out


def _poly_area(poly: list) -> float:
    """The unsigned XY area of ``poly``."""
    s = 0.0
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        s += p[0] * q[1] - q[0] * p[1]
    return 0.5 * abs(s)


def _ceiling_cover(floor, ceil, agent: AgentModel) -> list:
    """The half-planes (a, b, c), a * x + b * y + c >= 0, whose meet is where the down-facing
    ``ceil`` (3, 3) is a low ceiling over the floor face ``floor`` (3, 3): over it in XY, and
    more than ``HEAD_LID`` and less than a player's height (less ``HEAD_TOL``) above the
    floor's plane."""
    g0, gx, gy = _plane_xy(ceil)
    f0, fx, fy = _plane_xy(floor)
    g0, gx, gy = g0 - f0, gx - fx, gy - fy          # the gap over the floor, a plane too
    halves = [(gx, gy, g0 - HEAD_LID - 1e-9),
              (-gx, -gy, agent.player_height - HEAD_TOL - g0 - 1e-9)]
    (ax, ay, _), (bx, by, _), (cx, cy, _) = ceil
    ccw = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0.0
    for (px, py), (qx, qy) in (((ax, ay), (bx, by)), ((bx, by), (cx, cy)), ((cx, cy), (ax, ay))):
        a, b = -(qy - py), qx - px
        if not ccw:
            a, b = -a, -b
        halves.append((a, b, -(a * px + b * py)))
    return halves


def _solid_cover(floor, plan_tri, lo: float, hi: float) -> list:
    """The half-planes whose meet is where the floor face ``floor`` (3, 3) runs on inside a
    solid Feature (step 103): inside ``plan_tri`` (3, 2), a triangle of the solid's plan, at a
    height from ``lo`` to ``HEAD_LID`` under the solid's top ``hi`` (a dais's top, at ``hi``,
    is floor)."""
    f0, fx, fy = _plane_xy(floor)
    halves = [(fx, fy, f0 - lo), (-fx, -fy, hi - HEAD_LID - f0)]
    (ax, ay), (bx, by), (cx, cy) = plan_tri
    ccw = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0.0
    for (px, py), (qx, qy) in (((ax, ay), (bx, by)), ((bx, by), (cx, cy)), ((cx, cy), (ax, ay))):
        a, b = -(qy - py), qx - px
        if not ccw:
            a, b = -a, -b
        halves.append((a, b, -(a * px + b * py)))
    return halves


def _feature_solids(spec: Optional[ZoneSpec], agent: AgentModel):
    """Every solid Feature of ``spec`` as the triangles of its plan (S, 3, 2), fanned from its
    centre as the builder caps it, and each one's height band (S, 2): from a step under the
    room's floor (where the solid's foot stands) to its top (step 103)."""
    from generators.room_features import NOT_SOLID
    from generators.shapes.pillars import foot_of
    tris, band = [], []
    for room in (spec.rooms if spec is not None else ()):
        for feat in room.features:
            if feat.kind in NOT_SOLID:
                continue                # a floor cut (step 328): no solid stands there
            foot = foot_of(feat)
            ring = _solid_ring(foot)
            cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
            top = room.floor_z + (feat.height if feat.height > 0 else room.height)
            pts = [tuple(p) for p in foot]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                tris.append(((cx, cy), tuple(a), tuple(b)))
                band.append((room.floor_z - agent.max_step_up, top))
    return np.asarray(tris, np.float64).reshape(-1, 3, 2), np.asarray(band, np.float64).reshape(-1, 2)


#: The height of :func:`_low_headroom`'s grid cells (u).
_HEAD_ZCELL = 8.0


def _low_headroom(T: np.ndarray, nz: np.ndarray, standable: np.ndarray, solid: np.ndarray,
                  agent: AgentModel, solids=None) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The standable faces of ``T`` (F, 3, 3) a low ceiling covers, and their clear pieces
    (steps 83 and 103). A low ceiling over a floor is a solid face wound down (``nz``, the
    floor-wise normal Z, below -0.1) more than ``HEAD_LID`` and less than
    ``agent.player_height`` above it, as :func:`check_transition` reads a Transition's
    headroom. Each floor face is cut along every low ceiling's outline over it (and where the
    gap reaches those heights, for a sloped ceiling): ``low`` (F,) marks the faces any part
    of which is covered, and ``pieces`` (P, 3, 3) are the parts of them clear of every low
    ceiling, as triangles wound like their face, each cut from face ``parent`` (P,). A face
    under a ceiling all over gives none; a room's big floor triangle running on under a
    plinth keeps the floor beside it (the temple altar's spot, step 97 Decision 3). Covers
    and pieces under ``HEAD_CUT_AREA`` are float slivers and dropped.

    ``solids`` (:func:`_feature_solids`: plan triangles (S, 3, 2) and height bands (S, 2))
    cover the floor running on inside a solid Feature the same way: nobody stands in a
    solid, however tall (:func:`_solid_cover`)."""
    low = np.zeros(len(T), bool)
    none = (low, np.zeros((0, 3, 3)), np.zeros(0, np.int64))
    std = np.nonzero(standable)[0]
    det = ((T[:, 1, 1] - T[:, 2, 1]) * (T[:, 0, 0] - T[:, 2, 0])
           + (T[:, 2, 0] - T[:, 1, 0]) * (T[:, 0, 1] - T[:, 2, 1]))
    over = np.nonzero(solid & (nz < -0.1) & (np.abs(det) >= 1e-6))[0]
    plans, band = solids if solids is not None else (np.zeros((0, 3, 2)), np.zeros((0, 2)))
    # The covers: the ceilings, then the solids' plan triangles; XY boxes and height ranges.
    cxy = np.concatenate([T[over, :, :2], plans])
    m = len(cxy)
    if not len(std) or not m:
        return none
    # Floor and cover pairs whose boxes share a grid cell, then whose XY boxes overlap and
    # whose heights can put the cover's band over the floor. The grid has heights too (step
    # 157): a floor stands in the cells from its foot to a player's height over its top, a
    # ceiling in those of its own heights, a solid in those of its band, so every pair the
    # height test can pass shares a cell, and a storey's floor meets few of another's covers.
    cell, zcell = 16.0, _HEAD_ZCELL
    f_zlo, f_zhi = _min3(T[:, :, 2]), _max3(T[:, :, 2])
    zband = (np.column_stack([f_zlo[std], f_zhi[std] + agent.player_height]),
             np.concatenate([np.column_stack([f_zlo[over], f_zhi[over]]), band]))
    keys = []
    for box, zb in zip((T[std, :, :2], cxy), zband):
        lo = np.floor(np.column_stack([_min3(box), zb[:, 0]]) / [cell, cell, zcell]).astype(np.int64)
        hi = np.floor(np.column_stack([_max3(box), zb[:, 1]]) / [cell, cell, zcell]).astype(np.int64)
        ny = hi[:, 1] - lo[:, 1] + 1
        nz = hi[:, 2] - lo[:, 2] + 1
        cnt = (hi[:, 0] - lo[:, 0] + 1) * ny * nz
        ent = np.repeat(np.arange(len(box)), cnt)
        k = np.arange(len(ent)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        gz = lo[ent, 2] + k % nz[ent]
        k = k // nz[ent]
        gx = lo[ent, 0] + k // ny[ent]
        gy = lo[ent, 1] + k % ny[ent]
        keys.append((((gx + (1 << 20)) << 42) + ((gy + (1 << 20)) << 21) + (gz + (1 << 20)), ent))
    (fk, fe), (ck, ce) = keys
    order = np.argsort(ck, kind="stable")
    ck, ce = ck[order], ce[order]
    a0 = np.searchsorted(ck, fk, side="left")
    n = np.searchsorted(ck, fk, side="right") - a0
    pf = np.repeat(fe, n)
    pc = ce[np.repeat(a0, n) + (np.arange(int(n.sum())) - np.repeat(np.cumsum(n) - n, n))]
    pair = _sorted_unique(pf * np.int64(m) + pc)
    pf, pc = std[pair // m], pair % m
    # Each face's and cover's box and height range once, then gathered per pair (step 132).
    f_lo, f_hi = _min3(T[:, :, :2]), _max3(T[:, :, :2])
    c_lo, c_hi = _min3(cxy), _max3(cxy)
    ok = ((f_lo[pf] < c_hi[pc]) & (c_lo[pc] < f_hi[pf])).all(axis=1)
    fz_lo, fz_hi = f_zlo[pf], f_zhi[pf]
    ceil = pc < len(over)
    if len(over):
        oc = np.minimum(pc, len(over) - 1)
        cz_hi, cz_lo = f_zhi[over][oc], f_zlo[over][oc]
    else:
        cz_hi = cz_lo = np.zeros(len(pc))
    bd = band[np.maximum(pc - len(over), 0)] if len(band) else np.zeros((len(pc), 2))
    ok &= np.where(ceil,
                   (cz_hi - fz_lo > HEAD_LID)
                   & (cz_lo - fz_hi < agent.player_height - HEAD_TOL),
                   (fz_hi >= bd[:, 0]) & (fz_lo < bd[:, 1] - HEAD_LID))
    pf, pc = pf[ok], pc[ok]
    if not len(pf):
        return none

    pieces, parent = [], []
    starts = np.nonzero(np.r_[True, pf[1:] != pf[:-1]])[0]
    for s, e in zip(starts.tolist(), np.r_[starts[1:], len(pf)].tolist()):
        f = int(pf[s])
        tri = T[f].tolist()
        floor = [tuple(p) for p in tri]
        clear = [floor]
        cut = False
        for c in pc[s:e].tolist():
            halves = (_ceiling_cover(tri, T[over[c]].tolist(), agent) if c < len(over) else
                      _solid_cover(tri, plans[c - len(over)].tolist(), *band[c - len(over)].tolist()))
            kept = []
            for piece in clear:
                under = piece
                for h in halves:
                    under = _clip_poly(under, *h)
                    if len(under) < 3:
                        break
                if len(under) < 3 or _poly_area(under) <= HEAD_CUT_AREA:
                    kept.append(piece)          # this ceiling misses this piece
                    continue
                cut = True
                rest = piece
                for a, b, cc in halves:         # the piece less the cover: convex parts
                    out = _clip_poly(rest, -a, -b, -cc)
                    if len(out) >= 3 and _poly_area(out) > HEAD_CUT_AREA:
                        kept.append(out)
                    rest = _clip_poly(rest, a, b, cc)
                    if len(rest) < 3:
                        break
            clear = kept
            if not clear:
                break
        if not cut:
            continue
        low[f] = True
        for piece in clear:
            for i in range(1, len(piece) - 1):
                t3 = (piece[0], piece[i], piece[i + 1])
                if _poly_area(t3) > HEAD_CUT_AREA:
                    pieces.append(t3)
                    parent.append(f)
    if not pieces:
        return low, none[1], none[2]
    return low, np.asarray(pieces, np.float64), np.asarray(parent, np.int64)


def _add_pieces(verts: np.ndarray, faces: np.ndarray, pieces: np.ndarray,
                parent: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """``verts`` and ``faces`` with the floor ``pieces`` (P, 3, 3) appended as faces (step
    103). A piece's corner that is one of its parent face's corners is that mesh vertex, so
    the piece welds to the floor round it; the corners a cut made are new vertices, one per
    point (to 1e-6 u), so the pieces of one cut weld to each other."""
    corner = verts[faces[parent]]                                      # (P, 3, 3)
    same = (pieces[:, :, None, :] == corner[:, None, :, :]).all(axis=3)   # (P, 3, 3)
    hit = same.any(axis=2)
    vid = np.where(hit, faces[parent][np.arange(len(pieces))[:, None], same.argmax(axis=2)], -1)
    new = pieces[~hit]
    if len(new):
        key = np.round(new / 1e-6).astype(np.int64)
        _u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        vid[~hit] = len(verts) + inv.ravel()
        verts = np.concatenate([verts, new[first]])
    return verts, np.concatenate([faces, vid.astype(faces.dtype)])


#: A hidden wall's material prefix (``generators.geometry.HIDDEN_PREFIX``, step 329).
_HIDDEN_PREFIX = "hidden_"


def _hidden_faces(ter, n: int) -> np.ndarray:
    """(n,) bool: which of ``ter``'s polygons are a hidden wall's (``_HIDDEN_PREFIX``
    material); none for a mesh with no materials to read."""
    mats = getattr(ter, "materials", None) or ()
    ids = [i for i, m in enumerate(mats) if str(getattr(m, "name", "")).startswith(_HIDDEN_PREFIX)]
    material = ter.column("material") if ids and hasattr(ter, "column") else ()
    if len(material) != n:
        return np.zeros(n, bool)
    return np.isin(material, ids)


def build_walk_surface(ter: ColumnMesh, agent: AgentModel, *,
                       skip_passable: bool = True,
                       floors_up: bool = True,
                       spec: Optional[ZoneSpec] = None,
                       cut_solids: bool = True) -> WalkSurface:
    """
    Classify standable triangles and build walkable adjacency between them.

    A face is standable when it is a FLOOR: its winding normal points up within
    the walkable slope cap. A ceiling's underside (the same flat face wound the
    other way) is never standable, so a storey's ceiling can't pass as floor
    under the storey above (verticality task 18). Our builders wind floors up
    and ceilings down (``generators.geometry``; ``mapgeom`` reads floors the
    same way), and so does the EQG we write. ``floors_up=False`` is for meshes
    wound the other way, as the WLD loaders of the step 6/7 surveys read stock
    zones (floor normals point down there). A floor under a ceiling lower than a
    player's height is not standable either (:func:`_low_headroom`, step 83): a floor
    face is cut where such a ceiling ends, and its clear pieces stand (step 103), appended
    after the mesh's faces.

    Two standable faces are adjacent (the agent can walk between them) when
    their floors genuinely MEET: either they share a mesh vertex (an exact
    weld -- one 3D point, zero step), or their XY footprints actually touch (true
    triangle overlap, or an edge-to-edge gap within ``adjacency_eps`` by the real
    minimum XY distance) AND their interpolated floor heights AT THAT CONTACT
    POINT are within the step-up height. Comparing Z at the contact -- not at the
    two centroids -- and requiring true contact rather than a per-axis
    bounding-box clip is what keeps the gate sound: faces that merely overlap in
    XY while offset on the other axis, or stacked at different heights, do not
    connect.

    Polygons flagged ``FLAG_PASSABLE`` (non-collidable, e.g. a visual water
    plane) are never standable when ``skip_passable`` is set — the client walks
    through them. Generated dungeon/city meshes are all solid, so this leaves
    their results unchanged.

    With ``spec``, its shown level Feature tops (step 43: a plinth's, a short pillar's,
    faced up so they draw) are read as the down-facing lid under each is: neither floor nor
    solid, so the gate sees the solid as it did before they drew. The up-facing faces of a
    boulder, a plinth and a pillar (step 497) are no floor either, but stay solid: the shape has
    no lid under them
    (:func:`generators.geometry.feature_top_faces`). The floor running on inside each of
    its solid Features is cut out as a low ceiling's is (step 103, :func:`_feature_solids`).
    ``cut_solids=False`` leaves that floor in, as a stock zone's runs on under its solids:
    the room surveys compare a generated zone with stock by finding a solid's walls over
    the floor round it (``scripts/room_feature_survey.py``).
    """
    verts, faces, flags = _ter_arrays(ter)

    if len(faces) == 0:
        return WalkSurface(verts, faces, np.zeros((0, 3)), np.zeros((0, 3)),
                           np.zeros(0, bool), {}, np.zeros(0, np.int64))

    a = verts[faces[:, 0]]
    b = verts[faces[:, 1]]
    c = verts[faces[:, 2]]
    raw_n = np.cross(b - a, c - a)
    lens = np.linalg.norm(raw_n, axis=1)
    safe = lens > 1e-9
    normals = np.zeros_like(raw_n)
    normals[safe] = raw_n[safe] / lens[safe, None]
    centroids = (a + b + c) / 3.0

    # Standable: a floor-wound face (normal up, or down for a WLD-wound mesh)
    # within the slope cap. A two-sided slab is floor on top (wound up) and
    # ceiling underneath (wound down): only its top is stood on.
    nz = normals[:, 2] if floors_up else -normals[:, 2]
    standable = safe & (nz >= agent.min_up_normal)
    passable = (flags & FLAG_PASSABLE) != 0
    if skip_passable:
        standable &= ~passable
    lids = rocks = np.zeros(len(faces), bool)
    if spec is not None:
        corners, up = np.stack([a, b, c], axis=1), normals[:, 2] > 0
        lids = lid_faces(corners, up, spec)
        rocks = (boulder_faces(corners, up, spec) | plinth_faces(corners, up, spec)
                 | pillar_faces(corners, up, spec))
    standable &= ~(lids | rocks)
    # Headroom (steps 83, 103): a floor counts only where a player's height is clear over
    # it. A face a low ceiling covers drops out, and its clear pieces join the surface as
    # faces of their own after the mesh's (vertices likewise), so a face index under the
    # mesh's count is still its polygon.
    solid = (~passable if skip_passable else np.ones(len(faces), bool)) & ~lids
    # A hidden wall's faces (step 340) are never a wall to the walk: a one-way panel's far
    # face collides, so a player can't walk back through it, and the gate reads the panel
    # open as it read every panel at step 329. Which way it is walked is the layout's room
    # graph's (``layout.panel_arc``, ``gate_oneway``, ``hidden_ways``), as its placement is.
    if skip_passable:
        solid &= ~_hidden_faces(ter, len(faces))
    # With ``spec``, floor running on inside a solid Feature drops out the same way (step 103).
    low, pieces, parent = _low_headroom(np.stack([a, b, c], axis=1), nz, standable, solid, agent,
                                        _feature_solids(spec if cut_solids else None, agent))
    standable &= ~low
    # The pieces are walk floor, not mesh: never solid (the mesh's own face stays solid
    # under them), so the checks reading walls, seams and lids from the mesh never see them.
    if len(pieces):
        n0 = len(faces)
        solid = np.concatenate([solid, np.zeros(len(pieces), bool)])
        verts, faces = _add_pieces(verts, faces, pieces, parent)
        a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
        raw_n = np.cross(b - a, c - a)
        lens = np.linalg.norm(raw_n, axis=1)
        safe = lens > 1e-9
        normals = np.zeros_like(raw_n)
        normals[safe] = raw_n[safe] / lens[safe, None]
        centroids = (a + b + c) / 3.0
        nz = normals[:, 2] if floors_up else -normals[:, 2]
        standable = np.concatenate([standable, (safe & (nz >= agent.min_up_normal))[n0:]])

    std_idx = np.nonzero(standable)[0]

    # ---- Adjacency ----------------------------------------------------------
    # The walk surface is a graph whose nodes are standable faces; reachability
    # (``flood_reachable``) only cares about its CONNECTED COMPONENTS. So we keep
    # a union-find over standable faces alongside the adjacency lists: every
    # accepted edge is both recorded (so continuity floods can walk it) and
    # unioned (so the components stay current). The one thing the union-find buys
    # us for speed is a licence to DROP REDUNDANT EDGES -- an edge between two
    # faces already in the same component changes no component, so the expensive
    # seam contact test for such a pair can be skipped. Components, and therefore
    # ``flood_reachable`` from any face, are identical to the pre-speedup code;
    # only redundant seam edges are dropped (proved by M1-P4, task 2.3).
    #
    # Union-find indexed by POSITION in ``std_idx`` (0..S-1), not by face id, so
    # the parent/rank arrays stay small and dense.
    S = len(std_idx)
    pos_of = {int(fi): k for k, fi in enumerate(std_idx)}
    # Python lists, not arrays (step 132): the loops below touch one entry at a time.
    parent = list(range(S))
    rank = [0] * S

    def _roots() -> np.ndarray:
        # Every position's root at once, by pointer jumping: the roots ``_find`` gives
        # (compression never moves a root), and the tree left compressed as it leaves it.
        p = np.asarray(parent, dtype=np.int64)
        while True:
            q = p[p]
            if np.array_equal(q, p):
                break
            p = q
        parent[:] = p.tolist()
        return p

    def _find(x: int) -> int:
        root = x
        while parent[root] != root:
            root = parent[root]
        # Path compression.
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    def _union(x: int, y: int) -> None:
        rx, ry = _find(x), _find(y)
        if rx == ry:
            return
        if rank[rx] < rank[ry]:
            rx, ry = ry, rx
        parent[ry] = rx
        if rank[rx] == rank[ry]:
            rank[rx] += 1

    # 1) Shared-vertex adjacency (cheap, exact mesh connectivity).
    # Two faces that share a mesh vertex (same index) meet EXACTLY at that
    # vertex in 3D -- they already agree in Z there (it is one point), so the
    # step across that seam is zero and they are walkably connected. This is the
    # vertex-based form of the step check: a welded seam has no step to clear,
    # so the old centroid-Z gate here was a spurious proxy that could wrongly
    # cut a legitimately-welded pair of standable faces. We keep this pass as the
    # exact mesh-connectivity backbone and drop the centroid test. Union as we go
    # so the seam pass can see the weld components already formed here.
    #
    # A vertex's standable faces are a clique (every pair recorded), drawn with
    # numpy (step 35 task 14: the per-face dict and set building was most of a
    # giant zone's walk surface). The vertices run in the order a walk over
    # ``std_idx`` and each face's three corners first meets them, each one's
    # faces in that same order, and the union takes each vertex's star (its first
    # face to each other) in that order, as the per-vertex loop did: the same
    # union-find, so the same weld roots and component labels.
    ent_v = faces[std_idx].ravel()                       # (3S,) vertex per corner
    ent_f = np.repeat(std_idx, 3)                         # its face
    ent_p = np.repeat(np.arange(S, dtype=np.int64), 3)    # the face's position
    group = _first_seen_rank(ent_v)                       # vertex's meeting order
    order = np.argsort(group, kind="stable")
    g_sorted = group[order]
    g_start = np.searchsorted(g_sorted, g_sorted, side="left")
    g_size = np.searchsorted(g_sorted, g_sorted, side="right") - g_start
    f_sorted = ent_f[order]
    p_sorted = ent_p[order]
    star = np.nonzero(np.arange(len(order)) != g_start)[0]
    # Every ordered pair of corners in one vertex's group, but a corner with itself.
    k = np.arange(int(g_size.sum()), dtype=np.int64) - np.repeat(np.cumsum(g_size) - g_size, g_size)
    src = np.repeat(np.arange(len(order), dtype=np.int64), g_size)
    dst = np.repeat(g_start, g_size) + k
    mate = src != dst
    n_faces = np.int64(len(faces))
    vkeys = _sorted_unique(f_sorted[src[mate]] * n_faces + f_sorted[dst[mate]])
    # A wall standing on uncut ground (S-326: no vertex shared with any floor, as stock's
    # invisible sides stand on the terrain) parts the welded floors it stands across: each
    # welded pair near one is walked over as step 83 walks a seam. With none, nothing is
    # walked and the welds join as they always did.
    tris = np.stack([a, b, c], axis=1)  # (F, 3, 3): per-face vertex positions
    standing = _standing_walls(tris, solid, normals[:, 2], faces, standable)
    weld_cut = np.zeros(0, np.int64)
    if len(standing[0]) and len(vkeys):
        wi, wj = vkeys // n_faces, vkeys % n_faces
        up = wi < wj
        wi, wj = wi[up], wj[up]
        cut = _welds_through_walls(tris, wi, wj, agent.adjacency_eps, agent.max_step_up, standing)
        if cut.any():
            weld_cut = _sorted_unique(np.concatenate([wi[cut] * n_faces + wj[cut],
                                                      wj[cut] * n_faces + wi[cut]]))
            at = np.minimum(np.searchsorted(weld_cut, vkeys), len(weld_cut) - 1)
            vkeys = vkeys[weld_cut[at] != vkeys]
    if not len(weld_cut):
        for a_pos, b_pos in zip(p_sorted[g_start[star]].tolist(), p_sorted[star].tolist()):
            _union(a_pos, b_pos)
    else:
        # Some welds are cut: the faces join by the welds left, each as its own edge.
        ka, kb = vkeys // n_faces, vkeys % n_faces
        one = ka < kb
        pos_arr0 = np.full(len(faces), -1, np.int64)
        pos_arr0[std_idx] = np.arange(S, dtype=np.int64)
        lab = _components(S, pos_arr0[ka[one]], pos_arr0[kb[one]])
        least = np.full(int(lab.max()) + 1 if S else 0, S, np.int64)
        np.minimum.at(least, lab, np.arange(S, dtype=np.int64))
        parent[:] = least[lab].tolist()

    # 2) Footprint-contact adjacency across mesh seams (corridor->room joins
    #    where vertices don't coincide). Spatial hash on XY to keep it O(F).
    #    Two faces connect ONLY when their XY footprints genuinely touch (true
    #    triangle overlap, or an edge-to-edge gap within adjacency_eps) AND their
    #    interpolated floor heights AT THAT CONTACT POINT are within max_step_up.
    #    Comparing Z at the contact -- not the two centroids -- is the fix: a room
    #    floor and a ramp/jog passing over the same XY at a different height no
    #    longer wire together, and two slabs whose bounding boxes merely clip by a
    #    couple of units on each axis while sitting tens of units apart in the
    #    other no longer "touch".
    eps = agent.adjacency_eps
    tris = np.stack([a, b, c], axis=1)  # (F, 3, 3): per-face vertex positions
    fxy_min = np.minimum(np.minimum(a, b), c)[:, :2]
    fxy_max = np.maximum(np.maximum(a, b), c)[:, :2]

    # Weld components after the shared-vertex pass. A seam edge can only MERGE
    # two faces that sit in DIFFERENT weld components (same-component pairs are
    # redundant and skipped below), and a merging edge requires true XY contact
    # within eps -- which forces the two faces' weld-component XY bounding boxes
    # to overlap within eps. So a face whose entire weld component's bbox is
    # isolated (touches no other component's bbox within eps) can never be an
    # endpoint of a component-changing edge, and is dropped from the seam
    # candidates. A terrain is a single weld component, so EVERY face is
    # isolated and the seam pass is empty (design: "a terrain is one weld
    # component, so its seam pass is empty").
    weld_root = _roots()
    roots, inv = np.unique(weld_root, return_inverse=True)
    if len(roots) <= 1:
        # One weld component (e.g. terrain): nothing can merge. Seam pass empty.
        seam_pos = np.zeros(0, np.int64)
    else:
        rmin = np.full((len(roots), 2), np.inf)                # (C, 2)
        rmax = np.full((len(roots), 2), -np.inf)               # (C, 2)
        np.minimum.at(rmin, inv, fxy_min[std_idx])
        np.maximum.at(rmax, inv, fxy_max[std_idx])
        touches = np.zeros(len(roots), bool)
        lo_e, hi_e = rmin - eps, rmax + eps
        for r0 in range(0, len(roots), 256):
            # bbox(r) within eps of bbox(other) on both axes, for any other: a block of
            # components against all at once (step 157).
            blk = slice(r0, min(r0 + 256, len(roots)))
            near = ((lo_e[None, :, 0] <= rmax[blk, None, 0]) & (hi_e[None, :, 0] >= rmin[blk, None, 0])
                    & (lo_e[None, :, 1] <= rmax[blk, None, 1]) & (hi_e[None, :, 1] >= rmin[blk, None, 1]))
            near[np.arange(near.shape[0]), np.arange(blk.start, blk.stop)] = False
            touches[blk] = near.any(axis=1)
        # Only faces in a component that touches another component feed the grid.
        seam_pos = np.nonzero(touches[inv])[0].astype(np.int64)
    seam_faces = std_idx[seam_pos] if len(seam_pos) else np.zeros(0, np.int64)

    # The seam faces on a grid of ``cell``: each face in every cell its box (+/- eps)
    # covers. The cells run in the order a walk over ``seam_faces`` first meets
    # them (each face's cells x-major), each cell's faces in that walk's order.
    # The pairs the seam pass may test are each such cell's pairs (i < j), cell by
    # cell: a pair counts at its first meeting only, and a pair inside one weld
    # component never (it is same-component now and always, so redundant); so a
    # cell whose faces all share one weld component gives none (design: "skip the
    # per-cell pair loop for cells holding one component"). A pair whose faces
    # share a vertex is joined already, and one whose XY boxes aren't within eps
    # can't touch. All drawn with numpy (step 35 task 14: on an outdoor dungeon the
    # terrain's weld component touches the rooms', so every terrain face fed a
    # per-cell Python loop); the same candidates in the same order.
    cell = max(eps * 4.0, 16.0)
    cand_i: List[int] = []
    cand_j: List[int] = []
    if len(seam_faces):
        c_lo = np.floor((fxy_min[seam_faces] - eps) / cell).astype(np.int64)   # (n, 2)
        c_hi = np.floor((fxy_max[seam_faces] + eps) / cell).astype(np.int64)   # (n, 2)
        nx_c = c_hi[:, 0] - c_lo[:, 0] + 1
        ny_c = c_hi[:, 1] - c_lo[:, 1] + 1
        cnt = nx_c * ny_c
        ent = np.repeat(np.arange(len(seam_faces), dtype=np.int64), cnt)
        kk = np.arange(int(cnt.sum()), dtype=np.int64) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        cx = c_lo[ent, 0] + kk // ny_c[ent]
        cy = c_lo[ent, 1] + kk % ny_c[ent]
        base_y = int(cy.min())
        cid = (cx - int(cx.min())) * np.int64(int(cy.max()) - base_y + 1) + (cy - base_y)
        order = np.argsort(_first_seen_rank(cid), kind="stable")
        ent = ent[order]
        cid = cid[order]
        pos_arr = np.full(len(faces), -1, np.int64)
        pos_arr[std_idx] = np.arange(S, dtype=np.int64)
        face_s = seam_faces[ent]
        root_s = weld_root[pos_arr[face_s]]
        starts = np.nonzero(np.r_[True, cid[1:] != cid[:-1]])[0]
        mixed = (np.minimum.reduceat(root_s, starts) != np.maximum.reduceat(root_s, starts))
        size = np.diff(np.r_[starts, len(cid)])
        keep = np.repeat(mixed, size)
        g_end = np.repeat(starts + size, size)[keep]
        p = np.nonzero(keep)[0]
        later = g_end - p - 1                          # the cell's faces after p
        src = np.repeat(p, later)
        dst = src + 1 + (np.arange(int(later.sum()), dtype=np.int64)
                         - np.repeat(np.cumsum(later) - later, later))
        fi_a, fj_a = face_s[src], face_s[dst]
        sel = np.nonzero(root_s[src] != root_s[dst])[0]
        if len(vkeys):
            vk = fi_a[sel] * n_faces + fj_a[sel]
            at = np.minimum(np.searchsorted(vkeys, vk), len(vkeys) - 1)
            sel = sel[vkeys[at] != vk]
        pk = np.minimum(fi_a[sel], fj_a[sel]) * n_faces + np.maximum(fi_a[sel], fj_a[sel])
        sel = sel[np.sort(_first_index(pk))]
        fi_a, fj_a = fi_a[sel], fj_a[sel]
        near = ((fxy_min[fi_a, 0] - eps <= fxy_max[fj_a, 0])
                & (fxy_max[fi_a, 0] + eps >= fxy_min[fj_a, 0])
                & (fxy_min[fi_a, 1] - eps <= fxy_max[fj_a, 1])
                & (fxy_max[fi_a, 1] + eps >= fxy_min[fj_a, 1]))
        cand_i = fi_a[near].tolist()
        cand_j = fj_a[near].tolist()

    # True XY contact, and floors agreeing in height WHERE they touch (not at
    # centroids), for every candidate at once; then the pairs are replayed in
    # order. Redundant-edge skip: a pair already in one component (joined by an
    # earlier seam) changes nothing, so it is dropped here as the per-pair loop
    # dropped it before its contact test. Components, and the edges recorded,
    # are the per-pair loop's.
    walls = _seam_walls(tris, solid, normals[:, 2]) if len(cand_i) else None
    joins = _seam_joins(tris[cand_i], tris[cand_j], eps, agent.max_step_up, walls)
    seam_keys: List[int] = []
    for fi, fj, ok in zip(cand_i, cand_j, joins.tolist()):
        if not ok:
            continue
        pi, pj = pos_of[fi], pos_of[fj]
        if _find(pi) == _find(pj):
            continue
        seam_keys.append(fi * int(n_faces) + fj)
        seam_keys.append(fj * int(n_faces) + fi)
        _union(pi, pj)

    # Each standable face's neighbours, shared-vertex and seam, sorted, in
    # ``std_idx`` order (every one keyed, with or without a neighbour).
    keys = vkeys
    if seam_keys:
        keys = _sorted_unique(np.concatenate([vkeys, np.asarray(seam_keys, np.int64)]))
    nb_src, nb_dst = keys // n_faces, keys % n_faces
    lo = np.searchsorted(nb_src, std_idx, side="left").tolist()
    hi = np.searchsorted(nb_src, std_idx, side="right").tolist()
    nb_dst = nb_dst.tolist()
    adjacency_lists = {f: nb_dst[a:b] for f, a, b in zip(std_idx.tolist(), lo, hi)}

    # Component root per standable face (a face index), -1 elsewhere. Resolve to
    # the representative face id so callers can group faces by component without
    # re-flooding.
    component = np.full(len(faces), -1, dtype=np.int64)
    if S:
        roots_pos = _roots()
        component[std_idx] = std_idx[roots_pos]

    surf = WalkSurface(verts, faces, normals, centroids, standable,
                       adjacency_lists, component, solid)
    if len(weld_cut):
        # The welds a standing wall cuts (S-326), ``i * F + j`` both ways, sorted: the
        # local floods (``_local_adjacency``, ``_local_reach``) leave them out too.
        surf.__dict__["_weld_cut"] = weld_cut
    # Kept for the local seam passes (step 132): nearly every pair ``_local_adjacency``
    # tests was tested here, with the same faces, walls and limits, so its answer is reused.
    if walls is not None:
        surf.__dict__["_seam_walls"] = walls
        code = np.asarray(cand_i, np.int64) * n_faces + np.asarray(cand_j, np.int64)
        order = np.argsort(code, kind="stable")
        surf.__dict__["_seam_known"] = (eps, agent.max_step_up, code[order], joins[order])
    return surf


# ---------------------------------------------------------------------------
# Flood fill + room mapping
# ---------------------------------------------------------------------------

def _nearest_standable_face(surf: WalkSurface, point: np.ndarray,
                            xy_radius: float) -> Optional[int]:
    """
    Pick the standable face to start the walk from: the floor the player stands
    on at the safe point. The safe point is placed deliberately AT the entrance
    room centre (``entrance.center + (0, 0, 5)``), so the correct start face is
    the floor directly BENEATH it — the face whose XY projection CONTAINS the
    point — and, when several stacked faces contain it (a box dungeon where a
    corridor ramps up over the entrance floor), the one whose surface Z at that
    point is closest to the safe point's Z.

    The containment pass is what makes this correct on the elevation path. A
    plain "within ``xy_radius``, minimise |Δz|" rule (the historic behaviour,
    kept below only as a fallback) can prefer a DISTANT corridor face whose Z
    merely happens to sit nearer the safe point over the entrance's OWN floor
    directly under the safe point — stranding the whole flood on a tiny
    disconnected component and reporting every room unreachable even though the
    zone is fully connected from its real entrance floor (seed 2985, dungeon,
    26 rooms, dramatic: the entrance floor at z=0 floods to every room, but a
    ramp face ~370u away at z≈5.5 won the old |Δz| race against z=5 and reached
    almost nothing). Standing on the floor UNDER the spawn point, not the
    nearest-in-Z surface anywhere nearby, is the fix.
    """
    std_idx = np.nonzero(surf.standable)[0]
    if len(std_idx) == 0:
        return None

    # Preferred: the floor directly beneath the safe point — a face whose XY
    # projection contains it. Among those stacked faces, stand on the one whose
    # interpolated surface Z at the point is closest to the safe point's Z.
    containing: List[int] = []
    containing_z: List[float] = []
    # Only a face whose XY box holds the point (with a margin far past the test's
    # tolerance) can hold it: the exact test runs on those, in face order (step 35
    # task 14: it ran on every standable face, a Python call each).
    T = surf.verts[surf.faces[std_idx]]
    margin = 1e-3
    boxed = ((T[:, :, 0].min(axis=1) - margin <= point[0])
             & (T[:, :, 0].max(axis=1) + margin >= point[0])
             & (T[:, :, 1].min(axis=1) - margin <= point[1])
             & (T[:, :, 1].max(axis=1) + margin >= point[1]))
    for fi in std_idx[boxed]:
        tri = surf.verts[surf.faces[fi]]
        if _point_in_tri_xy(point[0], point[1], tri):
            containing.append(int(fi))
            containing_z.append(_plane_z_at(tri, point[0], point[1]))
    if containing:
        dz = np.abs(np.asarray(containing_z) - point[2])
        return int(containing[int(np.argmin(dz))])

    # Fallback (no face underfoot — e.g. a safe point placed off any floor):
    # the nearest face in XY within the radius, breaking ties by |Δz|; failing
    # that, the globally nearest in XY.
    cen = surf.centroids[std_idx]
    dxy = np.linalg.norm(cen[:, :2] - point[:2], axis=1)
    within = dxy <= xy_radius
    cand = std_idx[within]
    if len(cand) == 0:
        return int(std_idx[int(np.argmin(dxy))])
    cz = surf.centroids[cand]
    dz = np.abs(cz[:, 2] - point[2])
    return int(cand[int(np.argmin(dz))])


def seed_face_for(surf: WalkSurface, safe_point) -> Optional[int]:
    """The standable face the walk starts from at ``safe_point`` — the
    validator's own choice (``validate`` uses the same 400 u radius)."""
    return _nearest_standable_face(surf, np.asarray(safe_point, dtype=np.float64), 400.0)


def flood_reachable(surf: WalkSurface, seed_face: int) -> set:
    """BFS across the walkable adjacency graph from the seed face."""
    reached: set = set()
    if seed_face is None or seed_face not in surf.adjacency:
        return reached
    stack = [seed_face]
    reached.add(seed_face)
    while stack:
        f = stack.pop()
        for nb in surf.adjacency.get(f, ()):  # type: ignore[arg-type]
            if nb not in reached:
                reached.add(nb)
                stack.append(nb)
    return reached


# ---------------------------------------------------------------------------
# Drops: one-way links (district races step 31, task 2)
# ---------------------------------------------------------------------------
#
# The walk joins two floors only within ``max_step_up``, both ways. A DROP is the
# other way down: the agent walks off an open floor edge and falls onto floor more
# than the step below, which it can't climb back. ``find_drops`` reads one per probe
# along every open edge of the walk surface (an edge no other standable face shares):
#
#   * the probe stands ``DROP_PROBE`` u out past the edge, off the ledge;
#   * looking down its column from a player height over the edge, the first solid face
#     is a standable floor of ANOTHER walk component, more than ``max_step_up`` and at
#     most ``max_drop`` below the edge (a floor at the edge's own height, a ceiling, a
#     slab between storeys or a slope too steep to stand on is hit first otherwise, and
#     there is no drop);
#   * the step off is clear: a segment from ``DROP_BACK`` u back over the ledge out to
#     the probe, at just over a step (a lip the agent can step onto doesn't block) and
#     at a player height (headroom), crosses no solid face (a wall or a railing).
#
# Only links between DIFFERENT components are kept: inside one component the agent
# walks both ways already, so a ramp, a stair and every seam the walk joined (the
# seam test's slack included) stay two-way and add nothing here.

#: How far past an open floor edge the drop probe looks down (u).
DROP_PROBE = 1.0
#: The step-off segment starts this far back over the ledge (u).
DROP_BACK = 0.5
#: One drop probe per this much of an open edge (u).
DROP_SAMPLE = 4.0
#: Probes judged per batch (memory).
_DROP_CHUNK = 20000


def _seg_tri(p0: np.ndarray, p1: np.ndarray, tri: np.ndarray, eps: float = 1e-9,
             edge_tol: float = 0.0) -> np.ndarray:
    """(N,) bool: does segment ``p0`` -> ``p1`` (N, 3) cross triangle ``tri`` (N, 3, 3)
    strictly between its ends (Moller-Trumbore)? ``edge_tol`` (barycentric) counts a
    crossing on the triangle's edge whatever its vertex order rounds it to."""
    d = p1 - p0
    e1 = tri[:, 1] - tri[:, 0]
    e2 = tri[:, 2] - tri[:, 0]
    h = np.cross(d, e2)
    a = np.einsum("ij,ij->i", e1, h)
    ok = np.abs(a) > eps
    f = np.where(ok, 1.0 / np.where(ok, a, 1.0), 0.0)
    s = p0 - tri[:, 0]
    u = f * np.einsum("ij,ij->i", s, h)
    q = np.cross(s, e1)
    v = f * np.einsum("ij,ij->i", d, q)
    t = f * np.einsum("ij,ij->i", e2, q)
    return (ok & (u >= -edge_tol) & (v >= -edge_tol) & (u + v <= 1 + edge_tol)
            & (t > 1e-6) & (t < 1 - 1e-6))


def _open_edge_probes(surf: WalkSurface):
    """Probes along the walk surface's open edges: (face, edge point (N, 3), outward
    unit XY normal (N, 2)). An open edge is one no other standable face shares (by
    vertex); its outward side is away from the face's third vertex."""
    std = np.nonzero(surf.standable)[0]
    F = surf.faces[std]
    ea, eb, eo = F[:, [0, 1, 2]].ravel(), F[:, [1, 2, 0]].ravel(), F[:, [2, 0, 1]].ravel()
    owner = np.repeat(std, 3)
    nv = max(len(surf.verts), 1)
    key = np.minimum(ea, eb) * nv + np.maximum(ea, eb)
    _u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    open_ = cnt[inv] == 1
    ea, eb, eo, owner = ea[open_], eb[open_], eo[open_], owner[open_]
    A, B, O = surf.verts[ea], surf.verts[eb], surf.verts[eo]
    d = B[:, :2] - A[:, :2]
    length = np.hypot(d[:, 0], d[:, 1])
    keep = length > 1e-6
    A, B, O, owner, d, length = A[keep], B[keep], O[keep], owner[keep], d[keep], length[keep]
    n = np.stack([d[:, 1], -d[:, 0]], axis=1) / length[:, None]
    inward = np.einsum("ij,ij->i", n, O[:, :2] - A[:, :2]) > 0
    n[inward] *= -1.0
    ns = np.maximum(1, np.ceil(length / DROP_SAMPLE).astype(np.int64))
    e = np.repeat(np.arange(len(ns)), ns)
    k = np.arange(len(e)) - np.repeat(np.cumsum(ns) - ns, ns)
    t = (k + 0.5) / ns[e]
    M = A[e] + t[:, None] * (B[e] - A[e])
    return owner[e], M, n[e]


def _cells(lo: np.ndarray, hi: np.ndarray, cell: float) -> Dict[Tuple[int, int], np.ndarray]:
    """XY grid: cell -> the indices of the boxes ``lo``..``hi`` (N, 2) touching it."""
    c_lo = np.floor(lo / cell).astype(np.int64)
    c_hi = np.floor(hi / cell).astype(np.int64)
    ny = c_hi[:, 1] - c_lo[:, 1] + 1
    cnt = (c_hi[:, 0] - c_lo[:, 0] + 1) * ny
    box = np.repeat(np.arange(len(lo)), cnt)
    k = np.arange(len(box)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    gx = c_lo[box, 0] + k // ny[box]
    gy = c_lo[box, 1] + k % ny[box]
    order = np.lexsort((box, gy, gx))
    gx, gy, box = gx[order], gy[order], box[order]
    starts = np.nonzero(np.r_[True, (gx[1:] != gx[:-1]) | (gy[1:] != gy[:-1])])[0]
    ends = np.r_[starts[1:], len(box)]
    return {(int(gx[s]), int(gy[s])): box[s:t] for s, t in zip(starts.tolist(), ends.tolist())}


def _point_pairs(T: np.ndarray, P: np.ndarray, cell: float = 16.0):
    """Points ``P`` (N, 2) against the triangles ``T`` (M, 3, 3) whose XY box holds them:
    (point, triangle, inside, z), each (K,) — XY containment (edges inclusive, as
    ``_bary_z``) and the plane's height there."""
    e = np.zeros(0, np.int64)
    if not len(T) or not len(P):
        return e, e, np.zeros(0, bool), np.zeros(0)
    grid = _cells(T[:, :, :2].min(axis=1) - 0.01, T[:, :, :2].max(axis=1) + 0.01, cell)
    cx = np.floor(P[:, 0] / cell).astype(np.int64).tolist()
    cy = np.floor(P[:, 1] / cell).astype(np.int64).tolist()
    lists = [grid.get((x, y), e) for x, y in zip(cx, cy)]
    k = np.repeat(np.arange(len(P)), [len(t) for t in lists])
    if not len(k):
        return e, e, np.zeros(0, bool), np.zeros(0)
    t = np.concatenate(lists).astype(np.int64)
    inside, z = _bary_pairs(P[k], T[t])
    return k, t, inside, z


def _bary_pairs(P: np.ndarray, T: np.ndarray):
    """``_bary_z`` row by row: points ``P`` (K, 2) against triangles ``T`` (K, 3, 3)."""
    ax, ay, az = T[:, 0, 0], T[:, 0, 1], T[:, 0, 2]
    bx, by, bz = T[:, 1, 0], T[:, 1, 1], T[:, 1, 2]
    cx, cy, cz = T[:, 2, 0], T[:, 2, 1], T[:, 2, 2]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    ok = np.abs(det) > 1e-12
    det = np.where(ok, det, 1.0)
    dx, dy = P[:, 0] - cx, P[:, 1] - cy
    l1 = ((by - cy) * dx + (cx - bx) * dy) / det
    l2 = ((cy - ay) * dx + (ax - cx) * dy) / det
    l3 = 1.0 - l1 - l2
    tol = 1e-7
    return ok & (l1 >= -tol) & (l2 >= -tol) & (l3 >= -tol), l1 * az + l2 * bz + l3 * cz


def find_drops(surf: WalkSurface, agent: AgentModel,
               component: Optional[np.ndarray] = None) -> Dict[int, List[int]]:
    """The walk surface's drops: ``{upper face: [lower faces]}``, each a one-way link
    the agent can fall down and not climb back (the module note above). Only links
    between different walk components; empty when ``agent.max_drop`` is at most the
    step-up (the pass switched off) or the surface is one component. ``component``
    (one label per face) stands in for the walk's components: the corridor check labels
    a drop corridor's upper flood apart from everything else (district races task 7)."""
    if agent.max_drop <= agent.max_step_up or not len(surf.faces):
        return {}
    comp = surf.component if component is None else component
    std = np.nonzero(surf.standable)[0]
    if len(std) == 0 or len(np.unique(comp[std])) < 2:
        return {}
    owner, M, n = _open_edge_probes(surf)
    if not len(owner):
        return {}
    tris = surf.verts[surf.faces]
    tol = CONTACT_TOL
    step, deepest, head = agent.max_step_up, agent.max_drop, agent.player_height
    P = M[:, :2] + n * DROP_PROBE

    # 0) Only a probe inside another component's XY box (and its drop band) can land on it.
    roots, of = np.unique(comp[std], return_inverse=True)
    T = tris[std]
    blo = np.full((len(roots), 3), np.inf)
    bhi = np.full((len(roots), 3), -np.inf)
    np.minimum.at(blo, of, T.min(axis=1))
    np.maximum.at(bhi, of, T.max(axis=1))
    mine = np.searchsorted(roots, comp[owner])
    near = np.zeros(len(P), bool)
    for c in range(len(roots)):
        near |= ((mine != c)
                 & (P[:, 0] >= blo[c, 0] - 0.01) & (P[:, 0] <= bhi[c, 0] + 0.01)
                 & (P[:, 1] >= blo[c, 1] - 0.01) & (P[:, 1] <= bhi[c, 1] + 0.01)
                 & (blo[c, 2] < M[:, 2] - step) & (bhi[c, 2] >= M[:, 2] - deepest - tol))
    idx = np.nonzero(near)[0]
    if not len(idx):
        return {}

    # 1) Probes over another component's floor in the drop band.
    cand = np.zeros(len(idx), bool)
    for c0 in range(0, len(idx), _DROP_CHUNK):
        sub = idx[c0:c0 + _DROP_CHUNK]
        k, t, inside, z = _point_pairs(T, P[sub])
        q = sub[k]
        ok = (inside & (comp[std[t]] != comp[owner[q]])
              & (z < M[q, 2] - step - tol) & (z >= M[q, 2] - deepest - tol))
        cand[c0 + k[ok]] = True
    idx = idx[cand]
    if not len(idx):
        return {}

    # 2) The column under the probe: the first solid face down from a player height over
    #    the edge must be that floor. Faces with no XY area (walls) can't cover a point.
    #    The floor pieces cut from under a low ceiling (step 103) lie on their solid face.
    solid = np.nonzero(_solid(surf))[0]
    st = tris[solid]
    over = np.nonzero(_solid(surf) | surf.standable)[0]
    ot = tris[over]
    det = ((ot[:, 1, 1] - ot[:, 2, 1]) * (ot[:, 0, 0] - ot[:, 2, 0])
           + (ot[:, 2, 0] - ot[:, 1, 0]) * (ot[:, 0, 1] - ot[:, 2, 1]))
    covering = over[np.abs(det) >= 1e-6]
    k, t, inside, z = _point_pairs(tris[covering], P[idx])
    face = covering[t]
    top = M[idx[k], 2] + head + tol
    under = inside & (z <= top)
    k, face, z = k[under], face[under], z[under]
    landing = np.full(len(idx), -1, np.int64)
    if len(k):
        hit = np.full(len(idx), -np.inf)
        np.maximum.at(hit, k, z)
        # The landing is a standable face at the hit height (a two-sided slab's top
        # ties with nothing above it; any standable face among the ties will do).
        at_hit = (z >= hit[k] - tol) & surf.standable[face]
        landing[k[at_hit]] = face[at_hit]
        zl = hit
    else:
        zl = np.full(len(idx), -np.inf)
    zm = M[idx, 2]
    ok = ((landing >= 0) & (zl < zm - step - tol) & (zl >= zm - deepest - tol))
    ok &= np.where(landing >= 0, comp[np.maximum(landing, 0)] != comp[owner[idx]], False)
    idx, landing = idx[ok], landing[ok]
    if not len(idx):
        return {}

    # 3) The step off: no solid face (a wall, a railing, a low ceiling) across the way out.
    lo = st[:, :, :2].min(axis=1) - 0.01
    hi = st[:, :, :2].max(axis=1) + 0.01
    cell = 16.0
    grid = _cells(lo, hi, cell)
    clear = np.ones(len(idx), bool)
    for h in (step + 0.5, head):
        S = np.column_stack([M[idx, :2] - n[idx] * DROP_BACK, M[idx, 2] + h])
        E = np.column_stack([P[idx], M[idx, 2] + h])
        pk, pt = [], []
        for j in range(len(idx)):
            near = set()
            for x, y in (S[j, :2], E[j, :2]):
                near.update(grid.get((math.floor(x / cell), math.floor(y / cell)), ()).tolist())
            pk.extend([j] * len(near))
            pt.extend(near)
        if not pk:
            continue
        pk = np.asarray(pk, np.int64)
        pt = np.asarray(pt, np.int64)
        crossed = _seg_tri(S[pk], E[pk], st[pt])
        clear[pk[crossed]] = False
    drops: Dict[int, set] = {}
    for u, low in zip(owner[idx[clear]].tolist(), landing[clear].tolist()):
        drops.setdefault(int(u), set()).add(int(low))
    return {u: sorted(v) for u, v in sorted(drops.items())}


def directed_reach(surf: WalkSurface, seed_face: int, drops: Mapping[int, Sequence[int]],
                   reached: Optional[set] = None,
                   climax_faces: Sequence[int] = ()) -> Tuple[set, set]:
    """``(passed, forward)``: the standable faces the agent can reach from ``seed_face`` and
    go on from to a climax, and those it can reach at all, over the walk plus the one-way
    ``drops`` (the reach rule of step 457, ``layout.one_way_reach``, on the walk's
    components). ``climax_faces``: the climax rooms' floor faces; with none (a zone whose
    pacing marked no climax) a face passes only if the agent can walk or fall back from it
    to ``seed_face`` (strong connectivity). ``reached`` is ``flood_reachable(surf,
    seed_face)`` when the caller has it. With no drop both are that flood."""
    if reached is None:
        reached = flood_reachable(surf, seed_face)
    if not drops or seed_face is None:
        return set(reached), set(reached)
    comp = surf.component
    out: Dict[int, set] = {}
    for u, lows in drops.items():
        for low in lows:
            out.setdefault(int(comp[u]), set()).add(int(comp[low]))

    from generators.layout import one_way_reach
    c0 = int(comp[seed_face])
    both, fwd = one_way_reach(c0, out, {int(comp[f]) for f in climax_faces})
    std = np.nonzero(surf.standable)[0]

    def faces_of(comps: set) -> set:
        comps = comps - {c0}
        if not comps:
            return set()
        sel = np.isin(comp[std], np.fromiter(comps, np.int64, len(comps)))
        return set(std[sel].tolist())

    return set(reached) | faces_of(both), set(reached) | faces_of(fwd)


# ---------------------------------------------------------------------------
# Swims: links through water (vertical travel step 38, task 4)
# ---------------------------------------------------------------------------
#
# In the client a player swims anywhere inside a water region, up, down or across,
# and climbs out onto a floor the water touches. The walk alone can't see that: the
# water's surface faces are ``FLAG_PASSABLE`` (neither floor nor wall), so two floors
# joined only through water (a flooded shaft between Levels) read as apart.
# ``find_swims`` reads each water VOLUME, the ZoneSpec's ``RegionSpec(kind="water")``
# boxes (centre +/- half-extents, the top its water line: the region the flooded-room
# surface is drawn at, ``geometry.room_water_line``), as a grid of voxels:
#
#   * a voxel is shut when a solid face passes through it (walls, floors, slabs; the
#     water's own surface is not solid), and the open voxels fall into POOLS, the
#     parts of the volume a swimmer can move between (6-connected);
#   * a floor is IN a pool when its centroid lies in the volume and the first open
#     voxel over it, within a player height, belongs to the pool (the player sinks to
#     it, stands, and swims up off it);
#   * a floor is ON a pool (a lip) when an open edge of it sits within ``max_step_up``
#     of the water line (above or below), a probe out past that edge reaches an open
#     voxel of the pool's top layer (the surface), and nothing solid stands between
#     the water and the ledge (the climb out, at two heights over the higher of ledge
#     and water line);
#   * the floors in or on one pool are linked, both ways: one link per pair of walk
#     components the pool joins (a chain; reachability is all it feeds).
#
# A floor more than the step-up above the water line, or a lip with a wall between it
# and the water, is in no pool and isn't linked. Swims never touch the walk's
# adjacency or components; with no water region (or no pool joining two components)
# there are none, and the report is what it was.

#: The open-water grid's voxel (u): XY and Z.
SWIM_CELL_XY = 4.0
SWIM_CELL_Z = 2.0
#: Most voxels one water volume is read at; a bigger volume reads at a coarser grid.
_SWIM_VOXELS = 4_000_000


@dataclass(frozen=True)
class WaterVolume:
    """A box of water a player swims in: ``lo`` and ``hi`` (x, y, z) corners; ``hi[2]``
    is its water line."""
    lo: Tuple[float, float, float]
    hi: Tuple[float, float, float]

    @property
    def top(self) -> float:
        return self.hi[2]


def water_volumes(spec: ZoneSpec) -> List[WaterVolume]:
    """The spec's water regions as :class:`WaterVolume` boxes, in region order."""
    out: List[WaterVolume] = []
    for rg in getattr(spec, "regions", None) or ():
        if rg.kind != "water" or min(rg.extent_x, rg.extent_y, rg.extent_z) <= 0:
            continue
        out.append(WaterVolume(
            (rg.center_x - rg.extent_x, rg.center_y - rg.extent_y, rg.center_z - rg.extent_z),
            (rg.center_x + rg.extent_x, rg.center_y + rg.extent_y, rg.center_z + rg.extent_z)))
    return out


def _tri_samples(T: np.ndarray, spacing: float) -> np.ndarray:
    """Points over triangles ``T`` (N, 3, 3), neighbours at most ``spacing`` apart along
    the longest edge (a barycentric grid per triangle, corners included)."""
    if not len(T):
        return np.zeros((0, 3))
    edge = np.max(np.linalg.norm(T - np.roll(T, 1, axis=1), axis=2), axis=1)
    n = np.maximum(1, np.ceil(edge / spacing).astype(np.int64))
    out = []
    for m in np.unique(n).tolist():
        i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij")
        keep = (i + j) <= m
        u = (i[keep] / m)[None, :, None]
        v = (j[keep] / m)[None, :, None]
        sel = T[n == m]
        a, b, c = sel[:, None, 0], sel[:, None, 1], sel[:, None, 2]
        out.append((a + u * (b - a) + v * (c - a)).reshape(-1, 3))
    return np.concatenate(out)


def _swim_grid(vol: WaterVolume) -> Tuple[np.ndarray, np.ndarray]:
    """The voxel grid one water volume is read at: (dims (3,), cell size (3,)), the
    cells an exact fit to the box, coarser for a volume past ``_SWIM_VOXELS``."""
    size = np.asarray(vol.hi, np.float64) - np.asarray(vol.lo, np.float64)
    cxy, cz = SWIM_CELL_XY, SWIM_CELL_Z
    while True:
        dims = np.maximum(1, np.ceil(size / np.array([cxy, cxy, cz]) - 1e-9)).astype(np.int64)
        if int(np.prod(dims)) <= _SWIM_VOXELS:
            return dims, size / dims
        cxy, cz = cxy * 1.5, cz * 1.5


def _lip_reach(cell: np.ndarray) -> float:
    """How far past a floor's open edge a lip probe looks for the water (u)."""
    return float(cell[:2].max()) * 1.5 + DROP_PROBE


def _swim_pools(surf: WalkSurface, agent: AgentModel, vol: WaterVolume,
                probes) -> Dict[int, set]:
    """``{pool label: floors in or on it}`` for one water volume (the module note)."""
    lo = np.asarray(vol.lo, np.float64)
    hi = np.asarray(vol.hi, np.float64)
    dims, cell = _swim_grid(vol)
    pad = 1e-6

    def vox(P: np.ndarray) -> np.ndarray:
        return np.clip(np.floor((P - lo) / cell).astype(np.int64), 0, dims - 1)

    # Shut voxels: every solid face through the box, sampled finer than a voxel.
    tris = surf.verts[surf.faces]
    st = tris[_solid(surf)]
    meets = np.all((st.max(axis=1) >= lo - pad) & (st.min(axis=1) <= hi + pad), axis=1)
    shut = np.zeros(tuple(dims.tolist()), bool)
    if meets.any():
        P = _tri_samples(st[meets], float(min(cell.min(), 2.0)) / 3.0)
        P = P[np.all((P >= lo - pad) & (P <= hi + pad), axis=1)]
        if len(P):
            ix = vox(P)
            shut[ix[:, 0], ix[:, 1], ix[:, 2]] = True
    labels, n_pools = label(~shut)
    if not n_pools:
        return {}
    pools: Dict[int, set] = {}

    # In a pool: a floor whose centroid is in the volume, by the first open voxel over it.
    std = np.nonzero(surf.standable)[0]
    cen = surf.centroids[std]
    inside = np.all((cen >= lo - pad) & (cen <= hi + pad), axis=1)
    if inside.any():
        faces = std[inside]
        c = cen[inside]
        ix = vox(c)
        head = vox(np.column_stack([c[:, :2], np.minimum(c[:, 2] + agent.player_height,
                                                         hi[2])]))[:, 2]
        found = np.zeros(len(faces), np.int64)
        for k in range(int(dims[2])):
            iz = ix[:, 2] + k
            look = (found == 0) & (iz <= head)
            if not look.any():
                break
            found[look] = labels[ix[look, 0], ix[look, 1], iz[look]]
        for f, p in zip(faces.tolist(), found.tolist()):
            if p:
                pools.setdefault(int(p), set()).add(int(f))

    # On a pool: a floor's open edge near the water line, out to an open surface voxel,
    # with nothing solid between.
    owner, M, n = probes
    if not len(owner):
        return pools
    reach = _lip_reach(cell)
    near = ((np.abs(M[:, 2] - hi[2]) <= agent.max_step_up + CONTACT_TOL)
            & (M[:, 0] >= lo[0] - reach) & (M[:, 0] <= hi[0] + reach)
            & (M[:, 1] >= lo[1] - reach) & (M[:, 1] <= hi[1] + reach))
    idx = np.nonzero(near)[0]
    if not len(idx):
        return pools
    pool_at = np.zeros(len(idx), np.int64)
    out_at = np.zeros((len(idx), 2))
    d, stride = DROP_PROBE, float(cell[:2].min()) / 2.0
    while d <= reach + 1e-9:
        Q = M[idx, :2] + n[idx] * d
        fresh = (pool_at == 0) & np.all((Q >= lo[:2] - pad) & (Q <= hi[:2] + pad), axis=1)
        if fresh.any():
            ix = vox(np.column_stack([Q[fresh], np.full(int(fresh.sum()), hi[2])]))
            pool_at[fresh] = labels[ix[:, 0], ix[:, 1], ix[:, 2]]
            out_at[fresh] = Q[fresh]
        d += stride
    ok = pool_at > 0
    idx, pool_at, out_at = idx[ok], pool_at[ok], out_at[ok]
    if not len(idx):
        return pools
    zc = np.maximum(M[idx, 2], hi[2])
    clear = np.ones(len(idx), bool)
    slo = st[:, :, :2].min(axis=1) - 0.01
    shi = st[:, :, :2].max(axis=1) + 0.01
    for h in (0.5, agent.player_height / 2.0):
        S = np.column_stack([M[idx, :2] - n[idx] * DROP_BACK, zc + h])
        E = np.column_stack([out_at, zc + h])
        blo = np.minimum(S[:, :2], E[:, :2])
        bhi = np.maximum(S[:, :2], E[:, :2])
        for j in np.nonzero(clear)[0].tolist():
            cand = np.nonzero(np.all((shi >= blo[j]) & (slo <= bhi[j]), axis=1))[0]
            if len(cand) and _seg_tri(np.repeat(S[j:j + 1], len(cand), 0),
                                      np.repeat(E[j:j + 1], len(cand), 0), st[cand]).any():
                clear[j] = False
    for f, p in zip(owner[idx[clear]].tolist(), pool_at[clear].tolist()):
        pools.setdefault(int(p), set()).add(int(f))
    return pools


def pool_links(surf: WalkSurface, agent: AgentModel,
               volumes: Sequence[WaterVolume]) -> Dict[int, List[int]]:
    """``{face: [faces]}``: every floor in or on a pool of ``volumes`` linked to the others
    in or on that pool, two-way, by :func:`find_swims`' rule, whatever their walk components
    (``find_swims`` keeps only links between components). A water column's corridor check
    reads these (step 38 task 5): its two floors are often one component already, joined
    the long way round the zone."""
    if not volumes or not len(surf.faces) or not surf.standable.any():
        return {}
    probes = _open_edge_probes(surf)
    links: Dict[int, set] = {}
    for vol in volumes:
        for _p, floors in sorted(_swim_pools(surf, agent, vol, probes).items()):
            chain = sorted(floors)
            for a, b in zip(chain, chain[1:]):
                links.setdefault(a, set()).add(b)
                links.setdefault(b, set()).add(a)
    return {u: sorted(v) for u, v in sorted(links.items())}


def find_swims(surf: WalkSurface, agent: AgentModel,
               volumes: Sequence[WaterVolume]) -> Dict[int, List[int]]:
    """The walk surface's swims: ``{face: [faces]}``, two-way links between floors of
    different walk components that one pool of water joins (the module note above).
    Empty with no water volume, or when no pool joins two components."""
    if not volumes or not len(surf.faces) or not surf.standable.any():
        return {}
    comp = surf.component
    std = np.nonzero(surf.standable)[0]
    T = surf.verts[surf.faces[std]]
    flo, fhi = T.min(axis=1), T.max(axis=1)
    probes = None
    links: Dict[int, set] = {}
    for vol in volumes:
        # A pool joins floors in or near its box only (a lip's probe reaches
        # ``_lip_reach``); with one walk component there, there is nothing to join.
        lo, hi = np.asarray(vol.lo), np.asarray(vol.hi)
        reach = _lip_reach(_swim_grid(vol)[1]) + 1.0
        by = ((fhi[:, 0] >= lo[0] - reach) & (flo[:, 0] <= hi[0] + reach)
              & (fhi[:, 1] >= lo[1] - reach) & (flo[:, 1] <= hi[1] + reach)
              & (fhi[:, 2] >= lo[2] - 1.0) & (flo[:, 2] <= hi[2] + agent.max_step_up + 1.0))
        if len(np.unique(comp[std[by]])) < 2:
            continue
        if probes is None:
            probes = _open_edge_probes(surf)
        for _p, floors in sorted(_swim_pools(surf, agent, vol, probes).items()):
            reps: Dict[int, int] = {}
            for f in sorted(floors):
                reps.setdefault(int(comp[f]), f)
            chain = [reps[c] for c in sorted(reps)]
            for a, b in zip(chain, chain[1:]):
                links.setdefault(a, set()).add(b)
                links.setdefault(b, set()).add(a)
    return {u: sorted(v) for u, v in sorted(links.items())}


# ---------------------------------------------------------------------------
# Climbs (ladders step 308, S-308-Req-2; step 240's design "What the walk gate must learn")
# ---------------------------------------------------------------------------

#: A ladder's top over the upper floor it reaches, u: stock's dungeons, p10-p90 (step 240).
CLIMB_OVERSHOOT = (-0.7, 1.3)
#: How near the spec's record a placed ladder must stand, u (foot and top, in plan; foot in Z).
CLIMB_TOL = 0.5
#: The model-name mark the RoF2 client climbs by (step 240: both ``OBJ_LADDER`` and ``LADDER``
#: are in its dll; a name starting ``OBJ_LADDER`` has both).
LADDER_MARK = "OBJ_LADDER"
#: A body's width beside a ladder, as a share of the agent's height (3 u for the 6 u player).
CLIMB_BODY = 0.5
#: Probe spacing along a ladder's ends, u.
_CLIMB_STEP = 0.5


def ladder_objects(placed: Sequence["Placed"]) -> List["Placed"]:
    """The placed objects whose model is a ladder (its name starts ``LADDER_MARK``)."""
    return [p for p in placed or () if p.model_name.upper().startswith(LADDER_MARK)]


def ladders_key(placed: Sequence["Placed"]) -> tuple:
    """What :func:`find_climbs` reads of the placed ladders: model, origin and turn, rounded."""
    return tuple(sorted((p.model_name.lower(), round(p.x, 3), round(p.y, 3), round(p.z, 3),
                         round(p.yaw, 4), round(p.pitch, 4), round(p.roll, 4), round(p.scale, 4))
                        for p in ladder_objects(placed)))


def _floor_under(surf: WalkSurface, P: np.ndarray, zlo: float, zhi: float) -> List[int]:
    """The standable faces under any of the plan points ``P`` (N, 2) whose plane there lies in
    ``zlo``..``zhi``."""
    std = np.nonzero(surf.standable)[0]
    if not len(std) or not len(P):
        return []
    T = surf.verts[surf.faces[std]]
    lo, hi = P.min(axis=0), P.max(axis=0)
    near = ((T[:, :, 0].max(axis=1) >= lo[0]) & (T[:, :, 0].min(axis=1) <= hi[0])
            & (T[:, :, 1].max(axis=1) >= lo[1]) & (T[:, :, 1].min(axis=1) <= hi[1])
            & (T[:, :, 2].max(axis=1) >= zlo) & (T[:, :, 2].min(axis=1) <= zhi))
    idx = np.nonzero(near)[0]
    found: set = set()
    for x, y in P.tolist():
        if not len(idx):
            break
        Ti = T[idx]
        px, py = np.full(len(idx), x), np.full(len(idx), y)
        inside = _in_tri_xy_batch(px, py, Ti)
        z = _plane_z_at_batch(Ti, px, py)
        found.update(std[idx[inside & (z >= zlo) & (z <= zhi)]].tolist())
    return sorted(int(f) for f in found)


def _probe_line(o: np.ndarray, u: np.ndarray, d0: float, d1: float) -> np.ndarray:
    """Plan points from ``o`` along unit ``u``, ``d0`` to ``d1`` out, every ``_CLIMB_STEP``."""
    ds = np.arange(d0, d1 + 1e-9, _CLIMB_STEP)
    return o[None, :] + ds[:, None] * u[None, :]


def climb_ends(surf: WalkSurface, agent: AgentModel, spec: Optional[ZoneSpec],
               placed: Sequence["Placed"]) -> List[Tuple[str, List[int], List[int]]]:
    """Each ladder the gate can climb: ``(corridor id, foot faces, top faces)``, one per
    ``spec.ladders`` record that a placed ladder model proves (the module note): an object
    whose model starts ``LADDER_MARK`` with its origin within ``CLIMB_TOL`` of the record's
    foot, its length's top within ``CLIMB_TOL`` of the record's top in plan, a body's room of
    floor in front of its foot (the floor within the step-up of the foot, probed out from the
    slab a body and a half) and floor at its top (probed out from it each way a body's room
    past the model, a floor its top stands ``CLIMB_OVERSHOOT`` over)."""
    from analyzer.footprints import _rotation
    records = list(getattr(spec, "ladders", None) or ())
    objs = ladder_objects(placed)
    if not records or not objs or not surf.standable.any():
        return []
    body = CLIMB_BODY * agent.player_height
    out = []
    for rec in records:
        foot = np.asarray(rec.foot, np.float64)
        for p in objs:
            o = np.array([p.x, p.y, p.z], np.float64)
            if (np.hypot(*(o[:2] - foot[:2])) > CLIMB_TOL
                    or abs(o[2] - foot[2]) > CLIMB_TOL):
                continue
            v = np.stack([p.model.column(c) for c in ("x", "y", "z")], axis=1).astype(np.float64)
            if not len(v):
                continue
            lo, hi = v.min(axis=0) * p.scale, v.max(axis=0) * p.scale
            R = _rotation(p.yaw, p.pitch, p.roll)
            top = o + R @ np.array([0.0, 0.0, hi[2]])
            if np.hypot(*(top[:2] - np.asarray(rec.top[:2]))) > CLIMB_TOL:
                continue
            ax = R[:2, 0] / max(np.hypot(*R[:2, 0]), 1e-9)      # the rungs' way, in plan
            back = R[:2, 1] / max(np.hypot(*R[:2, 1]), 1e-9)    # toward what it leans on
            feet = _floor_under(surf, _probe_line(o[:2], -back, -lo[1] + 0.25, -lo[1] + 1.5 * body),
                                o[2] - 1.0, o[2] + agent.max_step_up)
            probes = [_probe_line(top[:2], back, hi[1] + 0.25, hi[1] + body),
                      _probe_line(top[:2], -back, -lo[1] + 0.25, -lo[1] + body),
                      _probe_line(top[:2], ax, hi[0] + 0.25, hi[0] + body),
                      _probe_line(top[:2], -ax, -lo[0] + 0.25, -lo[0] + body)]
            tops = _floor_under(surf, np.vstack(probes), top[2] - CLIMB_OVERSHOOT[1],
                                top[2] - CLIMB_OVERSHOOT[0])
            tops = [f for f in tops if f not in set(feet)]
            if feet and tops:
                out.append((rec.corridor, feet, tops))
                break
    return out


def climb_links(surf: WalkSurface, agent: AgentModel, spec: Optional[ZoneSpec],
                placed: Sequence["Placed"]) -> Dict[int, List[int]]:
    """``{face: [faces]}``: every floor face at a proven ladder's foot linked to every one at
    its top, both ways, whatever their walk components (:func:`find_climbs` keeps only links
    between components). A ladder corridor's check reads these."""
    links: Dict[int, set] = {}
    for _cid, feet, tops in climb_ends(surf, agent, spec, placed):
        for a in feet:
            links.setdefault(a, set()).update(tops)
        for b in tops:
            links.setdefault(b, set()).update(feet)
    return {u: sorted(v) for u, v in sorted(links.items())}


def find_climbs(surf: WalkSurface, agent: AgentModel, spec: Optional[ZoneSpec],
                placed: Sequence["Placed"]) -> Dict[int, List[int]]:
    """The walk surface's climbs: ``{face: [faces]}``, two-way links between the floors at a
    ladder's foot and top where they are different walk components (one link per pair, as
    :func:`find_swims` keeps them). Empty with no proven ladder."""
    comp = surf.component
    links: Dict[int, set] = {}
    for _cid, feet, tops in climb_ends(surf, agent, spec, placed):
        a = next((f for f in feet if comp[f] >= 0), None)
        for b in tops:
            if a is not None and comp[b] >= 0 and comp[a] != comp[b]:
                links.setdefault(a, set()).add(b)
                links.setdefault(b, set()).add(a)
                break
    return {u: sorted(v) for u, v in sorted(links.items())}


def merge_links(*links: Mapping[int, Sequence[int]]) -> Dict[int, List[int]]:
    """One link map from several (the drops, the swims): each face's targets, merged and
    sorted. A single non-empty map comes back as it was."""
    used = [m for m in links if m]
    if len(used) <= 1:
        return dict(used[0]) if used else {}
    out: Dict[int, set] = {}
    for m in used:
        for u, vs in m.items():
            out.setdefault(int(u), set()).update(int(v) for v in vs)
    return {u: sorted(v) for u, v in sorted(out.items())}


class _StandCentroids:
    """The standable faces (``std``) and their centroids (``cen``), with the centroids'
    x sorted once (step 212): a room's Box reads only its x strip, not every face."""

    def __init__(self, surf: WalkSurface):
        self.std = np.nonzero(surf.standable)[0]
        self.cen = surf.centroids[self.std]
        self.order = np.argsort(self.cen[:, 0], kind="stable")
        self.xs = self.cen[self.order, 0]

    def x_strip(self, xmin: float, xmax: float) -> np.ndarray:
        """Positions into ``std`` whose centroid has ``xmin <= x <= xmax``, ascending
        (a NaN x sorts last and is never in)."""
        a = np.searchsorted(self.xs, xmin, "left")
        b = np.searchsorted(self.xs, xmax, "right")
        return np.sort(self.order[a:b])


def _faces_in_room(surf: WalkSurface, room: RoomSpec,
                   rooms: Optional[List[RoomSpec]] = None,
                   cents: Optional[_StandCentroids] = None) -> np.ndarray:
    """
    Indices of standable faces whose floor lies within the room footprint.

    The footprint test is primarily an XY question — "is there walkable floor
    under this room's area?". Z is used only to disambiguate when multiple
    walkable surfaces stack at the same XY (e.g. a box dungeon where a room's
    floor sits directly above/below another room's): we prefer the faces nearest
    the room's own floor height. For open terrain (outdoor/cave), the nominal
    ``floor_z`` won't match the undulating heightfield, so if the Z band selects
    nothing we fall back to all XY-matching faces — the terrain IS the floor.

    ``rooms`` (the spec's rooms) z-bounds that fallback for stacked builds
    (step 7): a room stacked over or under this one in plan is another storey,
    so the fallback keeps only faces between the nearest such room below
    (over its ceiling) and above (under its floor). The band test already
    picks a room's own floor when it was built; without the bound a room
    with no floor of its own would be "found" on the storey above or below.
    A layout without stacked rooms (no plan overlap) is unchanged.

    ``cents``: the run's sorted standable centroids, when it has them (the same faces).
    """
    cents = cents if cents is not None else _StandCentroids(surf)
    pos, cen, in_xy = _box_strip(room, cents)
    if room.outline is not None:
        # A shaped room is only its Cells: floor in a corner of its Box is
        # something else's (step 8).
        hits = np.nonzero(in_xy)[0]
        in_xy[hits] = room.outline.contains(cen[hits, :2])
    return _room_floor(room, rooms, cents, pos, cen, in_xy)


def _box_strip(room: RoomSpec, cents: _StandCentroids):
    """The standable faces in ``room``'s Box in plan: (positions into ``cents.std`` of its x
    strip, in face order; their centroids; which lie in the Box's y too)."""
    (xmin, ymin, _), (xmax, ymax, _) = room.bounds
    pos = cents.x_strip(xmin, xmax)
    cen = cents.cen[pos]
    return pos, cen, (cen[:, 1] >= ymin) & (cen[:, 1] <= ymax)


def _room_floor(room: RoomSpec, rooms: Optional[List[RoomSpec]], cents: _StandCentroids,
                pos: np.ndarray, cen: np.ndarray, in_xy: np.ndarray) -> np.ndarray:
    """``_faces_in_room`` from the faces in its plan (``in_xy``, its Outline's test done):
    the z band, or the terrain fallback."""
    (_, _, zmin), (_, _, zmax) = room.bounds
    xy_idx = cents.std[pos[in_xy]]
    if len(xy_idx) == 0:
        return xy_idx

    xy_cen = cen[in_xy]
    # Prefer faces near this room's floor (box dungeon: a room is a slab of
    # floor at floor_z; a surface up near the ceiling or in a stacked neighbour
    # shouldn't count). Band: from a step below the floor up through the room.
    zlo = zmin - FLOOR_Z_TOL
    zhi = zmax + 4.0
    in_z = (xy_cen[:, 2] >= zlo) & (xy_cen[:, 2] <= zhi)
    if in_z.any():
        return xy_idx[in_z]
    # Terrain case: no face in the nominal floor band — the open ground under
    # this footprint IS the room floor. Return the XY matches (the flood fill
    # decides reachability), but none on a storey stacked above or below.
    lo, hi = _storey_band(room, rooms)
    if lo == -np.inf and hi == np.inf:
        return xy_idx
    return xy_idx[(xy_cen[:, 2] > lo) & (xy_cen[:, 2] < hi)]


def _storey_band(room: RoomSpec, rooms: Optional[List[RoomSpec]]):
    """``(lo, hi)``: the ceiling of the highest room under ``room`` and the
    floor of the lowest room over it, among the rooms overlapping it in plan
    (a stacked build's other storeys); infinite where there is none."""
    lo, hi = -np.inf, np.inf
    if not rooms:
        return lo, hi
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    for r in rooms:
        if r.id == room.id:
            continue
        (rx0, ry0, rz0), (rx1, ry1, rz1) = r.bounds
        if min(x1, rx1) - max(x0, rx0) <= 1e-6 or min(y1, ry1) - max(y0, ry0) <= 1e-6:
            continue
        if rz1 <= z0:
            lo = max(lo, rz1)
        elif rz0 >= z1:
            hi = min(hi, rz0)
    return lo, hi


FLOOR_Z_TOL = 8.0


class _RoomFloors:
    """``_faces_in_room(surf, room, rooms)`` for each room, worked out once: one gate run
    asks for a room's floor from the room pass, every corridor touching it, and its
    outline check (a shaped room's is the costly ``outline.contains``). A room is
    looked up as that object, so another room with the same id is worked out anew. The
    first lookup works out every room of ``rooms`` at once (step 215)."""

    def __init__(self, surf: "WalkSurface", rooms: Optional[List[RoomSpec]]):
        self.surf = surf
        self.rooms = rooms
        self.memo: Dict[int, Tuple[RoomSpec, np.ndarray]] = {}
        self.cents: Optional[_StandCentroids] = None
        self.primed = False

    def centroids(self) -> _StandCentroids:
        """The run's standable centroids, sorted once."""
        if self.cents is None:
            self.cents = _StandCentroids(self.surf)
        return self.cents

    def _prime(self) -> None:
        """Every room of the run at once (step 215): the shaped rooms' faces tested against
        their Outlines in one ``contains_many`` call, not one ``contains`` a room."""
        self.primed = True
        cents = self.centroids()
        strips = [(r, *_box_strip(r, cents)) for r in self.rooms or []]
        shaped = [(r, in_xy, np.nonzero(in_xy)[0], cen) for r, _pos, cen, in_xy in strips
                  if r.outline is not None]
        got = contains_many([r.outline for r, *_ in shaped], [cen[hits, :2] for _r, _i, hits, cen in shaped])
        for (_r, in_xy, hits, _c), g in zip(shaped, got):
            in_xy[hits] = g
        for r, pos, cen, in_xy in strips:
            self.memo[id(r)] = (r, _room_floor(r, self.rooms, cents, pos, cen, in_xy))

    def __call__(self, room: RoomSpec) -> np.ndarray:
        if not self.primed:
            self._prime()
        hit = self.memo.get(id(room))
        if hit is None or hit[0] is not room:
            hit = (room, _faces_in_room(self.surf, room, self.rooms, self.centroids()))
            self.memo[id(room)] = hit
        return hit[1]


# ---------------------------------------------------------------------------
# Shaped rooms (step 8, Requirement 3)
# ---------------------------------------------------------------------------
#
# Everything outside a room still judges its Box, which is only stricter than its
# walls. These checks read the mesh inside the Box: every door leads through a
# Throat to the Core, nothing stands across a Throat, and the room is closed.

OUTLINE_TOL = 0.05    # how far a door, Throat or seam may be off (u)
THROAT_CLEAR = 0.5    # a wall only counts as across a Throat this far in: cut pieces can
                      # graze a Throat's corner by a hair, and a real one spans it (u)
from generators.shapes.measures import BODY_RADIUS  # noqa: E402  (S-468: moved to shapes)
#: A Throat is read at least this wide (u) for the floor in it: ``_link``'s run from a stem
#: ending a few thousandths short of the Core is a sliver no face's centroid lies in, so
#: the floor joining Core and Throat read as missing (winding-tunnels task 5: a boulder took
#: the one face that happened to lie in such a sliver).
THROAT_READ = 2.0
DOOR_STUB = 3.0       # a corridor's end can stand this far into its room (u)


def _door_strips(room: RoomSpec, spec: ZoneSpec):
    """Each door on ``room``'s walls: (side, c0, c1) as ``_door_openings`` finds it."""
    return [(side, c0, c1) for side, cuts in _door_openings(room, spec).items()
            for c0, c1, _top in cuts]


def _strip_in_throat(side: str, c0: float, c1: float, plane: float, t: Rect) -> bool:
    """Does the Throat ``t`` hold the door strip on the wall at ``plane``?"""
    tol = OUTLINE_TOL
    if side in ("N", "S"):
        return (t[0] <= c0 + tol and t[2] >= c1 - tol
                and t[1] <= plane + tol and t[3] >= plane - tol)
    return (t[1] <= c0 + tol and t[3] >= c1 - tol
            and t[0] <= plane + tol and t[2] >= plane - tol)


def _segment_hits_rect(p: np.ndarray, q: np.ndarray, r: Rect) -> bool:
    """Does the plan segment ``p``..``q`` enter the open rect ``r``? (Liang-Barsky)"""
    t0, t1 = 0.0, 1.0
    d = q - p
    for axis, lo, hi in ((0, r[0], r[2]), (1, r[1], r[3])):
        if abs(d[axis]) < 1e-12:
            if p[axis] <= lo or p[axis] >= hi:
                return False
            continue
        a, b = (lo - p[axis]) / d[axis], (hi - p[axis]) / d[axis]
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t0 >= t1:
            return False
    return True


class _FaceBoxes:
    """Every solid face's box, worked out once for a gate run's outline checks: (lo, hi),
    each (S, 3), and the faces they belong to (step 138)."""

    def __init__(self, surf: WalkSurface):
        self.faces = np.nonzero(_solid(surf))[0]
        tri = surf.verts[surf.faces[self.faces]]
        self.lo, self.hi = tri.min(axis=1), tri.max(axis=1)


def _room_mesh_faces(surf: WalkSurface, room: RoomSpec, boxes: Optional[_FaceBoxes] = None) -> np.ndarray:
    """The faces wholly inside the room's Box. ``boxes``: the run's face boxes, when it has
    them (every corner inside is the box inside: the same faces)."""
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    tol = OUTLINE_TOL
    boxes = boxes if boxes is not None else _FaceBoxes(surf)
    lo, hi = boxes.lo, boxes.hi
    inside = ((lo[:, 0] >= x0 - tol) & (hi[:, 0] <= x1 + tol)
              & (lo[:, 1] >= y0 - tol) & (hi[:, 1] <= y1 + tol)
              & (lo[:, 2] >= z0 - tol) & (hi[:, 2] <= z1 + tol))
    return boxes.faces[inside]


def _wall_ends(walls: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Each wall face's farthest pair of corners in plan: (a, b), each (W, 2), from
    ``walls`` (W, 3, 3). The first farthest pair in the 3 by 3 distance table, as
    ``np.linalg.norm`` and ``argmax`` find it one face at a time."""
    pts = walls[:, :, :2]
    d = np.linalg.norm(pts[:, :, None] - pts[:, None], axis=3).reshape(len(pts), 9)
    k = d.argmax(axis=1)
    rows = np.arange(len(pts))
    return pts[rows, k // 3], pts[rows, k % 3]


def _segments_hit_rect(p: np.ndarray, q: np.ndarray, r: Rect) -> np.ndarray:
    """``_segment_hits_rect`` for many segments: (N,) bool for ``p``, ``q`` (N, 2), each
    row the scalar test's arithmetic."""
    n = len(p)
    t0, t1 = np.zeros(n), np.ones(n)
    ok = np.ones(n, bool)
    d = q - p
    with np.errstate(divide="ignore", invalid="ignore"):
        for axis, lo, hi in ((0, r[0], r[2]), (1, r[1], r[3])):
            pa, da = p[:, axis], d[:, axis]
            flat = np.abs(da) < 1e-12
            ok &= ~(flat & ((pa <= lo) | (pa >= hi)))
            a, b = (lo - pa) / da, (hi - pa) / da
            t0 = np.where(flat, t0, np.maximum(t0, np.minimum(a, b)))
            t1 = np.where(flat, t1, np.minimum(t1, np.maximum(a, b)))
            ok &= flat | (t0 < t1)
    return ok


def _seam_edges(keys: np.ndarray) -> np.ndarray:
    """The edges one face uses, of the faces whose corners rounded are ``keys`` (n, 3, 3),
    in key order. Edge ``i * n + f`` runs from face f's corner i to its corner i + 1; its key
    is its two ends, the lesser (by x, then y, then z) first. The rounded points are ranked
    once (step 186), so a key is one integer in the same order as the six coordinates."""
    n = len(keys)
    pts = np.concatenate([keys[:, i] for i in range(3)])         # corner i of face f at i * n + f
    q = np.rint(pts * 100.0)        # the rounding's own integers: k / 100 * 100 rounds to k
    packs = len(q) > 0
    if packs:
        # Every point finite iff each axis' least and greatest are (a NaN carries through both).
        lo, top = q.min(axis=0), q.max(axis=0)
        span = top - lo + 1.0
        packs = (bool(np.isfinite(lo).all() and np.isfinite(top).all())
                 and float(span[0]) * float(span[1]) * float(span[2]) < 2.0 ** 62)
    if packs:
        c = (q - lo).astype(np.int64)
        code = (c[:, 0] * np.int64(span[1]) + c[:, 1]) * np.int64(span[2]) + c[:, 2]
        # Ranked by one sort (step 204: ``np.unique``'s inverse, without its set-up).
        order = np.argsort(code)
        sc = code[order]
        new = np.empty(len(sc), bool)
        new[0] = True
        np.not_equal(sc[1:], sc[:-1], out=new[1:])
        rank = np.empty(len(sc), np.int64)
        rank[order] = np.cumsum(new) - 1
    else:
        order = np.lexsort((pts[:, 2], pts[:, 1], pts[:, 0]))
        sp = pts[order]
        new = np.r_[True, (sp[1:] != sp[:-1]).any(axis=1)] if len(sp) else np.zeros(0, bool)
        rank = np.empty(len(pts), np.int64)
        rank[order] = np.cumsum(new) - 1
    rank = rank.astype(np.int64, copy=False).ravel()
    ra, rb = rank, np.concatenate([rank[n:], rank[:n]])
    key = np.minimum(ra, rb) * np.int64(max(len(rank), 1)) + np.maximum(ra, rb)
    # A key one edge has keeps its place whatever the sort (step 204: not a stable one).
    order = np.argsort(key)
    sk = key[order]
    if len(sk) < 2:
        return order
    # A key alone: unlike the key before it and the key after it.
    differ = sk[1:] != sk[:-1]
    alone = np.ones(len(sk), bool)
    alone[1:] &= differ
    alone[:-1] &= differ
    return order[alone]


def _on_rims(p: np.ndarray, rims, tol: float) -> np.ndarray:
    """Which plan points ``p`` (N, 2) lie on or inside one of ``rims`` (each a closed
    convex plan polygon, counter-clockwise), within ``tol``: the pit and its vent."""
    hit = np.zeros(len(p), bool)
    for rim in rims:
        r = np.asarray(rim, dtype=np.float64)
        a, b = r, np.roll(r, -1, axis=0)
        ab = b - a
        ll = np.maximum((ab * ab).sum(axis=1), 1e-18)
        t = np.clip(((p[:, None, :] - a[None]) * ab[None]).sum(axis=2) / ll[None], 0.0, 1.0)
        d = np.linalg.norm(p[:, None, :] - (a[None] + t[:, :, None] * ab[None]), axis=2)
        rel = p[:, None, :] - a[None]
        inside = ((ab[None, :, 0] * rel[:, :, 1] - ab[None, :, 1] * rel[:, :, 0]) >= 0).all(axis=1)
        hit |= (d.min(axis=1) <= tol) | inside
    return hit


def _open_seam(surf: WalkSurface, room: RoomSpec, faces: np.ndarray, doors, slots, rims=()):
    """A point on an edge only one face uses, away from every door and slot. An edge on or
    inside a lava pool's rim (``rims``, step 246) is held too: the pit's sides close the
    rim under the room's Box, where this doesn't look, and the vent stands in the pit."""
    (x0, y0, _), (x1, y1, z1) = room.bounds
    planes = {"S": y0, "N": y1, "W": x0, "E": x1}
    tol = OUTLINE_TOL
    tri = surf.verts[surf.faces[faces]]
    if not len(tri):
        return None
    # Each edge keyed by its two ends rounded to 0.01 u (+0.0 folds -0.0 into 0.0, as
    # a tuple key did), the lesser end first; an edge one face uses is a seam, and
    # the seams are judged in key order.
    # Step 186: each corner's rounded point gets its rank among the distinct points in
    # (x, y, z) order, so an edge's key is one integer, (lesser rank, greater rank): the
    # same order as the six rounded coordinates, and a seam is a key one edge has.
    e = _seam_edges(np.round(tri, 2) + 0.0)
    f, i = e % len(tri), e // len(tri)          # edge i * n + f: face f's corner i to i + 1
    a, b = tri[f, i], tri[f, (i + 1) % 3]
    # ``allowed`` for every seam at once (step 163): the first seam no door or slot
    # holds, with the one-seam test's comparisons.
    held = np.zeros(len(e), bool)
    for side, c0, c1 in doors:
        axis, along = (1, 0) if side in ("N", "S") else (0, 1)
        held |= ((np.abs(a[:, axis] - planes[side]) <= DOOR_STUB) & (np.abs(b[:, axis] - planes[side]) <= DOOR_STUB)
                 & (np.minimum(a[:, along], b[:, along]) >= c0 - tol)
                 & (np.maximum(a[:, along], b[:, along]) <= c1 + tol))
    for s in slots:
        held |= ((np.abs(a[:, 2] - z1) <= tol) & (np.abs(b[:, 2] - z1) <= tol)
                 & (np.minimum(a[:, 0], b[:, 0]) >= s[0] - tol) & (np.maximum(a[:, 0], b[:, 0]) <= s[2] + tol)
                 & (np.minimum(a[:, 1], b[:, 1]) >= s[1] - tol) & (np.maximum(a[:, 1], b[:, 1]) <= s[3] + tol))
    if rims and not held.all():
        held |= _on_rims(a[:, :2], rims, tol) & _on_rims(b[:, :2], rims, tol)
    if held.all():
        return None
    k = int((~held).argmax())
    mid = (a[k] + b[k]) / 2
    return f"({mid[0]:.1f}, {mid[1]:.1f}, {mid[2]:.1f})"


def check_outline(surf: WalkSurface, room: RoomSpec, spec: ZoneSpec,
                  agent: AgentModel, *, floors: Optional[_RoomFloors] = None,
                  boxes: Optional[_FaceBoxes] = None) -> OutlineResult:
    """Judge one shaped room from the mesh (see ``OutlineResult``). ``floors`` and
    ``boxes`` are the gate run's room floors and face boxes when it has them."""
    outline = room.outline
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    planes = {"S": y0, "N": y1, "W": x0, "E": x1}
    doors = _door_strips(room, spec) + list(outline.extra_doors)
    slots = _bridge_slots(room, spec)

    def fail(reason: str) -> OutlineResult:
        return OutlineResult(room.id, False, reason)

    def touching(a: Rect, b: Rect) -> bool:
        tol = OUTLINE_TOL
        return a[0] <= b[2] + tol and a[2] >= b[0] - tol and a[1] <= b[3] + tol and a[3] >= b[1] - tol

    # A Throat reaches the Core directly or through another Throat (an L's two legs).
    joined = [outline.core]
    waiting = list(outline.throats)
    while True:
        more = [t for t in waiting if any(touching(t, j) for j in joined)]
        if not more:
            break
        joined += more
        waiting = [t for t in waiting if t not in more]

    used = []
    for side, c0, c1 in doors:
        holding = [t for t in outline.throats if _strip_in_throat(side, c0, c1, planes[side], t)]
        if not holding:
            return fail(f"door without a throat at {side} {c0:.1f}..{c1:.1f}")
        used.extend(holding)
    if waiting:
        return fail(f"throat {tuple(round(v, 1) for v in waiting[0])} does not reach the core")

    # A wall across a Throat stands in it at body height. Any near-vertical face counts.
    faces = _room_mesh_faces(surf, room, boxes)
    body = z0 + agent.player_height / 2
    tri = surf.verts[surf.faces[faces]]
    nz = np.abs(surf.normals[faces, 2])
    tall = (nz < 0.7) & (tri[:, :, 2].min(axis=1) <= body) & (tri[:, :, 2].max(axis=1) >= body)
    # A room holding solids may have one in a Throat with a way round it; check_features
    # judges that, door to door.
    throats = () if room.features else outline.throats
    if throats:
        wa, wb = _wall_ends(tri[tall])
    for t in throats:
        shrunk = (t[0] + THROAT_CLEAR, t[1] + THROAT_CLEAR, t[2] - THROAT_CLEAR, t[3] - THROAT_CLEAR)
        if _segments_hit_rect(wa, wb, shrunk).any():
            return fail(f"wall across throat {tuple(round(v, 1) for v in t)}")

    # The floor joins the Core to every Throat, on the room's own floor faces.
    own = floors(room) if floors is not None else _faces_in_room(surf, room, spec.rooms)
    if len(own) == 0:
        return fail("no walkable floor in the core")
    cen = surf.centroids[own]

    def faces_in(r: Rect) -> set:
        px = max(0.0, THROAT_READ - (r[2] - r[0])) / 2
        py = max(0.0, THROAT_READ - (r[3] - r[1])) / 2
        m = (cen[:, 0] >= r[0] - px) & (cen[:, 0] <= r[2] + px) &             (cen[:, 1] >= r[1] - py) & (cen[:, 1] <= r[3] + py)
        return {int(f) for f in own[m]}

    start = faces_in(outline.core)
    if not start:
        return fail("no walkable floor in the core")
    reached = _local_reach(surf, agent, own, start)
    for t in outline.throats:
        if not faces_in(t) & reached:
            return fail(f"no walkable path from the core to throat {tuple(round(v, 1) for v in t)}")

    from generators.room_features import CUT_KINDS
    from generators.semantics import has_pools, lava_pools
    rims = [p.rim for p in lava_pools(spec) if p.room == room.id] if has_pools(spec) else []
    # A floor cut's rim is held as a pool's is (step 328): its sides close it below the Box.
    rims += [tuple(tuple(q) for q in f.plan) for f in room.features if f.kind in CUT_KINDS]
    # A rough passage's splayed mouth (S-392-Req-1) is open on the wall plane as a door is.
    seam = _open_seam(surf, room, faces, doors + mouth_strips(room, spec), slots, rims)
    if seam is not None:
        return fail(f"open seam at {seam}")
    return OutlineResult(room.id, True)


# ---- Features (step 9, Requirement 2) --------------------------------------
#
# A solid stands on an unbroken floor, so the walk surface alone thinks you can walk through
# it. These checks read walls from the mesh, not RoomSpec.features, so the gate doesn't
# take the generator's word: a plan grid over the room, each cell free if it's floor and
# a body's radius from every wall at body height.

CLEAR_CELL = 2.0      # the grid's cell (u)
TRANSITION_CLEAR_H = 2.0    # a Transition leaves this much clear width, in body heights
TRANSITION_HEAD_H = 2.0     # and this much headroom, in body heights
TRANSITION_HEAD = 8.0       # or in u, if more: the player is 6 u tall
TRANSITION_MARGIN = 3.0     # the gate walks this far past a Transition each way (u)
WALLED_OFF = 64.0     # a pocket of free floor this big, with no door, is walled off (u^2)


def _room_grid(room: RoomSpec):
    """The room's plan grid: (x positions, y positions)."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    return np.arange(x0 + CLEAR_CELL / 2, x1, CLEAR_CELL), np.arange(y0 + CLEAR_CELL / 2, y1, CLEAR_CELL)


def _in_room(room: RoomSpec, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """(len(xs), len(ys)) bool: which points of the grid ``xs`` by ``ys`` lie on the room's
    floor (all of them for a room without an outline)."""
    return _in_room_grids(room, (xs, ys))[0]


def _in_room_grids(room: RoomSpec, *grids) -> List[np.ndarray]:
    """``_in_room`` on each grid ``(xs, ys)``, the points of them all asked of the outline
    in one call (step 163): each point's answer is its own, so they are the same."""
    shapes = [(len(xs), len(ys)) for xs, ys in grids]
    if room.outline is None:
        return [np.ones(sh, bool) for sh in shapes]
    pts = np.concatenate([np.c_[np.repeat(xs, len(ys)), np.tile(ys, len(xs))] for xs, ys in grids])
    got = room.outline.contains(pts)
    cut = np.cumsum([0] + [a * b for a, b in shapes])
    return [got[cut[k]:cut[k + 1]].reshape(sh) for k, sh in enumerate(shapes)]


def _free_cells(surf: WalkSurface, room: RoomSpec, agent: AgentModel, *,
                boxes: Optional[_FaceBoxes] = None, inside: Optional[np.ndarray] = None,
                corner_inside: Optional[np.ndarray] = None):
    """The room's plan grid: (x positions, y positions, free mask, over mask, corner mask).
    ``corner[i, j]`` is the same clear test at the corner shared by cells (i, j) and
    (i + 1, j + 1): a body steps diagonally between two free cells only through it.
    ``boxes``: the run's face boxes; ``inside`` and ``corner_inside``: ``_in_room`` on the
    grid and on its corners, when the caller has them."""
    (x0, y0, z0), (x1, y1, _z1) = room.bounds
    xs, ys = _room_grid(room)
    cx, cy = xs[:-1] + CLEAR_CELL / 2, ys[:-1] + CLEAR_CELL / 2
    if inside is None and corner_inside is None:
        inside, corner_inside = _in_room_grids(room, (xs, ys), (cx, cy))
    faces = _room_mesh_faces(surf, room, boxes)
    tri = surf.verts[surf.faces[faces]]
    nz = np.abs(surf.normals[faces, 2])
    body = z0 + agent.player_height / 2
    tall = (nz < 0.7) & (tri[:, :, 2].min(axis=1) <= body) & (tri[:, :, 2].max(axis=1) >= body)
    ends = _wall_ends(tri[tall])
    free, over = _clear_at(surf, room, faces, tri, nz, tall, xs, ys, ends=ends,
                           inside=None if inside is None else inside.copy())
    corner, _ = _clear_at(surf, room, faces, tri, nz, tall, cx, cy, ends=ends,
                          inside=None if corner_inside is None else corner_inside.copy())
    return xs, ys, free, over, corner


def _clear_at(surf: WalkSurface, room: RoomSpec, faces, tri, nz, tall, xs, ys, *, ends=None, inside=None,
              over: bool = True):
    """(free, over) at the points of the grid ``xs`` by ``ys``: free where a body's middle
    stands inside the outline, a body's radius from every wall and outside every solid;
    over where a raised top (a dais) covers it. ``ends``: ``_wall_ends(tri[tall])``, and
    ``inside``: ``_in_room`` on this grid (taken over as ``free``), when the caller has them.
    ``over=False``: only ``inside``'s points are judged, each pair by the same arithmetic,
    and ``over`` comes back None (step 221): for a few points of a big grid. ``free`` is
    the same either way, since a point outside ``inside`` is never free."""
    (_, _, z0), (_, _, z1) = room.bounds
    free = inside if inside is not None else _in_room(room, xs, ys)
    # Only cells within a body's radius of the wall's box can be within it of the wall;
    # the rest keep what they had (each cell's test is the whole grid's). The windows are
    # found for every wall at once, and a wall whose window holds no cell is passed by.
    wa, wb = ends if ends is not None else _wall_ends(tri[tall])
    r = BODY_RADIUS + 1.0
    lo, hi = np.minimum(wa, wb) - r, np.maximum(wa, wb) + r
    if not over:
        return _clear_points(surf, room, faces, tri, nz, xs, ys, free, wa, wb, lo, hi), None
    # The dense pass reads a tighter window (step 234): the wall's box grown by a body's
    # radius and a hair. A cell outside it is farther than that from every point of the
    # wall, and the closest point's rounding (about 1e-12 u) is far under the hair, so its
    # ``near`` was False and the pair changed nothing.
    g = BODY_RADIUS + 1e-3
    glo, ghi = np.minimum(wa, wb) - g, np.maximum(wa, wb) + g
    i0, i1 = np.searchsorted(xs, glo[:, 0], side="left"), np.searchsorted(xs, ghi[:, 0], side="right")
    j0, j1 = np.searchsorted(ys, glo[:, 1], side="left"), np.searchsorted(ys, ghi[:, 1], side="right")
    # Every (wall, cell in its window) pair is judged at once, with the one-wall-at-a-time
    # arithmetic term for term. Each wall's squared length is ``x * x + y * y``: bitwise
    # its own ``ab @ ab`` (step 234, over 0.7 M real and random walls), without a Python loop.
    ni, nj = np.maximum(i1 - i0, 0), np.maximum(j1 - j0, 0)
    per = ni * nj
    ab_w = wb - wa
    den = np.maximum(ab_w[:, 0] * ab_w[:, 0] + ab_w[:, 1] * ab_w[:, 1], 1e-9)
    ends_at = np.cumsum(per)
    w0 = 0
    while w0 < len(per):     # walls in runs of about a million pairs, to bound memory
        w1 = max(w0 + 1, int(np.searchsorted(ends_at, ends_at[w0] - per[w0] + 1_000_000, side="right")))
        run = per[w0:w1]
        k = np.repeat(np.arange(w0, w1), run)
        o = np.arange(len(k)) - np.repeat(np.cumsum(run) - run, run)
        w0 = w1
        if not len(k):
            continue
        ci, cj = i0[k] + o // nj[k], j0[k] + o % nj[k]
        # A cell not free already (outside the outline) stays so whatever its pairs say.
        live = free[ci, cj]
        k, ci, cj = k[live], ci[live], cj[live]
        a, ab = wa[k], ab_w[k]
        sx, sy = xs[ci], ys[cj]
        t = np.clip(((sx - a[:, 0]) * ab[:, 0] + (sy - a[:, 1]) * ab[:, 1]) / den[k], 0.0, 1.0)
        near = np.hypot(sx - (a[:, 0] + t * ab[:, 0]), sy - (a[:, 1] + t * ab[:, 1])) < BODY_RADIUS
        free[ci[near], cj[near]] = False
    # The floor runs on under a solid, so inside one looks free. A solid shows by a cap: a
    # raised top inside the room, or an underside wound down at the floor's height. Only
    # flat faces can be one, so only theirs are read (step 234), each corner's least and
    # greatest height taken pairwise (exact, as ``min``/``max`` along the corners are).
    fl = np.flatnonzero(nz > 0.9)
    zs = tri[fl, :, 2]
    zlo = np.minimum(np.minimum(zs[:, 0], zs[:, 1]), zs[:, 2])
    zhi = np.maximum(np.maximum(zs[:, 0], zs[:, 1]), zs[:, 2])
    up_z = surf.normals[faces[fl], 2]
    lifted = max(room.outline.lift) if room.outline is not None and room.outline.lift else 0.0
    raised = (zlo > z0 + lifted + 0.5) & (zhi < z1 - 0.5) & (up_z > 0)
    raised &= ~_built_tops(room, tri[fl], up_z > 0)     # a block's top or a ledge is no way over
    under = (zhi < z0 + 0.5) & (up_z < 0)
    over = np.zeros((len(xs), len(ys)), bool)     # raised floor: you can walk over it
    capped = raised | under
    cap, walkable = tri[fl[capped]][:, :, :2], raised[capped]
    a, b, c = cap[:, 0], cap[:, 1], cap[:, 2]
    d0 = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    keep = np.abs(d0) >= 1e-9
    cap, walkable, a, b, c, d0 = cap[keep], walkable[keep], a[keep], b[keep], c[keep], d0[keep]
    # A cell outside the cap's box (grown by 1 u) is outside the cap; a sliver cap
    # (|d0| < 1), whose rounding no box bounds, is judged on the whole grid. Every
    # (cap, cell in its window) pair at once (step 163), with the one-cap arithmetic.
    boxed = np.abs(d0) >= 1.0
    lo, hi = cap.min(axis=1) - 1.0, cap.max(axis=1) + 1.0
    i0 = np.where(boxed, np.searchsorted(xs, lo[:, 0], side="left"), 0)
    i1 = np.where(boxed, np.searchsorted(xs, hi[:, 0], side="right"), len(xs))
    j0 = np.where(boxed, np.searchsorted(ys, lo[:, 1], side="left"), 0)
    j1 = np.where(boxed, np.searchsorted(ys, hi[:, 1], side="right"), len(ys))
    ni, nj = np.maximum(i1 - i0, 0), np.maximum(j1 - j0, 0)
    per = ni * nj
    ends_at = np.cumsum(per)
    w0 = 0
    while w0 < len(per):     # caps in runs of about a million pairs, to bound memory
        w1 = max(w0 + 1, int(np.searchsorted(ends_at, ends_at[w0] - per[w0] + 1_000_000, side="right")))
        run = per[w0:w1]
        k = np.repeat(np.arange(w0, w1), run)
        o = np.arange(len(k)) - np.repeat(np.cumsum(run) - run, run)
        w0 = w1
        if not len(k):
            continue
        ci, cj = i0[k] + o // nj[k], j0[k] + o % nj[k]
        sx, sy = xs[ci], ys[cj]
        ak, bk, ck, dk = a[k], b[k], c[k], d0[k]
        l0 = ((bk[:, 1] - ck[:, 1]) * (sx - ck[:, 0]) + (ck[:, 0] - bk[:, 0]) * (sy - ck[:, 1])) / dk
        l1 = ((ck[:, 1] - ak[:, 1]) * (sx - ck[:, 0]) + (ak[:, 0] - ck[:, 0]) * (sy - ck[:, 1])) / dk
        inside = (l0 >= 0) & (l1 >= 0) & (l0 + l1 <= 1)
        free[ci[inside], cj[inside]] = False
        up = inside & walkable[k]
        over[ci[up], cj[up]] = True
    return free, over


def _built_tops(room: RoomSpec, tri: np.ndarray, up: np.ndarray) -> np.ndarray:
    """Which of the triangles ``tri`` are up-facing faces of one of ``room``'s built shapes, a
    plinth or a pillar, which nobody walks over (step 497)."""
    one = SimpleNamespace(rooms=[room])
    return plinth_faces(tri, up, one) | pillar_faces(tri, up, one)


def _clear_points(surf: WalkSurface, room: RoomSpec, faces, tri, nz, xs, ys, free, wa, wb, lo, hi):
    """``_clear_at``'s ``free`` judged only at ``free``'s own points (``over=False``): each
    (point, wall) and (point, cap) pair in the dense pass's window, by its arithmetic."""
    (_, _, z0), (_, _, z1) = room.bounds
    ci, cj = np.nonzero(free)
    if not len(ci):
        return free
    px, py = xs[ci], ys[cj]
    # A wall's window holds a point when lo <= x <= hi on both axes, as the dense pass's
    # searchsorted pair (left on lo, right on hi) reads it.
    win = ((px[:, None] >= lo[None, :, 0]) & (px[:, None] <= hi[None, :, 0])
           & (py[:, None] >= lo[None, :, 1]) & (py[:, None] <= hi[None, :, 1]))
    p, k = np.nonzero(win)
    if len(k):
        ab_w = wb - wa
        den = np.array([max(float(v @ v), 1e-9) for v in ab_w])
        a, ab = wa[k], ab_w[k]
        sx, sy = px[p], py[p]
        t = np.clip(((sx - a[:, 0]) * ab[:, 0] + (sy - a[:, 1]) * ab[:, 1]) / den[k], 0.0, 1.0)
        near = np.hypot(sx - (a[:, 0] + t * ab[:, 0]), sy - (a[:, 1] + t * ab[:, 1])) < BODY_RADIUS
        free[ci[p[near]], cj[p[near]]] = False
    zs = tri[:, :, 2]
    flat = nz > 0.9
    lifted = max(room.outline.lift) if room.outline is not None and room.outline.lift else 0.0
    raised = flat & (zs.min(axis=1) > z0 + lifted + 0.5) & (zs.max(axis=1) < z1 - 0.5) & (surf.normals[faces, 2] > 0)
    raised &= ~_built_tops(room, tri, surf.normals[faces, 2] > 0)
    under = flat & (zs.max(axis=1) < z0 + 0.5) & (surf.normals[faces, 2] < 0)
    cap = tri[raised | under][:, :, :2]
    a, b, c = cap[:, 0], cap[:, 1], cap[:, 2]
    d0 = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    keep = np.abs(d0) >= 1e-9
    cap, a, b, c, d0 = cap[keep], a[keep], b[keep], c[keep], d0[keep]
    boxed = np.abs(d0) >= 1.0
    clo, chi = cap.min(axis=1) - 1.0, cap.max(axis=1) + 1.0
    win = ((px[:, None] >= clo[None, :, 0]) & (px[:, None] <= chi[None, :, 0])
           & (py[:, None] >= clo[None, :, 1]) & (py[:, None] <= chi[None, :, 1])) | ~boxed[None, :]
    p, k = np.nonzero(win)
    if len(k):
        sx, sy = px[p], py[p]
        ak, bk, ck, dk = a[k], b[k], c[k], d0[k]
        l0 = ((bk[:, 1] - ck[:, 1]) * (sx - ck[:, 0]) + (ck[:, 0] - bk[:, 0]) * (sy - ck[:, 1])) / dk
        l1 = ((ck[:, 1] - ak[:, 1]) * (sx - ck[:, 0]) + (ak[:, 0] - ck[:, 0]) * (sy - ck[:, 1])) / dk
        inside = (l0 >= 0) & (l1 >= 0) & (l0 + l1 <= 1)
        free[ci[p[inside]], cj[p[inside]]] = False
    return free


def _label_free(free: np.ndarray, corner: np.ndarray) -> np.ndarray:
    """``scipy.ndimage.label(free)``'s labels (0 off the mask, 1.. numbered in scan order),
    where two diagonal neighbours also join when ``corner``, the point between them, is
    clear: a neck a body fits through runs diagonally as often as square to the grid
    (step 97), and a 4-connected reading splits it. ``corner`` is read only at
    ``_diagonal_necks(free)``: a diagonal pair with a free cell beside both is joined
    through it already (step 221)."""
    if not free.any():
        return np.zeros(free.shape, np.int64)
    lab, n = label(free)                          # 4-connected, numbered in scan order
    d1, d2 = _diagonal_necks(free)
    d1, d2 = d1 & corner, d2 & corner
    a = np.concatenate([lab[:-1, :-1][d1], lab[1:, :-1][d2]])
    b = np.concatenate([lab[1:, 1:][d1], lab[:-1, 1:][d2]])
    if not len(a):
        return lab.astype(np.int64)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _n, comp = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n + 1, n + 1)), directed=False)
    # Labels are in scan order, so a joined group is first met at its lowest label.
    rank = np.zeros(n + 1, np.int64)
    rank[1:] = _first_seen_rank(comp[1:]) + 1
    return rank[lab]


def _diagonal_necks(free: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """The corners (``corner``'s shape) where only a diagonal could join two free cells:
    (i, j) to (i + 1, j + 1), and (i + 1, j) to (i, j + 1), with neither other cell of the
    2 by 2 free. ``_label_free`` reads ``corner`` only there."""
    a, b, c, d = free[:-1, :-1], free[1:, 1:], free[1:, :-1], free[:-1, 1:]
    return a & b & ~c & ~d, c & d & ~a & ~b


def _door_cell(xs, ys, free, room: RoomSpec, door) -> Optional[Tuple[int, int]]:
    """The free cell nearest the middle of a door, just inside its wall."""
    side, c0, c1 = door
    (x0, y0, _), (x1, y1, _) = room.bounds
    mid = (c0 + c1) / 2
    px, py = {"N": (mid, y1), "S": (mid, y0), "E": (x1, mid), "W": (x0, mid)}[side]
    cand = np.argwhere(free)
    if len(cand) == 0:
        return None
    d = np.hypot(xs[cand[:, 0]] - px, ys[cand[:, 1]] - py)
    k = int(d.argmin())
    return (int(cand[k, 0]), int(cand[k, 1])) if d[k] <= (c1 - c0) / 2 + 2 * BODY_RADIUS + CLEAR_CELL else None


def _in_plan(P: np.ndarray, plan) -> np.ndarray:
    """(N,) bool: which XY points ``P`` (N, 2) lie inside the polygon ``plan`` (even-odd)."""
    inside = np.zeros(len(P), bool)
    pts = [tuple(map(float, p)) for p in plan]
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        crosses = (ay > P[:, 1]) != (by > P[:, 1])
        x = ax + (P[:, 1] - ay) * (bx - ax) / ((by - ay) or 1.0)
        inside ^= crosses & (P[:, 0] < x)
    return inside


def check_features(surf: WalkSurface, room: RoomSpec, spec: ZoneSpec, agent: AgentModel, *,
                   boxes: Optional[_FaceBoxes] = None,
                   cents: Optional[_StandCentroids] = None) -> OutlineResult:
    """Judge a room holding Features or POIs from the mesh (``boxes``: the run's face boxes,
    ``cents``: its sorted standable centroids, when it has them). ``reason`` is "" when it
    passes, or:

      * ``"door <side> <c0>..<c1> is blocked"``: no free floor at a door
      * ``"doors <a> and <b> are cut off from each other"``
      * ``"floor walled off at (x, y)"``: free floor no door can reach
      * ``"dais <n> can't be walked onto"``
      * ``"sunken floor <n> can't be walked into"``, ``"pit <n> can't be walked into"``
        (step 328: no reached floor on its bed)
      * ``"island <n> can't be walked onto"`` (step 328: a lava pool's, ``lava_islands``)
      * ``"POI <purpose> can't be reached"``
    """
    from generators.room_features import CUT_KINDS

    def fail(reason: str) -> OutlineResult:
        return OutlineResult(room.id, False, reason)

    extra = list(room.outline.extra_doors) if room.outline is not None else []
    doors = _door_strips(room, spec) + extra
    # ``_free_cells``' grid, with its corner test asked only where a reading below reads it
    # (``_diagonal_necks``: step 221); every other corner stays False, which no label sees.
    xs, ys = _room_grid(room)
    cx, cy = xs[:-1] + CLEAR_CELL / 2, ys[:-1] + CLEAR_CELL / 2
    # The grid's outline read by row spans (step 230): ``_in_room``'s answers.
    room_cells = (room.outline.contains_grid(xs, ys) if room.outline is not None
                  else np.ones((len(xs), len(ys)), bool))
    z_floor = room.bounds[0][2]
    faces = _room_mesh_faces(surf, room, boxes)
    tri = surf.verts[surf.faces[faces]]
    nz = np.abs(surf.normals[faces, 2])
    mid = z_floor + agent.player_height / 2
    tall = (nz < 0.7) & (tri[:, :, 2].min(axis=1) <= mid) & (tri[:, :, 2].max(axis=1) >= mid)
    ends = _wall_ends(tri[tall])
    free, over = _clear_at(surf, room, faces, tri, nz, tall, xs, ys, ends=ends, inside=room_cells.copy())
    corner = np.zeros((len(cx), len(cy)), bool)
    asked = np.zeros_like(corner)

    def corners_for(mask: np.ndarray) -> np.ndarray:
        """``corner``, its test asked at ``mask``'s diagonal necks not asked yet."""
        d1, d2 = _diagonal_necks(mask)
        need = (d1 | d2) & ~asked
        if need.any():
            ii, jj = np.nonzero(need)
            at = np.zeros_like(corner)
            at[ii, jj] = (room.outline.contains(np.c_[cx[ii], cy[jj]]) if room.outline is not None else True)
            got, _ = _clear_at(surf, room, faces, tri, nz, tall, cx, cy, ends=ends, inside=at, over=False)
            corner[need] = got[need]
            asked[need] = True
        return corner

    labels = _label_free(free, corners_for(free))
    door_labels = {}
    for door in doors:
        cell = _door_cell(xs, ys, free, room, door)
        side, c0, c1 = door
        name = f"{side} {c0:.1f}..{c1:.1f}"
        if cell is None:
            return fail(f"door {name} is blocked")
        door_labels[name] = labels[cell]
    names = sorted(door_labels)
    for other in names[1:]:
        if door_labels[other] != door_labels[names[0]]:
            return fail(f"doors {names[0]} and {other} are cut off from each other")
    if names and labels.max() > 1:     # one pocket, the doors': nothing walled off to read
        joined = door_labels[names[0]]
        # Inside a solid is a free pocket too, since the floor runs on under it. A pocket
        # counts as walled-off floor only if it reaches the room's own edge.
        outside = np.pad(~room_cells, 1, constant_values=True)
        near = binary_dilation(outside, iterations=int(BODY_RADIUS / CLEAR_CELL) + 1)[1:-1, 1:-1]
        # Floor behind a dais isn't walled off: you can walk over the dais to it.
        reach = int(np.ceil(BODY_RADIUS / CLEAR_CELL)) + 1
        # Both readings below join a diagonal neck where ``labels`` does, so neither splits
        # what the doors' own reading joined.
        if over.any():
            walk_over = free | (binary_dilation(over, iterations=reach) & room_cells)
            whole = _label_free(walk_over, corners_for(walk_over))
        else:
            whole = labels
        open_to_doors = {int(whole[c]) for c in np.argwhere(labels == joined).tolist() and
                         [tuple(np.argwhere(labels == joined)[0])]}
        # A nook of the room's own walls, too narrow for a body, is no Feature's doing: stock
        # caves have them. Judge only floor that a body could reach were the solids gone.
        body = binary_erosion(room_cells, iterations=reach) | free
        unsolid = _label_free(body, corners_for(body))
        door_side = int(unsolid[tuple(np.argwhere(labels == joined)[0])])
        for k in range(1, int(labels.max()) + 1):
            if k == joined:
                continue
            cells = np.argwhere(labels == k)
            if int(whole[tuple(cells[0])]) in open_to_doors or int(unsolid[tuple(cells[0])]) != door_side:
                continue
            if len(cells) * CLEAR_CELL ** 2 >= WALLED_OFF and near[labels == k].any():
                x, y = xs[cells[:, 0]].mean(), ys[cells[:, 1]].mean()
                return fail(f"floor walled off at ({x:.1f}, {y:.1f})")

    # Standing on them: the room's walkable floor, flooded from where the doors are.
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    cents = cents if cents is not None else _StandCentroids(surf)
    pos, cen, in_xy = _box_strip(room, cents)     # its Box's x strip, in face order
    # A floor cut's bed lies under the floor (step 328): the walk reaches down to it.
    cut = max((-f.height for f in room.features if f.kind in CUT_KINDS), default=0.0)
    own = cents.std[pos[in_xy & (cen[:, 2] >= z0 - 1 - cut) & (cen[:, 2] <= z1)]]
    if len(own) == 0:
        return fail("POI can't be reached") if room.pois else OutlineResult(room.id, True)
    oz = surf.centroids[own, 2]
    low = own[(oz >= z0 - 1) & (oz <= z0 + agent.max_step_up / 2)]
    # A pool's island stands at the floor's height (step 328): the walk starts off the pools,
    # so the island is reached over its footbridge or not at all.
    from generators.semantics import lava_islands, lava_pools
    islands = lava_islands(spec, room)
    if islands:
        for pool in (p for p in lava_pools(spec) if p.room == room.id):
            low = low[~_in_plan(surf.centroids[low, :2], list(pool.rim))]
    reached = _local_reach(surf, agent, own, {int(f) for f in low})

    on = np.fromiter(reached, np.int64, len(reached))
    on_tri = surf.verts[surf.faces[on]]

    def stands_at(x, y, z) -> bool:
        """Any reached face under (x, y) within a step of z: every face at once (step 163)."""
        return bool((_in_tri_xy_batch(x, y, on_tri, f32=True)
                     & (np.abs(_plane_z_at_batch(on_tri, x, y) - z) <= agent.max_step_up)).any())

    # A dais is walked onto when any reached floor is on its top: inside its plan, at its
    # height. Not at its plan's centre, which a plinth standing on it can cover (step 103).
    for k, feat in enumerate(room.features):
        if feat.kind == "dais":
            c = surf.centroids[on]
            at = on[np.abs(c[:, 2] - (z0 + feat.height)) <= agent.max_step_up]
            if not _in_plan(surf.centroids[at, :2], feat.plan).any():
                return fail(f"dais {k} can't be walked onto")
        elif feat.kind in CUT_KINDS:
            # Walked into: a reached floor on its bed, inside its plan.
            c = surf.centroids[on]
            at = on[np.abs(c[:, 2] - (z0 + feat.height)) <= agent.max_step_up / 2]
            if not _in_plan(surf.centroids[at, :2], feat.plan).any():
                name = "sunken floor" if feat.kind == "sunken" else feat.kind
                return fail(f"{name} {k} can't be walked into")
    # A pool's island (step 328) is walked onto over its footbridge: a reached floor on its top.
    for k, (island, _deck) in enumerate(islands):
        c = surf.centroids[on]
        at = on[np.abs(c[:, 2] - (z0 + island.height)) <= agent.max_step_up / 2]
        if not _in_plan(surf.centroids[at, :2], island.plan).any():
            return fail(f"island {k} can't be walked onto")
    for poi in room.pois:
        if not stands_at(poi.x, poi.y, poi.z):
            return fail(f"POI {poi.purpose} can't be reached")
    return OutlineResult(room.id, True)


def check_transition(surf: WalkSurface, cor: CorridorSpec, spec: ZoneSpec, agent: AgentModel, *,
                     bounds: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> OutlineResult:
    """Judge a corridor's Transition from the mesh: walk through it. ``bounds``: every
    face's (lo, hi) corners, when the caller has them. ``reason`` is "" when it passes, or:

      * ``"no floor through the <form>"``
      * ``"a step of <n> u through the <form>"``
      * ``"<form> leaves <n> u clear, under <m> u"``
      * ``"<form> leaves <n> u of headroom, under <m> u"``
      * ``"open seam at the <form> at (x, y, z)"``: an edge only one face uses
    """
    t = cor.transition

    def fail(reason: str) -> OutlineResult:
        return OutlineResult(cor.id, False, reason)

    # Sized by the race the opening was cut for: the smaller of its two ends' (a goblin hole into a
    # giant hall), the zone's when no District carries a race (district races task 16).
    h = body_height(corridor_race(spec, cor))
    least_clear, least_head = TRANSITION_CLEAR_H * h, max(TRANSITION_HEAD_H * h, TRANSITION_HEAD)
    axis, across = (0, 1) if t.along_x else (1, 0)
    line = (t.x, t.y)[axis]
    middle = (t.x, t.y)[across]
    reach = t.depth + TRANSITION_MARGIN
    half = cor.width / 2 + 1.0

    if bounds is None:
        every = surf.verts[surf.faces]
        bounds = every.min(axis=1), every.max(axis=1)
    lo, hi = bounds
    near = ((hi[:, axis] >= line - reach - 1) & (lo[:, axis] <= line + reach + 1)
            & (hi[:, across] >= middle - half) & (lo[:, across] <= middle + half)
            & (hi[:, 2] >= t.z - reach) & (lo[:, 2] <= t.z + cor.height + reach))
    faces = np.nonzero(near & _solid(surf))[0]
    walk = surf.verts[surf.faces[np.nonzero(near & surf.standable)[0]]]   # cut pieces too
    tri, nz = surf.verts[surf.faces[faces]], surf.normals[faces, 2]

    # Through it, down the middle: the floor, a step at a time. Floor with a solid's underside
    # resting on it is inside that solid, so the walker has to climb the solid's top instead.
    # Every (sample, face) pair is read at once (step 163) with the one-face helpers'
    # arithmetic, each sample's faces in face order.
    down = nz < -0.1
    samples = np.arange(-reach, reach + 0.5, 1.0)
    along = (line + samples)[:, None]
    px, py = (along, middle) if t.along_x else (middle, along)
    lid = tri[down]
    in_walk, z_walk = _in_tri_xy_batch(px, py, walk), _plane_z_at_batch(walk, px, py)
    in_lid, z_lid = _in_tri_xy_batch(px, py, lid), _plane_z_at_batch(lid, px, py)
    floor_z = []
    z = t.z
    for k, s in enumerate(samples):
        heights = z_walk[k][in_walk[k]]
        under = z_lid[k][in_lid[k]]
        keep = heights <= z + cor.height / 2
        if len(under):
            keep &= ~(np.abs(under[None, :] - heights[:, None]) < 0.5).any(axis=1)
        heights = heights[keep]
        if not len(heights):
            return fail(f"no floor through the {t.form}")
        best = float(heights[int(np.abs(heights - z).argmin())])
        if abs(best - z) > agent.max_step_up and s > samples[0]:
            return fail(f"a step of {abs(best - z):.1f} u through the {t.form}")
        z = best
        floor_z.append(z)

    # Width and head are the Transition's own, within its depth: past it is the corridor's.
    walked = list(zip(range(len(samples)), samples, floor_z))
    own = ([(k, s, z) for k, s, z in walked if abs(s) <= t.depth + 1e-6]
           or [min(walked, key=lambda ksz: abs(ksz[1]))])

    # At body height: how far a line across reaches each way from the middle before a wall.
    # A wall face's ends are its first two edges (in edge order) that cross body height.
    tall = np.abs(nz) < 0.7
    zlo, zhi = tri[:, :, 2].min(axis=1), tri[:, :, 2].max(axis=1)
    crossing = []
    for _k, s, z in own:
        body = z + agent.player_height / 2
        a = tri[tall & (zlo <= body) & (zhi >= body)]
        b = np.roll(a, -1, axis=1)
        az, bz = a[:, :, 2], b[:, :, 2]
        cut = ((az - body) * (bz - body) < 0) | (az == body)
        dz = bz - az
        p = a + (b - a) * ((body - az) / np.where(dz == 0, 1.0, dz))[:, :, None]
        nth = np.cumsum(cut, axis=1)
        two = nth[:, 2] >= 2
        rows = np.nonzero(two)[0]
        p0 = p[rows, (cut & (nth == 1))[two].argmax(axis=1)]
        p1 = p[rows, (cut & (nth == 2))[two].argmax(axis=1)]
        a0, c0, a1, c1 = p0[:, axis], p0[:, across], p1[:, axis], p1[:, across]
        run = line + float(s)
        on = (np.minimum(a0, a1) - 1e-6 <= run) & (run <= np.maximum(a0, a1) + 1e-6)
        level = np.abs(a1 - a0) < 1e-9
        with np.errstate(divide="ignore", invalid="ignore"):
            at = np.where(level, c0, c0 + (c1 - c0) * (run - a0) / (a1 - a0))
        hits = np.concatenate([at[on], c1[on & level]])
        below, above = hits[hits <= middle + 1e-6], hits[hits >= middle - 1e-6]
        left = float(below.max()) if len(below) else middle - half
        right = float(above.min()) if len(above) else middle + half
        crossing.append(right - left)
    clear = min(crossing)
    if clear < least_clear - 0.01:
        return fail(f"{t.form} leaves {clear:.1f} u clear, under {least_clear:.1f} u")

    # Overhead: the lowest surface over the floor.
    for k, s, z in own:
        over = z_lid[k][in_lid[k]]
        over = over[over > z + 1.0]
        if len(over) and float(over.min()) - z < least_head - 0.01:
            return fail(f"{t.form} leaves {float(over.min()) - z:.1f} u of headroom, under {least_head:.1f} u")

    # Nothing open where the sections meet: an edge lying in the line itself has a face each
    # side of it. Off the line one-faced edges are normal, as a broken wall's foot on a floor.
    # Each edge keyed by its two ends rounded to 0.01 u, the lesser end first, the keys
    # judged in order; a key shows its first edge's lesser end, as a tuple key kept it
    # (-0.0 and 0.0 are one key).
    if len(tri):
        keys = np.round(tri, 2)
        ka, kb = keys.reshape(-1, 3), np.roll(keys, -1, axis=1).reshape(-1, 3)   # face by face
        fa, fb = ka + 0.0, kb + 0.0
        lt = ((fa[:, 0] < fb[:, 0]) | ((fa[:, 0] == fb[:, 0]) & (
            (fa[:, 1] < fb[:, 1]) | ((fa[:, 1] == fb[:, 1]) & (fa[:, 2] < fb[:, 2])))))
        key = np.where(lt[:, None], np.hstack([fa, fb]), np.hstack([fb, fa]))
        shown = np.where(lt[:, None], ka, kb)
        order = np.lexsort(key.T[::-1])
        sk = key[order]
        starts = np.flatnonzero(np.r_[True, (sk[1:] != sk[:-1]).any(axis=1)])
        first, count = order[starts], np.diff(np.r_[starts, len(sk)])
        e = first[count == 1]
        ends = key[e].reshape(-1, 2, 3)
        lying = ((np.abs(ends[:, :, axis] - line) <= OUTLINE_TOL)
                 & (np.abs(ends[:, :, across] - middle) <= cor.width / 2 + 0.5)).all(axis=1)
        if lying.any():
            a = shown[e[int(lying.argmax())]]
            return fail(f"open seam at the {t.form} at ({a[0]:.1f}, {a[1]:.1f}, {a[2]:.1f})")
    return OutlineResult(cor.id, True)


def outline_checks(surf: WalkSurface, spec: ZoneSpec, agent: AgentModel, *,
                   floors: Optional[_RoomFloors] = None) -> List[OutlineResult]:
    """Every shaped room's verdict, every room holding Features or POIs, and every corridor
    with a Transition; none for a build of plain empty Boxes."""
    from generators.semantics import lava_islands
    floors = floors or _RoomFloors(surf, spec.rooms)
    # A pool's island (step 328) is judged as a Feature is.
    islanded = {r.id for r in spec.rooms if lava_islands(spec, r)}
    boxes = (_FaceBoxes(surf) if any(r.outline is not None or r.features or r.pois or r.id in islanded
                                     for r in spec.rooms)
             else None)
    out = [check_outline(surf, r, spec, agent, floors=floors, boxes=boxes)
           for r in spec.rooms if r.outline is not None]
    out += [check_features(surf, r, spec, agent, boxes=boxes, cents=floors.centroids())
            for r in spec.rooms if r.features or r.pois or r.id in islanded]
    shifts = [c for c in spec.corridors if c.transition is not None]
    if shifts:     # every face's box, once for all of them
        every = surf.verts[surf.faces]
        bounds = every.min(axis=1), every.max(axis=1)
        out += [check_transition(surf, c, spec, agent, bounds=bounds) for c in shifts]
    return out


# ---------------------------------------------------------------------------
# Corridor floor continuity (Requirement 5.2)
# ---------------------------------------------------------------------------
#
# ``validate`` answers "is every room reachable from the entrance?" by flooding
# the WHOLE walk surface. That is a weak oracle for a corridor: a corridor whose
# floor passes through a third room's footprint marks every room it touches as
# reachable, even though in the client the corridor is cut by that room's
# collidable walls (and the room by the corridor's). ``corridor_continuity``
# asks the stricter, local question for each corridor: *is there a walkable path
# from this corridor's own from-room floor to its own to-room floor, using only
# floor inside the corridor's route footprint and its two rooms — and NOT inside
# any other room?* A corridor that only "connects" by cutting through room C
# fails, because C's footprint is removed from the region.
#
# Design decision 15: the pruned walk surface (the union-find speed-up) keeps
# connected components but DROPS redundant seam edges, so flooding a small region
# across ``surf.adjacency`` could miss a seam the reference would have recorded.
# ``corridor_continuity`` therefore recomputes seam contacts LOCALLY among the
# region's standable faces (the region is small, so this is cheap) and never
# relies on the pruned adjacency lists. This is why M1-P4 (task 4.2) can assert
# that continuity results are identical on the optimised and reference surfaces.


def _room_footprint(room: RoomSpec) -> Rect:
    """The room's XY footprint as an axis-aligned rect ``(x0, y0, x1, y1)``."""
    (xmin, ymin, _), (xmax, ymax, _) = room.bounds
    return (xmin, ymin, xmax, ymax)


def _xy_in_rects(x: float, y: float, rects: List[Rect]) -> bool:
    """True when ``(x, y)`` lies inside (inclusive) any rect in ``rects``."""
    for x0, y0, x1, y1 in rects:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


def _rects_overlap(a: Rect, b: Rect) -> bool:
    """True when two axis-aligned rects overlap (inclusive) in XY."""
    return (a[0] <= b[2] and a[2] >= b[0] and
            a[1] <= b[3] and a[3] >= b[1])


def _region_faces(surf: WalkSurface, include: List[Rect],
                  exclude: List[Rect],
                  exclude_outside_z: Optional[List[Tuple[Rect, float, float]]] = None,
                  ) -> np.ndarray:
    """Standable faces whose centroid XY is in ``include`` and not in ``exclude``.

    ``exclude_outside_z`` holds ``(rect, zlo, zhi)`` entries for rooms a Bridge
    crosses: a face in ``rect`` is dropped unless its centroid Z is within
    ``[zlo, zhi]`` (the deck's band), so the crossed room's own floor and
    ceiling leave the region while the deck through its air stays. ``None``
    (every caller but a bridge) is the historic test.
    """
    std_idx = np.nonzero(surf.standable)[0]
    if len(std_idx) == 0:
        return std_idx
    cen = surf.centroids[std_idx]
    x, y, z = cen[:, 0], cen[:, 1], cen[:, 2]

    def in_rects(rects) -> np.ndarray:
        m = np.zeros(len(std_idx), dtype=bool)
        for x0, y0, x1, y1 in rects:
            m |= (x0 <= x) & (x <= x1) & (y0 <= y) & (y <= y1)
        return m

    keep = in_rects(include) & ~in_rects(exclude)
    for r, lo, hi in exclude_outside_z or ():
        keep &= ~(in_rects([r]) & ~((lo <= z) & (z <= hi)))
    return std_idx[keep]


def _local_adjacency(surf: WalkSurface, agent: AgentModel,
                     face_subset: np.ndarray) -> Dict[int, List[int]]:
    """Walkable adjacency among ``face_subset`` computed from scratch.

    Replays the two passes of ``build_walk_surface`` (shared mesh vertex, then
    XY footprint contact with a floor-height agreement test) but confined to
    ``face_subset`` and WITHOUT the union-find pruning that drops redundant seam
    edges. Confining the work to the region's handful of faces keeps this cheap;
    recomputing contacts (design decision 15) is what makes the flood immune to
    the speed-up having thrown away a seam between two faces already in the same
    global component.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    ids = np.asarray(face_subset, dtype=np.int64).ravel()
    if not len(ids):
        return {}
    # Positions 0..n-1 stand for the subset's faces (a region lists each face once).
    ids, first = np.unique(ids, return_index=True)
    ids = ids[np.argsort(first)]
    n = len(ids)
    tri_v = surf.faces[ids]                                   # (n, 3) vertex ids
    tris = surf.verts[tri_v]                                  # (n, 3, 3)

    # 1) Shared-vertex adjacency within the subset: the faces at one vertex are a
    #    clique. Pairs come from the (vertex, position) list sorted by vertex.
    ent_v = tri_v.ravel()
    ent_p = np.repeat(np.arange(n), 3)
    order = np.argsort(ent_v, kind="stable")
    ent_v, ent_p = ent_v[order], ent_p[order]
    weld_a, weld_b = [], []
    for d in range(1, len(ent_v)):
        same = ent_v[d:] == ent_v[:-d]
        if not same.any():
            break
        weld_a.append(ent_p[:-d][same])
        weld_b.append(ent_p[d:][same])
    weld_a = np.concatenate(weld_a) if weld_a else np.zeros(0, np.int64)
    weld_b = np.concatenate(weld_b) if weld_b else np.zeros(0, np.int64)
    keep = _welds_kept(surf, ids[weld_a], ids[weld_b])
    weld_a, weld_b = weld_a[keep], weld_b[keep]

    # Faces already joined can't change what a flood reaches, so their seam needn't be
    # worked out; a shaped room's many welded floor faces would otherwise cost seconds.
    if len(weld_a):
        g = coo_matrix((np.ones(len(weld_a), np.int8), (weld_a, weld_b)), shape=(n, n))
        _nc, comp = connected_components(g, directed=False)
    else:
        comp = np.arange(n)
    parent = list(range(int(comp.max()) + 1))

    def find(c: int) -> int:
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c

    # 2) Footprint-contact adjacency across seams (``_seam_pairs``).
    ci, cj = _seam_pairs(surf, agent, ids, tris, comp)
    # Replayed in the scan's order (by i, then j): a pair is skipped once an
    # earlier seam has joined its faces, as the scan skipped it.
    seam_a: List[int] = []
    seam_b: List[int] = []
    for i, j, li, lj in zip(ci.tolist(), cj.tolist(), comp[ci].tolist(), comp[cj].tolist()):
        ri, rj = find(li), find(lj)
        if ri == rj:
            continue
        seam_a.append(i)
        seam_b.append(j)
        parent[ri] = rj

    # Each face's neighbours, sorted by face id, keyed in the subset's order.
    pa = np.concatenate([weld_a, weld_b, np.asarray(seam_a, np.int64), np.asarray(seam_b, np.int64)])
    pb = np.concatenate([weld_b, weld_a, np.asarray(seam_b, np.int64), np.asarray(seam_a, np.int64)])
    span = int(ids.max()) + 1
    edge = _sorted_unique(ids[pa] * span + ids[pb])
    src, dst = edge // span, edge % span
    # Every face's slice of the sorted edges at once (step 132: one search per face was
    # most of this function's own time).
    k0 = np.searchsorted(src, ids, side="left").tolist()
    k1 = np.searchsorted(src, ids, side="right").tolist()
    dst = dst.tolist()
    return {f: dst[a:b] for f, a, b in zip(ids.tolist(), k0, k1)}


def _welds_kept(surf: WalkSurface, fa: np.ndarray, fb: np.ndarray) -> np.ndarray:
    """(N,) bool: the welds ``fa``-``fb`` (face ids) no standing wall cuts (S-326,
    ``build_walk_surface``'s ``_weld_cut``); all of them on a surface without one."""
    cut = surf.__dict__.get("_weld_cut")
    if cut is None or not len(fa):
        return np.ones(len(fa), bool)
    want = np.asarray(fa, np.int64) * np.int64(len(surf.faces)) + np.asarray(fb, np.int64)
    at = np.minimum(np.searchsorted(cut, want), len(cut) - 1)
    return cut[at] != want


def _seam_pairs(surf: WalkSurface, agent: AgentModel, ids: np.ndarray, tris: np.ndarray,
                comp: np.ndarray):
    """The seams :func:`_local_adjacency` joins between faces ``ids`` (``tris`` their
    corners) of different weld components ``comp``: positions ``(i, j)``, ``i < j``, in
    the scan's order (by i, then j).

    Footprint contact across a seam is a true XY overlap or a gap within adjacency_eps,
    floors agreeing in Z at the contact within max_step_up. The pairs near enough to
    test are every (i < j) with XY boxes within eps and heights within a step: two faces
    whose heights never come within a step can't meet, wherever they touch. A grid finds
    the candidates; the exact box test then keeps the same pairs the all-pairs scan kept."""
    eps = agent.adjacency_eps
    step = agent.max_step_up
    lo3, hi3 = _min3(tris), _max3(tris)       # step 204: the corners met pairwise, the same values
    lo, hi = lo3[:, :2], hi3[:, :2]
    zlo, zhi = lo3[:, 2], hi3[:, 2]
    # Most candidates share a weld component: dropped first (step 153), then the box test.
    ci, cj = _grid_pairs(lo - eps, hi + eps, max(eps * 4.0, 16.0), comp)
    keep = ((lo[cj, 0] - eps <= hi[ci, 0]) & (hi[cj, 0] + eps >= lo[ci, 0])
            & (lo[cj, 1] - eps <= hi[ci, 1]) & (hi[cj, 1] + eps >= lo[ci, 1])
            & (zlo[cj] <= zhi[ci] + step) & (zhi[cj] >= zlo[ci] - step))
    ci, cj = ci[keep], cj[keep]
    joins = _known_seam_joins(surf, ids[ci], ids[cj], eps, step)
    return ci[joins], cj[joins]


def _components(n: int, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """scipy's ``connected_components(directed=False)`` labels of the graph on ``n`` nodes
    with edges ``a[k]``-``b[k]``: the components numbered by their least node, in order.
    Each round hooks every edge's two roots to the lesser and flattens the trees, so the
    roots of a component at least halve each round."""
    lab = np.arange(n, dtype=np.int64)
    a = np.asarray(a, np.int64)
    b = np.asarray(b, np.int64)
    while len(a):
        la, lb = lab[a], lab[b]
        diff = la != lb
        if not diff.any():
            break
        la, lb = la[diff], lb[diff]
        a, b = a[diff], b[diff]
        lo = np.minimum(la, lb)
        np.minimum.at(lab, la, lo)
        np.minimum.at(lab, lb, lo)
        while True:
            up = lab[lab]
            if (up == lab).all():
                break
            lab = up
    # Every root is its component's least node (the one node its own root); number them
    # in that order, as a sort of the labels would (step 204: counted, not sorted).
    root = lab == np.arange(n)
    return (np.cumsum(root) - 1)[lab]


def _local_reach(surf: WalkSurface, agent: AgentModel, face_subset: np.ndarray,
                 start) -> set:
    """``_flood_subset(_local_adjacency(surf, agent, face_subset), start)`` as components
    (step 153): the flood reaches every face joined to a start face by welds and seams, so
    the faces it reaches are the start faces' components. A face's welds are its run of
    one vertex (each joined to the run's first face, the same components as the clique),
    and the seams are :func:`_seam_pairs`' (the same pairs, each tested alone). The
    components are :func:`_components`' (step 186: scipy's set-up cost more than the
    joining on these few hundred faces)."""
    ids = np.asarray(face_subset, dtype=np.int64).ravel()
    if not len(ids):
        return set()
    if not (ids[1:] > ids[:-1]).all():      # a room's floor comes sorted and once each
        ids, first = np.unique(ids, return_index=True)
        ids = ids[np.argsort(first)]
    n = len(ids)
    tri_v = surf.faces[ids]
    ent_v = tri_v.ravel()
    ent_p = np.repeat(np.arange(n), 3)
    order = np.argsort(ent_v, kind="stable")
    ent_v, ent_p = ent_v[order], ent_p[order]
    run = np.empty(len(ent_v), bool)
    run[0] = True
    np.not_equal(ent_v[1:], ent_v[:-1], out=run[1:])
    head = ent_p[np.nonzero(run)[0][np.cumsum(run) - 1]]
    weld = ~run
    if "_weld_cut" in surf.__dict__:
        # A standing wall cut some welds (S-326): every weld of the run, not just its
        # star, so the cut ones can be left out.
        weld_a, weld_b = [], []
        for d in range(1, len(ent_v)):
            same = ent_v[d:] == ent_v[:-d]
            if not same.any():
                break
            weld_a.append(ent_p[:-d][same])
            weld_b.append(ent_p[d:][same])
        wa = np.concatenate(weld_a) if weld_a else np.zeros(0, np.int64)
        wb = np.concatenate(weld_b) if weld_b else np.zeros(0, np.int64)
        keep = _welds_kept(surf, ids[wa], ids[wb])
        comp = _components(n, wa[keep], wb[keep])
    else:
        comp = _components(n, head[weld], ent_p[weld])
    si, sj = _seam_pairs(surf, agent, ids, surf.verts[tri_v], comp)
    if len(si):
        comp = _components(int(comp.max()) + 1, comp[si], comp[sj])[comp]
    pos = np.full(int(ids.max()) + 1, -1, np.int64)
    pos[ids] = np.arange(n)
    st = np.fromiter(start, np.int64, len(start))
    st = pos[st[(st >= 0) & (st < len(pos))]]
    st = st[st >= 0]
    if not len(st):
        return set()
    hit = np.zeros(int(comp.max()) + 1, bool)
    hit[comp[st]] = True
    return set(ids[hit[comp]].tolist())


def _known_seam_joins(surf: WalkSurface, fi: np.ndarray, fj: np.ndarray,
                      eps: float, step: float) -> np.ndarray:
    """:func:`_seam_joins` of ``surf``'s faces ``fi`` to ``fj`` (step 132): a pair
    :func:`build_walk_surface` already tested, in that order and with the same limits, takes
    its answer from there (each pair stands alone in the test, so it is the same answer);
    the rest are tested now."""
    out = np.zeros(len(fi), bool)
    if not len(fi):
        return out
    todo = np.arange(len(fi))
    known = surf.__dict__.get("_seam_known")
    if known is not None and known[0] == eps and known[1] == step and len(known[2]):
        codes, res = known[2], known[3]
        want = fi * np.int64(len(surf.faces)) + fj
        at = np.minimum(np.searchsorted(codes, want), len(codes) - 1)
        hit = codes[at] == want
        out[hit] = res[at[hit]]
        todo = np.nonzero(~hit)[0]
    if len(todo):
        tris = surf.verts[surf.faces[np.concatenate([fi[todo], fj[todo]])]]
        out[todo] = _seam_joins(tris[:len(todo)], tris[len(todo):], eps, step, _surface_walls(surf))
    return out


def _grid_pairs(lo: np.ndarray, hi: np.ndarray, cell: float,
                 comp: Optional[np.ndarray] = None):
    """Every pair ``(i, j)``, ``i < j``, of the XY boxes ``lo``..``hi`` (each (n, 2))
    that share a grid cell of side ``cell`` (a superset of the boxes that overlap),
    unique and sorted by ``i`` then ``j``. With ``comp`` (a label per box), only the
    pairs of different labels (step 153: dropped before the sort)."""
    n = len(lo)
    if n < 2:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    c_lo = np.floor(lo / cell).astype(np.int64)
    c_hi = np.floor(hi / cell).astype(np.int64)
    nx = c_hi[:, 0] - c_lo[:, 0] + 1
    ny = c_hi[:, 1] - c_lo[:, 1] + 1
    cnt = nx * ny
    box = np.repeat(np.arange(n), cnt)
    k = np.arange(len(box)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    cx = c_lo[box, 0] + k // ny[box]
    cy = c_lo[box, 1] + k % ny[box]
    # One key per cell (Cantor-free: offset the cell ids so both are >= 0).
    cx -= cx.min()
    cy -= cy.min()
    key = cx * (int(cy.max()) + 1) + cy
    # Every pair within each cell's run, drawn at once (step 132: a pass per offset ran as
    # many times as the fullest cell holds boxes). Each box pairs with the boxes after it
    # in its cell; with ``comp``, the run is sorted by label too and a box pairs only with
    # the boxes after its label's run (step 153), so no same-label pair is drawn.
    lab = np.zeros(len(box), np.int64) if comp is None else np.asarray(comp, np.int64)[box]
    # Sorted by cell, then label, then box: one packed key when it fits (step 204), each
    # (cell, label, box) once, so any sort gives lexsort's order.
    nl = int(lab.max()) + 1 if len(lab) else 1
    if (float(key.max()) + 1.0) * nl * n < 2.0 ** 62:
        order = np.argsort((key * nl + lab) * n + box)
    else:
        order = np.lexsort((box, lab, key))
    key, box, lab = key[order], box[order], lab[order]
    m = len(key)
    cell_new = np.empty(m, bool)
    cell_new[0] = True
    np.not_equal(key[1:], key[:-1], out=cell_new[1:])
    starts = np.flatnonzero(cell_new)
    ends = np.append(starts[1:], m)              # each run's end
    cell_end = np.repeat(ends, ends - starts)
    if comp is None:
        after = np.arange(1, m + 1)
    else:
        sub_new = cell_new.copy()
        sub_new[1:] |= lab[1:] != lab[:-1]
        sub = np.flatnonzero(sub_new)
        sub_end = np.append(sub[1:], m)
        after = np.repeat(sub_end, sub_end - sub)
    later = cell_end - after
    if not later.sum():
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    src = np.repeat(np.arange(len(key)), later)
    dst = np.repeat(after, later) + (np.arange(int(later.sum()))
                                     - np.repeat(np.cumsum(later) - later, later))
    pi, pj = box[src], box[dst]
    pair = _sorted_unique(np.minimum(pi, pj) * n + np.maximum(pi, pj))
    return pair // n, pair % n


def _flood_subset(adj: Dict[int, List[int]], start: set) -> set:
    """BFS across a local adjacency map from a set of start faces."""
    reached: set = set()
    stack = [f for f in start if f in adj]
    reached.update(stack)
    while stack:
        f = stack.pop()
        for nb in adj.get(f, ()):  # type: ignore[arg-type]
            if nb not in reached:
                reached.add(nb)
                stack.append(nb)
    return reached


def _route_penetration_span(route, rect: Rect) -> float:
    """Longest run of ``route``'s CENTRELINE inside ``rect`` (any leg).

    Liang-Barsky clip of each leg segment against the rectangle; the result is
    the clipped leg's length. Mirrors ``LayoutGenerator._resolve_crossings``'s
    ``_seg_enters_rect`` span measure EXACTLY, so the validator and the layout
    agree on what "the corridor cuts through this room" means.
    """
    best = 0.0
    wps = route.waypoints
    rx0, ry0, rx1, ry1 = rect
    for k in range(len(wps) - 1):
        (x0, y0), (x1, y1) = wps[k], wps[k + 1]
        dx, dy = x1 - x0, y1 - y0
        t0, t1 = 0.0, 1.0
        ok = True
        for p, q in ((-dx, x0 - rx0), (dx, rx1 - x0),
                     (-dy, y0 - ry0), (dy, ry1 - y0)):
            if abs(p) < 1e-9:
                if q < 0:
                    ok = False
                    break
                continue
            t = q / p
            if p < 0:
                if t > t1:
                    ok = False
                    break
                if t > t0:
                    t0 = t
            else:
                if t < t0:
                    ok = False
                    break
                if t < t1:
                    t1 = t
        if not ok or t1 <= t0:
            continue
        span = ((dx * (t1 - t0)) ** 2 + (dy * (t1 - t0)) ** 2) ** 0.5
        best = max(best, span)
    return best


def _genuinely_crossed_rooms(route, hw: float, spec: ZoneSpec,
                             cor: CorridorSpec, eps: float) -> List[str]:
    """Ids of rooms the corridor's CENTRELINE genuinely cuts through.

    "Genuinely" means the same bar ``LayoutGenerator._resolve_crossings`` uses
    to decide a route needs splitting: the centreline's clipped run inside the
    room (shrunk by ``eps`` so a leg merely running ALONG a wall face is not
    counted) exceeds one corridor width (``hw``). A corridor that only grazes a
    room's corner (span <= hw) is deliberately left unsplit by the layout, so
    the validator must NOT treat that graze as a crossing -- excluding such a
    room from the continuity region would sever the corridor's OWN floor where
    it legitimately runs beside the room (seed 8, dungeon, 30 rooms, dramatic,
    corr_5 grazing room_8 by ~23 u < hw 24.5: connected in the full mesh, but
    the old any-overlap exclusion cut its region and mislabelled it a crossing).
    """
    out: List[str] = []
    for r in spec.rooms:
        if r.id in (cor.from_room, cor.to_room):
            continue
        rfp = _room_footprint(r)
        shrunk = (rfp[0] + eps, rfp[1] + eps, rfp[2] - eps, rfp[3] - eps)
        if shrunk[0] > shrunk[2] or shrunk[1] > shrunk[3]:
            shrunk = rfp
        if _route_penetration_span(route, shrunk) > hw:
            out.append(r.id)
    return out


def corridor_continuity(surf: WalkSurface, spec: ZoneSpec,
                        agent: AgentModel, *,
                        floors: Optional[_RoomFloors] = None,
                        climbs: Optional[Mapping[int, Sequence[int]]] = None
                        ) -> List[CorridorResult]:
    """Per-corridor floor-continuity verdicts (Requirement 5.2).

    For each corridor joining rooms A and B:

    1. ``region`` = the route footprint grown by ``agent.adjacency_eps`` ∪
       footprint(A) ∪ footprint(B), minus the footprint of every OTHER room.
    2. ``faces`` = standable faces whose centroid XY lies in ``region``.
    3. ``start`` = A's floor faces ∩ ``faces``; ``goal`` = B's floor faces ∩
       ``faces``.
    4. Flood from ``start`` across adjacency recomputed locally over ``faces``
       (design decision 15); ``connected`` iff start ≠ ∅, goal ≠ ∅ and the
       flood reaches a goal face.
    5. ``reason`` names the failure; a third-room crossing is reported as
       ``"crosses room <id>"``.

    The result does NOT include corridor–corridor conflicts; those are attached
    by :func:`corridor_conflicts` so the two checks stay independent.

    The entryway (``CorridorSpec.entryway``, step 346) joins its room to no room: its goal is
    the floor at its dead end, under a point a quarter of its width in from the end.

    A ladder corridor (``CorridorSpec.ladder``, step 308) is judged by its climb: ``climbs``
    (:func:`climb_links`, the ladders the ZON places) joins its floors with the walk, and
    with none it has no way through.
    """
    rooms_by_id: Dict[str, RoomSpec] = {r.id: r for r in spec.rooms}
    results: List[CorridorResult] = []
    floors = floors or _RoomFloors(surf, spec.rooms)
    swims = None          # the swims, worked out at the first water column

    for cor in spec.corridors:
        a = rooms_by_id.get(cor.from_room)
        b = rooms_by_id.get(cor.to_room)
        entry = bool(getattr(cor, "entryway", "")) and a is not None and b is None
        if (a is None or b is None) and not entry:
            # A corridor to a point that isn't a room: no room floor to join.
            results.append(CorridorResult(
                cor.id, cor.from_room, cor.to_room, False,
                "no floor in from_room" if a is None else "no floor in to_room"))
            continue

        hw = cor.width / 2
        route = corridor_route(cor, rooms_by_id)
        leg_rects = route_footprint(route, hw + agent.adjacency_eps)
        fp_a = _room_footprint(a)
        if entry:
            # The entryway (step 346): from its room to the floor at its dead end.
            ex, ey = cor.to_x, cor.to_y
            fp_b = (ex - hw, ey - hw, ex + hw, ey + hw)
        else:
            fp_b = _room_footprint(b)
        include = leg_rects + [fp_a, fp_b]
        # A winding leg (winding-tunnels task 3) strays off its straight footprint: each run of
        # its centreline, grown by the same margin, holds its floor. A corridor with a ``path``
        # (winding-routes task 2) is built along that one line instead, and its legs don't wind.
        from generators.routing import built_line, tunnel_for, winding_legs
        grow = hw + agent.adjacency_eps
        line = built_line(cor, rooms_by_id, tunnel_for(cor, spec))
        lines = [line] if line else winding_legs(cor, rooms_by_id, tunnel_for(cor, spec))
        for line in lines:
            if line is not None:
                include += [(min(p[0], q[0]) - grow, min(p[1], q[1]) - grow,
                             max(p[0], q[0]) + grow, max(p[1], q[1]) + grow)
                            for p, q in zip(line, line[1:])]
        # A planned Switchback climbs in a stairwell beside its carry leg.
        lay = stair_layout(cor, rooms_by_id)
        if lay is not None and lay.stairwell is not None:
            e = agent.adjacency_eps
            x0, y0, x1, y1 = lay.stairwell
            include.append((x0 - e, y0 - e, x1 + e, y1 + e))
        # Exclude only the rooms the corridor's centreline GENUINELY cuts through
        # (span > hw) -- the same bar ``_resolve_crossings`` splits on. A room
        # the corridor merely grazes (span <= hw, left unsplit by the layout on
        # purpose) is NOT excluded, so subtracting it can't sever the corridor's
        # own floor where it legitimately runs beside that room.
        crossed_ids = set(_genuinely_crossed_rooms(
            route, hw, spec, cor, agent.adjacency_eps))
        # A Bridge: a crossed room the corridor passes through at height, in
        # its air (see ``bridged_rooms``). Only that room's floor and ceiling
        # leave the region; the deck over it stays. Empty for every corridor a
        # layout makes today, so the region below is the historic one.
        bridged = bridged_rooms(cor, crossed_ids, rooms_by_id, agent)
        # A crossed room the corridor passes wholly over or under, with the
        # Slab between (a stacked build's other storey, step 7), is not a
        # crossing, and its footprint stays in the region: its floor is far
        # from the corridor's floor and its ceiling is no floor at all, so the
        # flood can't step onto either, and the corridor's own rooms may lie
        # over or under it too. Any spec, stacked by a layout or not.
        stacked = stacked_rooms(cor, route, crossed_ids - bridged, rooms_by_id,
                                agent)
        exclude = [_room_footprint(r) for r in spec.rooms
                   if r.id not in (cor.from_room, cor.to_room)
                   and r.id in crossed_ids and r.id not in bridged
                   and r.id not in stacked]
        deck_band = None
        if bridged:
            lo = min(cor.from_z, cor.to_z) - agent.max_step_up
            hi = max(cor.from_z, cor.to_z) + agent.max_step_up
            deck_band = [(_room_footprint(rooms_by_id[rid]), lo, hi)
                         for rid in sorted(bridged)]

        region_faces = _region_faces(surf, include, exclude, deck_band)
        faces_set = {int(f) for f in region_faces}

        start = {int(f) for f in floors(a)} & faces_set
        if entry:
            # The floor under a point a quarter-width in from the dead end, along its last leg.
            (px, py), (qx, qy) = route.waypoints[-2], route.waypoints[-1]
            d = math.hypot(qx - px, qy - py) or 1.0
            at = np.array([qx - (qx - px) / d * hw / 2, qy - (qy - py) / d * hw / 2,
                           cor.to_z + 1.0], dtype=np.float64)
            f_end = _nearest_standable_face(surf, at, hw)
            goal = ({int(f_end)} if f_end is not None else set()) & faces_set
        else:
            goal = {int(f) for f in floors(b)} & faces_set

        connected = False
        reason = ""
        end = drop_end(cor, rooms_by_id)
        if end is not None:
            # A drop (district races step 31): walked one way, from the upper room down.
            # The flood starts there only; the corridor passes when the flood reaches its
            # lower end and that end falls onto the lower room's floor (``find_drops``, the
            # flood's faces against the rest). The lower room's floor is its faces more than
            # a step under the sill, so the corridor's own lip inside its Box isn't counted.
            # Floor that walks both ways from the upper room into the lower one fails: the
            # player has no way back up a drop, so the gate mustn't see one.
            upper, lower = (a, b) if end == "to" else (b, a)
            sill = cor.to_z if end == "to" else cor.from_z
            start = {int(f) for f in floors(upper)} & faces_set
            low = [int(f) for f in floors(lower) if int(f) in faces_set]
            if low:
                lz = surf.verts[surf.faces[low]][:, :, 2].mean(axis=1)
                low = [f for f, z in zip(low, lz) if z < sill - agent.max_step_up]
            goal = set(low)
            if not start:
                reason = f"no floor in {'from_room' if end == 'to' else 'to_room'}"
            elif not goal:
                reason = f"no floor in {'to_room' if end == 'to' else 'from_room'}"
            else:
                reached = _local_reach(surf, agent, region_faces, start)
                if reached & goal:
                    reason = "drop walks both ways"
                else:
                    comp = np.ones(len(surf.faces), np.int64)
                    comp[sorted(reached)] = 0
                    falls = find_drops(surf, agent, component=comp)
                    if any(u in reached and v in goal for u, vs in falls.items() for v in vs):
                        connected = True
                    else:
                        reason = "drop: no fall onto its lower room"
        elif not start:
            reason = "no floor in from_room"
        elif not goal:
            reason = "no floor in to_room"
        elif getattr(cor, "ladder", ""):
            # A ladder (step 308): no walk joins its floors, the placed ladder does.
            adj = _local_adjacency(surf, agent, region_faces)
            for u, vs in (climbs or {}).items():
                if u in faces_set:
                    adj[u] = list(adj.get(u, ())) + [v for v in vs if v in faces_set]
            reached = _flood_subset(adj, start)
            if reached & goal:
                connected = True
            else:
                reason = "ladder: no placed ladder joins its floors"
        elif getattr(cor, "shaft", False):
            # A water column (step 38 task 5): no walk joins its floors, the swim does. The
            # flood takes the swims (``pool_links``: floors one pool of the spec's water
            # joins, by ``find_swims``' rule) between the corridor's own faces as well as the
            # walk: no swim, no way through.
            if swims is None:
                swims = pool_links(surf, agent, water_volumes(spec))
            adj = _local_adjacency(surf, agent, region_faces)
            for u, vs in swims.items():
                if u in faces_set:
                    adj[u] = list(adj.get(u, ())) + [v for v in vs if v in faces_set]
            reached = _flood_subset(adj, start)
            if reached & goal:
                connected = True
            else:
                reason = "shaft: no swim joins its floors"
        else:
            reached = _local_reach(surf, agent, region_faces, start)
            if reached & goal:
                connected = True
            else:
                reason = "gap"

        # A third-room crossing is the more specific diagnosis when the route
        # GENUINELY cuts through another room (centreline span > hw -- the same
        # bar the layout splits on, so detection and prevention agree). A mere
        # corner graze is not a crossing and leaves the gap diagnosis in place.
        # It fails even when the flood found a way round: the corridor's walls
        # stand inside that room, whatever a stairwell beside the route lets
        # the flood do (seeds 7 and 8 at 30 rooms before task 12's fix).
        walled = crossed_ids - bridged - set(stacked)
        if walled:
            connected = False
            reason = f"crosses room {sorted(walled)[0]}"

        # A Vertical_Connector (a Staircase, or a Bridge) is walkable only if
        # its built floor also passes the connector check: risers, treads,
        # headroom and flush ends, read off the same mesh. The flood above
        # can't see a tread too short or a ceiling too low. Not run for flat
        # corridors and ramps, whose verdict stays the flood's alone, nor for a
        # water column, which has no treads: its swim is its check.
        if (start and goal and not walled
                and (is_staircase(cor) or bridged)
                and not getattr(cor, "shaft", False) and not getattr(cor, "ladder", "")):
            chk = check_connector(surf, cor, rooms_by_id, agent,
                                  route=route, bridged=bridged)
            if not chk.ok:
                connected = False
                reason = chk.reason

        results.append(CorridorResult(
            cor.id, cor.from_room, cor.to_room, connected, reason))

    return results


def _route_floor_z_at(route, cor: CorridorSpec, x: float, y: float,
                      lay=None, z: Optional[float] = None) -> float:
    """Expected floor height of ``cor``'s own tube at the XY point ``(x, y)``.

    For a planned stair, ``lay`` (its ``stair_layout``) gives the walk path
    and the pitch line: the height is the profile at the nearest point of the
    route walked through the stair (``_walk_path``), so a compact flight's
    level approaches and a switchback's stairwell read at their real heights.
    A stair tower (step 118) walks over one point once a storey: of the walk's
    points within half a lane and half a turning landing of ``(x, y)`` (every
    point of a storey's floor is that near its own stretch of the walk), the
    one whose height is nearest ``z`` (a face's own height); without ``z``,
    the nearest.

    Mirrors the geometry builder's carry-leg rule (``MeshBuilder._emit_route``):
    the entire rise is confined to leg ``carry`` (defaulting to the longest leg),
    every leg before it sits flat at ``from_z`` and every leg after at ``to_z``.
    We find the route leg whose segment is nearest ``(x, y)`` in XY and return
    that leg's floor height, interpolating along the carry leg. This lets
    :func:`_corridor_floor_z` tell this corridor's own floor apart from a second
    corridor crossing its footprint at a different height.
    """
    zz = None if z is None else np.array([float(z)])
    return float(_route_floor_z_many(route, cor, np.array([float(x)]),
                                     np.array([float(y)]), lay, zz)[0])


def _seg_params(pts, x: np.ndarray, y: np.ndarray):
    """Each point's projection on every segment of the polyline ``pts``:
    ``(t, ax, dx, ay, dy)``, each (points, segments), ``t`` clamped to [0, 1]
    (0 on a degenerate segment), as the scalar walks computed it."""
    P = np.asarray(pts, dtype=float).reshape(-1, 2)
    ax, ay = P[:-1, 0], P[:-1, 1]
    dx, dy = P[1:, 0] - ax, P[1:, 1] - ay
    seg2 = dx * dx + dy * dy
    deg = seg2 <= 1e-12
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.clip(((x[:, None] - ax) * dx + (y[:, None] - ay) * dy)
                    / np.where(deg, 1.0, seg2), 0.0, 1.0)
    t[:, deg] = 0.0
    return t, ax, dx, ay, dy


def _route_floor_z_many(route, cor: CorridorSpec, x: np.ndarray, y: np.ndarray,
                        lay=None, z: Optional[np.ndarray] = None) -> np.ndarray:
    """:func:`_route_floor_z_at` for many points at once (arrays ``x``, ``y``
    and, for a tower, ``z``): the same nearest segment (the first of equals)
    and the same arithmetic, so each height is the scalar walk's."""
    n = len(x)
    rows = np.arange(n)
    if lay is not None and not lay.cramped:
        pts, cum, s_off = _walk_path(route, lay)
        if len(pts) < 2:
            raise ValueError("min() arg is an empty sequence")
        t, ax, dx, ay, dy = _seg_params(pts, x, y)
        d = (x[:, None] - ax - t * dx) ** 2 + (y[:, None] - ay - t * dy) ** 2
        cum = np.asarray(cum, dtype=float)
        S = cum[:-1] + t * (cum[1:] - cum[:-1])
        k = np.argmin(d, axis=1)
        best_s = S[rows, k]
        if z is not None and getattr(lay, "tower", False):
            reach = math.hypot(lay.lane, max(lay.near, lay.far)) / 2
            best_d = d[rows, k]
            tie = d <= (np.maximum(best_d, reach * reach) + 1e-6)[:, None]
            cost = np.where(tie, np.abs(_profile_z(lay, S - s_off) - z[:, None]), np.inf)
            best_s = S[rows, np.argmin(cost, axis=1)]
        return np.asarray(_profile_z(lay, best_s - s_off), dtype=float)
    wps = route.waypoints
    n_legs = len(wps) - 1
    if n_legs <= 0:
        return np.full(n, float(cor.from_z))
    carry = route.carry
    if carry is None or carry < 0:
        # Builder default: the longest leg carries the rise.
        def _leg_len(k: int) -> float:
            (ax, ay), (bx, by) = wps[k], wps[k + 1]
            return abs(bx - ax) + abs(by - ay)
        carry = max(range(n_legs), key=_leg_len)

    # Per-waypoint floor heights: from_z up to the carry leg, to_z after it.
    zs = np.array([cor.from_z if i <= carry else cor.to_z for i in range(len(wps))],
                  dtype=float)

    # Nearest leg to (x, y) (the first of equals); interpolate within it by arc fraction.
    t, ax, dx, ay, dy = _seg_params(wps, x, y)
    px, py = ax + t * dx, ay + t * dy
    d = (x[:, None] - px) ** 2 + (y[:, None] - py) ** 2
    k = np.argmin(d, axis=1)
    tk = t[rows, k]
    return zs[k] + tk * (zs[k + 1] - zs[k])


def _near_line(line, x: np.ndarray, y: np.ndarray, reach: float) -> np.ndarray:
    """Which of the points ``(x, y)`` lie within ``reach`` of the polyline ``line``."""
    best = np.full(len(x), np.inf)
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        seg2 = dx * dx + dy * dy
        t = (np.zeros(len(x)) if seg2 <= 1e-12
             else np.clip(((x - ax) * dx + (y - ay) * dy) / seg2, 0.0, 1.0))
        best = np.minimum(best, (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2)
    return best <= reach * reach


def _line_z_at(line, zs, x: float, y: float) -> float:
    """The floor height of a route line (``zs`` per vertex, ``routing.path_zs``) at its
    point nearest ``(x, y)``: the builder raises it evenly along each run."""
    best_d, best_z = float("inf"), float(zs[0])
    for k in range(len(line) - 1):
        (ax, ay), (bx, by) = line[k], line[k + 1]
        dx, dy = bx - ax, by - ay
        seg2 = dx * dx + dy * dy
        t = 0.0 if seg2 <= 1e-12 else max(0.0, min(1.0, (
            (x - ax) * dx + (y - ay) * dy) / seg2))
        d = (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2
        if d < best_d:
            best_d, best_z = d, zs[k] + t * (zs[k + 1] - zs[k])
    return float(best_z)


def _line_z_many(line, zs, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """:func:`_line_z_at` for many points at once: the same nearest run (the
    first of equals) and the same arithmetic."""
    zs = np.asarray(zs, dtype=float)
    if len(line) < 2:
        return np.full(len(x), float(zs[0]))
    t, ax, dx, ay, dy = _seg_params(line, x, y)
    d = (x[:, None] - ax - t * dx) ** 2 + (y[:, None] - ay - t * dy) ** 2
    k = np.argmin(d, axis=1)
    tk = t[np.arange(len(x)), k]
    return zs[k] + tk * (zs[k + 1] - zs[k])


def _corridor_floor_z(surf: WalkSurface, cor: CorridorSpec,
                      agent: AgentModel,
                      rooms: Optional[Mapping[str, "RoomSpec"]] = None,
                      spec: Optional[ZoneSpec] = None,
                      ) -> Dict[Tuple[int, int], List[float]]:
    """Bucket a corridor's OWN walkable floor heights by a coarse XY grid cell.

    The region is the corridor's own route footprint (no room footprints, so two
    corridors are compared only where their TUBES overlap, not where they share a
    room). Returns ``{(cx, cy): [z, …]}`` keyed by a floor-cell index, so two
    corridors can be compared cell-by-cell over the XY intersection.

    Crucially, the region footprint is an XY test, so where a SECOND corridor
    crosses this one it drops its own floor faces into this corridor's
    footprint too. Keeping those would merge the two corridors' Z ranges and
    make every overlapping pair "conflict" regardless of how far apart they
    sit in Z — defeating design decision 16's clearance exemption. So we keep
    only faces that belong to THIS corridor's own tube: a face whose centroid
    Z lies within the tube (from its expected floor at that XY up to the
    floor + the corridor's height, with ``max_step_up`` slack). A crossing
    corridor passing over (above the ceiling) or under (below the floor) is
    excluded, so a pair separated by at least the clearance shares no floor in
    any cell and is correctly NOT a conflict.
    """
    hw = cor.width / 2
    # Plan the route exactly as the MESH was built: MeshBuilder.add_corridor
    # calls ``corridor_route(cor, {r.id: r for r in spec.rooms})``, so the exit
    # axis (hence a Z-corridor's jog position, hence the whole XY footprint)
    # is decided by the rooms' footprint separation. Planning with an EMPTY map
    # falls back to the endpoint-delta basis, which for a Z-corridor can pick
    # the OTHER primary axis and place the jog in a different column — a
    # footprint that no longer matches the built tube. That mismatch made the
    # gate flag pairs whose real tubes never touch (false-positive conflicts,
    # confirmed on the flat sweep: the mesh floors share zero XY cells). Pass
    # the real rooms so the gate measures the geometry that was actually built.
    from generators.routing import built_line, path_zs, tunnel_for, winding_legs
    rooms = rooms if rooms is not None else {}
    route = corridor_route(cor, rooms)
    lay = stair_layout(cor, rooms)
    # The path the corridor is built along (step 74 task 2, P-2-13): a route
    # line (``CorridorSpec.path``, or an angled corridor's line) replaces the
    # legs, and a wound leg strays off its straight footprint. Each is a strip
    # ``hw`` either side of its centreline, as ``corridor_continuity`` reads it.
    rules = tunnel_for(cor, spec) if spec is not None else None
    line = built_line(cor, rooms, rules)
    if line:
        strips, rects = [line], []
    else:
        strips = [w for w in winding_legs(cor, rooms, rules) if w]
        rects = route_footprint(route, hw)
    if lay is not None and lay.stairwell is not None:
        rects = rects + [lay.stairwell]
    # A mitred turn reaches past ``hw`` at its outer corner; the Z band below
    # keeps a crossing corridor's floor out of this one's either way.
    reach = hw * 1.1
    for s in strips:
        rects = rects + [(min(p[0], q[0]) - reach, min(p[1], q[1]) - reach,
                          max(p[0], q[0]) + reach, max(p[1], q[1]) + reach)
                         for p, q in zip(s, s[1:])]
    faces = _region_faces(surf, rects, [])
    if line:
        # Only the strip, not the bounding boxes of its slanted runs.
        cen = surf.centroids[faces]
        faces = faces[_near_line(line, cen[:, 0], cen[:, 1], reach)]
        line_zs = path_zs(line, cor.from_z, cor.to_z, hw)
    cell = max(agent.adjacency_eps * 4.0, 16.0)
    slack = agent.max_step_up
    buckets: Dict[Tuple[int, int], List[float]] = {}
    if len(faces) == 0:
        return buckets
    c = surf.centroids[faces].astype(float)
    cx, cy, cz = c[:, 0], c[:, 1], c[:, 2]
    if line:
        floor_z = _line_z_many(line, line_zs, cx, cy)
    else:
        floor_z = _route_floor_z_many(route, cor, cx, cy, lay, cz)
    # Only this corridor's own tube: floor (minus a step) up through the
    # clearance (plus a step). Crossing corridors at a separated height fall
    # outside this band and are dropped.
    keep = (floor_z - slack <= cz) & (cz <= floor_z + cor.height + slack)
    if not keep.any():
        return buckets
    kx = np.floor(cx[keep] / cell).astype(np.int64)
    ky = np.floor(cy[keep] / cell).astype(np.int64)
    kz = cz[keep]
    # One list per cell, its heights in face order (a stable sort by cell).
    order = np.lexsort((ky, kx))
    kx, ky, kz = kx[order], ky[order], kz[order]
    cut = np.flatnonzero((np.diff(kx) != 0) | (np.diff(ky) != 0)) + 1
    starts = np.concatenate(([0], cut))
    for a, b, zrun in zip(kx[starts].tolist(), ky[starts].tolist(), np.split(kz, cut)):
        buckets[(a, b)] = zrun.tolist()
    return buckets


def corridor_conflicts(surf: WalkSurface, spec: ZoneSpec,
                       agent: AgentModel) -> List[Tuple[str, str]]:
    """Pairs of corridors whose walkable floors cross too close in Z.

    Design decision 12: two corridors that SHARE NO ROOM conflict when their
    route footprints intersect in XY AND their walkable floors over the
    intersection are closer in Z than the clearance. Floors only: a tube's
    ceiling is wound down, so it is not on the walk surface (task 18).
    Decision 16: clearance is the lower corridor's ``height`` + 1 u (the box
    backend models no ceiling thickness), never less than
    ``agent.player_height``; a pair separated by at least the clearance is NOT
    a conflict — so a future open **bridge** kind that spans over another
    corridor at a separated height is exempt by construction,
    not by a special case.

    A junction (``generators.routing.junction``, S-430): two links crossing square through
    each other on one floor, built as one joint, meet there as two corridors from one room do.

    Returns a sorted list of conflicting ``(corridor_id, corridor_id)`` pairs
    (ids ordered within each pair).
    """
    from generators.routing import junctions
    corridors = list(spec.corridors)
    rooms = {r.id: r for r in spec.rooms}
    buckets = [_corridor_floor_z(surf, c, agent, rooms, spec) for c in corridors]
    pairs: List[Tuple[str, str]] = []
    # Two links crossing square through each other on one floor are a junction (S-430),
    # built as one joint: they meet there, as corridors from one room do.
    joined = {frozenset(j.ids) for j in junctions(spec)}

    for i in range(len(corridors)):
        ci = corridors[i]
        for j in range(i + 1, len(corridors)):
            cj = corridors[j]
            # Corridors that share a room are allowed to meet (they join there).
            if {ci.from_room, ci.to_room} & {cj.from_room, cj.to_room}:
                continue
            if frozenset((ci.id, cj.id)) in joined:
                continue
            bi, bj = buckets[i], buckets[j]
            # Clearance: the lower corridor's clearance height + 1 u, floored at
            # the player's height. Use the smaller of the two corridor heights.
            clearance = max(min(ci.height, cj.height) + 1.0, agent.player_height)
            conflict = False
            for key, zi_list in bi.items():
                zj_list = bj.get(key)
                if not zj_list:
                    continue
                # Floors over this shared cell: any pair within the clearance is
                # a conflict (tubes too close to pass one over the other).
                zi_min, zi_max = min(zi_list), max(zi_list)
                zj_min, zj_max = min(zj_list), max(zj_list)
                gap = max(zi_min - zj_max, zj_min - zi_max, 0.0)
                if gap < clearance:
                    conflict = True
                    break
            if conflict:
                pair = (ci.id, cj.id) if ci.id <= cj.id else (cj.id, ci.id)
                pairs.append(pair)

    return sorted(set(pairs))


# ---------------------------------------------------------------------------
# Vertical connectors: Staircases and Bridges (verticality step 7, Req 2)
# ---------------------------------------------------------------------------
#
# The flood above joins two floor faces when they touch within
# ``adjacency_eps`` and their heights agree within ``max_step_up``. That is
# exactly the riser rule, but it is blind to two things a stair needs: a tread
# long enough to stand on, and a ceiling high enough to walk under. So a
# connector gets a second, stricter look at the same mesh: a walk along the
# corridor's centreline (``check_connector``), reading the floor under each
# point, every riser it climbs, the tread between risers and the ceiling over
# the floor. The spec-level oracle (``classify_corridor``) predicts the same
# verdict from the corridor's numbers; the two are built to agree:
#
#   * a riser is a jump in floor height where the floor is discontinuous; the
#     oracle's riser is ``|to_z - from_z| / steps`` (the builder's).
#   * a tread is the run between two risers; the oracle's is the built carry
#     leg's length / ``steps`` (the builder pulls a leg back by half a width at
#     a bend; ``_built_leg`` mirrors it).
#   * headroom is the lowest ceiling over the floor; a stair's is the
#     corridor height over every tread, walked up or down (a planned stair
#     since step 131, a hand-count one since step 137).
#   * a landing is where the flight meets flat floor: a room's doorway or a
#     bend. A break there that isn't the stair's own riser is a gap.
#
# The failure classes, in the order a reason lists them. Each detail follows
# its class name after a colon; several classes are joined with "; ".
STAIR_FAILURES = ("gap at landing", "riser too tall", "tread too short",
                  "no headroom", "gap in flight", "too steep")
BRIDGE_FAILURES = ("gap at bridge end", "gap in bridge deck",
                   "bridge deck too steep", "no headroom")

# A floor jump smaller than this is a lip, not a riser: it makes no tread.
RISER_MIN = 0.1
# A riser at a landing that differs from the stair's own riser by more than
# this is a landing mismatch, not the stair's riser.
LANDING_TOL = 0.05
# Centreline sample spacing (u) for the connector walk; finer for fine treads.
PROFILE_STEP = 0.1
# How far the connector walk starts and ends inside each room's floor.
PROFILE_INSET = 4.0


def is_staircase(cor: CorridorSpec) -> bool:
    """True when the builder makes treads and risers for ``cor``: ``steps``
    > 0 and a height change (``_add_straight_leg``'s own condition), or a
    planned stair (``steps == AUTO_STAIRS``, ``generators.geometry``)."""
    return bool(cor.steps and cor.steps > 0
                and abs(cor.to_z - cor.from_z) > 0.01) or is_auto_stair(cor)


def _planned(cor: CorridorSpec, rooms):
    """How the gate judges ``cor``: ``(cor, layout)``. A planned stair gives
    its ``stair_layout`` (the one the builder built from); a cramped one,
    built as the hand-count stair stretched over its leg, is judged as that
    stair (``steps`` = its risers, no layout). Any other corridor comes back
    as it is, with no layout."""
    lay = stair_layout(cor, rooms or {})
    if lay is None:
        return cor, None
    if lay.cramped:
        return replace(cor, steps=lay.plan.risers), None
    return cor, lay


def _walk_path(route, lay):
    """The route walked through a planned stair: the legs before the carry
    leg, the stair's ``path``, the legs after. Returns (points, arc lengths,
    arc length of ``lay.path[0]``)."""
    wps = list(route.waypoints)
    k = lay.carry
    raw = wps[:k + 1] + list(lay.path) + wps[k + 2:]
    mark = k + 1                       # lay.path[0] in raw
    pts, off = [], 0
    for i, p in enumerate(raw):
        dup = bool(pts) and abs(p[0] - pts[-1][0]) + abs(p[1] - pts[-1][1]) < 1e-9
        if not dup:
            pts.append((float(p[0]), float(p[1])))
        if i == mark:
            off = len(pts) - 1
    cum = [0.0]
    for p, q in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    return pts, cum, cum[off]


def _profile_z(lay, s):
    """The planned stair's pitch line at arc length ``s`` along its path
    (level at from_z before it, at to_z after)."""
    xs, zs = zip(*lay.profile)
    return np.interp(s, xs, zs)


def bridged_rooms(cor: CorridorSpec, crossed_ids, rooms: Mapping[str, RoomSpec],
                  agent: AgentModel) -> set:
    """The rooms ``cor`` crosses as a Bridge: through the room's air.

    A crossed room (the route genuinely cuts its footprint) is bridged when
    the corridor's floor stays at least a player's height above the room's
    floor and a player's height below its ceiling, all the way: the deck is
    in the room's volume, clear of its floor (a player under it) and of its
    ceiling (a player on it). A corridor crossing a room at the room's own
    floor is the "crosses room" failure, as before.

    A built Bridge (task 11: ``cor.bridge`` names the room and
    ``geometry.bridge_layout`` places it) runs over the room's ceiling, which
    is cut open under the deck: that room is bridged when the deck is at
    least a player's height over its floor (the shaft over the slot is the
    deck's headroom, which the connector walk measures).
    """
    out = set()
    lo = min(cor.from_z, cor.to_z)
    hi = max(cor.from_z, cor.to_z)
    built = None
    if cor.bridge and cor.bridge in crossed_ids:
        built = bridge_layout(cor, rooms)
    for rid in crossed_ids:
        r = rooms.get(rid)
        if r is None:
            continue
        if built is not None and rid == built.room:
            if min(built.z0, built.z1, lo) >= r.floor_z + agent.player_height:
                out.add(rid)
            continue
        if (lo >= r.floor_z + agent.player_height
                and hi + agent.player_height <= r.floor_z + r.height):
            out.add(rid)
    return out


def stacked_rooms(cor: CorridorSpec, route, crossed_ids,
                  rooms: Mapping[str, RoomSpec], agent: AgentModel
                  ) -> Dict[str, Tuple[float, float]]:
    """The crossed rooms ``cor`` passes wholly over or under (a stacked
    build's other storeys, step 7), each with the corridor's floor band over
    it: ``{room id: (lowest floor, highest floor)}``. The band is taken over
    the route's legs whose footprint overlaps the room (the carry leg spans
    its whole rise); the corridor's tube (floor to floor + height) must lie
    under the room's floor or over its ceiling, with the Slab between, all
    along it (the layout's rule, ``LayoutGenerator._z_clear``). Closer than
    the Slab, the corridor runs through the room's roof or floor: the
    "crosses room" failure."""
    from generators.topology.embed import SLAB
    out: Dict[str, Tuple[float, float]] = {}
    if not crossed_ids:
        return out
    wps = list(route.waypoints)
    zs, _ = _waypoint_zs(wps, None if route.carry < 0 else route.carry,
                         cor.from_z, cor.to_z)
    hw = cor.width / 2
    for rid in crossed_ids:
        r = rooms.get(rid)
        if r is None:
            continue
        fp = _room_footprint(r)
        lo, hi = np.inf, -np.inf
        for k in range(len(wps) - 1):
            (x0, y0), (x1, y1) = wps[k], wps[k + 1]
            leg = (min(x0, x1) - hw, min(y0, y1) - hw, max(x0, x1) + hw, max(y0, y1) + hw)
            if (min(leg[2], fp[2]) - max(leg[0], fp[0]) > 1e-6
                    and min(leg[3], fp[3]) - max(leg[1], fp[1]) > 1e-6):
                lo, hi = min(lo, zs[k], zs[k + 1]), max(hi, zs[k], zs[k + 1])
        if lo > hi:
            continue
        if (hi + cor.height + SLAB <= r.floor_z + 1e-6
                or lo >= r.floor_z + r.height + SLAB - 1e-6):
            out[rid] = (float(lo), float(hi))
    return out


def _resolve_carry(route) -> int:
    """The leg carrying the rise (the builder's rule: -1 → the longest)."""
    wps = route.waypoints
    n = len(wps) - 1
    if route.carry is not None and route.carry >= 0:
        return route.carry
    return max(range(n), key=lambda k: abs(wps[k + 1][0] - wps[k][0])
               + abs(wps[k + 1][1] - wps[k][1]))


def _built_leg(route, k: int, hw: float, rising: bool):
    """Leg ``k``'s built span as ``(t0, t1)`` distances from its start
    waypoint, or None. Mirrors ``MeshBuilder._leg_ends``: a leg ending at a
    bend is pulled back ``hw`` to the bend square; a rising leg too short for
    that is built whole."""
    wps = route.waypoints
    n = len(wps) - 1
    (x0, y0), (x1, y1) = wps[k], wps[k + 1]
    length = abs(x1 - x0) + abs(y1 - y0)
    t0 = hw if k > 0 else 0.0
    t1 = hw if k < n - 1 else 0.0
    if length - t0 - t1 <= 1e-6:
        if length > 1e-6 and rising:
            return 0.0, length
        return None
    return t0, length - t1


@dataclass
class _Flight:
    """A staircase's flight as the builder makes it."""
    carry: int
    n_legs: int
    length: float          # built carry-leg length
    up_coord: bool         # the carry leg runs toward higher X/Y in route order
    a_z: float             # builder's tread-0 height (low-coordinate end)
    b_z: float             # builder's landing height (high-coordinate end)


def _flight_of(cor: CorridorSpec, route) -> _Flight:
    wps = route.waypoints
    n = len(wps) - 1
    carry = _resolve_carry(route)
    span = _built_leg(route, carry, cor.width / 2,
                      abs(cor.to_z - cor.from_z) > 0.01)
    length = 0.0 if span is None else span[1] - span[0]
    (x0, y0), (x1, y1) = wps[carry], wps[carry + 1]
    up = (x1 - x0) + (y1 - y0) > 0
    a_z, b_z = (cor.from_z, cor.to_z) if up else (cor.to_z, cor.from_z)
    return _Flight(carry, n, length, up, a_z, b_z)


def _order(failures: List[Tuple[str, str]], classes) -> str:
    """One reason string: each class once (its first detail), in ``classes``
    order."""
    first: Dict[str, str] = {}
    for cls, detail in failures:
        first.setdefault(cls, detail)
    return "; ".join(f"{c}: {first[c]}" for c in classes if c in first)


def _stair_failures_spec(corr: CorridorSpec, agent: AgentModel,
                         rooms: Optional[Mapping[str, RoomSpec]]
                         ) -> List[Tuple[str, str]]:
    """The spec-level staircase verdict: (class, detail) per failure."""
    rooms = rooms or {}
    corr, lay = _planned(corr, rooms)
    route = corridor_route(corr, rooms)
    fl = _flight_of(corr, route)
    dz = abs(corr.to_z - corr.from_z)
    # A planned stair: its own riser and tread, every riser on the leg (none
    # at a doorway), and the ceiling following its pitch line.
    n = lay.plan.risers if lay is not None else corr.steps
    r = lay.plan.riser if lay is not None else dz / corr.steps
    out: List[Tuple[str, str]] = []

    # Landings: each doorway must meet its room's floor. A room the corridor
    # names but whose wall the doorway misses by more than the seam tolerance
    # is a hole; a floor height off by more than the step-up (after the
    # stair's own riser, when the flight's top riser is at that door) is a
    # step nobody climbs.
    for end in ("from", "to"):
        room = rooms.get(corr.from_room if end == "from" else corr.to_room)
        if room is None:
            continue
        ex, ey, ez = ((corr.from_x, corr.from_y, corr.from_z) if end == "from"
                      else (corr.to_x, corr.to_y, corr.to_z))
        (rx0, ry0, _), (rx1, ry1, _) = room.bounds
        miss = math.hypot(max(rx0 - ex, 0.0, ex - rx1),
                          max(ry0 - ey, 0.0, ey - ry1))
        if miss > agent.adjacency_eps:
            out.append(("gap at landing",
                        f"{end} doorway {miss:.1f}u short of {room.id}"))
            continue
        off = room.floor_z - ez
        if abs(off) <= LANDING_TOL:
            continue
        jump = off
        touches = (fl.carry == 0) if end == "from" else (fl.carry == fl.n_legs - 1)
        # The builder's end riser stands at the flight's upper end, walked up
        # or down (step 137): the tread there is a riser under that doorway.
        riser_here = (lay is None and touches
                      and (end == "to") == (corr.to_z > corr.from_z))
        if riser_here:
            jump = off + dz / corr.steps
        if abs(jump) > agent.max_step_up:
            out.append(("gap at landing",
                        f"{abs(jump):.1f}u step onto {room.id}'s floor exceeds "
                        f"step-up {agent.max_step_up:.1f}u"))

    if r > agent.max_step_up:
        out.append(("riser too tall",
                    f"stair step ~{r:.1f}u exceeds step-up "
                    f"{agent.max_step_up:.1f}u (too tall to climb)"))
    if n >= 2 and r >= RISER_MIN:
        tread = lay.plan.tread if lay is not None else fl.length / corr.steps
        if tread < agent.min_tread:
            out.append(("tread too short",
                        f"tread {tread:.2f}u under {agent.min_tread:.1f}u"))
    # A stair has the corridor's full height over every tread, walked up or
    # down: a planned one since step 131, a hand-count one since step 137.
    headroom = corr.height
    if headroom < agent.player_height:
        out.append(("no headroom",
                    f"{headroom:.1f}u over a tread under player height "
                    f"{agent.player_height:.0f}u"))
    return out


@dataclass
class ConnectorCheck:
    """The mesh-level verdict on one Vertical_Connector (``check_connector``).

    ``risers`` are the signed floor jumps the centreline walk climbed, in route
    order; ``treads`` the runs between consecutive risers on the flight;
    ``min_headroom`` the lowest ceiling over the corridor's floor (``inf`` when
    open to the sky). ``reason`` lists each failure class once, in the order
    of ``STAIR_FAILURES`` / ``BRIDGE_FAILURES``.
    """
    corridor_id: str
    kind: str                      # "stair" | "bridge"
    ok: bool
    reason: str = ""
    risers: List[float] = field(default_factory=list)
    treads: List[float] = field(default_factory=list)
    min_headroom: float = math.inf


def _bary_z(P: np.ndarray, T: np.ndarray):
    """Points ``P`` (N, 2) against triangles ``T`` (M, 3, 3): (inside, z),
    each (N, M) — XY containment (edges inclusive) and the plane height."""
    ax, ay, az = T[:, 0, 0], T[:, 0, 1], T[:, 0, 2]
    bx, by, bz = T[:, 1, 0], T[:, 1, 1], T[:, 1, 2]
    cx, cy, cz = T[:, 2, 0], T[:, 2, 1], T[:, 2, 2]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    ok = np.abs(det) > 1e-12
    det = np.where(ok, det, 1.0)
    px = P[:, 0:1]
    py = P[:, 1:2]
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    tol = 1e-7
    inside = ok & (l1 >= -tol) & (l2 >= -tol) & (l3 >= -tol)
    z = l1 * az + l2 * bz + l3 * cz
    return inside, z


class _TriBuckets:
    """An XY grid over triangles ``T`` (M, 3, 3) for point lookups: ``pairs(P)`` looks at,
    for each point, in ascending order, every triangle ``_bary_z`` could find holding it.

    A triangle goes in each cell its XY box touches, the box grown by more than
    ``_bary_z``'s tolerance and rounding can reach (:meth:`_reach`). A triangle whose
    rounding no box bounds (badly conditioned) is in every lookup; one ``_bary_z``
    never finds a point in (|det| <= 1e-12) is in none.

    The cells are one flat list of triangles, a run per cell in (x, y) cell order, with
    the every-lookup ones alone as the last run (a point in no cell): a lookup finds
    every point's run at once (step 127) instead of a dict read per point."""

    TOL = 1e-7          # ``_bary_z``'s inside tolerance on a barycentric coordinate

    @staticmethod
    def _reach(size, det, a1, b1, a2, b2):
        """How far outside its plan box a point can be that ``_bary_z`` finds inside the
        triangle (step 127), or ``inf`` when rounding can't be bounded.

        ``_bary_z`` works the barycentrics of the triangle its rounded terms describe,
        each off by at most ``g`` times the largest one: ``rho`` from ``det`` (two
        products' rounding over ``|det|``) and the rest from each numerator (``8 u
        W^2 / |det|`` per unit of the largest, the point at most ``2 W`` per unit off).
        A point found inside then has no exact barycentric under ``-nu``, ``nu <= (1.01
        tol + 3u + g) / (1 - 2g)``, so it lies within ``2 nu W`` of the box (W the
        box's larger side). Only ``g <= 1e-4`` is bounded: below that ``nu`` is about
        ``tol`` for every triangle of any real size, and the 0.01 u ``__init__`` adds
        holds the rounding of the point's and the corners' own coordinates."""
        u = 2.0 ** -53
        adet = np.abs(det)
        rho = 1.01 * u * ((np.abs(a1 * b2) + np.abs(b1 * a2)) / adet + 1.0)
        g = 2.2 * (rho + 4 * u + 8 * u * size * size / adet)
        nu = (1.01 * _TriBuckets.TOL + 3 * u + g) / (1 - 2 * np.minimum(g, 0.25))
        return np.where(g <= 1e-4, 2 * nu * size, np.inf)

    def __init__(self, T: np.ndarray, cell: float = 4.0):
        self.cell = cell
        self.always = np.zeros(0, np.int64)
        self.n_cells = 0
        if not len(T):
            return
        lo = T[:, :, :2].min(axis=1)
        hi = T[:, :, :2].max(axis=1)
        ax, ay, bx, by = T[:, 0, 0], T[:, 0, 1], T[:, 1, 0], T[:, 1, 1]
        cx, cy = T[:, 2, 0], T[:, 2, 1]
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        ok = np.abs(det) > 1e-12
        size = (hi - lo).max(axis=1)
        reach = self._reach(size, np.where(ok, det, 1.0), by - cy, cx - bx, cy - ay, ax - cx)
        bounded = ok & np.isfinite(reach)
        self.always = np.nonzero(ok & ~bounded)[0]
        # The box grown by 1e-6 of its size (step 127's reach is under that for any
        # triangle of a real zone), or by the reach where that is larger.
        slack = (0.01 + np.maximum(1e-6 * size, 1.01 * np.where(bounded, reach, 0.0)))[:, None]
        c_lo = np.floor((lo - slack) / cell).astype(np.int64)
        c_hi = np.floor((hi + slack) / cell).astype(np.int64)
        ny = c_hi[:, 1] - c_lo[:, 1] + 1
        cnt = np.where(bounded, (c_hi[:, 0] - c_lo[:, 0] + 1) * ny, 0)
        box = np.repeat(np.arange(len(T)), cnt)
        k = np.arange(len(box)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        gx = c_lo[box, 0] + k // ny[box]
        gy = c_lo[box, 1] + k % ny[box]
        order = np.lexsort((box, gy, gx))
        gx, gy, box = gx[order], gy[order], box[order]
        starts = np.nonzero(np.r_[True, (gx[1:] != gx[:-1]) | (gy[1:] != gy[:-1])])[0]
        ends = np.r_[starts[1:], len(box)]
        # ``_bary_z``'s per-triangle terms, worked out once: per call only the
        # point's own terms are left (each value is the one ``_bary_z`` computes).
        self.coef = np.stack([by - cy, cx - bx, cy - ay, ax - cx, cx, cy,
                              np.where(ok, det, 1.0), T[:, 0, 2], T[:, 1, 2], T[:, 2, 2]])
        self.ok = ok
        # Each triangle's height range, grown past what ``_bary_z`` can find at a point
        # inside it (step 153): the barycentrics each at least -TOL and summing to 1, the
        # plane height is off the corners' range by at most 3 TOL of the span, plus rounding.
        tz = T[:, :, 2]
        zmin, zmax = tz.min(axis=1), tz.max(axis=1)
        zs = 1e-6 * (1.0 + (zmax - zmin) + np.maximum(np.abs(zmin), np.abs(zmax)))
        self.zlo, self.zhi = zmin - zs, zmax + zs
        if not len(box):
            starts = ends = np.zeros(0, np.int64)
        if len(self.always) and len(starts):
            runs = [np.union1d(box[s0:s1], self.always)
                    for s0, s1 in zip(starts.tolist(), ends.tolist())]
            size = np.array([len(r) for r in runs], np.int64)
        else:
            runs, size = [box], ends - starts
        self.n_cells = len(starts)
        self.flat = np.concatenate(runs + [self.always]).astype(np.int64)
        self.size = np.r_[size, len(self.always)].astype(np.int64)
        self.start = np.cumsum(self.size) - self.size
        # Each cell as one sortable int (cells in (x, y) order, so ascending).
        cgx, cgy = gx[starts], gy[starts]
        self.gx0, self.gy0 = (int(cgx.min()), int(cgy.min())) if len(starts) else (0, 0)
        self.w = int(cgy.max()) - self.gy0 + 1 if len(starts) else 1
        self.codes = (cgx - self.gx0) * self.w + (cgy - self.gy0)

    def pairs(self, P: np.ndarray, zlo: Optional[np.ndarray] = None,
              zhi: Optional[np.ndarray] = None):
        """``_bary_z`` of points ``P`` (N, 2) against their cells' triangles, as pairs:
        (point, triangle, inside, z), each (K,), by point then triangle. A pair left
        out is one ``_bary_z`` finds outside, or (given ``zlo``/``zhi`` per point, step
        153) one whose height can't be in ``[zlo, zhi]`` at any point inside it."""
        if not len(P) or not (self.n_cells or len(self.always)):
            e = np.zeros(0, np.int64)
            return e, e, np.zeros(0, bool), np.zeros(0)
        cid = np.zeros(len(P), np.int64)          # the every-lookup run alone
        if self.n_cells:
            # The cell ``floor(x / cell)`` of each point, then its run.
            gx = np.floor(P[:, 0] / self.cell).astype(np.int64) - self.gx0
            gy = np.floor(P[:, 1] / self.cell).astype(np.int64) - self.gy0
            code = gx * self.w + gy
            pos = np.minimum(np.searchsorted(self.codes, code), self.n_cells - 1)
            found = (gx >= 0) & (gy >= 0) & (gy < self.w) & (self.codes[pos] == code)
            cid = np.where(found, pos, self.n_cells)
        n = self.size[cid]
        k = np.repeat(np.arange(len(P)), n)
        t = self.flat[np.arange(len(k)) - np.repeat(np.cumsum(n) - n - self.start[cid], n)]
        if zlo is not None:
            m = (self.zhi[t] >= zlo[k]) & (self.zlo[t] <= zhi[k])
            k, t = k[m], t[m]
        a1, b1, a2, b2, cx, cy, det, az, bz, cz = self.coef[:, t]
        dx = P[k, 0] - cx
        dy = P[k, 1] - cy
        l1 = (a1 * dx + b1 * dy) / det
        l2 = (a2 * dx + b2 * dy) / det
        l3 = 1.0 - l1 - l2
        tol = 1e-7
        inside = self.ok[t] & (l1 >= -tol) & (l2 >= -tol) & (l3 >= -tol)
        return k, t, inside, l1 * az + l2 * bz + l3 * cz


def check_connector(surf: WalkSurface, cor: CorridorSpec,
                    rooms: Mapping[str, RoomSpec], agent: AgentModel, *,
                    route=None, bridged: Optional[set] = None) -> ConnectorCheck:
    """Walk a Staircase or Bridge along its centreline on the built mesh.

    The walk runs from ``PROFILE_INSET`` inside the from-room's floor, along
    the corridor's route, to the same distance inside the to-room. At each
    point it stands on the floor-wound face (normal up, within the slope cap)
    nearest the floor it stood on before, among the faces near the height the
    spec intends there (within one riser plus the step-up: a lower room's
    floor under a bridge is not this corridor's floor). It records:

    * a **riser** wherever the floor jumps (located exactly by bisection);
      one taller than the step-up fails. On the flight it is "riser too tall";
      at a landing, unless it is the stair's own riser, "gap at landing".
    * a **hole** wherever no floor is underfoot for longer than
      ``adjacency_eps`` (the walk's seam tolerance): "gap at landing" (or
      "gap in flight" between two treads; "too steep" when the floor there is
      a face over the slope cap). For a Bridge, a hole or step before or
      after the bridged rooms is "gap at bridge end", over them "gap in bridge
      deck".
    * the **tread** between consecutive risers on the flight; one shorter than
      ``agent.min_tread`` is "tread too short".
    * the **headroom**: the lowest ceiling-wound face over the floor, along the
      corridor (not inside the rooms); under ``agent.player_height`` is "no
      headroom", and so is one under the corridor's height (less
      ``HEAD_TOL``) over a stair's flights and the landings between them,
      walked up or down (a planned stair since step 131, a hand-count one
      since step 137).

    Winding is the floor/ceiling test: the box backend winds floors up and
    ceilings down (the walk surface's standable faces are the floors).
    """
    rooms = rooms or {}
    if route is None:
        route = corridor_route(cor, rooms)
    bridged = set(bridged or ())
    stair = is_staircase(cor)
    kind = "stair" if stair else "bridge"
    hw = cor.width / 2
    # A planned stair is walked along its own path, against its pitch line.
    cor, lay = _planned(cor, rooms) if stair else (cor, None)
    if not stair:
        rise = 0.0
    elif lay is not None:
        rise = lay.plan.riser
    else:
        rise = abs(cor.to_z - cor.from_z) / cor.steps

    # ---- the path: route waypoints, extended into each room ---------------
    if lay is not None:
        walk_pts, _, s_lay = _walk_path(route, lay)
        wps = [np.asarray(p, dtype=np.float64) for p in walk_pts]
    else:
        wps = [np.asarray(p, dtype=np.float64) for p in route.waypoints]

    def _unit(d):
        n = float(np.hypot(d[0], d[1]))
        return d / n if n > 1e-9 else None

    d0 = next((u for u in (_unit(wps[i] - wps[i + 1])
                           for i in range(len(wps) - 1)) if u is not None), None)
    d1 = next((u for u in (_unit(wps[i + 1] - wps[i])
                           for i in reversed(range(len(wps) - 1))) if u is not None),
              None)
    if d0 is None or d1 is None:
        return ConnectorCheck(cor.id, kind, False,
                              "gap at landing: corridor has no length")
    pts = [wps[0] + d0 * PROFILE_INSET] + wps + [wps[-1] + d1 * PROFILE_INSET]
    seg = np.array([float(np.hypot(*(pts[i + 1] - pts[i])))
                    for i in range(len(pts) - 1)])
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = float(cum[-1])
    pts_a = np.array(pts)

    def point_at(s):
        s = np.atleast_1d(np.asarray(s, dtype=np.float64))
        i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(seg) - 1)
        t = np.where(seg[i] > 1e-12, (s - cum[i]) / np.where(seg[i] > 1e-12,
                                                            seg[i], 1.0), 0.0)
        return pts_a[i] + (pts_a[i + 1] - pts_a[i]) * t[:, None]

    # Arc position of waypoint k is cum[k + 1] (pts[0] is the room inset).
    if lay is not None:
        # The flights run from the profile's first rise to its last.
        s0 = float(cum[1]) + s_lay
        f0 = s0 + lay.profile[1][0]
        f1 = s0 + lay.profile[-2][0]
    else:
        carry = _resolve_carry(route)
        span = _built_leg(route, carry, hw, abs(cor.to_z - cor.from_z) > 0.01)
        if span is None:
            f0 = f1 = float(cum[carry + 1])
        else:
            f0 = float(cum[carry + 1]) + span[0]
            f1 = float(cum[carry + 1]) + span[1]

    def expected_z(s):
        s = np.asarray(s, dtype=np.float64)
        if lay is not None:
            return _profile_z(lay, s - s0)
        if f1 - f0 <= 1e-9:
            return np.where(s <= f0, cor.from_z, cor.to_z)
        t = np.clip((s - f0) / (f1 - f0), 0.0, 1.0)
        return cor.from_z + (cor.to_z - cor.from_z) * t

    band = rise + agent.max_step_up + 1e-6
    # The window ``pairs`` may drop floors outside of: past the band by more than the
    # rounding of ``|z - zexp|`` (step 153).
    wide = band + 1e-6 * (1.0 + band)
    slope_rate = math.tan(math.radians(agent.walkable_slope_deg))

    # ---- the faces near the path -------------------------------------------
    margin = hw + agent.adjacency_eps + 1.0
    pmin = pts_a.min(axis=0) - margin
    pmax = pts_a.max(axis=0) + margin
    if len(surf.faces):
        # A face's box misses the path's box when all three corners lie past one of
        # its sides (step 127: one flag per vertex, not every face's corners and box).
        V = surf.verts
        u8 = np.uint8
        side = ((V[:, 0] < pmin[0]).astype(u8) | ((V[:, 0] > pmax[0]).astype(u8) << 1)
                | ((V[:, 1] < pmin[1]).astype(u8) << 2) | ((V[:, 1] > pmax[1]).astype(u8) << 3))
        c = side[surf.faces]
        near = ((c[:, 0] & c[:, 1] & c[:, 2]) == 0) & _solid(surf)
    else:
        near = np.zeros(0, bool)
    nz = surf.normals[:, 2] if len(surf.faces) else np.zeros(0)
    # Floor by slope alone: the walk surface leaves out a floor under a low ceiling (step 83),
    # and this walk judges a flight's headroom itself ("no headroom").
    up = nz >= agent.min_up_normal
    floor_m = near & up & (nz > 1e-9)
    steep_m = near & ~up & (nz > 1e-6)
    ceil_m = near & (nz < -1e-6)

    def tris(m: np.ndarray) -> np.ndarray:
        return surf.verts[surf.faces[m]] if len(surf.faces) else np.zeros((0, 3, 3))

    T_floor = tris(floor_m)
    T_steep = tris(steep_m)
    T_ceil = tris(ceil_m)

    floor_grid = _TriBuckets(T_floor)

    def edges(asks: List[Tuple[float, float, float]]) -> List[float]:
        """Bisect the edge of the surface holding (s_in, z_ref) for each ask
        (s_in, s_out, z_ref): ``s_in`` is on it, ``s_out`` is not. Returns the last
        position still on it, per ask. Every ask's 40 halvings run side by side
        (step 127); each judges its midpoint ``m`` as the walk did one point at a
        time, by the same arithmetic: a floor in the band at ``m`` within the slope's
        reach of ``z_ref``, ``|z - z_ref| <= slope_rate * |m - s_in| + 1e-3``."""
        if not asks:
            return []
        s_in, hi, z_ref = (np.array(c, dtype=np.float64) for c in zip(*asks))
        lo = s_in.copy()
        for _ in range(40):
            m = (lo + hi) / 2
            on = np.zeros(len(m), bool)
            if len(T_floor):
                ez = expected_z(m)
                k, _t, ins, z = floor_grid.pairs(point_at(m), ez - wide, ez + wide)
                ok = ins & (np.abs(z - ez[k]) <= band)
                ok &= np.abs(z - z_ref[k]) <= slope_rate * np.abs(m - s_in)[k] + 1e-3
                on[k[ok]] = True
            lo = np.where(on, m, lo)
            hi = np.where(on, hi, m)
        return lo.tolist()

    # ---- sample the floor along the path -----------------------------------
    ds = PROFILE_STEP
    if lay is not None:
        ds = max(0.01, min(ds, lay.plan.tread / 4))
    elif stair and f1 - f0 > 1e-9:
        ds = max(0.01, min(ds, (f1 - f0) / cor.steps / 4))
    S = np.linspace(0.0, total, max(2, int(math.ceil(total / ds)) + 1))
    ds = float(S[1] - S[0])
    jump_thr = slope_rate * ds + 1e-3
    zexp = expected_z(S)

    # ``_bary_z`` of every sample against the faces of its grid cell only (the
    # faces it can be inside), as (sample, face) pairs in face order: each
    # sample's floors in the band, and whether a too-steep face is underfoot.
    P_all = point_at(S)
    k, _t, ins, z = floor_grid.pairs(P_all, zexp - wide, zexp + wide)
    m = ins & (np.abs(z - zexp[k]) <= band)
    k, z = k[m], z[m]
    cut = np.searchsorted(k, np.arange(len(S) + 1)).tolist()
    cand_z = z.tolist()
    steep_at = np.zeros(len(S), bool)
    if len(T_steep):
        reach = band + agent.player_height
        reach_w = reach + 1e-6 * (1.0 + reach)
        k, _t, ins, z = _TriBuckets(T_steep).pairs(P_all, zexp - reach_w, zexp + reach_w)
        steep_at[k[ins & (np.abs(z - zexp[k]) <= reach)]] = True
    steep_l = steep_at.tolist()
    S_l, zexp_l = S.tolist(), zexp.tolist()

    # The walk: the floor it stands on at each sample (nearest the last one), and
    # what it met in order. An edge's position is asked for here and bisected
    # after the walk, all at once (``edges``): the walk itself never reads one.
    floor_z = [math.nan] * len(S)
    asks: List[Tuple[float, float, float]] = []
    met: List[tuple] = []

    def ask(s_in: float, s_out: float, z_ref: float) -> int:
        asks.append((s_in, s_out, z_ref))
        return len(asks) - 1

    prev_k: Optional[int] = None                # last sample with floor
    hole_k: Optional[int] = None                # first sample of current hole
    steep_in_hole = False
    for k in range(len(S)):
        c0, c1 = cut[k], cut[k + 1]
        if c0 == c1:
            if hole_k is None:
                hole_k = k
                steep_in_hole = False
            steep_in_hole = steep_in_hole or steep_l[k]
            continue
        if c1 - c0 == 1:
            z = cand_z[c0]
        else:
            # The first of the nearest (``np.argmin``'s pick), in float64 either way.
            ref = floor_z[prev_k] if prev_k is not None else zexp_l[k]
            c = cand_z[c0:c1]
            z = min(c, key=lambda v: abs(v - ref))
        floor_z[k] = z
        if prev_k is None:
            if hole_k is not None:       # no floor where the walk starts
                met.append(("start", ask(S_l[k], S_l[hole_k], z)))
        elif hole_k is not None:
            zl = floor_z[prev_k]
            met.append(("hole", ask(S_l[prev_k], S_l[hole_k], zl), ask(S_l[k], S_l[k - 1], z),
                        z - zl, zl, steep_in_hole))
        else:
            zl = floor_z[prev_k]
            dz = z - zl
            if abs(dz) > jump_thr and abs(dz) >= RISER_MIN:
                met.append(("riser", ask(S_l[prev_k], S_l[k], zl), dz, zl))
        prev_k = k
        hole_k = None
    if hole_k is not None:                       # no floor where the walk ends
        met.append(("end", None if prev_k is None
                    else ask(S_l[prev_k], S_l[hole_k], floor_z[prev_k])))

    at = edges(asks)
    risers: List[Tuple[float, float, float]] = []  # (pos, signed rise, floor before)
    breaks: List[Tuple[str, float, float, str]] = []  # (what, s0, s1, detail)
    for e in met:
        if e[0] == "start":
            right = at[e[1]]
            breaks.append(("hole", 0.0, right, f"{right:.1f}u without floor"))
        elif e[0] == "hole":
            _, li, ri, dz, zl, steep = e
            left, right = at[li], at[ri]
            gap = right - left
            if gap > agent.adjacency_eps:
                what = "steep" if steep else "hole"
                breaks.append((what, left, right,
                               f"{gap:.1f}u without floor"
                               if what == "hole" else
                               f"{gap:.1f}u of floor over the "
                               f"{agent.walkable_slope_deg:.0f}deg cap"))
            elif abs(dz) >= RISER_MIN:
                risers.append(((left + right) / 2, dz, zl))
        elif e[0] == "riser":
            _, pi, dz, zl = e
            risers.append((at[pi], dz, zl))
        else:
            left = 0.0 if e[1] is None else at[e[1]]
            breaks.append(("hole", left, total, f"{total - left:.1f}u without floor"))

    # ---- headroom along the corridor (not inside the rooms) ----------------
    min_head = math.inf
    head_pts = [(s, z) for s, z in zip(S_l, floor_z) if not math.isnan(z)]
    for pos, dz, zl in risers:   # both sides of each riser: a tread's ends
        head_pts.append((pos - 1e-6, zl))
        head_pts.append((pos + 1e-6, zl + dz))
    head_pts = [(s, z) for s, z in head_pts
                if PROFILE_INSET - 1e-9 <= s <= total - PROFILE_INSET + 1e-9]
    head_at = 0.0
    flight_head, flight_at = math.inf, 0.0
    if head_pts and len(T_ceil):
        hs = np.array([p[0] for p in head_pts])
        hz = np.array([p[1] for p in head_pts])
        # The lowest ceiling over each point (of the faces in its grid cell, the
        # only ones it can be under), and the first point where it is lowest.
        k, _t, ins, z = _TriBuckets(T_ceil).pairs(point_at(hs))
        above = ins & (z > hz[k] + 1e-6)
        room = np.full(len(hs), np.inf)
        np.minimum.at(room, k[above], z[above] - hz[k[above]])
        k = int(np.argmin(room))
        if room[k] < min_head:
            min_head = float(room[k])
            head_at = float(hs[k])
        # A stair's flights and the landings between them: the corridor's full
        # height (a planned stair since step 131, a hand-count one since step
        # 137). The level ways in and out keep the player's (a doorway's frame
        # carries its lintel under the corridor's ceiling). A hand-count
        # stair's end risers stand at its leg's ends, where a room's floor or
        # a bend's begins: only its treads are asked, not the floor past them.
        e = 1e-3 if lay is not None else -1e-3
        on = (hs >= f0 - e) & (hs <= f1 + e)
        if stair and on.any():
            j = int(np.flatnonzero(on)[np.argmin(room[on])])
            flight_head, flight_at = float(room[j]), float(hs[j])

    # ---- verdict -------------------------------------------------------------
    failures: List[Tuple[str, str]] = []
    tol = 1e-3
    step = agent.max_step_up
    flight_risers = sorted(p for p, _, _ in risers if f0 - tol <= p <= f1 + tol)
    treads = [float(b - a) for a, b in zip(flight_risers, flight_risers[1:])]

    if stair:
        for pos, dz, _ in risers:
            if abs(dz) <= step:
                continue
            interior = f0 + tol < pos < f1 - tol
            own = abs(abs(dz) - rise) <= LANDING_TOL
            on_flight = f0 - tol <= pos <= f1 + tol
            if interior or (on_flight and own):
                failures.append(("riser too tall",
                                 f"stair step ~{abs(dz):.1f}u exceeds step-up "
                                 f"{step:.1f}u (too tall to climb)"))
            else:
                failures.append(("gap at landing",
                                 f"{abs(dz):.1f}u step at the landing exceeds "
                                 f"step-up {step:.1f}u"))
        for what, s0, s1, detail in breaks:
            if what == "steep":
                failures.append(("too steep", detail))
            elif f0 + tol < s0 and s1 < f1 - tol:
                failures.append(("gap in flight", detail))
            else:
                failures.append(("gap at landing", detail))
        if treads and min(treads) < agent.min_tread:
            failures.append(("tread too short",
                             f"tread {min(treads):.2f}u under "
                             f"{agent.min_tread:.1f}u"))
        classes = STAIR_FAILURES
    else:
        inb = []
        for rid in bridged:
            r = rooms.get(rid)
            if r is None:
                continue
            (x0, y0, _), (x1, y1, _) = r.bounds
            P = point_at(S)
            m = ((P[:, 0] >= x0) & (P[:, 0] <= x1) &
                 (P[:, 1] >= y0) & (P[:, 1] <= y1))
            if m.any():
                inb.extend([float(S[m].min()), float(S[m].max())])
        b0, b1 = (min(inb), max(inb)) if inb else (f0, f1)

        def where(s0, s1):
            if s1 <= b0:
                return "gap at bridge end", f" ({cor.from_room} end)"
            if s0 >= b1:
                return "gap at bridge end", f" ({cor.to_room} end)"
            return "gap in bridge deck", ""

        for pos, dz, _ in risers:
            if abs(dz) > step:
                cls, at = where(pos, pos)
                failures.append((cls, f"{abs(dz):.1f}u step exceeds step-up "
                                      f"{step:.1f}u{at}"))
        for what, s0, s1, detail in breaks:
            if what == "steep":
                failures.append(("bridge deck too steep", detail))
            else:
                cls, at = where(s0, s1)
                failures.append((cls, detail + at))
        classes = BRIDGE_FAILURES

    if min_head < agent.player_height:
        failures.append(("no headroom",
                         f"{min_head:.1f}u over the floor at {head_at:.1f}u "
                         f"along, under player height "
                         f"{agent.player_height:.0f}u"))
    elif flight_head < cor.height - HEAD_TOL:
        # A stair is built a corridor's height tall over every tread and
        # landing, walked up or down (S-131-Req-2, S-137-Req-1).
        failures.append(("no headroom",
                         f"{flight_head:.1f}u over the stair at {flight_at:.1f}u "
                         f"along, under the corridor's height "
                         f"{cor.height:.1f}u"))

    reason = _order(failures, classes)
    return ConnectorCheck(cor.id, kind, not failures, reason,
                          risers=[dz for _, dz, _ in sorted(risers)],
                          treads=treads, min_headroom=min_head)


def classify_corridor(corr: CorridorSpec, agent: AgentModel,
                      rooms: Optional[Mapping[str, RoomSpec]] = None
                      ) -> Tuple[bool, str]:
    """
    Judge a corridor's intended geometry against the agent, from the spec alone.

    Returns (walkable, reason). This is the "why" oracle: when a room is
    unreachable and the corridor that should serve it is itself a cliff ramp or
    an oversized staircase, we can name that precisely instead of a generic gap.
    A flat/shallow corridor returns walkable=True (so the break is elsewhere —
    a true mesh disconnect).

    A Staircase (``steps > 0``) is judged as the builder will make it, the
    verdict ``check_connector`` reaches on the built mesh: "riser too tall"
    (riser over the step-up), "tread too short" (built flight / steps under
    ``agent.min_tread``), "no headroom" (the corridor's height, which every
    stair has over each tread walked either way since step 137, under the
    player's height) and, given
    ``rooms``, "gap at landing" (a doorway off its room's wall, or a floor step
    onto the room over the step-up). Each class is listed once, in
    ``STAIR_FAILURES`` order. Without ``rooms`` the route is planned from the
    endpoints alone, as the builder does for a corridor naming no rooms.
    """
    dz = abs(corr.to_z - corr.from_z)
    run = math.hypot(corr.to_x - corr.from_x, corr.to_y - corr.from_y)
    if dz < 1e-3:
        return True, "flat"
    if is_staircase(corr):
        judged, lay = _planned(corr, rooms)
        step = lay.plan.riser if lay is not None else dz / judged.steps
        failures = _stair_failures_spec(corr, agent, rooms)
        if failures:
            return False, _order(failures, STAIR_FAILURES)
        return True, f"stairs ~{step:.1f}u/step"
    # Ramp: slope angle vs the walkable cap.
    slope = math.degrees(math.atan2(dz, max(run, 1e-6)))
    if slope > agent.walkable_slope_deg:
        return False, (f"ramp {slope:.0f}deg exceeds walkable cap "
                       f"{agent.walkable_slope_deg:.0f}deg (cliff ramp)")
    return True, f"ramp {slope:.0f}deg"


def _diagnose_via_graph(room_id: str, spec: ZoneSpec, agent: AgentModel,
                        reachable_room_ids: set) -> Optional[str]:
    """
    Use the corridor graph to name the offending corridor for an unreachable
    room: find a corridor joining this room to an already-reachable room and, if
    that corridor's own geometry is unwalkable, report it (cliff ramp / oversized
    step). Returns None if the graph doesn't explain it (then fall back to the
    mesh-geometry guess).
    """
    best: Optional[str] = None
    rooms = {r.id: r for r in spec.rooms}
    for c in spec.corridors:
        ends = {c.from_room, c.to_room}
        if room_id not in ends:
            continue
        other = (ends - {room_id}).pop() if len(ends) == 2 else ""
        # Rooms only matter to a staircase's landings; a ramp or flat
        # corridor's verdict is the historic one.
        walkable, why = classify_corridor(c, agent, rooms)
        if not walkable:
            via = f" (reachable from {other})" if other in reachable_room_ids else ""
            return f"{c.id} {c.from_room}->{c.to_room}: {why}{via}"
        if other in reachable_room_ids and best is None:
            # A walkable corridor from a reachable room that still didn't connect
            # on the mesh: the mesh join is broken (misaligned opening / gap).
            best = (f"{c.id} from reachable {other} is nominally walkable ({why}) "
                    f"but its mesh opening doesn't meet {room_id} "
                    f"(misaligned/detached corridor)")
    return best


def _diagnose_unreachable(surf: WalkSurface, agent: AgentModel,
                          room_faces: np.ndarray, reachable: set) -> str:
    """
    Best-effort reason why a room's floor couldn't be reached.

    Looks at the room's floor faces and the nearest reachable face to guess the
    failure class: a too-steep ramp between them (cliff), a vertical gap beyond
    step-up (oversized stair / drop), or no nearby walkable surface at all
    (sealed room / disconnected corridor / floating geometry).
    """
    if len(room_faces) == 0:
        return "no standable floor in room footprint (sealed, floating, or steep floor)"

    reachable_idx = np.array(sorted(reachable), dtype=np.int64)
    if len(reachable_idx) == 0:
        return "nothing reachable from safe point (entrance not on walkable floor?)"

    room_cen = surf.centroids[room_faces]
    reach_cen = surf.centroids[reachable_idx]

    # Nearest reachable face to any room floor face (XY distance).
    best_xy = float("inf")
    best_dz = 0.0
    for rc in room_cen:
        dxy = np.linalg.norm(reach_cen[:, :2] - rc[:2], axis=1)
        k = int(np.argmin(dxy))
        if dxy[k] < best_xy:
            best_xy = float(dxy[k])
            best_dz = float(abs(reach_cen[k, 2] - rc[2]))

    if best_xy <= agent.adjacency_eps + 4.0 and best_dz > agent.max_step_up:
        return (f"vertical gap ~{best_dz:.1f}u to nearest walkable surface "
                f"exceeds step-up {agent.max_step_up:.1f}u "
                f"(oversized stair step or drop)")
    if best_xy <= 40.0 and best_dz > agent.max_step_up:
        return (f"nearest walkable surface is {best_xy:.0f}u away and "
                f"{best_dz:.1f}u higher/lower (unwalkable ramp/cliff or step gap)")
    return (f"nearest walkable surface is {best_xy:.0f}u away in XY "
            f"(disconnected corridor or gap in the mesh)")


# ---------------------------------------------------------------------------
# Top-level validation
# ---------------------------------------------------------------------------

#: A room the agent reaches only by falling, from which no climax can be reached (step 457;
#: with no climax in the zone, no way back to the entrance).
TRAPPED = "trapped: reached only by a drop, no way on to a climax or back to the entrance"


def mesh_print(mesh: ColumnMesh) -> bytes:
    """A digest of all the walk reads from a mesh: every vertex's place, and every triangle's
    corners, whether it is solid, and its material's name (which tells a hidden wall from a
    plain one). The names are digested, not their places in the mesh's list."""
    h = hashlib.blake2b(digest_size=16)
    for k in ("x", "y", "z"):
        h.update((mesh.column(k).astype(np.float32) + np.float32(0)).tobytes())   # -0.0 is 0.0
    for k in ("v1", "v2", "v3"):
        h.update(mesh.column(k).astype(np.int64).tobytes())
    h.update((mesh.column("flags").astype(np.int64) & 1).tobytes())
    names = [m.name for m in mesh.materials]
    order = {n: i for i, n in enumerate(sorted(set(names)))}
    # The last slot is a triangle's with no material, -1.
    slot = np.array([order[n] for n in names] + [-1], dtype=np.int64)
    h.update(slot[mesh.column("material").astype(np.int64)].tobytes())
    h.update("\0".join(order).encode("utf-8"))
    return h.digest()


@dataclass
class Shell:
    """The part of the room gate the mesh alone decides (partial-rebuild Req 4.2): the walk
    surface, the faces reached from the entrance, the seed face, every room's reachability,
    the outline checks, the corridor results and the mesh's collidable triangles. Props
    change none of it (the TER is the same whatever the Props), so a kept ``Shell`` judges a
    new set of Props with :func:`report_with_props` alone.

    :func:`shell_report` makes one; :func:`validate` is ``report_with_props(shell_report(...))``.
    The lists here are the shell's own: ``report_with_props`` hands out copies."""
    zone_name: str
    agent: AgentModel
    surface: "WalkSurface" = field(repr=False)
    seed_face: Optional[int] = None
    reachable: frozenset = field(default=frozenset(), repr=False)
    total_rooms: int = 0
    reachable_rooms: int = 0
    rooms: List[RoomResult] = field(default_factory=list)
    outlines: List[OutlineResult] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    checked_corridors: bool = False
    corridors: List[CorridorResult] = field(default_factory=list)
    conflicts: List[Tuple[str, str]] = field(default_factory=list)
    # The walk surface's one-way drops (``find_drops``): upper face -> lower faces.
    drops: Dict[int, List[int]] = field(default_factory=dict, repr=False)
    # The walk surface's two-way swims through water (``find_swims``): face -> faces.
    swims: Dict[int, List[int]] = field(default_factory=dict, repr=False)
    # The walk surface's two-way climbs up placed ladders (``find_climbs``): face -> faces,
    # and the placed ladders they were read from (``ladders_key``).
    climbs: Dict[int, List[int]] = field(default_factory=dict, repr=False)
    ladders: tuple = field(default=(), repr=False)
    # The mesh this shell was made from, kept until ``mesh`` is first read (the
    # collidable triangles are only needed when there are placed models).
    ter: Optional[ColumnMesh] = field(default=None, repr=False)
    # What a caller files the shell under when it keeps it (``generators.rebuild``).
    key: Optional[object] = field(default=None, repr=False)
    # Set once a player was found unable to see out of this mesh (``analyzer.closed``), so a
    # partial rebuild of the same mesh doesn't look again.
    closed_judged: bool = False
    _mesh: Optional[np.ndarray] = field(default=None, repr=False)
    _print: Optional[bytes] = field(default=None, repr=False)

    @property
    def mesh(self) -> np.ndarray:
        """The mesh's own collidable triangles (T, 3, 3), ``footprints.collidable_triangles``."""
        if self._mesh is None:
            from analyzer.footprints import collidable_triangles
            self._mesh = collidable_triangles(self.ter)
            self._print = mesh_print(self.ter)
            self.ter = None
        return self._mesh

    def is_of(self, mesh: ColumnMesh) -> bool:
        """Whether this shell was made from ``mesh``: the same :func:`mesh_print`. A shell stands
        in for the walk of the mesh judged, so it must be that mesh's in all the walk reads."""
        self.mesh  # noqa: B018 - the property fills ``_print``
        return self._print == mesh_print(mesh)

    def keep(self) -> "Shell":
        """This shell made ready to be kept across builds: its mesh triangles drawn now and
        the TER let go (it holds a Python object per vertex and polygon)."""
        self.mesh  # noqa: B018 - the property fills ``_mesh``
        return self

    def nbytes(self) -> int:
        """About how much memory the shell holds: its arrays, the adjacency lists and the
        reached set (ints and list slots at CPython's sizes; small ints are shared, so this
        is an upper bound)."""
        surf = self.surface
        arrays = sum(a.nbytes for a in (surf.verts, surf.faces, surf.normals,
                                         surf.centroids, surf.standable, surf.component))
        adj = sys.getsizeof(surf.adjacency) + sum(
            sys.getsizeof(v) + 28 * (len(v) + 1) for v in surf.adjacency.values())
        reached = sys.getsizeof(self.reachable) + 28 * len(self.reachable)
        mesh = self._mesh.nbytes if self._mesh is not None else 0
        return int(arrays + adj + reached + mesh)


def shell_report(ter: ColumnMesh, spec: ZoneSpec, agent: Optional[AgentModel] = None,
                 check_corridors: bool = False, *, zone_name: str = "",
                 bowl: Optional[BowlGateParams] = None, floor_only: bool = False,
                 ladders: Sequence["Placed"] = ()) -> Shell:
    """The room gate on ``ter`` without the placed models (:class:`Shell`): what
    :func:`validate` computes before it judges the Props, in the same order. ``ladders``: the
    placed objects the climbs are proven by (:func:`find_climbs`; any placed list, only its
    ladders are read): with none, no ladder is climbed. ``floor_only``:
    only the walk surface, its seed face and the faces reached (what judging Props reads,
    ``footprints.check_room_props``), without the rooms' and corridors' verdicts (S-112-Req-1:
    the room view's floor-cut check)."""
    agent = agent or AgentModel()
    surf = build_walk_surface(ter, agent, spec=spec)
    shell = Shell(zone_name=zone_name, agent=agent, surface=surf,
                  total_rooms=len(spec.rooms), ter=ter)

    # Flood seed. The dungeon/city path (``bowl is None``) uses the spec's safe
    # point EXACTLY as before — no behaviour change. A wilderness build may hand
    # the bowl gate a Spawn point to seed from instead; when it doesn't, the
    # safe point is used, so even a supplied ``bowl`` without a spawn_point keeps
    # the historic seed.
    if bowl is not None and bowl.spawn_point is not None:
        safe = np.array(bowl.spawn_point, dtype=np.float64)
    else:
        safe = np.array(spec.safe_point, dtype=np.float64)
    # XY search radius for the start face: generous so a safe point placed at the
    # entrance room centre still lands on its floor.
    seed_face = _nearest_standable_face(surf, safe, xy_radius=400.0)
    shell.seed_face = seed_face
    if seed_face is None:
        shell.notes.append("no standable face anywhere in the mesh")
        for room in spec.rooms:
            shell.rooms.append(RoomResult(room.id, room.role, False, 0, 0,
                                          "mesh has no walkable surface"))
        if check_corridors:
            shell.checked_corridors = True
            for cor in spec.corridors:
                shell.corridors.append(CorridorResult(
                    cor.id, cor.from_room, cor.to_room, False,
                    "no floor in from_room"))
        return shell

    # Reachable means reached and not trapped (step 457): the faces the agent reaches
    # from the entrance and can go on from to a climax (with no climax, come back from),
    # over the walk and the one-way drops.
    # ``forward`` adds the faces reached only by falling. With no drop both are the
    # undirected flood, as before step 31.
    # Swims (step 38) are two-way links through the spec's water volumes, read with the
    # drops: with none, the links are the drops alone.
    flooded = flood_reachable(surf, seed_face)
    drops = find_drops(surf, agent)
    shell.drops = drops
    swims = find_swims(surf, agent, water_volumes(spec))
    shell.swims = swims
    shell.ladders = ladders_key(ladders)
    climbs = find_climbs(surf, agent, spec, ladders)
    shell.climbs = climbs
    links = merge_links(drops, swims, climbs)
    floors = _RoomFloors(surf, spec.rooms)
    # The climax rooms' floors, where the one-way rule's backward flood starts (step 457).
    climax_faces = ([int(f) for r in spec.rooms if r.role == "climax" for f in floors(r)]
                    if links else [])
    reachable, forward = directed_reach(surf, seed_face, links, flooded, climax_faces)
    shell.reachable = frozenset(reachable)
    if floor_only:
        return shell

    # First pass: determine reachability per room (needed before graph diagnosis,
    # which asks "is this unreachable room adjacent to a reachable one?").
    room_faces_by_id: Dict[str, np.ndarray] = {}
    reached_by_id: Dict[str, List[int]] = {}
    for room in spec.rooms:
        rf = floors(room)
        room_faces_by_id[room.id] = rf
        reached_by_id[room.id] = [int(f) for f in rf if int(f) in reachable]
    reachable_room_ids = {rid for rid, rl in reached_by_id.items() if rl}

    for room in spec.rooms:
        room_faces = room_faces_by_id[room.id]
        reached_here = reached_by_id[room.id]
        is_reachable = len(reached_here) > 0
        reason = ""
        if not is_reachable:
            # Prefer the corridor-graph explanation (names the offending
            # corridor + the exact failure: cliff ramp / oversized step);
            # fall back to the mesh-geometry guess.
            reason = _diagnose_via_graph(room.id, spec, agent, reachable_room_ids)
            if links and any(int(f) in forward for f in room_faces):
                # Reached by falling, with no way on: its own reason, the
                # corridor graph's explanation (if any) after it.
                reason = TRAPPED + (f" ({reason})" if reason else "")
            if not reason:
                reason = _diagnose_unreachable(surf, agent, room_faces, reachable)
        shell.rooms.append(RoomResult(
            room_id=room.id,
            role=room.role,
            reachable=is_reachable,
            floor_faces=int(len(room_faces)),
            reached_faces=len(reached_here),
            reason=reason,
        ))
        if is_reachable:
            shell.reachable_rooms += 1

    shell.outlines = outline_checks(surf, spec, agent, floors=floors)

    if check_corridors:
        shell.checked_corridors = True
        results = corridor_continuity(surf, spec, agent, floors=floors,
                                      climbs=climb_links(surf, agent, spec, ladders))
        conflicts = corridor_conflicts(surf, spec, agent)
        shell.conflicts = conflicts
        # Attach the conflict reason to each corridor in a conflicting pair
        # (design decision 16). A corridor can already carry a continuity reason;
        # the conflict reason only replaces an empty one so continuity diagnoses
        # aren't lost. ``corridors_passed`` fails on either count regardless.
        conflict_partner: Dict[str, str] = {}
        for ci, cj in conflicts:
            conflict_partner.setdefault(ci, cj)
            conflict_partner.setdefault(cj, ci)
        for cr in results:
            if cr.corridor_id in conflict_partner and not cr.reason:
                cr.reason = f"conflicts with corridor {conflict_partner[cr.corridor_id]}"
        shell.corridors = results

    return shell


def report_with_props(shell: Shell, spec: ZoneSpec, placed: Sequence["Placed"], *,
                      zone_name: Optional[str] = None) -> TraversalReport:
    """``shell``'s verdict with ``placed`` judged against it
    (``analyzer.footprints.check_room_props``), as the :class:`TraversalReport`
    :func:`validate` returns: each Prop failure is one more failed entry in
    ``report.outlines``. The shell is not changed; with no seed face (no walkable
    surface) the Props aren't judged, as before. ``zone_name`` names the report
    (default the shell's: a kept shell may come from another zone with the same TER)."""
    surf = shell.surface
    report = TraversalReport(
        zone_name=shell.zone_name if zone_name is None else zone_name,
        agent=shell.agent,
        total_rooms=shell.total_rooms,
        reachable_rooms=shell.reachable_rooms,
        rooms=[replace(r) for r in shell.rooms],
        total_faces=len(surf.faces),
        standable_faces=int(surf.standable.sum()),
        seed_face=shell.seed_face,
        notes=list(shell.notes),
        surface=surf,
        shell=shell,
    )
    if shell.checked_corridors:
        report.checked_corridors = True
        report.corridors = [replace(c) for c in shell.corridors]
        report.conflicts = list(shell.conflicts)
    if shell.seed_face is None:
        return report
    report.reachable_faces = len(shell.reachable)
    report.outlines = [replace(o) for o in shell.outlines]
    if placed:
        from analyzer.footprints import check_room_props

        for f in check_room_props(surf, shell.reachable, spec, placed, shell.mesh,
                                  shell.seed_face, shell.agent):
            report.outlines.append(OutlineResult(f.where or "props", False, str(f)))
    return report


def validate(zone: "Scene | str | Path",
             spec: Optional[ZoneSpec] = None,
             spec_path: Optional[str | Path] = None,
             agent: Optional[AgentModel] = None,
             check_corridors: bool = False,
             *,
             bowl: Optional[BowlGateParams] = None,
             placed: Optional[Sequence["Placed"]] = None) -> TraversalReport:
    """
    Walk the mesh of ``zone`` (a build's scene, or the path of an archive:
    :func:`scene_of`) from the safe point, and report per-room reachability.

    When ``check_corridors`` is True, also fill ``report.corridors`` (per-corridor
    floor continuity, Requirement 5.2) and ``report.conflicts`` (corridor pairs
    that cross too close in Z, design decision 12), and set
    ``report.checked_corridors``. ``report.passed`` keeps its umbrella Req 4.2
    meaning (every room reachable) regardless; ``report.corridors_passed``
    reflects the extra checks (and is ``True`` when they were not run).

    ``bowl`` is the defaulted wilderness bowl-gate parameter set (keyword-only).
    **When it is ``None`` — the dungeon/city path — this function behaves
    EXACTLY as it always has: the Spawn flood seeds from the spec's safe point,
    reachability is reported over the whole walk surface, and the returned
    ``TraversalReport`` is unchanged (no regression).** When supplied, it carries
    the playable mask, the exterior off-map bands, and an optional Spawn-point
    override that the bowl invariant (task 10.2) consumes; task 10.1 only threads
    the parameters through (flood seed + the reachable set are exposed on the
    report for 10.2 to test) and does not yet compute a bowl pass/fail verdict.

    Placed models (room-decor task 5): the objects standing in the zone, or
    ``placed`` when given, are judged from their own collidable triangles as
    obstacles beside the mesh's (``analyzer.footprints.check_room_props``).
    Each failure is one more failed entry in ``report.outlines``, its
    ``room_id`` the room it's in. With no placed model in the room graph the
    report is exactly what it was without this check.

    It is :func:`shell_report` (the mesh's part) then :func:`report_with_props` (the
    Props' part); a partial rebuild keeps the shell and runs the second alone.
    """
    agent = agent or AgentModel()
    scene = scene_of(zone)

    if spec is None:
        if spec_path is None:
            # Default: sibling <zone>.json next to the .eqg
            if isinstance(zone, Scene):
                raise ValueError("a scene needs its spec handed over with it")
            spec_path = Path(zone).with_suffix(".json")
        spec_path = Path(spec_path)
        if not spec_path.exists():
            raise ValueError(
                f"Room-graph spec not found: {spec_path}. Pass --spec explicitly."
            )
        spec = ZoneSpec.load(spec_path)

    if placed is None:
        placed = placed_in(scene)
    shell = shell_report(ShippedMesh(scene.world), spec, agent, check_corridors, zone_name=scene.name, bowl=bowl,
                         ladders=placed)
    return report_with_props(shell, spec, placed or ())


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _resolve_eqg(arg: str, output_dir: str) -> Path:
    """Accept either a path to an .eqg or a bare zone name under the output dir."""
    p = Path(arg)
    if p.suffix.lower() == ".eqg" and p.exists():
        return p
    if p.exists() and p.is_file():
        return p
    cand = Path(output_dir) / f"{arg}.eqg"
    if cand.exists():
        return cand
    # last resort: return the given path so the error message is clear
    return p


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Validate that every room in a generated zone is reachable "
                    "on foot from the safe point, walking the real TER mesh."
    )
    parser.add_argument("zone", help="Path to .eqg, or a zone name under --output")
    parser.add_argument("--spec", help="Path to the ZoneSpec .json "
                                        "(default: <zone>.json next to the .eqg)")
    parser.add_argument("--output", default="output",
                        help="Output dir to resolve a bare zone name (default: output)")
    parser.add_argument("--slope-cap", type=float, default=40.0,
                        help="Max walkable slope in degrees (default: 40)")
    parser.add_argument("--step-up", type=float, default=3.0,
                        help="Max climbable vertical step in world units (default: 3.0)")
    parser.add_argument("--max-drop", type=float, default=AgentModel().max_drop,
                        help="Deepest fall read as a one-way link, in world units "
                             "(default: 80; 0 switches drops off)")
    parser.add_argument("--check-corridors", action="store_true",
                        help="Also report per-corridor floor continuity and "
                             "corridor-corridor conflicts (Requirement 5.2)")
    args = parser.parse_args()

    eqg = _resolve_eqg(args.zone, args.output)
    agent = AgentModel(walkable_slope_deg=args.slope_cap, max_step_up=args.step_up,
                       max_drop=args.max_drop)

    spec_path = args.spec
    if spec_path is None and eqg.suffix.lower() == ".eqg":
        spec_path = eqg.with_suffix(".json")

    try:
        rep = validate(eqg, spec_path=spec_path, agent=agent,
                       check_corridors=args.check_corridors)
    except Exception as e:  # noqa: BLE001 - CLI boundary, show a clean message
        print(f"error: {e}", file=sys.stderr)
        sys.exit(2)

    print(rep.summary())
    sys.exit(0 if rep.passed else 1)
