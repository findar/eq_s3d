"""
generators/wilderness/biome.py
------------------------------
Biome kits (wilderness spec task 7, Requirement 11).

A biome is DATA, not a generator: ``styles/biomes.json`` names, per biome, the
ground-texture layers, the region materials, a water-presence flag, the
sky/fog tint and a vegetation-kit id. :func:`load_biome_kit` reads one entry;
:func:`ground_materials` applies it over the shared terrain core, choosing a
material per fine quad from the cell's region kind and, on the playable plains,
its slope, height and moisture (distance to water).

The vegetation-kit id is carried only (trees are roadmap step 2).
"""

from __future__ import annotations

import json
import zlib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, Mapping, Optional, Tuple

import numpy as np
from scipy.ndimage import distance_transform_cdt, distance_transform_edt, maximum_filter

from generators.field.noise import _value_noise_3d

BIOMES_PATH = Path(__file__).resolve().parents[2] / "styles" / "biomes.json"

Color = Tuple[int, int, int]


@dataclass(frozen=True)
class KitMaterial:
    """One material a kit can put on the ground."""

    material: str
    color: Color
    description: str


@dataclass(frozen=True)
class BiomeKit:
    """One biome's entry from ``styles/biomes.json``."""

    name: str
    description: str
    water: bool
    sky_tint: Color
    fog_tint: Color
    fog_range: Tuple[float, float]
    ambient_light: Tuple[float, float, float]
    vegetation_kit: str
    ground: Mapping[str, KitMaterial]   # grass / dry / dirt / mud / rock
    regions: Mapping[str, KitMaterial]  # Node_Type (+ water_surface) -> material
    rules: Mapping[str, float]

    def materials(self) -> Dict[str, KitMaterial]:
        """Every material the kit can emit, by material name."""
        out: Dict[str, KitMaterial] = {}
        for m in (*self.ground.values(), *self.regions.values()):
            out.setdefault(m.material, m)
        return out

    def advisory(self) -> Dict[str, object]:
        """The look the binary can't carry (sky/fog tint, vegetation kit): advisory
        data, re-derived from the biome name rather than stored on the spec."""
        return {"sky_tint": list(self.sky_tint), "fog_tint": list(self.fog_tint),
                "fog_range": list(self.fog_range), "vegetation_kit": self.vegetation_kit}


def _material(d: Mapping) -> KitMaterial:
    return KitMaterial(material=d["material"], color=tuple(d["color"]),
                       description=d.get("description", ""))


@lru_cache(maxsize=None)
def _table(path: str) -> Dict[str, dict]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_")}


def biome_names(path: Optional[Path] = None) -> Tuple[str, ...]:
    return tuple(sorted(_table(str(path or BIOMES_PATH))))


def load_biome_kit(biome: str, path: Optional[Path] = None) -> BiomeKit:
    """The kit for ``biome`` (from ``BIOMES_PATH`` unless ``path`` is given).
    Raises ``KeyError`` naming the known biomes."""
    table = _table(str(path or BIOMES_PATH))
    if biome not in table:
        raise KeyError(f"no biome kit {biome!r}; known: {', '.join(sorted(table))}")
    d = table[biome]
    return BiomeKit(
        name=biome,
        description=d.get("description", ""),
        water=bool(d.get("water", False)),
        sky_tint=tuple(d["sky_tint"]),
        fog_tint=tuple(d["fog_tint"]),
        fog_range=tuple(float(x) for x in d["fog_range"]),
        ambient_light=tuple(float(x) for x in d["ambient_light"]),
        vegetation_kit=d["vegetation_kit"],
        ground={k: _material(v) for k, v in d["ground"].items()},
        regions={k: _material(v) for k, v in d["regions"].items()},
        rules={k: float(v) for k, v in d.get("rules", {}).items()},
    )


# Step 248 (S-248-Req-1): how far, in quads, a ground boundary may wander off
# its exact contour, and the noise's feature size in quads.
EDGE_WANDER = 1.5
EDGE_SCALE = 2.5
# Raw value noise spreads thinly (std ~0.3); the gain stretches it toward
# the full [-1, 1] so a boundary actually uses its wander.
EDGE_GAIN = 2.0


def _edge_noise(shape: Tuple[int, int], seed: int, salt: int) -> np.ndarray:
    """Smooth value noise in [-1, 1] per quad, features ``EDGE_SCALE`` quads
    across with a finer octave on top; vectorised over the whole grid."""
    i, j = np.meshgrid(np.arange(shape[0], dtype=np.float64),
                       np.arange(shape[1], dtype=np.float64), indexing="ij")
    s = (seed + salt * 7919) & 0x7FFFFFFF
    n = (_value_noise_3d(i / EDGE_SCALE, j / EDGE_SCALE, np.zeros_like(i), s) * (2 / 3)
         + _value_noise_3d(i * 2 / EDGE_SCALE, j * 2 / EDGE_SCALE, np.full_like(i, 0.5), s + 1)
         * (1 / 3))
    return np.clip(n.astype(np.float64) * EDGE_GAIN, -1.0, 1.0)


def _wander(field: np.ndarray, noise: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The offset that moves ``field``'s contours by ``noise * EDGE_WANDER``
    quads: the noise scaled by the field's change per quad, measured over the
    ``mask`` quads only (each other quad takes its nearest masked value first,
    so a rim wall beside the plains doesn't read as a steep ground contour)."""
    if not mask.any():
        return np.zeros_like(field)
    idx = distance_transform_edt(~mask, return_distances=False, return_indices=True)
    gi, gj = np.gradient(field[tuple(idx)])
    # The steepest change within reach: a step-like edge (a terrace lip) still
    # lends its scale to the flat quads beside it, so its line can wander too.
    reach = 2 * int(np.ceil(EDGE_WANDER)) + 1
    return noise * EDGE_WANDER * maximum_filter(np.hypot(gi, gj), size=reach)


def _top(value: np.ndarray, among: np.ndarray, count: int) -> np.ndarray:
    """The ``count`` quads of ``among`` with the highest ``value`` (stable
    ties): a jittered rule keeps exactly its exact rule's share."""
    out = np.zeros(value.shape, dtype=bool)
    flat = np.flatnonzero(among)
    if count > 0:
        order = np.argsort(-value.ravel()[flat], kind="stable")
        out.ravel()[flat[order[:count]]] = True
    return out


def ground_materials(kit: BiomeKit, node_type: np.ndarray, heights: np.ndarray,
                     resolution: float) -> np.ndarray:
    """Per fine QUAD (shape ``(nx-1, ny-1)``), the material name its two
    triangles use.

    Region kinds other than ``plains`` take the kit's region material. Plains
    quads are layered: rock above ``rock_slope``, dirt above ``dirt_slope``,
    mud within ``wet_distance`` cells of water, dry grass on the highest
    ``1 - dry_height_quantile`` of the plains, grass everywhere else. The
    dirt, mud and dry lines wander up to ``EDGE_WANDER`` quads off their exact
    contours by smooth noise seeded from ``heights`` (step 248); rock is exact.
    """
    h = np.asarray(heights, dtype=np.float64)
    node = node_type[:-1, :-1]
    # Quad slope: the steeper of its two triangles (a-b-c and a-c-d, the TER's
    # split), from the quad's own corners — a vertex gradient would bleed a
    # neighbouring rim wall onto the plains cell beside it.
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    slope = np.maximum(np.hypot(hb - ha, hc - hb), np.hypot(hc - hd, hd - ha)) / resolution
    quad_h = (ha + hb + hc + hd) / 4.0

    out = np.empty(node.shape, dtype=object)
    fallback = kit.ground["grass"].material
    for kind in np.unique(node):
        mat = kit.regions.get(kind)
        out[node == kind] = mat.material if mat else fallback

    plains = node == "plains"
    if not plains.any():
        return out
    r = kit.rules
    # Step 248: each soft rule thresholds its value plus a smooth noise offset
    # scaled to move the boundary up to EDGE_WANDER quads, so the line between
    # two layers wanders like a painted stroke instead of stepping on the grid.
    # Seeded from the heights, so the same seed gives the same ground.
    seed = zlib.crc32(np.ascontiguousarray(h).tobytes())
    # Rock is exact, and the gradients that scale the jitter skip it (a wall
    # beside flat ground is not a gentle contour to wander along).
    rock = slope > r.get("rock_slope", np.inf)
    soft = plains & ~rock
    wet_src = np.isin(node, ("water", "river"))
    wet_n = int(r.get("wet_distance", 0))
    wet = np.zeros_like(plains)
    if wet_n > 0 and wet_src.any():
        # Mud: distance to water in quads (city-block, as the old 4-connected
        # dilation), its line pushed in and out by the noise, its share kept.
        wet_d = distance_transform_cdt(~wet_src, metric="taxicab").astype(np.float64)
        wet = _top(-(wet_d + EDGE_WANDER * _edge_noise(node.shape, seed, 1)), soft,
                   int((soft & (wet_d <= wet_n)).sum()))
    dry_v = quad_h + _wander(quad_h, _edge_noise(node.shape, seed, 2), soft)
    dry_cut = np.quantile(dry_v[plains], r.get("dry_height_quantile", 1.0))
    # Dirt: the slope band below rock, its line jittered but its share kept
    # (the slope field is rough, so a plain offset would grow the band).
    dirt_v = slope + _wander(slope, _edge_noise(node.shape, seed, 3), soft)
    dirt = _top(dirt_v, soft, int((soft & (slope > r.get("dirt_slope", np.inf))).sum()))

    layer = np.full(node.shape, "grass", dtype=object)
    layer[dry_v > dry_cut] = "dry"
    layer[wet] = "mud"
    layer[dirt] = "dirt"
    # Rock stays exact: a steep face is rock wherever it is steep.
    layer[rock] = "rock"
    for name, mat in kit.ground.items():
        out[plains & (layer == name)] = mat.material
    return out
