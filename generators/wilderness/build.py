"""
generators/wilderness/build.py
------------------------------
The one seam between the wilderness generator and the rest of the build
(wilderness spec task 2).

Everything here is a pure function of ``(seed, edges, biome)``:

    build_matrix -> rewrite_matrix -> synthesize_heightfield -> assemble_bowl

``plan_to_spec`` calls :func:`wilderness_spec` to describe the zone (regions,
materials, Spawn as the safe point); ``TerrainBackend.build`` calls
:func:`build_wilderness_ter` to make the mesh; the pipeline calls
:func:`bowl_report` to gate the built mesh. All three re-derive the same
landscape from the spec's ``wilderness`` payload + seed, so the spec JSON stays
small and the three can never disagree. A small cache makes the repeat calls
free (a full landscape is ~50 ms anyway).

Later tasks extend THIS module, not ``backends.py``. Materials come from the
biome kit (``biome.py`` over ``styles/biomes.json``, task 7).
"""

from __future__ import annotations

import json
import zlib
from dataclasses import asdict, dataclass
from functools import lru_cache
from typing import Dict, List, Mapping, Optional, Tuple

import numpy as np
from scipy.ndimage import distance_transform_cdt

from analyzer.shipped import ColumnMesh, ShippedMesh, placed_in
from analyzer.traverse import AgentModel, RoomResult, TraversalReport
from core.ter import (
    MAGIC_TERRAIN,
    PROP_DIFFUSE1,
    PROP_FALLBACK,
    SHADER_ALPHA,
    SHADER_BLEND,
    Material,
    MaterialProperty,
    Polygon,
    TerFile,
    Vertex,
)
from generators.textures.library import HIDDEN_MATERIAL, HIDDEN_SHADER, HIDDEN_TEXTURE
from generators.textures.library import kind as material_kind
from generators.wilderness.biome import (EDGE_WANDER, BiomeKit, _edge_noise,
                                         ground_materials, load_biome_kit)
from generators.wilderness.bowl import (
    BowlResult,
    _spawn_world_point,
    add_shell,
    assemble_bowl,
    check_bowl,
)
from generators.wilderness.matrix import (
    DEFAULT_SIDES,
    DEFAULT_ZONE_SIZE,
    EDGE_TYPES,
    DesignMatrix,
    EdgeConnection,
    Landform,
    ZoneSize,
    build_matrix,
    zone_extent,
    zone_size_value,
)
from generators.wilderness.rewrite import rewrite_matrix
from generators.wilderness.synth import SynthResult, synthesize_heightfield
from generators.wilderness.water import (
    WATER_SURFACE_MATERIAL,
    add_water_surface,
    sink_water_bed,
    water_quad_mask,
    water_regions,
)
from generators.zone_spec import MaterialSpec, ZoneSpec
from scene import Scene

DEFAULT_BIOME = "plains"

# ---------------------------------------------------------------------------
# Edge declarations
# ---------------------------------------------------------------------------

def normalise_edges(edges: Optional[Mapping[str, str]]) -> Dict[str, str]:
    """Validate a ``{side: edge_type}`` declaration and fill the four sides.

    Sides are N/E/S/W (case-insensitive); types are mountain/river/zoneline.
    An undeclared side is ``mountain`` (Req 3.3). Raises ``ValueError`` naming
    the bad side or type.
    """
    out = {side: "mountain" for side in DEFAULT_SIDES}
    for side, etype in (edges or {}).items():
        s = str(side).strip().upper()
        t = str(etype).strip().lower()
        if s not in out:
            raise ValueError(f"unknown edge side {side!r}; expected one of N, E, S, W")
        if t not in EDGE_TYPES:
            raise ValueError(
                f"unknown edge type {etype!r} for side {s}; "
                f"expected one of {', '.join(sorted(EDGE_TYPES))}"
            )
        out[s] = t
    return out


def parse_edges(text: str) -> Dict[str, str]:
    """``"N=zoneline,E=river"`` -> normalised four-side declaration."""
    pairs: Dict[str, str] = {}
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        side, sep, etype = part.partition("=")
        if not sep:
            raise ValueError(f"bad edge {part!r}; expected SIDE=TYPE, e.g. N=zoneline")
        pairs[side] = etype
    return normalise_edges(pairs)


# ---------------------------------------------------------------------------
# The landscape
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Landscape:
    """One synthesized wilderness: the rewritten matrix, the heightfield and
    the assembled bowl. Shared between callers via the cache — don't mutate."""

    matrix: DesignMatrix
    synth: SynthResult
    bowl: BowlResult


@lru_cache(maxsize=8)
def _landscape(seed: int, edges: Tuple[Tuple[str, str], ...], biome: str,
               landform: Optional[Landform] = None,
               zone_size: Tuple[float, float] = (DEFAULT_ZONE_SIZE, DEFAULT_ZONE_SIZE),
               lava: bool = False) -> Landscape:
    ecs = [EdgeConnection(side=s, edge_type=t) for s, t in edges]
    matrix = rewrite_matrix(build_matrix(biome, ecs, seed, zone_size=zone_size,
                                         landform=landform, lava=lava)).matrix
    synth = synthesize_heightfield(matrix, seed=seed)
    return Landscape(matrix=matrix, synth=synth, bowl=assemble_bowl(synth, matrix))


def synthesize_landscape(seed: int, edges: Optional[Mapping[str, str]] = None,
                         biome: str = DEFAULT_BIOME,
                         landform: Optional[Landform] = None,
                         zone_size: ZoneSize = None,
                         lava: bool = False) -> Landscape:
    """Deterministic landscape for ``(seed, edges, biome)``, optionally with a
    Landform (outdoor dungeons) and a zone size other than the wilderness
    default: a square's side or a ``(width, depth)`` pair (``matrix.zone_extent``).
    Size scales the matrix grid; the TER resolution is unchanged.
    ``lava`` draws the interior lava patch (a lava theme, ``matrix.wants_lava``)."""
    norm = normalise_edges(edges)
    return _landscape(int(seed) & 0x7FFFFFFF,
                      tuple((s, norm[s]) for s in DEFAULT_SIDES), biome,
                      landform, zone_extent(zone_size), bool(lava))


def _landform_args(payload: Mapping) -> Tuple[Optional[Landform], Tuple[float, float]]:
    """The Landform and zone ``(width, depth)`` a spec's wilderness payload records."""
    lf = payload.get("landform")
    return (Landform.from_dict(lf) if lf else None, zone_extent(payload.get("zone_size")))


def lava_arg(payload: Optional[Mapping]) -> bool:
    """Does a spec's wilderness payload ask for the lava patch? Recorded only when on."""
    return bool((payload or {}).get("lava", False))


def landscape_for(spec: ZoneSpec) -> Landscape:
    """The landscape a wilderness spec describes."""
    if spec.wilderness is None:
        raise ValueError(f"spec {spec.name!r} carries no wilderness payload")
    if spec.seed is None:
        raise ValueError(f"wilderness spec {spec.name!r} has no seed")
    landform, zone_size = _landform_args(spec.wilderness)
    return synthesize_landscape(spec.seed, spec.wilderness.get("edges"),
                                spec.wilderness.get("biome", DEFAULT_BIOME),
                                landform, zone_size, lava_arg(spec.wilderness))


def _quad_materials(land: Landscape, kit: BiomeKit, seed: int) -> np.ndarray:
    """Per fine quad, the TER material name its two triangles use (task 7:
    from the biome kit, by region kind, slope, height and moisture; the
    boundaries' wander seeded from the zone's ``seed``, step 258), with the
    grass at a wall's foot turned to dirt (step 321, :func:`wall_foot`), and the line
    where the ground meets rock under a wall wandering off the grid (step 334,
    :func:`rock_edge`), the grass at that rock's foot turned to dirt as at a wall's, so
    grass fades into dirt and dirt into rock, never three layers at one quad; and the
    border of a patch two layers of one family reach laid as one of them (step 367,
    :func:`ground_fringe`)."""
    out = ground_materials(kit, land.synth.node_type, land.bowl.heights,
                           land.synth.resolution, int(seed) & 0x7FFFFFFF)
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    out = rock_edge(out, kit, wall, int(seed) & 0x7FFFFFFF)
    rock = np.isin(out, rock_layers(kit)[0])
    out = wall_foot(out, kit, wall | rock, int(seed) & 0x7FFFFFFF)
    return ground_fringe(out, kit, wall)


#: The fringes :func:`ground_fringe` and :func:`_ground_fringe` lay (step 367): per
#: family, the layer a mixed border takes and the layers that give way to it at a corner.
#: The earths first (dirt between the grass and the mud or the path, which keep their
#: quads), then the grasses (dry grass between the dirt and the grass).
FRINGES = (("earth", "dirt", ("mud",)), ("grass", "dry", ("grass",)))


def ground_fringe(quad_mat: np.ndarray, kit: BiomeKit, wall: np.ndarray) -> np.ndarray:
    """``quad_mat`` with no patch of ground meeting two layers of one family at once (step
    367, :data:`FRINGES`). Where the quads round a patch (the gentle quads of the layers
    that fade but are not of the family, joined corner to corner; its border the gentle
    quads of the family that touch it, corners counting) hold two of the family (grass and
    dry grass round the wall's dirt band; dirt and mud on a river bank, or dirt and the
    road, beside the grass), the line between those two runs into the patch and the three
    meet at a point, which one blend of two textures per quad can't show (Sperner's
    lemma): a hard, square-cornered seam (the user, 2026-12-08: "one additional case
    where it connects to green grass"; on a river bank, "i see some texture sharpness in
    these spots"). So the patch meets one layer of the family all round:

    * the earths: a grass quad of the patch that touches the mud or the road is laid as dirt,
      so the dirt stands between them and the grass (the mud by the water and the road
      keep their quads);
    * the grasses: a grass quad round the patch is laid as dry grass, so the dirt fades
      into dry grass and that into the grass (the grass most of the border holds was
      tried: it pulled every dry patch back from the dirt by a band of grass, undoing
      step 358's dirt fading into dry grass, in grid-stepped shapes).

    :func:`_ground_fringe` then gives the corners round the patch that layer. Repeated
    while a fringe makes another border mixed. A copy when any quad moves."""
    from scipy.ndimage import binary_dilation, find_objects, label

    family = _layer_families(kit)
    box = np.ones((3, 3), dtype=bool)
    out = quad_mat
    for fam, take, _give in FRINGES:
        if take not in kit.ground:
            continue
        target = kit.ground[take].material
        members = [m for m, f in family.items() if f == fam]
        others = [m for m, f in family.items() if f != fam]
        grasses = [m for m, f in family.items() if f == "grass"]
        for _ in range(8):
            other = np.isin(out, others) & ~wall
            if not other.any():
                break
            patches, _ = label(other, structure=box)
            moved = False
            for p, (si, sj) in enumerate(find_objects(patches), 1):
                # The patch's box grown by one quad each way, where its ring lies.
                si = slice(max(si.start - 1, 0), si.stop + 1)
                sj = slice(max(sj.start - 1, 0), sj.stop + 1)
                mine = patches[si, sj] == p
                ring = binary_dilation(mine, structure=box) & ~wall[si, sj] & ~mine
                held = set(np.unique(out[si, sj][ring]).tolist()) & set(members)
                if len(held) < 2 or target not in held:
                    continue
                if fam == "grass":
                    move = ring & np.isin(out[si, sj], members) & (out[si, sj] != target)
                else:
                    # The patch's grass quads beside an earth other than the dirt take
                    # the dirt (rock keeps its line).
                    odd = ring & np.isin(out[si, sj], members) & (out[si, sj] != target)
                    move = (mine & binary_dilation(odd, structure=box)
                            & np.isin(out[si, sj], grasses))
                if move.any():
                    if out is quad_mat:
                        out = quad_mat.copy()
                    out[si, sj][move] = target
                    moved = True
            if not moved:
                break
    return out


def _shown_materials(land: Landscape, kit: BiomeKit, seed: int) -> np.ndarray:
    """:func:`_quad_materials` as the blended TER lays them (:func:`settle_blend`): a
    quad that shows another layer at all four corners counts as that layer."""
    qm = _quad_materials(land, kit, seed)
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    return settle_blend(qm, ground_blend(qm, kit, wall))[0]


def _wet_quads(land: Landscape, kit: BiomeKit) -> np.ndarray:
    """Quads that get the visual water plane: none if the kit has no water."""
    wet = water_quad_mask(land.synth.node_type)
    return wet if kit.water else np.zeros_like(wet)


# ---------------------------------------------------------------------------
# Ground blend (step 268)
# ---------------------------------------------------------------------------

#: The kit's ground layers that fade into each other, the one that keeps its quads
#: first: where two meet, the quads of the later one beside it take the fade (step 268,
#: S-247's design: "per-vertex blend" for wilderness ground to ground). Features
#: (rock on a steep face, dirt on a slope, mud by water, dry grass up high) keep their
#: full extent and fade out into the grass round them. Region materials (cliff, rim,
#: river bed, lava) never blend; a path (:data:`PATH_REGIONS`) does.
BLEND_ORDER = ("rock", "dirt", "mud", "dry", "grass")

#: The kit's region kinds that are rock, ranked between the path and the ground layers:
#: a scenic cliff's outcrop and the mountain rim (step 334). The ground fades into their
#: rock as it does into the ground's own rock wherever the face is under a wall
#: (stock's ``drockgrass`` faces, South Karana's grass climbing its rock at 11 to 49
#: degrees); a wall (over :data:`WALL_DEGREES`) still cuts hard. Water, river bed and
#: lava keep their hard line.
ROCK_REGIONS = ("cliff", "mountain_rim")

#: The kit's region kinds that are a path over ground, ranked above every ground layer:
#: the zone line's packed dirt road (step 274, S-247's design table: "the same blend,
#: the path as the second texture along the route's quads"). A path keeps its quads, so
#: its width is what was laid out; the ground quads beside it fade into it. A District
#: never lies on the heightfield (its rooms are the dungeon's mesh), so none blends here.
PATH_REGIONS = ("zoneline_gap",)

#: A quad steeper than this (degrees, its steeper triangle) is a wall: it cuts hard,
#: as stock does on a wall (step 272, S-247's design table: "cut hard only where the
#: face is a wall (over 75°)"); gentler slope breaks still blend.
WALL_DEGREES = 75.0

#: How many of the (up to 4) quads round a grid vertex a soft ground layer
#: (:data:`CORNER_SHARE_LAYERS`) must hold for the vertex to show it (step 345). With 1
#: (step 268's "highest wins") a lone quad of dry grass or dirt showed at all four of its
#: corners, a full square with its fade starting on its straight edges (the user,
#: 2026-12-07, at a tree's foot); with 2 a lone quad gives way to the ground round it, a
#: pair of quads shows as a soft blot across their shared edge, and a patch's convex
#: corners round off, so the layer's outline leaves the grid. A path and rock keep their
#: quads (1): their extent is what was laid out.
CORNER_SHARE = 2
CORNER_SHARE_LAYERS = ("dirt", "mud", "dry", "grass")

#: A version 3 vertex's colour: stock terrain's neutral grey (``0xFF808080`` on most
#: vertices of every stock ``.ter`` version 3 zone, every shader).
NEUTRAL_COLOR = 0xFF808080

#: A blend material's shine, as every stock blend material sets it (``e_fShininess0``).
BLEND_SHININESS = 12.0


def blend_name(low: str, high: str) -> str:
    """The blend material where ``low`` fades into ``high`` (stock's ``<a>2<b>``,
    ``beaststone2dirt``): ``e_TextureDiffuse0`` is ``low``'s texture."""
    return f"{low}2{high}"


@dataclass(frozen=True)
class GroundBlend:
    """Which quads fade, from the per-quad materials (``ground_materials``).

    Each grid vertex shows the highest :data:`BLEND_ORDER` ground layer among the
    quads round it that holds enough of them (:data:`CORNER_SHARE`, step 345; where
    none does, the highest); a ground quad whose corners all show its own layer stays
    plain.
    Any other ground quad fades over its own width from its own layer (``low``) to the
    layer most of its other corners show (``high``): ``weight`` is 1 at a corner that
    shows ``low`` and 0 at one that shows anything else (``e_TextureDiffuse0`` and
    ``1``). Two quads that share an edge then show the same layer at both its ends, so
    no hard line is left between ground layers."""

    pair: np.ndarray      # (nx-1, ny-1) object: (low, high) material names, or None
    weight: np.ndarray    # (nx-1, ny-1, 4) float: corners a, b, c, d as the TER's quad
    #: (nx-1, ny-1, 4) object: the layer each corner shows (None where no ground layer
    #: does), for :func:`settle_blend`; None when not known.
    shown: Optional[np.ndarray] = None
    #: The layers by rank, the one that keeps its quads first (:func:`blend_order`).
    order: Tuple[str, ...] = ()

    def blended(self) -> np.ndarray:
        """The quads that fade (bool, (nx-1, ny-1))."""
        return np.not_equal(self.pair, None)

    def names(self) -> List[Tuple[str, str]]:
        """Every (low, high) pair in use, sorted."""
        return sorted({p for p in self.pair.ravel() if p is not None})


def wall_quads(h: np.ndarray, res: float) -> np.ndarray:
    """The grid quads (bool, (nx-1, ny-1)) whose steeper triangle (a-b-c or a-c-d, as
    ``build_wilderness_ter`` splits them) is steeper than :data:`WALL_DEGREES`."""
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    rise = np.maximum(np.hypot(hb - ha, hc - hb), np.hypot(hc - hd, hd - ha))
    return rise > res * np.tan(np.radians(WALL_DEGREES))


#: The ground layers a wall's foot turns to dirt (step 321): grass and dry grass. Mud
#: by water and rock keep theirs; a region's material (cliff, river bed, zone line) is
#: not a ground layer and keeps its own.
FOOT_LAYERS = ("grass", "dry")

#: How far the dirt at a wall's foot reaches, in quads from the wall (step 321): at
#: least ``FOOT_REACH[0]``, out to ``FOOT_REACH[1]`` where the seeded edge noise
#: (step 248's, its own salt) is high, so the band's outer line wanders as the other
#: ground lines do rather than running as a stripe beside the wall.
FOOT_REACH = (1, 2)
FOOT_SALT = 9
#: The salts of the warp that wanders the foot band's outer line off the grid (step
#: 358, as :func:`rock_edge` wanders rock's): a straight wall stood on a band whose
#: edge ran straight along the grid with square steps where the reach changed (the
#: user, 2026-12-08: "i do notice these when dirt touches dry ground").
FOOT_WARP_SALTS = (12, 13)

#: World units per texture repeat, on the ground (planar in x, y) and up a wall (step
#: 321: in the wall's own plane, so the texture keeps its size and shape).
UV_REPEAT = 128.0


def wall_foot(quad_mat: np.ndarray, kit: BiomeKit, wall: np.ndarray,
              seed: int = 0) -> np.ndarray:
    """``quad_mat`` with each :data:`FOOT_LAYERS` quad within :data:`FOOT_REACH` quads
    (corners count: a chessboard distance) of a ``wall`` quad (``wall_quads``) on the
    kit's dirt (step 321), the reach wandering by ``seed``. Stock never runs grass
    flat into a rock wall: South Karana's walls stand on a band of dirt (``drymud1``
    against ``grydirt2``, the line on the crease) and North Karana's rock meets its
    grass through its ``drymud`` set. The dirt then fades into the grass beside it
    (step 268's blend) and cuts hard at the wall's crease (step 272). ``_quad_materials``
    passes rock under a wall in ``wall`` too (step 334), so the grass at rock's foot
    turns to dirt that fades into it. A copy; the input is unchanged. Without a dirt
    layer or a wall, the input itself."""
    if "dirt" not in kit.ground or not wall.any():
        return quad_mat
    dist = distance_transform_cdt(~wall, metric="chessboard")
    lo, hi = FOOT_REACH
    reach = lo + np.rint((_edge_noise(wall.shape, seed, FOOT_SALT) + 1) / 2 * (hi - lo))
    # The band's outer line wanders (step 358): a quad past the least reach reads its
    # distance from a quad up to EDGE_WANDER quads away (two smooth noise fields), so
    # the line leaves the grid as step 248's ground lines do.
    shape = wall.shape
    i, j = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing="ij")
    si = np.clip(np.rint(i + EDGE_WANDER * _edge_noise(shape, seed, FOOT_WARP_SALTS[0])),
                 0, shape[0] - 1).astype(np.int64)
    sj = np.clip(np.rint(j + EDGE_WANDER * _edge_noise(shape, seed, FOOT_WARP_SALTS[1])),
                 0, shape[1] - 1).astype(np.int64)
    soft = [kit.ground[k].material for k in FOOT_LAYERS if k in kit.ground]
    foot = ((dist <= lo) | (dist[si, sj] <= reach)) & ~wall & np.isin(quad_mat, soft)
    if not foot.any():
        return quad_mat
    out = quad_mat.copy()
    out[foot] = kit.ground["dirt"].material
    return out


#: The salts of :func:`rock_edge`'s warp along x and y (step 248's edge noise).
ROCK_SALTS = (10, 11)


def rock_layers(kit: BiomeKit) -> Tuple[List[str], List[str]]:
    """The kit's rock materials (its :data:`ROCK_REGIONS` and its ground rock) and its
    other ground layers (the soft ones), by material name."""
    rock = ([kit.regions[k].material for k in ROCK_REGIONS if k in kit.regions]
            + [kit.ground[k].material for k in ("rock",) if k in kit.ground])
    soft = [kit.ground[k].material for k in BLEND_ORDER
            if k in kit.ground and kit.ground[k].material not in rock]
    return rock, soft


def rock_edge(quad_mat: np.ndarray, kit: BiomeKit, wall: np.ndarray,
              seed: int = 0) -> np.ndarray:
    """``quad_mat`` with the line where soft ground meets rock (:func:`rock_layers`)
    wandering up to ``EDGE_WANDER`` quads off the grid (step 334), as step 248 wanders
    the ground's own lines: a gentle quad of either takes the material of a quad near
    it (two smooth noise fields, :data:`ROCK_SALTS`) when that quad is gentle soft
    ground or rock too, one of the two is rock, and no wall lies between them. A cliff
    or the rim's top is a region laid on the grid's cells, so without this its edge
    steps along them. Walls, water, lava and the path keep theirs. A copy; the input
    is unchanged."""
    rock, soft = rock_layers(kit)
    is_rock = np.isin(quad_mat, rock) & ~wall
    ok = (is_rock | np.isin(quad_mat, soft)) & ~wall
    if not is_rock.any() or not (ok & ~is_rock).any():
        return quad_mat
    shape = quad_mat.shape
    i, j = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing="ij")
    si = np.clip(np.rint(i + EDGE_WANDER * _edge_noise(shape, seed, ROCK_SALTS[0])),
                 0, shape[0] - 1).astype(np.int64)
    sj = np.clip(np.rint(j + EDGE_WANDER * _edge_noise(shape, seed, ROCK_SALTS[1])),
                 0, shape[1] - 1).astype(np.int64)
    # Walls in the box from a quad to its source (a summed-area table).
    sat = np.zeros((shape[0] + 1, shape[1] + 1), dtype=np.int64)
    sat[1:, 1:] = wall.astype(np.int64).cumsum(0).cumsum(1)
    i0, i1 = np.minimum(i, si), np.maximum(i, si) + 1
    j0, j1 = np.minimum(j, sj), np.maximum(j, sj) + 1
    walls_between = sat[i1, j1] - sat[i0, j1] - sat[i1, j0] + sat[i0, j0]
    take = ok & ok[si, sj] & (is_rock | is_rock[si, sj]) & (walls_between == 0)
    if not take.any():
        return quad_mat
    out = quad_mat.copy()
    out[take] = quad_mat[si, sj][take]
    return out


def wall_axes(h: np.ndarray, res: float) -> np.ndarray:
    """Per grid triangle (int, (nx-1, ny-1, 2): a quad's a-b-c, then its a-c-d, as
    ``build_wilderness_ter`` splits it), the plane its texture is laid in: the one its
    normal faces most (step 321, the box projection stock's cliffs read as). 0 when that
    is x (laid in y and z), 1 when y (laid in x and z), -1 when it faces up more than
    either (laid flat, as the ground is). A triangle's texture is then stretched at most
    sqrt(3), and a wall's (over ``WALL_DEGREES``) at most sqrt(2) / sin(WALL_DEGREES)
    (1.46: a wall facing 45 degrees between the axes at its least slope); laid flat, a
    triangle at slope s stretches it 1 / cos(s): 10 on the rim's 84-degree walls."""
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    out = []
    for gx, gy in ((hb - ha, hc - hb), (hc - hd, hd - ha)):
        gx, gy = np.abs(gx) / res, np.abs(gy) / res
        out.append(np.where(np.maximum(gx, gy) <= 1.0, -1, np.where(gx >= gy, 0, 1)))
    return np.stack(out, -1)


def blend_order(kit: BiomeKit) -> List[str]:
    """The materials that fade, by material name, the one that keeps its quads first:
    the path (:data:`PATH_REGIONS`), the rock regions (:data:`ROCK_REGIONS`), then the
    ground layers (:data:`BLEND_ORDER`)."""
    return list(dict.fromkeys(
        [kit.regions[k].material for k in PATH_REGIONS + ROCK_REGIONS if k in kit.regions]
        + [kit.ground[k].material for k in BLEND_ORDER if k in kit.ground]))


def ground_blend(quad_mat: np.ndarray, kit: BiomeKit,
                 wall: Optional[np.ndarray] = None) -> GroundBlend:
    """The :class:`GroundBlend` of per-quad materials ``quad_mat`` in ``kit``: its ground
    layers, a path (:data:`PATH_REGIONS`) over them (step 274), and the rock of a cliff
    or the mountain rim (:data:`ROCK_REGIONS`, step 334). A
    ``wall`` quad (``wall_quads``) neither fades nor lends its layer to the corners
    round it, so the change at a wall is a hard line (step 272).

    Every layer must be natural (S-278, ``generators.textures.library.kind``): a built
    material (tile, flagstone, planks) never fades into ground, so one here raises
    ``ValueError`` rather than blend by mistake (``docs/LESSONS.md``, "A texture blend
    respects what the two materials are")."""
    order = blend_order(kit)
    built = [m for m in order if material_kind(m, "ground") != "natural"]
    if built:
        raise ValueError(f"ground_blend: {built} not natural; a built material never "
                         "blends (S-278)")
    vrank, rank, name_of = _vertex_layers(quad_mat, kit, order, wall)
    qx, qy = quad_mat.shape
    # Corners a (i, j), b (i+1, j), c (i+1, j+1), d (i, j+1): build_wilderness_ter's.
    corners = np.stack([vrank[:-1, :-1], vrank[1:, :-1], vrank[1:, 1:], vrank[:-1, 1:]], -1)
    own = rank[..., None]
    other = (corners != own) & (own > 0)
    pair = np.full((qx, qy), None, dtype=object)
    weight = np.ones((qx, qy, 4), dtype=np.float64)
    family = _layer_families(kit)
    fam = {r: family.get(m, m) for r, m in name_of.items()}
    for i, j in zip(*np.nonzero(other.any(-1))):
        shown = corners[i, j].tolist()
        own = int(rank[i, j])
        layers = sorted(set(shown))
        if len(layers) == 1:
            # Another layer at every corner: settle_blend lays the quad as it.
            low, high, as_ = own, layers[0], shown
        else:
            # Two layers at its corners, or (where three layers meet, which a blend of two
            # textures cannot show: step 358) the two that leave the corners they don't
            # show to the layer most like them (dry grass for grass, dirt for mud). The
            # quad fades from its own layer if it is one of them, else from the one more
            # corners show (a tie to the higher); settle_blend lays it as that.
            best = None
            for x, p in enumerate(layers):
                for q in layers[x + 1:]:
                    as_ = [t if t in (p, q) else
                           max((p, q), key=lambda u: (fam[u] == fam[t], u)) for t in shown]
                    unlike = sum(fam[t] != fam[a] for t, a in zip(shown, as_))
                    wrong = sum(t != a for t, a in zip(shown, as_))
                    key = (unlike, wrong, own not in (p, q), -max(p, q), -min(p, q))
                    if best is None or key < best[0]:
                        best = (key, p, q, as_)
            _, p, q, as_ = best
            low = own if own in (p, q) else max((p, q), key=lambda u: (as_.count(u), u))
            high = q if low == p else p
        pair[i, j] = (name_of[low], name_of[high])
        weight[i, j] = np.where(np.array(as_) == low, 1.0, 0.0)
    shown = np.full((qx, qy, 4), None, dtype=object)
    for r, m in name_of.items():
        shown[corners == r] = m
    return GroundBlend(pair=pair, weight=weight, shown=shown, order=tuple(order))


def _layer_families(kit: BiomeKit) -> Dict[str, str]:
    """Each fading material's family, by material name (step 358): the grasses (grass,
    dry grass), the earths (dirt, mud, the path) and the rocks (:func:`rock_layers`).
    Where three layers meet round one quad, the one its blend can't show is shown as
    one of its own family."""
    out = {}
    for k in ("grass", "dry"):
        if k in kit.ground:
            out[kit.ground[k].material] = "grass"
    for k in ("dirt", "mud"):
        if k in kit.ground:
            out[kit.ground[k].material] = "earth"
    for k in PATH_REGIONS:
        if k in kit.regions:
            out[kit.regions[k].material] = "earth"
    for m in rock_layers(kit)[0]:
        out[m] = "rock"
    return out


def _vertex_layers(quad_mat: np.ndarray, kit: BiomeKit, order: List[str],
                   wall: Optional[np.ndarray]) -> Tuple[np.ndarray, np.ndarray, Dict[int, str]]:
    """Per grid vertex, the rank of the layer it shows (int, (nx, ny)); per quad, its
    own rank (0 for a wall or a material that never fades); and each rank's material
    (:func:`ground_blend`'s vertex rule)."""
    rank_of = {m: len(order) - i for i, m in enumerate(order)}      # higher keeps
    name_of = {r: m for m, r in rank_of.items()}
    qx, qy = quad_mat.shape
    rank = np.zeros((qx, qy), dtype=np.int64)
    for m, r in rank_of.items():
        rank[quad_mat == m] = r
    if wall is not None:
        rank[wall] = 0
    # A vertex's layer: the highest rank among the (up to 4) quads round it that holds
    # enough of them (:data:`CORNER_SHARE`); where none does, the highest there is.
    pad = np.zeros((qx + 2, qy + 2), dtype=np.int64)
    pad[1:-1, 1:-1] = rank
    round_ = [pad[:-1, :-1], pad[1:, :-1], pad[:-1, 1:], pad[1:, 1:]]
    vrank = np.maximum.reduce(round_)
    shared = np.zeros_like(vrank)
    soft = {kit.ground[k].material for k in CORNER_SHARE_LAYERS if k in kit.ground}
    for m, r in rank_of.items():
        need = CORNER_SHARE if m in soft else 1
        held = sum((q == r).astype(np.int64) for q in round_) >= need
        shared = np.where(held & (r > shared), r, shared)
    vrank = np.where(shared > 0, shared, vrank)
    vrank = _break_squares(vrank, rank, {rank_of[m] for m in soft if m in rank_of})
    fringes = _fringe_ranks(kit, rank_of)
    vrank = _ground_fringe(vrank, rank, fringes)
    vrank = _two_layers(vrank, rank)
    vrank = _ground_fringe(vrank, rank, fringes)
    return vrank, rank, name_of


def _fringe_ranks(kit: BiomeKit, rank_of: Mapping[str, int]):
    """:data:`FRINGES` by rank: per family, (its ranks, the rank its mixed border takes,
    the ranks that give way to it)."""
    family = _layer_families(kit)
    out = []
    for fam, take, give in FRINGES:
        if take not in kit.ground or kit.ground[take].material not in rank_of:
            continue
        members = {r for m, r in rank_of.items() if family.get(m) == fam}
        movable = {rank_of[kit.ground[k].material] for k in give
                   if k in kit.ground and kit.ground[k].material in rank_of}
        if len(members) > 1 and movable:
            out.append((members, rank_of[kit.ground[take].material], movable))
    return out


def _ground_fringe(vrank: np.ndarray, rank: np.ndarray, fringes) -> np.ndarray:
    """``vrank`` (a layer rank per grid vertex) with no patch of other grounds meeting two
    layers of one family at once (step 367, :func:`_fringe_ranks`). Where a patch (the
    vertices of the families other than this one, joined through the fading quads they
    share) has two of the family round it (grass and dry grass round the wall's dirt
    band; dirt and mud on a river bank, beside the grass), the line between them runs
    into it, and some triangle there has all three at its corners (Sperner's lemma): a
    blend of two textures showed one of them as the wrong one, a hard, square-cornered
    seam (the user, 2026-12-08: "one additional case where it connects to green grass").
    The corners that share a fading quad with such a patch and show a layer that gives
    way then show the one the border takes (dry grass; dirt), which :func:`ground_fringe`
    lays on the quads round such a patch, so a quad round each of those corners holds it:
    the patch fades into one layer all round and that layer into the next, lines that
    never meet. (The layer most of the border shows was tried for the grasses: it pulled
    every dry patch back from the dirt by a band of grass, undoing step 358's dirt
    fading into dry grass, in grid-stepped shapes.) Repeated while a fringe makes another
    patch's border mixed (a corner only ever moves to the layer the border takes, so it
    ends). A copy when any moves."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    out = vrank
    nvx, nvy = vrank.shape
    soft = rank > 0
    corner_ids = np.arange(nvx * nvy).reshape(nvx, nvy)
    quad_corners = np.stack([corner_ids[:-1, :-1], corner_ids[1:, :-1],
                             corner_ids[1:, 1:], corner_ids[:-1, 1:]], -1)[soft]   # (q, 4)
    n = nvx * nvy
    for members, take, give in fringes:
        member_ranks = np.array(sorted(members))
        for _ in range(8):
            flat = out.ravel()
            is_member = np.isin(flat, member_ranks)
            other = (flat > 0) & ~is_member
            if not other.any():
                break
            # The other families' vertices, joined through the fading quads they share.
            c_other = other[quad_corners]
            rows, cols = [], []
            for k in range(4):
                for m in range(k + 1, 4):
                    pair = c_other[:, k] & c_other[:, m]
                    rows.append(quad_corners[pair, k])
                    cols.append(quad_corners[pair, m])
            r = np.concatenate(rows)
            c = np.concatenate(cols)
            graph = coo_matrix((np.ones(len(r), dtype=np.int8), (r, c)), shape=(n, n))
            _, comp = connected_components(graph, directed=False)
            # Each patch's border: the family's corners of the fading quads that touch it.
            border_v, border_c = [], []
            for k in range(4):
                for m in range(4):
                    sel = c_other[:, k] & is_member[quad_corners[:, m]]
                    border_v.append(quad_corners[sel, m])
                    border_c.append(comp[quad_corners[sel, k]])
            bv = np.concatenate(border_v)
            bc = np.concatenate(border_c)
            if not len(bv):
                break
            lab = flat[bv]
            kinds = np.zeros(int(comp.max()) + 1, dtype=np.int64)
            for g in member_ranks:
                has = np.zeros(len(kinds), dtype=bool)
                has[bc[lab == g]] = True
                kinds += has
            sel = (kinds > 1)[bc] & np.isin(lab, list(give))
            if not sel.any():
                break
            if out is vrank:
                out = vrank.copy()
            out.ravel()[bv[sel]] = take
    return out


def _quad_excess(vrank: np.ndarray, rank: np.ndarray, i: int, j: int) -> int:
    """How many layers past two quad ``(i, j)``'s corners show (0 for a quad that never
    fades: a wall or a material outside the blend)."""
    if rank[i, j] <= 0:
        return 0
    return max(0, len({int(vrank[i, j]), int(vrank[i + 1, j]), int(vrank[i + 1, j + 1]),
                       int(vrank[i, j + 1])}) - 2)


def _two_layers(vrank: np.ndarray, rank: np.ndarray) -> np.ndarray:
    """``vrank`` (a layer rank per grid vertex) with no fading quad showing more than two
    layers at its corners (step 358). A blend material fades between two textures, so a
    quad whose corners show three (grass and dry grass meeting the dirt at a wall's foot
    in steps) showed one of them as the wrong layer, cut hard against the quad beside
    it: the user's "squares ... when dirt touches dry ground" (2026-12-08). One corner,
    or two, of such a quad take, each of the layers the quads round it hold, the ones
    that leave the fewest layers over two in the quads round them, a move made only when
    it lowers that count (so it ends): the fewest corners moved, then the layers more
    quads round them hold, then the higher, then their place. A copy when any moves."""
    qx, qy = rank.shape
    out = vrank

    def around(v):
        return [(a, b) for a in (v[0] - 1, v[0]) for b in (v[1] - 1, v[1])
                if 0 <= a < qx and 0 <= b < qy]

    def excess(quads) -> int:
        return sum(_quad_excess(out, rank, a, b) for a, b in quads)

    for _ in range(8):
        corners = np.stack([out[:-1, :-1], out[1:, :-1], out[1:, 1:], out[:-1, 1:]], -1)
        s = np.sort(corners, -1)
        bad = ((1 + (np.diff(s, axis=-1) != 0).sum(-1)) > 2) & (rank > 0)
        if not bad.any():
            break
        if out is vrank:
            out = vrank.copy()
        changed = False
        for i, j in zip(*np.nonzero(bad)):
            i, j = int(i), int(j)
            if _quad_excess(out, rank, i, j) == 0:
                continue
            verts = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            options = {v: sorted({int(rank[q]) for q in around(v)} - {0, int(out[v])})
                       for v in verts}
            moves = [((v,), (g,)) for v in verts for g in options[v]]
            moves += [((v, w), (g, h)) for x, v in enumerate(verts) for w in verts[x + 1:]
                      for g in options[v] for h in options[w]]
            best = None
            for vs, gs in moves:
                quads = sorted({q for v in vs for q in around(v)})
                before = excess(quads)
                was = [int(out[v]) for v in vs]
                for v, g in zip(vs, gs):
                    out[v] = g
                after = excess(quads)
                for v, g in zip(vs, was):
                    out[v] = g
                if after >= before:
                    continue
                held = sum(int(rank[q]) == g for v, g in zip(vs, gs) for q in around(v))
                key = (after - before, len(vs), -held, tuple(-g for g in gs), vs)
                if best is None or key < best[0]:
                    best = (key, vs, gs)
            if best is not None:
                for v, g in zip(best[1], best[2]):
                    out[v] = g
                changed = True
        if not changed:
            break
    return out


def settle_blend(quad_mat: np.ndarray, blend: GroundBlend) -> Tuple[np.ndarray, GroundBlend]:
    """``quad_mat`` and ``blend`` with each quad that shows other layers at all four
    corners laid as the one it fades into (step 345: a lone quad gives way to the ground
    round it, :data:`CORNER_SHARE`): plain where every corner shows that layer, else
    fading from it into the layer its other corners show (S-352: laid plain, a quad with
    two layers at its corners cut hard against its neighbour on the corners it did not
    take). A quad that fades from a layer other than its own (its own at none of its
    corners, step 358: :func:`ground_blend` fades it between the two its corners show) is
    laid as the layer it fades from. So no material is left that no quad shows. Copies
    when any quad moves."""
    blended = blend.blended()
    gone = blended & (blend.weight.max(-1) == 0.0)
    moved = np.zeros_like(blended)
    for i, j in zip(*np.nonzero(blended & ~gone)):
        moved[i, j] = blend.pair[i, j][0] != quad_mat[i, j]
    if not gone.any() and not moved.any():
        return quad_mat, blend
    out, pair, weight = quad_mat.copy(), blend.pair.copy(), blend.weight.copy()
    rank = {m: len(blend.order) - i for i, m in enumerate(blend.order)}
    for i, j in zip(*np.nonzero(gone)):
        low = pair[i, j][1]
        out[i, j] = low
        pair[i, j] = None
        weight[i, j] = 1.0
        if blend.shown is None:
            continue
        corners = blend.shown[i, j].tolist()
        others = [m for m in corners if m is not None and m != low]
        if not others:
            continue
        high = max(set(others), key=lambda m: (others.count(m), rank.get(m, 0)))
        pair[i, j] = (low, high)
        weight[i, j] = [1.0 if m == low else 0.0 for m in corners]
    for i, j in zip(*np.nonzero(moved)):
        out[i, j] = pair[i, j][0]
    return out, GroundBlend(pair=pair, weight=weight, shown=blend.shown, order=blend.order)


def _break_squares(vrank: np.ndarray, rank: np.ndarray, soft: set) -> np.ndarray:
    """``vrank`` (a layer rank per grid vertex) with each lone square broken (step 345).
    A quad whose four corners show one soft layer while none of the four quads beside it
    along its edges does shows that layer in full with its fade starting on its four
    straight edges: a square on the grid (the user, 2026-12-07: a patch of dirt at a
    tree's foot, exactly one quad). One of its corners then shows the ground a quad
    round it holds instead, so the patch keeps three corners, a ragged blot with a diagonal side: the
    corner with the fewest of that layer's vertices beside it, then the fewest of its
    quads, a tie going by the corner's place. Repeated while a break makes another square
    (a corner moves once at most, so it ends). A wall quad (rank 0) is no square. A copy
    when any is broken."""
    out = vrank
    nvx, nvy = vrank.shape
    moved = np.zeros(vrank.shape, dtype=bool)
    for _ in range(8):
        pad = np.full((nvx + 2, nvy + 2), -1, dtype=np.int64)
        pad[1:-1, 1:-1] = out
        a, b, c, d = out[:-1, :-1], out[1:, :-1], out[1:, 1:], out[:-1, 1:]
        full = (a == b) & (a == c) & (a == d) & np.isin(a, list(soft)) & (rank > 0)
        fpad = np.zeros((full.shape[0] + 2, full.shape[1] + 2), dtype=np.int64)
        fpad[1:-1, 1:-1] = np.where(full, a, -1)
        same = np.zeros_like(full)
        for di, dj in ((0, 1), (2, 1), (1, 0), (1, 2)):
            same |= fpad[di:di + full.shape[0], dj:dj + full.shape[1]] == np.where(full, a, -2)
        lone = full & ~same
        if not lone.any():
            break
        if out is vrank:
            out = vrank.copy()
        changed = False
        for i, j in zip(*np.nonzero(lone)):
            i, j = int(i), int(j)
            r = int(out[i, j])
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if any(out[v] != r for v in corners):
                continue      # a neighbour's square already took a corner
            options = []
            for k, (vi, vj) in enumerate(corners):
                # The ground a quad round the corner holds, so the fade it gains reads a
                # layer that is there (never one only a wall or a farther quad has).
                q = rank[max(vi - 1, 0):vi + 1, max(vj - 1, 0):vj + 1].ravel().tolist()
                ground = [x for x in q if x > 0 and x != r]
                if not ground or moved[vi, vj]:
                    continue
                # The corner's two neighbours off the quad, along the grid.
                di, dj = (-1 if k in (0, 3) else 1), (-1 if k in (0, 1) else 1)
                beside = int(pad[vi + 1 + di, vj + 1] == r) + int(pad[vi + 1, vj + 1 + dj] == r)
                g = max(set(ground), key=lambda x: (ground.count(x), x))
                options.append(((beside, q.count(r), (i * 7 + j * 13 + k) % 4), (vi, vj), g))
            if options:
                _, (vi, vj), g = min(options)
                out[vi, vj] = g
                moved[vi, vj] = True
                changed = True
        if not changed:
            break
    return out


def blends_ground(spec: ZoneSpec) -> bool:
    """Whether ``spec``'s wilderness TER fades its ground (step 268): every wilderness,
    and an outdoor dungeon's host since step 271 (``outdoor_dungeon.build_outdoor_ter``
    carries the blend through the Apron)."""
    return True


def grid_heights(land: Landscape, kit: BiomeKit) -> np.ndarray:
    """The TER's grid vertex heights (float64, shape ``land.bowl.heights``):
    the bowl's heights with the water bed sunk under the kit's water quads.
    ``build_wilderness_ter`` writes exactly these; the World carries them."""
    return sink_water_bed(np.asarray(land.bowl.heights, dtype=np.float64),
                          _wet_quads(land, kit), float(land.matrix.water_level))


# ---------------------------------------------------------------------------
# Spec, mesh and gate
# ---------------------------------------------------------------------------

def wilderness_spec(name: str, seed: int, edges: Optional[Mapping[str, str]] = None,
                    biome: str = DEFAULT_BIOME,
                    landform: Optional[Landform] = None,
                    zone_size: ZoneSize = None,
                    lava: bool = False) -> ZoneSpec:
    """A ``ZoneSpec`` for an open wilderness: no rooms, the bowl's regions,
    one material per region kind present, Spawn as the safe point.

    ``landform`` and ``zone_size`` (an outdoor dungeon's, or a wilderness's from the
    plan's Size: a side or ``[width, depth]``) are recorded in the
    wilderness payload only when given, so plain wilderness specs are
    unchanged; the payload records the PLACED Landform. ``lava`` (a lava
    theme) is recorded only when on."""
    norm = normalise_edges(edges)
    land = synthesize_landscape(seed, norm, biome, landform, zone_size, lava)
    kit = load_biome_kit(biome)
    payload = {"biome": biome, "edges": norm}
    if zone_size:
        payload["zone_size"] = zone_size_value(zone_size)
    if landform is not None:
        payload["landform"] = land.matrix.landform.to_dict()
    if lava:
        payload["lava"] = True
    spec = ZoneSpec(name=name, zone_type="wilderness", style_profile="outdoor",
                    seed=seed, wilderness=payload)
    spec.ambient_light = kit.ambient_light
    kit_mats = kit.materials()
    for mat_name in sorted(set(_shown_materials(land, kit, seed).ravel())):
        m = kit_mats[mat_name]
        spec.materials[mat_name] = MaterialSpec(
            name=mat_name, texture=f"{mat_name}.dds", color=m.color,
            description=m.description)
    spec.regions = list(land.bowl.regions)
    spec.water_level = float(land.matrix.water_level)
    if _wet_quads(land, kit).any():
        # Task 6: the visual water plane gets its own (alpha) material and an
        # AWT region per water body — only where the kit declares water (11.4).
        m = kit_mats[WATER_SURFACE_MATERIAL]
        spec.materials[WATER_SURFACE_MATERIAL] = MaterialSpec(
            name=WATER_SURFACE_MATERIAL, texture=f"{WATER_SURFACE_MATERIAL}.dds",
            shader=SHADER_ALPHA, color=m.color, description=m.description)
        spec.regions += water_regions(land.synth.node_type, land.synth.origin,
                                      land.synth.resolution, spec.water_level)
    spec.safe_point = _spawn_world_point(land.synth, land.matrix, land.bowl.heights)
    return spec


def build_wilderness_ter(spec: ZoneSpec, ter_name: str, ter_version: int,
                         blend: Optional[bool] = None) -> TerFile:
    """Triangulate the spec's bowl heightfield into a TER, materials from the
    biome kit. Same vertex frame and triangulation as ``build_bowl_ter`` (so
    the bowl gate's bands and Spawn line up), vectorised. Water quads also get
    a flat, passable surface at the water level (task 6, see ``water.py``). ``blend``:
    whether the ground fades (step 268); ``blends_ground(spec)`` when None. A wall's
    texture is laid in its own plane (step 321), on its own corner copies too."""
    land = landscape_for(spec)
    kit = load_biome_kit(spec.wilderness.get("biome", DEFAULT_BIOME))
    res = float(land.synth.resolution)
    ox, oy = land.synth.origin
    water_level = float(land.matrix.water_level)
    wet = _wet_quads(land, kit)
    h = grid_heights(land, kit)
    nx, ny = h.shape

    quad_mat = _quad_materials(land, kit, spec.seed)
    if blend is None:
        blend = blends_ground(spec)
    wall = wall_quads(h, res)
    blend = ground_blend(quad_mat, kit, wall) if blend else None
    if blend is not None:
        quad_mat, blend = settle_blend(quad_mat, blend)
    if blend is not None and not blend.blended().any():
        blend = None
    # A blend needs version 3's second UV (step 268).
    ter = TerFile(name=ter_name, magic=MAGIC_TERRAIN,
                  version=ter_version if blend is None else max(ter_version, 3))
    # A material only blend quads use (their first texture) gets no plain entry: stock
    # leaves no material unused (step 345: a quad can fade from rock with none plain).
    plain = quad_mat if blend is None else quad_mat[~blend.blended()]
    names = sorted(set(plain.ravel()) | ({WATER_SURFACE_MATERIAL} if wet.any() else set()))
    index = {n: i for i, n in enumerate(names)}

    def texture(n: str) -> str:
        return spec.materials[n].texture if n in spec.materials else f"{n}.dds"

    for n in names:
        shader = spec.materials[n].shader if n in spec.materials else "Opaque_MaxCB1.fx"
        mat = Material(index=index[n], name=n, shader=shader)
        mat.add_diffuse(texture(n))
        ter.materials.append(mat)
    for low, high in (blend.names() if blend is not None else []):
        # Stock's blend (beastdomain's ``beaststone2dirt``) without its coverage map.
        k = index[blend_name(low, high)] = len(ter.materials)
        mat = Material(index=k, name=blend_name(low, high), shader=SHADER_BLEND)
        mat.add_diffuse(texture(low))
        mat.properties += [MaterialProperty.string(PROP_DIFFUSE1, texture(high)),
                           MaterialProperty.string(PROP_FALLBACK, texture(low))]
        mat.add_shininess(BLEND_SHININESS)
        ter.materials.append(mat)

    # Vertices: cell-centre XY (the bowl's frame), gradient normals.
    gx, gy = np.gradient(h, res)
    nlen = np.sqrt(gx ** 2 + gy ** 2 + 1.0)
    ii, jj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    xs = (ox + (ii + 0.5) * res).ravel().tolist()
    ys = (oy + (jj + 0.5) * res).ravel().tolist()
    zs = h.ravel().tolist()
    nxs = (-gx / nlen).ravel().tolist()
    nys = (-gy / nlen).ravel().tolist()
    nzs = (1.0 / nlen).ravel().tolist()
    # Planar UVs, one texture repeat per UV_REPEAT u.
    us = [x / UV_REPEAT for x in xs]
    vs = [y / UV_REPEAT for y in ys]
    ter.vertices = [Vertex(x=x, y=y, z=z, nx=a, ny=b, nz=c, u=u, v=v)
                    for x, y, z, a, b, c, u, v
                    in zip(xs, ys, zs, nxs, nys, nzs, us, vs)]

    # Two CCW (from +Z) triangles per quad, material from the biome kit.
    qi, qj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij")
    a = (qi * ny + qj).ravel()
    b = ((qi + 1) * ny + qj).ravel()
    c = ((qi + 1) * ny + qj + 1).ravel()
    d = (qi * ny + qj + 1).ravel()
    mats = np.array([index.get(m, -1) for m in quad_mat.ravel()], dtype=np.int64)
    # Triangles on their own copies of their corners (stock splits a vertex wherever its
    # texture or its mapping changes), each copy keyed (grid vertex, material, tag): a
    # fading quad's carry its weight in the second UV (step 268, tag the weight); a
    # wall's carry its texture laid in its own plane (step 321, tag 2 + the axis its
    # triangle faces). Copies with the same key are one.
    tri = np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1)   # (quads, 2, 3)
    tri_mat = np.repeat(mats[:, None], 2, 1)
    parts = []          # (flat triangle indices, quad * 2 + its triangle; each corner's tag)
    if blend is not None:
        q = np.nonzero(blend.blended().ravel())[0]
        mats[q] = [index[blend_name(*p)] for p in blend.pair.ravel()[q]]
        tri_mat[q] = mats[q, None]
        w = blend.weight.reshape(-1, 4)[q].astype(np.int64)
        parts.append((np.stack([2 * q, 2 * q + 1], 1).ravel(),
                      np.stack([w[:, [0, 1, 2]], w[:, [0, 2, 3]]], 1).reshape(-1, 3)))
    if wall.any():
        # A wall quad's triangles, each laid in the plane it faces (one facing up stays
        # on the grid's own vertices, laid flat).
        axis = np.where(wall.ravel()[:, None], wall_axes(h, res).reshape(-1, 2), -1).ravel()
        t = np.nonzero(axis >= 0)[0]
        parts.append((t, np.repeat(2 + axis[t, None], 3, 1)))
    if parts:
        t = np.concatenate([p[0] for p in parts])
        tag = np.concatenate([p[1] for p in parts])
        flat, flat_mat = tri.reshape(-1, 3), tri_mat.ravel()
        corner = flat[t]
        key = np.stack([corner.ravel(), np.repeat(flat_mat[t], 3), tag.ravel()], 1)
        uniq, inv = np.unique(key, axis=0, return_inverse=True)
        # No vertex without a triangle, as stock has none (step 283): a grid vertex only
        # split triangles touch becomes its first copy (the grid keeps its (i, j) index);
        # the other copies follow the grid, renumbered.
        plain = np.ones(len(flat), dtype=bool)
        plain[t] = False
        used = np.zeros(nx * ny, dtype=bool)
        used[flat[plain].ravel()] = True
        g, first = np.unique(uniq[:, 0], return_index=True)
        fold = np.zeros(len(uniq), dtype=bool)
        fold[first[~used[g]]] = True
        to = np.empty(len(uniq), dtype=np.int64)
        to[fold] = uniq[fold, 0]
        to[~fold] = nx * ny + np.arange(int((~fold).sum()))
        tri = flat.copy()
        tri[t] = to[inv.reshape(corner.shape)]
        # Each copy from its grid vertex as laid, not as a copy folded into it before
        # (step 334: a wall's copy folded first would lend a fading copy its wall UV).
        grid = ter.vertices[:nx * ny]
        for k, (gv, _m, tg) in enumerate(uniq.tolist()):
            v = grid[gv]
            if tg >= 2:
                # A wall: the texture in the plane of the axis it faces, its top up (v
                # grows down the image), at the ground's repeat; no second UV.
                u = (v.y if tg == 2 else v.x) / UV_REPEAT
                v = Vertex(x=v.x, y=v.y, z=v.z, nx=v.nx, ny=v.ny, nz=v.nz,
                           u=u, v=-v.z / UV_REPEAT)
            else:
                v = Vertex(x=v.x, y=v.y, z=v.z, nx=v.nx, ny=v.ny, nz=v.nz,
                           u=v.u, v=v.v, su=float(tg), sv=float(1 - tg))
            if fold[k]:
                ter.vertices[gv] = v
            else:
                ter.vertices.append(v)
    polys = [Polygon(v1, v2, v3, material=m, flags=0)
             for (v1, v2, v3), m in zip(tri.reshape(-1, 3).tolist(), tri_mat.ravel().tolist())]
    ter.polygons = polys
    if wet.any():
        add_water_surface(ter, wet, (ox, oy), res, water_level,
                          material=index[WATER_SURFACE_MATERIAL])
    if land.bowl.walls:
        # The invisible shell (S-326): walls, lid and floor in the one hidden material,
        # after the ground and the water, the ground uncut beneath them.
        mat = Material(index=len(ter.materials), name=HIDDEN_MATERIAL, shader=HIDDEN_SHADER)
        mat.add_diffuse(HIDDEN_TEXTURE)
        ter.materials.append(mat)
        add_shell(ter, land.bowl, land.synth, material=mat.index)
    if ter.version >= 3:
        for v in ter.vertices:
            v.color = NEUTRAL_COLOR
    return ter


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
                # An archive read back has no markers: its Sites are the spec's.
                pois = site_pois(scene) if scene.markers else sites_for(spec).pois()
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


# ---------------------------------------------------------------------------
# Trees (roadmap step 2, spec zone-generator-wilderness-trees)
# ---------------------------------------------------------------------------

#: The Density_Level when the spec doesn't name one (Req 3.1).
DEFAULT_TREES = "normal"
#: Half the player's width: trunks grow by this much for the walkability check.
PLAYER_HALF_WIDTH = 1.5
#: Raster step of the walkability check (world units).
TREE_CHECK_STEP = 2.0


def _salted_seed(*parts) -> int:
    """A 31-bit seed from ``parts`` (crc32, stable across processes). Trees
    salt their own streams so the terrain's never moves (design Decision 4)."""
    return zlib.crc32("|".join(str(p) for p in parts).encode("utf-8")) & 0x7FFFFFFF


@dataclass(frozen=True)
class Vegetation:
    """Everything the build adds for trees: the placement, one model per
    Species placed (by archive filename), their textures (by filename), the
    sidecar block and any warnings. Shared through the cache; don't mutate."""

    placement: object                  # generators.vegetation.placement.Placement
    models: Mapping[str, TerFile]
    textures: Mapping[str, bytes]
    model_index: Mapping[str, str]     # Species name -> model filename
    report: Mapping[str, object]
    warnings: Tuple[str, ...] = ()
    #: Species name -> Species, where the trees' kits differ (planted trees); else the
    #: report's kit holds them.
    species: Optional[Mapping[str, object]] = None


class _TerRef:
    """Carries the TER into the cached function without making it part of the
    key (the heights fingerprint is the key; equal heights give equal trees)."""

    def __init__(self, ter: TerFile):
        self.ter = ter

    def __hash__(self) -> int:
        return 0

    def __eq__(self, other) -> bool:
        return isinstance(other, _TerRef)


def _ter_fingerprint(ter: TerFile) -> int:
    z = np.fromiter((v.z for v in ter.vertices), dtype=np.float64, count=len(ter.vertices))
    return zlib.crc32(z.tobytes())


def vegetation_for(spec: ZoneSpec, ter: TerFile) -> Vegetation:
    """The trees for a wilderness spec and its built TER. Pure; cached on the
    spec's landscape inputs, the Density_Level and the TER's heights, so the
    builder and the bowl gate share one result. Trees keep off every Site's
    ground and Site_Clear (``sites_for``); with Sites ``none`` there are none
    and the trees are step 9's."""
    payload = spec.wilderness or {}
    edges = normalise_edges(payload.get("edges"))
    landform, zone_size = _landform_args(payload)
    keep_clear = sites_for(spec, ter).placement.clear_shapes()
    return _vegetation(int(spec.seed) & 0x7FFFFFFF,
                       tuple((s, edges[s]) for s in DEFAULT_SIDES),
                       payload.get("biome", DEFAULT_BIOME),
                       payload.get("trees", DEFAULT_TREES),
                       payload.get("trees_source", "default"),
                       (float(spec.safe_point[0]), float(spec.safe_point[1])),
                       _ter_fingerprint(ter), _TerRef(ter), landform, zone_size,
                       keep_clear, lava_arg(payload))


@lru_cache(maxsize=8)
def _vegetation(seed: int, edges: Tuple[Tuple[str, str], ...], biome: str, level: str,
                source: str, spawn_xy: Tuple[float, float], _fp: int,
                ter_ref: _TerRef, landform: Optional[Landform] = None,
                zone_size: Tuple[float, float] = (DEFAULT_ZONE_SIZE, DEFAULT_ZONE_SIZE),
                keep_clear: Tuple[Tuple[float, ...], ...] = (),
                lava: bool = False) -> Vegetation:
    from generators.vegetation.kit import load_vegetation_kit
    from generators.vegetation.models import model_name, tree_model
    from generators.vegetation.placement import grove_ratio, place_trees
    from generators.vegetation.textures import (
        bark_texture, bark_texture_name, leaf_texture, leaf_texture_name)

    land = _landscape(seed, edges, biome, landform, zone_size, lava)
    kit_id = load_biome_kit(biome).vegetation_kit
    kit = load_vegetation_kit(kit_id)
    warnings: List[str] = []
    if kit is None:
        warnings.append(f"vegetation_kit_missing:{kit_id}")
    placement = place_trees(land, ter_ref.ter, kit, level,
                            _salted_seed(seed, "vegetation", "placement"),
                            spawn_xy=spawn_xy, keep_clear=keep_clear)

    models: Dict[str, TerFile] = {}
    textures: Dict[str, bytes] = {}
    model_index: Dict[str, str] = {}
    for name in sorted({t.species for t in placement.instances}):
        sp = kit.species[name]
        fname = model_name(sp)
        model_index[name] = fname
        models[fname] = tree_model(sp, _salted_seed(seed, "vegetation", "model", name))
        tex_seed = _salted_seed(seed, "vegetation", "texture", name)
        textures[bark_texture_name(sp)] = bark_texture(sp, tex_seed)
        textures[leaf_texture_name(sp)] = leaf_texture(sp, tex_seed)

    n = len(placement.instances)
    report: Dict[str, object] = {
        "kit": kit_id, "level": level, "level_source": source,
        "counts": {k: placement.counts.get(k, 0) for k in sorted(placement.counts)},
        "total": n,
        "models": sorted(models),
        "grove_ratio": (round(grove_ratio(placement.instances, placement.eligible_area), 3)
                        if n >= 2 else None),
    }
    if placement.capped:
        report["capped"] = {"placed": n, "target": placement.target}
        warnings.append(f"vegetation_capped:{n}/{placement.target}")
    return Vegetation(placement=placement, models=models, textures=textures,
                      model_index=model_index, report=report, warnings=tuple(warnings))


# ---------------------------------------------------------------------------
# Sites (roadmap step 10, spec zone-generator-wilderness-pois)
# ---------------------------------------------------------------------------

#: The Sites control when the spec doesn't name one (POIs spec Req 8.1).
DEFAULT_SITES = "normal"


@dataclass(frozen=True)
class Sites:
    """Everything the build adds for Sites: the placement, one model per
    (kind, variant, material set) placed (by archive filename), their textures
    (by filename), each Structure in ZON order with its model, and the sidecar
    block. Shared through the cache; don't mutate."""

    placement: object                  # generators.sites.placement.SitePlacement
    models: Mapping[str, TerFile]
    textures: Mapping[str, bytes]
    structures: Tuple[Tuple[str, object], ...]   # (model filename, PlacedStructure)
    report: Mapping[str, object]

    def pois(self):
        """Every Site's POIs as the gate's ``footprints.POI`` (names
        ``site<i>:<poi>``), so the gate checks each stands on reached ground."""
        from analyzer.footprints import POI
        return tuple(POI(f"site{i}:{p.name}", p.x, p.y)
                     for i, s in enumerate(self.placement.sites) for p in s.pois)


class _SpecRef:
    """Carries the spec into the cached ``_sites`` without making it part of the key (the
    World's inputs and the Entrance are the key; equal inputs give equal Worlds)."""

    def __init__(self, spec: ZoneSpec):
        self.spec = spec

    def __hash__(self) -> int:
        return 0

    def __eq__(self, other) -> bool:
        return isinstance(other, _SpecRef)


def sites_for(spec: ZoneSpec, ter: Optional[TerFile] = None) -> Sites:
    """The Sites for a wilderness (or outdoor-dungeon) spec: the ``ground`` Socket of the
    spec's World (``world_of``) attached after the outdoor dungeon's Entrance, whose Apron
    is applied as a Terrain edit and whose Tunnel, Apron, rooms and corridors are Kept_Clear
    (``stages.entrance_attachment``, ``stages.apply_edits``, ``stages.attach_sites``).

    ``ter`` (the built TER) is not read: the World with the Apron applied holds the same
    grid. Pure; cached on the World's inputs, the Entrance, the dungeon's rooms and
    corridors and the controls, so the builder,
    the trees and the gate share one result."""
    from generators.sites.rules import DENSITIES

    payload = spec.wilderness or {}
    control = getattr(spec, "sites", DEFAULT_SITES) or DEFAULT_SITES
    if control not in DENSITIES:
        raise ValueError(f"unknown Sites control {control!r}; "
                         f"expected one of {', '.join(DENSITIES)}")
    edges = normalise_edges(payload.get("edges"))
    landform, zone_size = _landform_args(payload)
    # The dungeon's key: its Entrance, rooms and corridors (they are its Kept_Clear), so two
    # specs sharing a seed and Entrance but not their rooms never share cached Sites.
    entrance = None
    if control != "none" and "dungeon" in payload:
        entrance = json.dumps({"entrance": payload["dungeon"]["entrance"],
                               "rooms": [asdict(r) for r in spec.rooms],
                               "corridors": [asdict(c) for c in spec.corridors]},
                              sort_keys=True)
    return _sites(int(spec.seed) & 0x7FFFFFFF,
                  tuple((s, edges[s]) for s in DEFAULT_SIDES),
                  payload.get("biome", DEFAULT_BIOME), control,
                  getattr(spec, "inhabitant", "") or "",
                  getattr(spec, "sites_source", "default") or "default",
                  spec.zone_type, landform, zone_size, entrance, _SpecRef(spec),
                  getattr(spec, "rooms_seed", None), lava_arg(payload))


def _ground_world(spec: ZoneSpec, entrance: Optional[str]):
    """The spec's World with its Entrance's Attachment applied (``entrance``: ``sites_for``'s
    key; the rooms and corridors are read off ``spec``): what the ground Socket attaches
    to."""
    from generators import stages
    from generators.world import world_of

    world = world_of(spec)
    if entrance is None:
        return world
    from generators.outdoor_dungeon import Entrance
    att = stages.entrance_attachment(world, world.socket("hill0"),
                                     Entrance.from_dict(json.loads(entrance)["entrance"]), spec)
    return stages.apply_edits(world, [att])


@lru_cache(maxsize=8)
def _sites(seed: int, edges: Tuple[Tuple[str, str], ...], biome: str, control: str,
           inhabitant: str, source: str, zone_type: str,
           landform: Optional[Landform] = None,
           zone_size: Tuple[float, float] = (DEFAULT_ZONE_SIZE, DEFAULT_ZONE_SIZE),
           entrance: Optional[str] = None, spec_ref: Optional[_SpecRef] = None,
           rooms: Optional[int] = None, lava: bool = False) -> Sites:
    from generators import stages
    from generators.sites.models import model_name, structure_model
    from generators.sites.placement import SitePlacement
    from generators.sites.rules import load_sites
    from generators.textures.sites import site_texture, site_texture_name

    if control == "none":
        placement = SitePlacement(sites=[], drops=[], target=0, walkable_area=0.0,
                                  control=control, band=(0.0, 0.0))
    else:
        rules = load_sites()
        if inhabitant and inhabitant not in rules.inhabitants:
            raise ValueError(f"unknown Inhabitant {inhabitant!r}; "
                             f"expected one of {', '.join(sorted(rules.inhabitants))}")
        world = _ground_world(spec_ref.spec, entrance)
        placement = stages.attach_sites(world, world.socket("ground"), stages.rooms_seed(seed, rooms),
                                        biome=biome, control=control, inhabitant=inhabitant,
                                        rules=rules).sites

    models: Dict[str, TerFile] = {}
    textures: Dict[str, bytes] = {}
    structures: List[Tuple[str, object]] = []
    if placement.sites:
        rules = load_sites()
    for site in placement.sites:
        mset = rules.inhabitants[site.inhabitant].materials
        for st in site.structures:
            fname = model_name(st.kind, st.variant, mset)
            if fname not in models:
                model = structure_model(st.kind, st.variant, mset,
                                        _salted_seed(seed, "sites", "model", fname))
                models[fname] = model.ter
                for mat in model.ter.materials:
                    material = mat.name[len("site_"):]
                    tex = site_texture_name(material)
                    if tex not in textures:
                        textures[tex] = site_texture(
                            material, _salted_seed(seed, "sites", "texture", material))
            structures.append((fname, st))

    report: Dict[str, object] = {**placement.to_dict(), "control_source": source,
                                 "inhabitant": inhabitant, "models": sorted(models)}
    return Sites(placement=placement, models=models, textures=textures,
                 structures=tuple(structures), report=report)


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


def _grid_ids(ter: ColumnMesh, nx: int, ny: int) -> np.ndarray:
    """For each TER vertex, the grid vertex it is: itself for the first ``nx * ny``, the
    grid vertex at the same point for a fading quad's or a wall's copy of a corner (steps
    268 and 321), else -1 (a water surface's, a Mouth's or a dungeon's vertex). A copy
    sits exactly on its grid point and carries a blend weight (``su + sv == 1``), or is
    a wall's: its grid vertex's own normal with its texture laid up the wall
    (``v == -z / UV_REPEAT``). A water surface's or a Mouth's vertex has neither (a
    Mouth's jamb is laid up its face too, but its normal is level)."""
    g = nx * ny
    x, y, z = (ter.column(k) for k in ("x", "y", "z"))
    out = np.arange(len(x), dtype=np.int64)
    if len(out) <= g:
        return out
    res = float(x[ny] - x[0]) if nx > 1 else 1.0
    i = np.rint((x[g:] - x[0]) / res).astype(np.int64)
    j = np.rint((y[g:] - y[0]) / res).astype(np.int64)
    inside = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
    k = np.where(inside, i * ny + j, 0)
    weighted = (ter.column("su") + ter.column("sv"))[g:] == 1.0
    n = [ter.column(c) for c in ("nx", "ny", "nz")]
    wall = ((ter.column("v")[g:] == -z[g:] / UV_REPEAT)
            & np.logical_and.reduce([c[k] == c[g:] for c in n]))
    same = inside & (weighted | wall) & (x[k] == x[g:]) & (y[k] == y[g:]) & (z[k] == z[g:])
    out[g:] = np.where(same, k, -1)
    return out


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


def ground_scene(spec: ZoneSpec, ter: TerFile) -> Scene:
    """What a build of ``spec`` on ``ter`` stands on the open ground, as a scene, for a caller
    with a mesh and no build (tests, sweeps): the trees, the Sites and the Sites' Props
    (room-decor task 20). A Vegetation missing a Species' model (hand-built in tests) gets
    the kit's, the model the builder would pack."""
    from dataclasses import replace

    from generators.builder import decor_for
    from generators.to_scene import to_scene

    veg = vegetation_for(spec, ter)
    missing = sorted({t.species for t in veg.placement.instances} - set(veg.model_index))
    if missing:
        from generators.vegetation.kit import load_vegetation_kit
        from generators.vegetation.models import model_name, tree_model

        biome = (spec.wilderness or {}).get("biome", DEFAULT_BIOME)
        kit = load_vegetation_kit(load_biome_kit(biome).vegetation_kit)
        models, index = dict(veg.models), dict(veg.model_index)
        for name in missing:
            sp = kit.species[name]
            index[name] = model_name(sp)
            models[index[name]] = tree_model(
                sp, _salted_seed(int(spec.seed) & 0x7FFFFFFF, "vegetation", "model", name))
        veg = replace(veg, models=models, model_index=index)
    sites = sites_for(spec, ter)
    decor = decor_for(spec, ter, [], rooms=False)
    return to_scene(spec, ter, textures={}, trees=veg, sites=sites, decor=decor)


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

