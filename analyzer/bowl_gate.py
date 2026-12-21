"""
analyzer/bowl_gate.py
---------------------
The walk gate on open ground, read from a build's scene: :func:`bowl_report` for a wilderness, and
:func:`outdoor_dungeon_report` for one with a dungeon under its hill, whose rooms
``analyzer.traverse.validate`` judges.

The bowl invariant itself is ``generators.wilderness.bowl.check_bowl``; the trees, Structures and
Props on the ground are ``analyzer.footprints``'. What the ground should be is worked out again
from the spec (``landscape_for``), so the mesh is judged against the plan and not against itself.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np

from analyzer.shipped import ColumnMesh, ShippedMesh, placed_in
from analyzer.traverse import AgentModel, RoomResult, TraversalReport, scene_of, validate
from generators.wilderness.bowl import _spawn_world_point, check_bowl
from generators.wilderness.build import _grid_ids, ground_scene, landscape_for, sites_for
from generators.zone_spec import ZoneSpec
from scene import Scene

#: Half the player's width: trunks grow by this much for the walkability check.
PLAYER_HALF_WIDTH = 1.5
#: Raster step of the walkability check (world units).
TREE_CHECK_STEP = 2.0


def bowl_report(spec: ZoneSpec, ground: "Scene | ColumnMesh",
                agent: Optional[AgentModel] = None, *,
                placed=None, pois=None, surface=None) -> TraversalReport:
    """Run the bowl gate on a built wilderness, phrased as a ``TraversalReport``
    so the pipeline's retry, logging and CLI output work unchanged: the whole
    bowl is one "room" that passes or fails.

    ``ground`` is the build's scene, or a wilderness TER with none (a test, a
    sweep), whose trees and Sites are then placed again (:func:`ground_scene`).

    The placed models are judged by ``analyzer.footprints`` (POIs spec task 2)
    from their own triangles, where they stand in the scene; ``placed`` gives
    others instead (a hand-built zone). ``pois`` (``footprints.POI`` items) are
    the points that must stand on reached ground: with neither given, every
    Site's. ``surface`` is a walk surface already built on this mesh for
    ``agent`` (an outdoor dungeon's room gate), else one is built."""
    scene = ground if isinstance(ground, Scene) else None
    ter = ground if scene is None else ShippedMesh(scene.world)
    agent = agent or AgentModel()
    land = landscape_for(spec)
    res = check_bowl(land.bowl, land.synth, land.matrix, agent=agent,
                     ter=welded(ter, *land.synth.heights.shape), surface=surface, spec=spec)
    # The Footprint checks below read the same flood on the same TER: hand it on, so the
    # walk surface (pure Python per triangle, growing with the area) is built once.
    flood = (res.surface, res.reached)
    problems = [str(x) for x in (*res.leaks, *res.zoneline_failures)]
    if res.unreachable:
        problems.append(f"{len(res.unreachable)} playable cell(s) unreachable "
                        f"from Spawn, e.g. {res.unreachable[0].region}")
    problems.extend(res.notes if not res.passed else [])
    passed = res.passed
    if passed:
        # Placed models (trees since step 2, Structures in step 10): their
        # Footprints must not cut anything off; Enterables let a player in;
        # every POI stands on reached ground.
        if placed is None:
            scene = scene if scene is not None else ground_scene(spec, ground)
            placed = ground_objects(spec, scene)
            if pois is None:
                pois = planned = sites_for(spec).pois()
                if scene.markers:           # an archive read back has none
                    pois = site_pois(scene)
                    lost = {p.name for p in planned} - {p.name for p in pois}
                    if lost:
                        passed = False
                        problems.append(f"{len(lost)} Site point(s) the plan has are not in the "
                                        f"scene, e.g. {min(lost)}")
        for failure in structure_failures(spec, ter, placed, pois or (), agent, flood=flood):
            passed = False
            problems.append(failure)
    room = RoomResult(room_id="bowl", role="bowl", reachable=passed,
                      floor_faces=res.playable_faces,
                      reached_faces=res.reachable_faces,
                      reason="; ".join(problems))
    return TraversalReport(
        zone_name=spec.name, agent=agent, total_rooms=1,
        reachable_rooms=1 if passed else 0, rooms=[room],
        total_faces=res.total_faces, standable_faces=res.standable_faces,
        reachable_faces=res.reachable_faces, seed_face=res.seed_face,
        notes=list(res.notes),
        # The walk surface the bowl flooded, for the map writer's outline (step 56 task 1):
        # the same ``build_walk_surface(ter, agent)`` it would build again.
        surface=res.surface,
    )


def outdoor_dungeon_report(zone, spec: ZoneSpec, agent=None, *, rooms=None):
    """The gate on a built outdoor dungeon (its scene, or its archive's path), as one
    ``TraversalReport``: the wilderness bowl check on the open ground (its "bowl" room), then
    every dungeon room reached from the outdoor Spawn (the spec's safe point) and
    every corridor continuous, on the same one mesh.

    ``rooms`` is the room gate's report when the caller already has it (the
    pipeline judges a partial rebuild's Props against a kept shell); else it is
    ``validate``'s. The bowl always runs here in full: it judges the Sites'
    Props, which the decor seed places too."""
    agent = agent or AgentModel()
    scene = scene_of(zone)
    report = rooms if rooms is not None else validate(scene, spec=spec, agent=agent,
                                                      check_corridors=True)
    # The room gate built its walk surface on the same mesh for the same agent: the bowl
    # floods that one, not a second (step 35 task 14; the same verdict).
    surface = report.surface if report.agent == agent else None
    bowl = bowl_report(spec, scene, agent, surface=surface)
    report.rooms = list(bowl.rooms) + list(report.rooms)
    report.total_rooms += bowl.total_rooms
    report.reachable_rooms += bowl.reachable_rooms
    report.notes = list(bowl.notes) + list(report.notes)
    return report


def _reached_faces(spec: ZoneSpec, ter: ColumnMesh, agent: AgentModel, flood=None):
    """The walk surface and the faces reached from Spawn, flooded exactly as the
    bowl gate floods them (the invisible walls in the mesh, S-326). ``flood`` is the bowl gate's own
    ``(surface, reached)`` on this TER and agent (``check_bowl``), taken as it is."""
    if flood is not None and flood[0] is not None:
        return flood
    from analyzer.traverse import _nearest_standable_face, build_walk_surface, flood_reachable

    land = landscape_for(spec)
    surf = build_walk_surface(welded(ter, *land.synth.heights.shape), agent, spec=spec)
    spawn = _spawn_world_point(land.synth, land.matrix, land.bowl.heights)
    seed = _nearest_standable_face(surf, np.asarray(spawn, dtype=np.float64),
                                   xy_radius=float(land.synth.resolution) * 8.0)
    if seed is None:
        return surf, set()
    return surf, flood_reachable(surf, seed)


class _Welded:
    """``ter`` with its triangles' corners replaced."""

    def __init__(self, ter: ColumnMesh, corners: Dict[str, np.ndarray]):
        self.materials = ter.materials
        self._ter, self._corners = ter, corners

    def column(self, name: str) -> np.ndarray:
        return self._corners[name] if name in self._corners else self._ter.column(name)


def welded(ter: ColumnMesh, nx: int, ny: int) -> ColumnMesh:
    """``ter`` with every fading quad's corner copies (step 268) put back on their grid
    vertices, for the walk gate: the copies sit exactly on the grid's points (the
    client's collision is per triangle, by position), but the walk surface joins faces
    by shared vertex index. Same polygons in the same order, so a face index is the
    same in both. ``ter`` itself when it has no copies."""
    gid = _grid_ids(ter, nx, ny)
    own = np.arange(len(gid), dtype=np.int64)
    if not np.any((gid >= 0) & (gid != own)):
        return ter
    to = np.where(gid >= 0, gid, own)
    return _Welded(ter, {k: to[ter.column(k)] for k in ("v1", "v2", "v3")})


def _grid_faces(ter: ColumnMesh, nx: int, ny: int) -> np.ndarray:
    """For each grid triangle (quad q's a-b-c is 2q, its a-c-d 2q+1, as
    ``build_wilderness_ter`` builds them), its index among the TER's polygons, or -1
    when the TER has no such triangle (an outdoor dungeon's notch quad). The identity
    for a plain wilderness TER. A fading quad's triangles use copies of its corners
    (step 268): they count as the grid's (``_grid_ids``)."""
    n = 2 * (nx - 1) * (ny - 1)
    gid = _grid_ids(ter, nx, ny)
    tris = list(zip(*(gid[ter.column(k)[:n]].tolist() for k in ("v1", "v2", "v3"))))
    if len(tris) == n and all(_is_grid_tri(tris[k], k, ny) for k in (0, n - 1)):
        return np.arange(n)
    out = np.full(n, -1, dtype=np.int64)
    for k, (a, b, c) in enumerate(tris):
        if a < 0:
            continue
        qi, qj = divmod(a, ny)
        if qi >= nx - 1 or qj >= ny - 1:
            continue
        across = (qi + 1) * ny + qj
        g = 2 * (qi * (ny - 1) + qj)
        if (b, c) == (across, across + 1):
            out[g] = k
        elif (b, c) == (across + 1, a + 1):
            out[g + 1] = k
    return out


def _is_grid_tri(tri: Tuple[int, int, int], g: int, ny: int) -> bool:
    """Is ``tri`` (its corners' grid vertices) grid triangle ``g``?"""
    qi, qj = divmod(g // 2, ny - 1)
    a, b = qi * ny + qj, (qi + 1) * ny + qj
    return tri == ((a, b, b + 1) if g % 2 == 0 else (a, b + 1, a + 1))


def _ground_raster(spec: ZoneSpec, ter: ColumnMesh, agent: AgentModel,
                   step: float = TREE_CHECK_STEP, flood=None):
    """The reached ground of the grid TER as a ``footprints.GroundRaster`` at
    ``step``, or ``None`` when Spawn reaches nothing. Pixel centres over the
    vertex grid, each mapped to its grid triangle (quad q holds triangles 2q
    (a-b-c, fx >= fy) and 2q+1 (a-c-d), as ``build_wilderness_ter`` builds)."""
    from analyzer.footprints import GroundRaster

    land = landscape_for(spec)
    nx, ny = land.synth.heights.shape
    res = float(land.synth.resolution)
    ox, oy = land.synth.origin
    surf, reached = _reached_faces(spec, ter, agent, flood)
    if not reached:
        return None
    on = np.zeros(len(surf.faces), dtype=bool)
    on[list(reached)] = True

    x0, y0 = ox + 0.5 * res, oy + 0.5 * res
    xs = x0 + step * (np.arange(int((nx - 1) * res / step)) + 0.5)
    ys = y0 + step * (np.arange(int((ny - 1) * res / step)) + 0.5)
    gx = (xs - x0) / res
    gy = (ys - y0) / res
    qi, fx = np.floor(gx).astype(int), gx - np.floor(gx)
    qj, fy = np.floor(gy).astype(int), gy - np.floor(gy)
    tri = 2 * (qi[:, None] * (ny - 1) + qj[None, :]) + (fx[:, None] < fy[None, :])
    # The TER's own index of each grid triangle: an outdoor dungeon's TER drops the
    # notch quad's two (``outdoor_dungeon.build_outdoor_ter``), so every grid triangle
    # after it sits two places earlier, and the notch has none (random-placement task 4:
    # a shrine's altar read the quad north of it, the bowl's rim, and wasn't reached).
    faces = _grid_faces(ter, nx, ny)
    walk = on[np.maximum(faces[tri], 0)] & (faces[tri] >= 0)
    tri = np.maximum(faces[tri], 0)

    sx, sy = spec.safe_point[0], spec.safe_point[1]
    si = min(max(int((sx - x0) / step), 0), len(xs) - 1)
    sj = min(max(int((sy - y0) / step), 0), len(ys) - 1)
    return GroundRaster(xs=xs, ys=ys, walk=walk, spawn=(si, sj), face_of=tri,
                        face_verts=surf.verts[surf.faces], cell_origin=(ox, oy),
                        cell_res=res)


def ground_objects(spec: ZoneSpec, scene: Scene) -> list:
    """The scene's objects the bowl judges: every tree and Structure, and the Props that dress a
    Site. An outdoor dungeon's rooms are under its hill, and their Props are the room gate's:
    one is a room's when it stands within ``CLEAR_WIDTH`` of a room or corridor, which every
    Site keeps clear of them (``outdoor_dungeon.SITE_CLEAR``)."""
    from analyzer.footprints import CLEAR_WIDTH, _region_boxes

    placed = placed_in(scene)
    if not spec.rooms:
        return placed
    boxes = _region_boxes(spec)

    def in_rooms(p) -> bool:
        at = np.array([p.x, p.y, p.z])
        return bool((np.maximum(boxes[:, :3] - at, at - boxes[:, 3:]).max(axis=1)
                     <= CLEAR_WIDTH).any())

    return [p for p in placed if p.kind != "prop" or not in_rooms(p)]


def site_pois(scene: Scene) -> tuple:
    """The Sites' POIs among the scene's markers, as ``Sites.pois`` names them."""
    from analyzer.footprints import POI
    return tuple(POI(f"site{m.data['site']}:{m.data['label']}", m.position[0], m.position[1])
                 for m in scene.markers if m.kind == "poi" and "site" in m.data)


def structure_failures(spec: ZoneSpec, ter: ColumnMesh, placed,
                       pois=(), agent: Optional[AgentModel] = None,
                       flood=None) -> List[str]:
    """The Footprint gate's failures on this TER, phrased for the bowl report
    (empty when it passes). A cut made by trunks alone reads as step 2's
    "tree trunks cut off ..."; everything else is ``footprints.GateFailure``.
    ``flood`` is the bowl gate's ``(surface, reached)`` on this TER (``_reached_faces``)."""
    from analyzer.footprints import check_footprints

    if not placed and not pois:
        return []
    agent = agent or AgentModel()
    ground = _ground_raster(spec, ter, agent, flood=flood)
    if ground is None:
        return []
    by_name = {p.name: p for p in placed}
    out = []
    for f in check_footprints(ground, placed, pois, agent).failures:
        trees = f.subjects and all(by_name[s].kind == "tree" for s in f.subjects if s in by_name)
        if f.kind == "footprint_cut" and trees:
            out.append("tree trunks " + f.detail.replace("cuts off", "cut off", 1))
        else:
            out.append(str(f))
    return out


def trees_block(spec: ZoneSpec, ter: ColumnMesh, trees, agent: Optional[AgentModel] = None,
                step: float = TREE_CHECK_STEP) -> Optional[str]:
    """Req 6.1 of step 2: with every Trunk_Disc grown by the player's
    half-width removed, is every walkable point still connected to Spawn?
    Returns ``None`` when it is, else names a cut-off fine cell.

    No longer on the gate's path: ``bowl_report`` judges trees by their
    Footprints (``analyzer.footprints``), and this disc check is the reference
    it's proven against on tree-only zones (POIs spec P2).

    The reached faces of the grid TER are rasterised at ``step``; pixels
    connected to Spawn WITHOUT trees must stay connected WITH them (outside the
    grown discs), so raster artefacts can't fail a zone.
    """
    from scipy.ndimage import label

    if not trees:
        return None
    agent = agent or AgentModel()
    land = landscape_for(spec)
    res = float(land.synth.resolution)
    ox, oy = land.synth.origin
    ground = _ground_raster(spec, ter, agent, step)
    if ground is None:
        return None
    xs, ys, walk = ground.xs, ground.ys, ground.walk
    x0, y0 = ox + 0.5 * res, oy + 0.5 * res

    covered = np.zeros_like(walk)
    for t in trees:
        r = t.radius + PLAYER_HALF_WIDTH
        i0 = max(int((t.x - r - x0) / step) - 1, 0)
        i1 = min(int((t.x + r - x0) / step) + 2, len(xs))
        j0 = max(int((t.y - r - y0) / step) - 1, 0)
        j1 = min(int((t.y + r - y0) / step) + 2, len(ys))
        if i0 >= i1 or j0 >= j1:
            continue
        dx = xs[i0:i1, None] - t.x
        dy = ys[None, j0:j1] - t.y
        covered[i0:i1, j0:j1] |= dx * dx + dy * dy <= r * r

    si, sj = ground.spawn

    def spawn_component(mask):
        labels, _ = label(mask)
        lab = labels[si, sj]
        if lab == 0:  # Spawn's own pixel isn't in the mask: use the nearest one
            ii, jj = np.nonzero(mask)
            if len(ii) == 0:
                return np.zeros_like(mask)
            k = int(np.argmin((ii - si) ** 2 + (jj - sj) ** 2))
            lab = labels[ii[k], jj[k]]
        return labels == lab

    before = spawn_component(walk)
    after = spawn_component(walk & ~covered)
    cut = before & ~covered & ~after
    if not cut.any():
        return None
    ci, cj = (int(v[0]) for v in np.nonzero(cut))
    return f"playable cell ({int((xs[ci] - ox) // res)},{int((ys[cj] - oy) // res)})"

