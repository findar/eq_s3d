"""
tests/test_properties_mapgeom.py
--------------------------------
Property tests for the outline extractor and depth bands
(``generators/mapgeom.py``) on synthetic slab worlds, where the true outline is
known by construction.

Design reference: ``docs/pillars/P-4-true-layout/slices/S-1b-true-layout-artifacts/design.md``,
"Correctness Properties" 1-7 and "Testing Strategy". Properties 2 and 3 also
draw real box builds (dungeon and city) in the same ``@given``, weighted so the
build count stays inside the build budget; Property 3 also draws wilderness
builds (the terrain border plus slope breaks over 40 degrees). Property 1 runs
on builds only. Those three tests build zones, so they carry the ``slow``
marker.

Box builds assert no depth-band count: they have real stacked floors until the
corridors-inside-rooms layout fix (spec task 14), which owns that check.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import numpy as np
import pytest
from hypothesis import HealthCheck, example, given, settings
from hypothesis import strategies as st

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, flood_reachable, seed_face_for
from core.ter import Polygon, TerFile, Vertex
from generators.mapgeom import (
    EmptyFloorRegion,
    FloorSet,
    MAX_BANDS,
    depth_bands,
    extract_outline,
    floor_faces,
    outline_summary,
)
from tests.pbt_helpers import (
    build_raw,
    build_settings,
    clear_advisory,
    doorway_spans,
    floor_boundary_samples,
    fresh_dir,
    on_floor_boundary,
    reference_bands,
    scaled,
)
from tests.strategies import (
    box_zone_types,
    room_counts_wide,
    seeds,
    slab_worlds,
    stacked_worlds,
    verticality_all,
)


def _synthetic_settings(n: int = 100) -> settings:
    return settings(
        max_examples=scaled(n),
        deadline=None,
        suppress_health_check=[HealthCheck.too_slow, HealthCheck.data_too_large],
    )


# ---------------------------------------------------------------------------
# Box builds
# ---------------------------------------------------------------------------

#: Built TERs by case, shared by Properties 1-3 on one worker (a build is the
#: expensive part; the same pinned seeds are drawn by all three).
_BUILDS: dict = {}


def _plan_spec(zone_type: str, rooms: int, seed: int, verticality: str,
               edges: tuple = ()):
    plan = ZonePlan(name="mapgeom", zone_type=zone_type, room_count=rooms, walls="built",
                    verticality=verticality, elevation=verticality != "flat")
    return plan_to_spec(plan, seed=seed, edges=dict(edges) or None)


def _build_ter(spec) -> bytes:
    with fresh_dir() as out:
        _result, ter_bytes, _zon = build_raw(spec, out)
    return ter_bytes


@dataclass(frozen=True)
class BoxBuild:
    """A box build drawn by its plan parameters, built on first use. Quacks
    like a synthetic world for the oracles (``ter``, ``safe_point``)."""
    zone_type: str
    rooms: int
    seed: int
    verticality: str

    def _built(self):
        key = (self.zone_type, self.rooms, self.seed, self.verticality)
        if key not in _BUILDS:
            spec = _plan_spec(*key)
            _BUILDS[key] = (spec, _build_ter(spec))
        return _BUILDS[key]

    @property
    def spec(self):
        return self._built()[0]

    @property
    def ter_bytes(self) -> bytes:
        return self._built()[1]

    @property
    def ter(self) -> TerFile:
        return TerFile.from_bytes(self.ter_bytes)

    @property
    def safe_point(self):
        return tuple(self.spec.safe_point)


@st.composite
def box_builds(draw) -> BoxBuild:
    return BoxBuild(draw(box_zone_types), draw(room_counts_wide), draw(seeds),
                    draw(verticality_all))


@dataclass(frozen=True)
class WildBuild(BoxBuild):
    """A wilderness build drawn by seed and Rim edges. Room count and
    verticality don't shape the landscape; they stay fixed."""
    edges: tuple = ()

    def _built(self):
        key = ("wilderness", self.seed, self.edges)
        if key not in _BUILDS:
            spec = _plan_spec("wilderness", 12, self.seed, "moderate", self.edges)
            _BUILDS[key] = (spec, _build_ter(spec))
        return _BUILDS[key]


#: Rim edges from the Step 1 acceptance cases (undeclared sides are mountain):
#: zoneline gaps and river edges open the border into ledges.
_WILD_EDGES = ((), (("N", "zoneline"),), (("E", "river"), ("N", "zoneline")),
               (("S", "river"),))


@st.composite
def wilderness_builds(draw) -> WildBuild:
    return WildBuild("wilderness", 12, draw(seeds), "moderate",
                     draw(st.sampled_from(_WILD_EDGES)))


#: Share of mixed-property examples that are builds: 15 per 100 synthetic, so
#: the build count stays inside the build budget (and scales x5 with the
#: thorough profile like everything else).
_BUILD_SHARE = 15


def worlds_or_builds(wild_share: int = 0):
    """One strategy for the mixed properties; shrinks toward synthetic worlds.
    ``wild_share`` per 100 examples are wilderness builds."""
    box_from = 100 - _BUILD_SHARE
    return st.integers(0, 99).flatmap(
        lambda k: box_builds() if k >= box_from
        else wilderness_builds() if k >= box_from - wild_share
        else slab_worlds())


#: The design's test seeds (finding 5), pinned on every build property.
_PINNED = tuple(BoxBuild("dungeon", 12, s, "moderate")
                for s in (1955208177, 1516796975, 678358326))


def _pinned(f):
    for case in reversed(_PINNED):
        f = example(world=case)(f)
    return f


# ---------------------------------------------------------------------------
# Doorway_Span oracle plumbing
# ---------------------------------------------------------------------------

DOOR_DZ = 3.0      # a span and an outline point meet within the step-up in Z


def _spans(world) -> np.ndarray:
    if not isinstance(world, BoxBuild):
        return np.zeros((0, 2, 3))
    return np.array(doorway_spans(world.spec), dtype=float).reshape(-1, 2, 3)


def _seg_seg_dist2d(P, Q, a, b) -> np.ndarray:
    """XY distance from each segment ``P[i]-Q[i]`` to the one segment ``a-b``."""
    def pt_seg(X, A, B):
        AB = B - A
        L2 = np.maximum(np.einsum("...k,...k->...", AB, AB), 1e-18)
        t = np.clip(np.einsum("...k,...k->...", X - A, AB) / L2, 0.0, 1.0)
        return np.linalg.norm(A + t[..., None] * AB - X, axis=-1)

    def cross(u, v):
        return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]

    d = np.minimum.reduce([pt_seg(P, a, b), pt_seg(Q, a, b),
                           pt_seg(a[None], P, Q), pt_seg(b[None], P, Q)])
    r, s = Q - P, b - a
    den = cross(r, s[None])
    ok = np.abs(den) > 1e-12
    den = np.where(ok, den, 1.0)
    t = cross(a[None] - P, s[None]) / den
    u = cross(a[None] - P, r) / den
    hit = ok & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
    return np.where(hit, 0.0, d)


def _span_crossings(outline, spans: np.ndarray, end_gap: float = 0.1,
                    tol: float = 0.05):
    """Emitted segments that meet a Doorway_Span's interior: within ``tol`` in
    XY of the span shrunk by ``end_gap`` at each side edge, at a height within
    the step-up of the span. Touching only at a side edge is allowed."""
    segs = _segments(outline)
    bad = []
    if len(segs) == 0:
        return bad
    P, Q = segs[:, 0], segs[:, 1]
    for a, b in spans:
        L = np.linalg.norm(b[:2] - a[:2])
        if L <= 2 * end_gap:
            continue
        d = (b[:2] - a[:2]) / L
        a2, b2 = a[:2] + end_gap * d, b[:2] - end_gap * d
        near_z = ((np.minimum(P[:, 2], Q[:, 2]) <= a[2] + DOOR_DZ)
                  & (np.maximum(P[:, 2], Q[:, 2]) >= a[2] - DOOR_DZ))
        dist = _seg_seg_dist2d(P[:, :2], Q[:, :2], a2, b2)
        for i in np.nonzero(near_z & (dist <= tol))[0]:
            bad.append((segs[i].tolist(), (a.tolist(), b.tolist())))
    return bad


def _in_spans(pts: np.ndarray, spans: np.ndarray, tol: float = 0.05) -> np.ndarray:
    """Is each point on a Doorway_Span (XY within ``tol``, Z within the step-up)?"""
    out = np.zeros(len(pts), bool)
    for a, b in spans:
        ab = b[:2] - a[:2]
        t = np.clip((pts[:, :2] - a[:2]) @ ab / max(ab @ ab, 1e-18), 0.0, 1.0)
        d = np.linalg.norm(a[:2] + t[:, None] * ab - pts[:, :2], axis=1)
        out |= (d <= tol) & (np.abs(pts[:, 2] - a[2]) <= DOOR_DZ)
    return out


# ---------------------------------------------------------------------------
# Shared oracle plumbing
# ---------------------------------------------------------------------------

def _region(world, reachable_only: bool = True) -> np.ndarray:
    """The Floor_Region by its definition: signed-normal Floor_Faces, cut to
    the validator's reachable set from the safe point when reachable-only."""
    floor = floor_faces(world.ter)
    if not reachable_only:
        return floor
    surf = build_walk_surface(world.ter, AgentModel())
    # The walk surface appends the floor pieces a low ceiling cuts after the mesh's
    # faces (step 103): the region runs over its faces, the pieces counting as floor.
    floor = np.r_[floor, np.ones(len(surf.faces) - len(floor), bool)]
    reach = np.zeros(len(floor), bool)
    reach[list(flood_reachable(surf, seed_face_for(surf, world.safe_point)))] = True
    return floor & reach


def _segments(outline) -> np.ndarray:
    segs = [(p, q) for pl in outline.polylines for p, q in zip(pl.points, pl.points[1:])]
    return np.array(segs, dtype=float).reshape(-1, 2, 3)


def _dist_to_segments(pts: np.ndarray, segs: np.ndarray) -> np.ndarray:
    """Min 3D distance from each point to any segment."""
    if len(segs) == 0:
        return np.full(len(pts), np.inf)
    A, B = segs[:, 0], segs[:, 1]
    AB = B - A
    L2 = np.maximum(np.einsum("ij,ij->i", AB, AB), 1e-18)
    out = np.empty(len(pts))
    for s in range(0, len(pts), 256):
        q = pts[s:s + 256, None, :]
        t = np.clip(np.einsum("nsk,sk->ns", q - A, AB) / L2, 0.0, 1.0)
        d = np.linalg.norm(A + t[..., None] * AB - q, axis=2)
        out[s:s + 256] = d.min(axis=1)
    return out


def _segment_samples(outline, spacing: float = 1.0) -> np.ndarray:
    pts = []
    for pl in outline.polylines:
        for p, q in zip(pl.points, pl.points[1:]):
            p, q = np.array(p), np.array(q)
            n = max(1, int(math.ceil(np.linalg.norm(q - p) / spacing)))
            for k in range(n + 1):
                pts.append(p + (q - p) * (k / n))
    return np.array(pts, dtype=float).reshape(-1, 3)


def _covered_fraction(world, region, outline, spans=None) -> float:
    """Share of the Floor_Boundary length outside Doorway_Spans that lies
    within 0.05 u of an emitted segment."""
    pts, w, boundary = floor_boundary_samples(world.ter, region, 0.5)
    if spans is not None and len(spans):
        boundary &= ~_in_spans(pts, spans)
    if not boundary.any():
        return 1.0
    near = _dist_to_segments(pts[boundary], _segments(outline)) <= 0.05
    return float(w[boundary][near].sum() / w[boundary].sum())


# ---------------------------------------------------------------------------
# Property 1: the outline is a function of the TER and the safe point
# ---------------------------------------------------------------------------

@pytest.mark.slow
@build_settings(15)
@_pinned
@given(world=box_builds())
def test_outline_function_of_ter(world):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 1: The
    outline is a function of the TER and the safe point (umbrella P21).

    For box builds: extracting from the built TER, from its byte round trip,
    with the validator's walk surface passed in, and from the build of the same
    spec with every Advisory_Data field cleared gives equal outlines. (The
    Pipeline-written SVG clause waits for the post-pass, task 7.)

    Validates: Requirements 1.1
    """
    ter = world.ter
    sp = world.safe_point
    base = extract_outline(ter, sp)
    assert extract_outline(TerFile.from_bytes(ter.to_bytes()), sp) == base
    surf = build_walk_surface(ter, AgentModel())
    assert extract_outline(ter, sp, surface=surf) == base

    cleared = clear_advisory(world.spec)
    ter2 = TerFile.from_bytes(_build_ter(cleared))
    assert extract_outline(ter2, tuple(cleared.safe_point)) == base


# ---------------------------------------------------------------------------
# Property 2: fidelity
# ---------------------------------------------------------------------------

@pytest.mark.slow
@_synthetic_settings()
@_pinned
@given(world=worlds_or_builds())
def test_outline_fidelity(world):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 2: Outline
    fidelity — sound and clear of doorways (umbrella P22).

    For synthetic worlds and box builds: every point of every emitted segment
    lies within 0.05 u of the Floor_Boundary, checked by its definition; for
    builds, no emitted segment meets the interior of a Doorway_Span from
    ``routing.corridor_route`` (touching a side edge is allowed).

    Validates: Requirements 1.2, 1.3, 1.7
    """
    ter = world.ter
    outline = extract_outline(ter, world.safe_point)
    region = _region(world)
    pts = _segment_samples(outline)
    ok = on_floor_boundary(ter, region, pts, tol=0.05)
    assert ok.all(), f"outline points off the Floor_Boundary: {pts[~ok][:5].tolist()}"
    crossings = _span_crossings(outline, _spans(world))
    assert not crossings, f"segments cross a Doorway_Span: {crossings[:3]}"


# ---------------------------------------------------------------------------
# Property 3: completeness
# ---------------------------------------------------------------------------

@pytest.mark.slow
@_synthetic_settings()
@_pinned
@example(world=WildBuild("wilderness", 12, 1955208177, "moderate",
                         (("E", "river"), ("N", "zoneline"))))
@given(world=worlds_or_builds(wild_share=5))
def test_outline_completeness(world):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 3: Outline
    completeness (M2-P1).

    For synthetic worlds, box builds and 5 wilderness builds per 100: of the Floor_Boundary length outside
    Doorway_Spans, sampled every 0.5 u along every Floor_Region edge, at least
    99 % lies within 0.05 u of an emitted segment.

    Validates: Requirements 1.4, 1.7
    """
    outline = extract_outline(world.ter, world.safe_point)
    frac = _covered_fraction(world, _region(world), outline, _spans(world))
    assert frac >= 0.99, f"only {frac:.4f} of the Floor_Boundary is drawn"


# ---------------------------------------------------------------------------
# Property 4: wall / ledge classification
# ---------------------------------------------------------------------------

def _on_wall_base(world, p, q, x) -> bool:
    """Does a wall base run along segment ``p-q`` (collinear) through ``x``?
    A base that only touches the segment at a point does not count."""
    d = (q - p) / np.linalg.norm(q - p)
    for a, b in world.wall_bases:
        a, b = np.array(a, float), np.array(b, float)
        off = lambda v: np.linalg.norm((v - p) - ((v - p) @ d) * d)  # noqa: E731
        if off(a) > 1e-6 or off(b) > 1e-6:
            continue
        ab = b - a
        t = float(np.clip((x - a) @ ab / (ab @ ab), 0.0, 1.0))
        if np.linalg.norm(a + t * ab - x) <= 1e-6:
            return True
    return False


@_synthetic_settings()
@given(world=slab_worlds())
def test_wall_ledge_classification(world):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 4: Wall and
    ledge classification (M2-P2).

    Every emitted polyline on a slab side is ``wall`` exactly where that side
    carries a rising wall quad over its span, and ``ledge`` otherwise. Checked
    at the quarter points of every segment against the recorded wall bases.

    Validates: Requirements 1.5
    """
    outline = extract_outline(world.ter, world.safe_point)
    for pl in outline.polylines:
        for p, q in zip(pl.points, pl.points[1:]):
            p, q = np.array(p), np.array(q)
            for f in (0.25, 0.5, 0.75):
                x = p + f * (q - p)
                expected = "wall" if _on_wall_base(world, p, q, x) else "ledge"
                assert pl.kind == expected, (
                    f"{pl.kind} polyline at {x.tolist()} should be {expected}")


# ---------------------------------------------------------------------------
# Property 5: reachable-only
# ---------------------------------------------------------------------------

@_synthetic_settings()
@given(world=slab_worlds(island=True))
def test_reachable_only(world):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 5:
    Reachable-only selects the walked floor (M2-P3).

    The default outline has no point within 0.05 u of the island's edges; the
    ``reachable_only=False`` outline covers the island's Floor_Boundary by the
    completeness rule; both agree exactly on the reachable part.

    Validates: Requirements 1.6
    """
    reach = extract_outline(world.ter, world.safe_point)
    full = extract_outline(world.ter, world.safe_point, reachable_only=False)

    x0, y0, x1, y1, z = world.slabs[world.island]
    island_edges = np.array([[(x0, y0, z), (x1, y0, z)], [(x1, y0, z), (x1, y1, z)],
                             [(x1, y1, z), (x0, y1, z)], [(x0, y1, z), (x0, y0, z)]], float)
    pts = _segment_samples(reach, spacing=0.25)
    assert (_dist_to_segments(pts, island_edges) > 0.05).all(), "default outline draws the island"

    # The island's own boundary is drawn in the all-floor outline.
    floor = floor_faces(world.ter)
    ipts, w, boundary = floor_boundary_samples(world.ter, floor, 0.5)
    on_island = _dist_to_segments(ipts, island_edges) <= 1e-6
    sel = boundary & on_island
    assert sel.any()
    near = _dist_to_segments(ipts[sel], _segments(full)) <= 0.05
    assert w[sel][near].sum() >= 0.99 * w[sel].sum()

    # Exact agreement on the reachable part: every default polyline appears
    # unchanged in the all-floor outline, and every extra one lies on floor the
    # walk does not reach.
    full_set = set(full.polylines)
    assert all(p in full_set for p in reach.polylines)
    region = _region(world)
    unreached = floor & ~region
    extra = [p for p in full.polylines if p not in set(reach.polylines)]
    if extra:
        tris = np.array([[(v.x, v.y, v.z) for v in (world.ter.vertices[f.v1],
                                                   world.ter.vertices[f.v2],
                                                   world.ter.vertices[f.v3])]
                         for f in world.ter.polygons])[unreached]
        edges = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
        for pl in extra:
            d = _dist_to_segments(np.array(pl.points), edges)
            assert (d <= 0.05).all(), f"extra polyline {pl.points[:3]} is not on unreached floor"


# ---------------------------------------------------------------------------
# Property 6: canonical outline
# ---------------------------------------------------------------------------

def _scramble(ter: TerFile, rnd: random.Random) -> TerFile:
    """Shuffle face order, rotate each face's vertices, renumber vertices."""
    perm = list(range(len(ter.vertices)))
    rnd.shuffle(perm)                       # new index of old vertex i = perm[i]
    verts = [None] * len(perm)
    for old, new in enumerate(perm):
        v = ter.vertices[old]
        verts[new] = Vertex(x=v.x, y=v.y, z=v.z)
    polys = []
    for p in ter.polygons:
        ids = [perm[p.v1], perm[p.v2], perm[p.v3]]
        r = rnd.randrange(3)
        ids = ids[r:] + ids[:r]
        polys.append(Polygon(v1=ids[0], v2=ids[1], v3=ids[2], material=p.material, flags=p.flags))
    rnd.shuffle(polys)
    return TerFile(name=ter.name, vertices=verts, polygons=polys)


@_synthetic_settings()
@given(world=slab_worlds(), salt=st.integers(0, 2**32 - 1))
def test_canonical_outline(world, salt):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 6: Canonical
    outline (M2-P4).

    Shuffling faces, rotating each face's vertex order and renumbering vertices
    leaves the outline unchanged (the seed face is compared by its corners, the
    one field that is an index into the TER), and every polyline has at least 2
    points with consecutive points at least 0.01 u apart.

    Validates: Requirements 1.8
    """
    a = extract_outline(world.ter, world.safe_point)
    scrambled = _scramble(world.ter, random.Random(salt))
    b = extract_outline(scrambled, world.safe_point)
    assert a.polylines == b.polylines
    assert a.bands == b.bands
    assert a.bounds == b.bounds
    assert a.reachable_only == b.reachable_only

    def corners(ter, f):
        p = ter.polygons[f]
        return sorted((v.x, v.y, v.z) for v in (ter.vertices[p.v1], ter.vertices[p.v2],
                                                 ter.vertices[p.v3]))
    seed_z = lambda ter, f: corners(ter, f)[0][2]  # noqa: E731
    # Ties between the two triangles of slab 0 under the safe point may pick
    # either; both are the same floor.
    assert seed_z(world.ter, a.seed_face) == seed_z(scrambled, b.seed_face)

    for pl in a.polylines:
        assert len(pl.points) >= 2
        for p, q in zip(pl.points, pl.points[1:]):
            assert math.dist(p, q) >= 0.01


def test_canonical_outline_at_exact_limits_and_stacked_floors():
    """The thorough profile's failing world (2026-11-17), as plain quads.

    A floor exactly 2 u (``adjacency_eps``) and 3 u (``max_step_up``) from the safe
    floor joined it or not by rounding that followed the face order, and a slab
    stacked three times left a stray 0.5 u ledge on its diagonal.
    """
    slabs = [(0, 0, 10, 1, 7), (0, -1, 10, 0, 7), (-12, -1, -11, 0, 6),
             (-12, -10, -11, -1, 10), (0, 1, 10, 2, 7), (0, 1, 10, 2, 7),
             (-11, -7, 1, -3, 10), (0, 1, 10, 2, 7)]
    verts, polys = [], []
    for x0, y0, x1, y1, z in slabs:
        b = len(verts)
        verts += [Vertex(x=float(x), y=float(y), z=float(z))
                  for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        polys += [Polygon(v1=b, v2=b + 1, v3=b + 2, material=0, flags=0),
                  Polygon(v1=b, v2=b + 2, v3=b + 3, material=0, flags=0)]
    ter = TerFile(name="synthetic", vertices=verts, polygons=polys)
    safe = (5.0, 0.5, 7.25)
    a = extract_outline(ter, safe)
    for salt in range(8):
        assert extract_outline(_scramble(ter, random.Random(salt)), safe).polylines == a.polylines
    assert {pl.points[0][2] for pl in a.polylines} == {7.0, 10.0}   # the z 10 floor joins
    assert len(a.polylines) == 2                                     # no stray diagonal


# ---------------------------------------------------------------------------
# Property 7: depth bands
# ---------------------------------------------------------------------------

def _level_polylines(world, outline, k):
    h = world.levels[k]
    x0, y0, x1, y1 = world.column
    return [pl for pl in outline.polylines
            if all(abs(p[2] - h) <= 1e-6 and x0 <= p[0] <= x1 and y0 <= p[1] <= y1
                   for p in pl.points)]


@_synthetic_settings()
@given(world=stacked_worlds())
def test_depth_bands(world):
    """Feature: zone-generator-m2-true-layout-artifacts, Property 7: Depth bands
    separate stacked floors (M2-P5).

    For 1-7 stacked levels (optionally a ramp, plus non-overlapping slabs): the
    outline has ``min(levels', 4)`` bands; every polyline's points lie inside
    its band's height range; the polylines of two levels share a band exactly
    when the reference model's smallest-gap merge joined them; the safe point's
    level is in the band marked ``main`` (index 0).

    Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5
    """
    outline = extract_outline(world.ter, world.safe_point, reachable_only=False)
    groups = reference_bands(world.levels, world.others)
    assert len(outline.bands) == len(groups) == min(len(world.levels), MAX_BANDS)
    by_index = {b.index: b for b in outline.bands}
    assert sorted(by_index) == list(range(len(outline.bands)))
    assert by_index[0].role == "main"
    assert sum(b.role == "main" for b in outline.bands) == 1

    for pl in outline.polylines:
        b = by_index[pl.band]
        for p in pl.points:
            assert b.z_lo <= p[2] <= b.z_hi, f"{p} outside band {b}"

    level_band = {}
    for k in range(len(world.levels)):
        bands = {pl.band for pl in _level_polylines(world, outline, k)}
        assert len(bands) == 1, f"level {k} drawn in bands {bands}"
        level_band[k] = bands.pop()
    group_of = {k: g for g, members in enumerate(groups) for k in members}
    for i in level_band:
        for j in level_band:
            same = group_of[i] == group_of[j]
            assert (level_band[i] == level_band[j]) == same, (i, j, groups)
    assert level_band[world.main_level] == 0


def test_depth_bands_single_level_is_main():
    """No stacked floors: one band, the Main_Band, unbounded (Req 2.2)."""
    tris = np.array([[(0, 0, 0), (10, 0, 0), (10, 10, 5)],
                     [(20, 0, 30), (30, 0, 30), (30, 10, 30)]], float)
    bands = depth_bands(FloorSet(tris), 0.0)
    assert len(bands) == 1
    b = bands[0]
    assert (b.index, b.role, b.offset) == (0, "main", 0)
    assert b.z_lo == -math.inf and b.z_hi == math.inf


def test_empty_floor_region_raises():
    """A safe point whose walk reaches no Floor_Face raises EmptyFloorRegion:
    a lone ceiling (down-facing) is standable to the validator's |n_z| rule but
    is not floor under the signed rule (Decision 1)."""
    ter = TerFile(name="ceiling")
    ter.vertices = [Vertex(0, 0, 10), Vertex(0, 10, 10), Vertex(10, 0, 10)]
    ter.polygons = [Polygon(v1=0, v2=1, v3=2)]
    with pytest.raises(EmptyFloorRegion):
        extract_outline(ter, (2.0, 2.0, 9.0))


def test_outline_summary_shape():
    ter = TerFile(name="slab")
    ter.vertices = [Vertex(0, 0, 0), Vertex(4, 0, 0), Vertex(4, 4, 0), Vertex(0, 4, 0),
                    Vertex(0, 0, 8), Vertex(4, 0, 8)]
    ter.polygons = [Polygon(v1=0, v2=1, v3=2), Polygon(v1=0, v2=2, v3=3),
                    Polygon(v1=0, v2=4, v3=5), Polygon(v1=0, v2=5, v3=1)]
    summary = outline_summary(extract_outline(ter, (2.0, 2.0, 0.25)))
    assert summary["reachable_only"] is True
    assert summary["bounds"] == [0.0, 0.0, 0.0, 4.0, 4.0, 0.0]
    (band,) = summary["bands"]
    assert band == {"index": 0, "role": "main", "z_lo": None, "z_hi": None,
                    "median_z": 0.0, "walls": 1, "ledges": 1}


def test_bin_helpers_match_their_definitions():
    """Step 56 task 1: ``_cell_pairs`` keeps each pair once from the first bin both boxes
    share, and ``_covered_cells`` marks boxes on a difference table; each gives what its
    definition does: every pair sharing a bin, sorted; every cell of every box, sorted."""
    import math as _m

    from generators.mapgeom import PAIR_CELL, _cell_pairs, _covered_cells

    rng = np.random.default_rng(56)
    for trial in range(60):
        na, nb = (int(x) for x in rng.integers(1, 40, 2))
        sc = float(rng.choice([5.0, 50.0, 300.0]))
        amin = rng.uniform(-sc, sc, (na, 3))
        amax = amin + rng.exponential(sc / 5, (na, 3))
        bmin = rng.uniform(-sc, sc, (nb, 3))
        bmax = bmin + rng.exponential(sc / 5, (nb, 3))
        if trial % 5 == 0:                           # boxes on the bin lines
            amin[:, :2] = np.round(amin[:, :2] / PAIR_CELL) * PAIR_CELL
            amax[:, :2] = amin[:, :2] + PAIR_CELL

        def bins(lo, hi):
            return {(x, y) for x in range(_m.floor(lo[0] / PAIR_CELL), _m.floor(hi[0] / PAIR_CELL) + 1)
                    for y in range(_m.floor(lo[1] / PAIR_CELL), _m.floor(hi[1] / PAIR_CELL) + 1)}

        ba = [bins(amin[i], amax[i]) for i in range(na)]
        bb = [bins(bmin[j], bmax[j]) for j in range(nb)]
        want = sorted((i, j) for i in range(na) for j in range(nb) if ba[i] & bb[j])
        pa, pb = _cell_pairs(amin, amax, bmin, bmax)
        assert list(zip(pa.tolist(), pb.tolist())) == want

        cmin = rng.integers(-20, 20, (na, 2))
        cmax = cmin + rng.integers(0, 6, (na, 2))
        cells = sorted({(x, y) for k in range(na) for x in range(cmin[k, 0], cmax[k, 0] + 1)
                        for y in range(cmin[k, 1], cmax[k, 1] + 1)})
        assert [tuple(c) for c in _covered_cells(cmin, cmax).tolist()] == cells
