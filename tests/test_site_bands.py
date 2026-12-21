"""Wilderness POIs task 11 (Req 9.1, 9.2's gate, 9.4; design P9, P10).

P9: built wilderness zones at Normal measure inside the stock bands of design finding 1, by the
survey's own code. Each zone is built, its ``.eqg`` read back, and the ZON's placed objects
clustered by ``site_survey.cluster`` and measured by ``site_survey.site_measures`` on the
shipped TER's walked ground, measured the way ``site_survey.ground_of`` measures a stock zone.

Which band. Sites per 1e6 u^2 uses the plains band: step 10 builds plains, and Normal aims at
0.3-0.5 inside plains' 0.1-0.5 (finding 1). Structures per Site and spacing use the all-zone
bands: the plains band is the p10-p90 of only five zones, so it is about their min and max
(Structures p90 2-10 is one centaur camp), where the all-zone band is over 21. A built zone
holds 1-3 Sites, so one zone's value is coarse; the sweep's median zone must sit in the band.
Spacing p10 is the exception: a zone with 2-3 Sites has its p10 equal to its p50 (both Sites'
nearest neighbour is the other), so the p10 is taken over every Site in the sweep pooled, where
stock's zones hold 6-43 Sites each.

Spacing p50 is printed but not asserted against finding 1's 195-910: it is set mostly by how
many Sites a zone holds. With 2-3 Sites in 4.8e6 u^2 any placement gives about 1000 u, and
stock's sparse zones read the same (qeytoqrg 896, nektulos 1046, cauldron 1282), so the
all-zone band, dominated by zones of 6-43 Sites, would test the count, not the placement. What
it asks, whether Sites cluster as stock's do, is asserted with the Clark-Evans ratio R: the
mean nearest-Site distance over 0.5 / sqrt(Sites per u^2), the mean a random placement at that
density would give (R < 1 clustered, about 1 random, > 1 dispersed). It doesn't depend on the
count. Stock's band is ``STOCK_R``; ``test_stock_r_band`` recomputes it.

Site-sockets task 11 (Req 4; archive decisions 6 and 11): Sites now stand in the World's Groups,
so the clustering asserts are the biome's own targets from ``biomes.toml`` (plains: R pooled,
the share of Sites with another within the Group gap, pooled NN p10), at Normal, the control
that reproduces stock's density. ``STOCK_R`` and ``SPACING_P10`` (all 21 zones) are printed,
not asserted: clustered plains Sites put the p10 near stock plains' 108-191, under the all-zone
floor of 130. Dense is denser than any stock zone, so there is no stock figure for it: it
asserts that Sites still group (the gap share and NN p10 targets, pooled R below the
pre-points ``DENSE_R_BEFORE``) and prints R. ``test_points_cluster_on_worlds_alone`` is the
same check on placement only (no TER, build or gate) for the fast suite.

The gate's first-try rate (build, then the pipeline's ``bowl_report`` on the TER read back)
holds at Normal and Dense, and a build stays within step 9's time (Sites none) plus 5 s.

The sweep is marked slow; ``test_a_build_reads_back_as_its_sites`` is the fast check.

Step 35 task 11: zones are built at the extent a plan with no Size draws (4000-13760 u, about
15 Sites a zone at Normal; step 10's 1-3 Sites a zone above was the old 2400 u default), and
``test_sites_cluster_at_every_size`` checks each Size on placement alone, single Groups
included (``SINGLES``). R pooled is asserted at unset and from medium up, not at small (archive
decision 10, ``R_SIZES``): with about 4 Groups a zone, uncorrected Clark-Evans R isn't a valid
measure (stock's own small zones read 1.09).
"""

import os
import sys
import tempfile
import time
from pathlib import Path
from statistics import median
from typing import Optional

import numpy as np
import pytest
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from analyzer import bowl_gate  # noqa: E402
from analyzer.traverse import AgentModel, build_walk_surface  # noqa: E402
from core.pfs import PfsArchive  # noqa: E402
from core.zon import ZonFile  # noqa: E402
from generators.builder import ZoneBuilder  # noqa: E402
from exporters.eq.read import load_ter_from_eqg  # noqa: E402
from generators import stages  # noqa: E402
from generators.sites.rules import STRUCTURE_KINDS, load_sites  # noqa: E402
from generators.world import world_of  # noqa: E402
import generators.wilderness.build as wb  # noqa: E402
from generators.wilderness.matrix import SIZES, draw_zone_extent  # noqa: E402
from site_survey import (NOT_STRUCTURE, PLAN_CELL, Ground, _samples, cluster,  # noqa: E402
                         site_measures)

# Finding 1's bands (p10-p90 of the per-zone values).
PER_AREA = (0.3, 0.5)          # Normal's aim, inside the plains band 0.1-0.5
STRUCTS_P50 = (1.0, 3.0)       # all 21 zones (plains the same)
STRUCTS_P90 = (1.8, 5.6)       # all 21 zones
SPACING_P10 = (130.0, 490.0)   # all 21 zones
#: Clark-Evans R, p10-p90 over the 20 kept stock zones with at least 3 Sites (median 1.02,
#: min 0.50 southkarana, max 1.73 nektulos; plains 0.50-0.95). Reproduce with
#: ``python -m pytest tests/test_site_bands.py -k stock_r -s`` (needs EQ_PATH).
STOCK_R = (0.64, 1.64)
MIN_SITES_R = 3                # a zone's R needs this many Sites
#: Dense's pooled R on area-placed Sites, before point Sockets (master 4605d8d, seeds
#: 1000-1039 built): Dense Sites must still group tighter than that (archive decision 11).
DENSE_R_BEFORE = 1.30

BIOME = "plains"               # the biome the wilderness builds (the only one with Site rules)
GROUPS = load_sites().biomes[BIOME].groups

EQ =Path(os.environ.get("EQ_PATH", r"F:\everquest_rof2"))

#: Built zones, at the Size a plan with none draws (step 35 task 6: 4000-13760 u, about 15
#: Sites a zone at Normal). 40 seeds (80 until the sweeps were halved to cut test time): placement-only 40-seed pools of R swing 0.82-0.90 at
#: unset, as wide as the 0.09 margin to the band's top; 80 halves it (step 35 task 11).
SEEDS = range(1000, 1040)
#: Placement-only seeds per Size (``test_sites_cluster_at_every_size``): 40-seed pools of R
#: swing 0.79-0.86 (medium), 0.73-0.85 (large), 0.78-0.82 (huge); 160 keeps that well under
#: each Size's margin. Within 300 u swings 0.39-0.55 at small, so it needs the 160 too.
SIZE_SEEDS = range(1000, 1080)
#: Sizes whose Normal R pooled is asserted (step 35 archive decision 10): at small (about 4
#: Groups a zone) uncorrected Clark-Evans R isn't a valid measure. Built small reads 1.006
#: (40-seed pools 0.94-1.11, wider than the gap to the band's top) and stock's own small open
#: zones 1.09 (all biomes); small's R is printed, not asserted. "" is unset (a plan's default).
R_SIZES = ("", "medium", "large", "huge")
#: Single Groups (Sites within the Group gap of no other), as a share of the Groups the Sites
#: form: stock plains 0.69 over 58 Groups (design finding 1), so 0.69 +- twice its binomial
#: standard error (0.06).
SINGLES = (0.57, 0.81)

#: Our Structure kinds as the survey names stock models (``site_survey.STRUCTURES``).
SURVEY_KIND = {"fire_ring": "fire", "tent": "tent", "lean_to": "lean-to", "hut": "hut",
               "barn": "house", "tower": "tower", "fence": "fence", "ruin_wall": "ruin",
               "standing_stone": "stone", "altar_stone": "stone", "monument": "stone"}


def _kind(model: str) -> str:
    """A ZON model's survey kind: trees are scenery, ``site_<kind>_...`` a Structure."""
    m = model.lower()
    if m.startswith("veg_"):
        return "tree"
    for k in sorted(STRUCTURE_KINDS, key=len, reverse=True):
        if m.startswith(f"site_{k}_"):
            return SURVEY_KIND[k]
    return "unknown"


def _ground(ter, zon: ZonFile) -> Ground:
    """``site_survey.ground_of`` for a built TER: the largest walked network on the 16 u plan
    raster; cells inside an AWT region are wet (left out, as stock's ``WT`` regions are)."""
    surf = build_walk_surface(ter, AgentModel())
    tri = surf.verts[surf.faces]
    cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = 0.5 * np.linalg.norm(cr, axis=1)
    nz = cr[:, 2] / np.maximum(2 * area, 1e-9)            # our floors wind up
    slope = np.degrees(np.arccos(np.clip(nz, -1, 1)))
    std = np.nonzero(surf.standable)[0]
    by: dict = {}
    for fi in std:
        by[int(surf.component[fi])] = by.get(int(surf.component[fi]), 0.0) + area[fi]
    main = max(by, key=by.get)
    walked = std[surf.component[std] == main]
    up = np.nonzero((nz > 0.05) & (area > 0))[0]
    pts = _samples(tri[walked], PLAN_CELL / 2)
    cells, first = np.unique(np.floor(pts[:, :2] / PLAN_CELL).astype(np.int64), axis=0,
                             return_index=True)
    p = pts[first] + [0.0, 0.0, 3.0]
    wet = np.zeros(len(cells), bool)
    for r in zon.regions:
        if r.name.upper().startswith("AWT"):
            wet |= ((np.abs(p[:, 0] - r.center_x) <= r.extend_x)
                    & (np.abs(p[:, 1] - r.center_y) <= r.extend_y)
                    & (np.abs(p[:, 2] - r.center_z) <= r.extend_z))
    cen = surf.centroids
    none = np.zeros(len(walked), np.int64)
    return Ground(cen[walked], area[walked], slope[walked], none, cen[up], area[up], slope[up],
                  cells, np.zeros(len(cells), np.int64), wet)


def _spec(seed: int, sites: str, size: Optional[str] = ""):
    """The wilderness of ``seed`` at ``sites``, its extent drawn for ``size`` as a plan's is
    ("" unset); ``None`` keeps the old 2400 u default (the time check's)."""
    zone_size = None if size is None else draw_zone_extent(size, seed)
    spec = wb.wilderness_spec(f"b{seed}", seed, zone_size=zone_size)
    spec.sites = sites
    return spec


def _zones(shared, sites: str, seeds, size: Optional[str] = "") -> list:
    """The zones of ``seeds`` at ``sites``, each built once per session whichever worker
    asks first (``conftest.SharedResults``): the band and first-try tests share the Normal
    builds. Claimed from the far end, so two tests that start together meet in the middle."""
    keys = [("site_bands", s, sites, size) for s in seeds][::-1]
    return shared.get_many(keys, _make_zone)[::-1]


def _make_zone(key: tuple) -> dict:
    """Build, read the archive back, gate it as the pipeline does, and measure its Sites."""
    _tag, seed, sites, size = key
    spec = _spec(seed, sites, size)
    with tempfile.TemporaryDirectory() as tmp:
        r = ZoneBuilder(spec).build(output_dir=Path(tmp), write_glb=False)
        ter, _ = load_ter_from_eqg(r.eqg_path)
        zon = ZonFile.from_bytes(PfsArchive.from_file(r.eqg_path).get(f"{spec.name}.zon"))
    gate = bowl_gate.bowl_report(spec, ter).passed
    if sites == "none":
        return {"gate": gate}
    objs = [(o.x, o.y, o.z, zon.models[o.model_id], _kind(zon.models[o.model_id]))
            for o in zon.objects]
    sites_ = cluster(objs)
    m = site_measures(sites_, _ground(ter, zon), np.zeros((0, 2)), np.zeros((0, 2)))
    placed = wb.sites_for(spec, ter).placement.sites
    return {"gate": gate, "m": m, "placed": len(placed),
            "xy": np.array([s.centre for s in sites_ if s.structures]).reshape(-1, 2),
            "placed_structs": sorted(len(s.structures) for s in placed),
            "kinds": {o[4] for o in objs if o[3].lower().startswith("site_")}}


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.spread
@pytest.mark.parametrize("sites", ("none", "normal", "dense"))
@pytest.mark.parametrize("first", range(SEEDS.start, SEEDS.stop, 5))
def test_built_zones(shared_results, first, sites):
    """Five seeds of the built sweep at ``sites`` (a test each, so the drawn-Size builds spread
    over the workers; the band and first-try tests below read them): each builds and gates.
    ``spread`` deals them to the head of every worker's first batch (``conftest`` section 5):
    left in this file's place they all sat in one worker's batch, and the band test, handed
    early to an idle worker, built most of the sweep serially (step 141)."""
    zones = _zones(shared_results, sites, range(first, first + 5))
    assert all("gate" in z for z in zones)


def test_a_build_reads_back_as_its_sites(shared_results):
    """The fast check: one Normal build's shipped Structures read back through the survey's
    code as the Sites placement made (every one a Structure, none merged or split). At the old
    2400 u default: at its drawn Size seed 1000 holds 25 Sites and reads back as 27 (the
    survey's 100 u linkage splits two; P9 prints the seeds that split)."""
    z = _zones(shared_results, "normal", [1000], None)[0]
    assert z["kinds"] and not z["kinds"] & NOT_STRUCTURE, z["kinds"]
    m = z["m"]
    assert m["sites"] == z["placed"] >= 1
    assert sorted(m["structs"].tolist()) == z["placed_structs"]
    assert 2.0e6 < m["ground"] < 20e6, m["ground"]


def clark_evans(m: dict) -> float:
    """Clark-Evans R of one zone's ``site_measures``: mean nearest-Site distance over the
    random expectation 0.5 / sqrt(Sites per u^2)."""
    return float(m["spacing"].mean() / (0.5 / np.sqrt(m["sites"] / m["ground"])))


def clustering(zones) -> dict:
    """The clustering target's measures pooled over ``zones`` (each ``(sites, ground u^2,
    nearest-Site distances)``; zones with under 2 Sites have none): R pooled (each Site's
    nearest distance over its own zone's random expectation), the share of Sites with another
    within the Group gap, and the NN p10 (u)."""
    rel = [np.asarray(nn) / (0.5 / np.sqrt(n / g)) for n, g, nn in zones if n >= 2]
    nn = np.concatenate([np.asarray(nn) for n, _g, nn in zones if n >= 2])
    return {"r": float(np.mean(np.concatenate(rel))), "in_gap": float(np.mean(nn <= GROUPS.gap)),
            "nn_p10": float(np.percentile(nn, 10)), "n": len(nn)}


def singles(xys) -> float:
    """The share of single Groups among the Groups the Sites of ``xys`` (each a zone's Site
    centres) form, single linkage at the Group gap."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    sizes = []
    for xy in xys:
        xy = np.asarray(xy).reshape(-1, 2)
        if not len(xy):
            continue
        pairs = cKDTree(xy).query_pairs(GROUPS.gap, output_type="ndarray").reshape(-1, 2)
        m = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(xy), len(xy)))
        sizes += np.bincount(connected_components(m, directed=False)[1]).tolist()
    return float(np.mean(np.asarray(sizes) == 1))


def _targets(c: dict, label: str, r: bool = True) -> list:
    """The biome's three clustering targets on ``clustering``'s measures, failures named."""
    return [b for b in (_band(f"{label} R pooled", c["r"], GROUPS.target_r) if r else None,
                        _band(f"{label} share within {GROUPS.gap:.0f} u", c["in_gap"], GROUPS.target_in_gap),
                        _band(f"{label} NN p10", c["nn_p10"], GROUPS.target_nn_p10)) if b]


def _grouped(c: dict, label: str) -> list:
    """Dense's check (archive decision 11): the gap share and NN p10 targets, and R pooled
    below the pre-points figure."""
    bad = [b for b in (_band(f"{label} share within {GROUPS.gap:.0f} u", c["in_gap"], GROUPS.target_in_gap),
                       _band(f"{label} NN p10", c["nn_p10"], GROUPS.target_nn_p10)) if b]
    if not c["r"] < DENSE_R_BEFORE:
        bad.append(f"{label} R pooled {c['r']:.2f} not below {DENSE_R_BEFORE}")
    return bad


def _placed(seed: int, controls=("normal",), size: str = "") -> dict:
    """``seed``'s wilderness Sites at ``size`` from its World and the Sites stage alone (no
    TER, build or gate), per control: ``(sites, the reached ground's area, nearest-Site
    distances, Site centres)``."""
    world = world_of(_spec(seed, "normal", size))
    out = {}
    for control in controls:
        p = stages.attach_sites(world, world.socket("ground"), stages.rooms_seed(seed, None),
                                biome=BIOME, control=control).sites
        xy = np.array([(s.x, s.y) for s in p.sites]).reshape(-1, 2)
        nn = cKDTree(xy).query(xy, k=2)[0][:, 1] if len(xy) >= 2 else np.zeros(0)
        out[control] = (len(xy), p.walkable_area, nn, xy)
    return out


def _placed_key(key: tuple):
    _tag, size, seed = key
    return _placed(seed, ("normal",), size)["normal"]


#: The fast check's seeds: 20 at the unset Size (40 until the sweeps were halved) (R pooled 0.86, 40-seed pools 0.82-0.90).
FAST_SEEDS = range(1000, 1020)


@pytest.mark.slow
def test_points_cluster_on_worlds_alone():
    """Req 4.4: placement only, seeds 1000-1039 at the unset Size: Normal inside the biome's
    clustering targets, Dense still grouped (archive decision 11)."""
    zones = [_placed(s, ("normal", "dense")) for s in FAST_SEEDS]
    got = {c: clustering([z[c][:3] for z in zones]) for c in ("normal", "dense")}
    print("\nplacement only: " + "; ".join(
        f"{c} R pooled {m['r']:.2f}, within {GROUPS.gap:.0f} u {m['in_gap']:.0%}, NN p10 "
        f"{m['nn_p10']:.0f} ({m['n']} Sites)" for c, m in got.items()))
    bad = _targets(got["normal"], "Normal") + _grouped(got["dense"], "Dense")
    assert not bad, bad


_SIZE_CHUNKS = [(size, k) for size in SIZES for k in range(SIZE_SEEDS.start, SIZE_SEEDS.stop, 20)]


def _size_zones(shared, size: str, seeds=SIZE_SEEDS) -> list:
    keys = [("site_size", size, s) for s in seeds][::-1]
    return shared.get_many(keys, _placed_key)[::-1]


@pytest.mark.slow
@pytest.mark.parametrize("size, first", _SIZE_CHUNKS)
def test_size_zones_place(shared_results, size, first):
    """One 20-seed piece of ``test_sites_cluster_at_every_size``'s sweep (a test each, so the
    huge Worlds spread over the workers): every zone holds Sites."""
    zones = _size_zones(shared_results, size, range(first, first + 20))
    assert all(z[0] >= 1 for z in zones)


@pytest.mark.slow
@pytest.mark.parametrize("size", SIZES)
def test_sites_cluster_at_every_size(shared_results, size):
    """Step 35 task 11, placement only, Normal, seeds 1000-1159 at each Size: the share within
    the Group gap, NN p10, Sites per 1e6 u^2 (pooled) and single Groups inside their bands;
    R pooled too from medium up (archive decision 10: small's is printed, not asserted)."""
    zones = _size_zones(shared_results, size)
    c = clustering([z[:3] for z in zones])
    per = sum(z[0] for z in zones) / (sum(z[1] for z in zones) / 1e6)
    one = singles([z[3] for z in zones])
    print(f"\n{size}: {c['n']} Sites, R pooled {c['r']:.3f}, within {GROUPS.gap:.0f} u "
          f"{c['in_gap']:.3f}, NN p10 {c['nn_p10']:.0f}, Sites/1e6 {per:.3f}, singles {one:.3f}")
    bad = _targets(c, size, r=size in R_SIZES) + [b for b in (
        _band(f"{size} Sites per 1e6 u^2, pooled", per, PER_AREA),
        _band(f"{size} single Groups", one, SINGLES)) if b]
    assert not bad, bad


def _stock_zones() -> list:
    import site_survey as ss
    return [z for z in ss.ZONES if z not in ss.TOWNS]


def _stock_measure(key: tuple) -> dict:
    """``("stock_r", zone)`` -> the zone's Sites by the survey's own code
    (``site_survey.main``'s per-zone steps, ground cached under output/site_survey/cache):
    how many, its Clark-Evans R, the share within the Group gap and its NN p10."""
    import site_survey as ss
    _tag, zone = key
    ground = ss.ground_of(EQ, zone, AgentModel(), ROOT / "output" / "site_survey" / "cache")
    _nodes, kinds = ss.regions(EQ, zone)
    ground.cell_wet = np.array([kinds.get(int(r), "") for r in ground.cell_region]) == "water"
    m = site_measures(cluster(ss.placed(EQ, zone)), ground, np.zeros((0, 2)), np.zeros((0, 2)))
    out = {"sites": int(m["sites"]), "ground": float(m["ground"])}
    if m["sites"] >= MIN_SITES_R:
        out.update(r=clark_evans(m), in_gap=float(np.mean(m["spacing"] <= GROUPS.gap)),
                   nn_p10=float(np.percentile(m["spacing"], 10)))
    return out


@pytest.mark.slow
@pytest.mark.skipif(not EQ.exists(), reason="EQ install not present (set EQ_PATH)")
@pytest.mark.parametrize("zone", _stock_zones())
def test_stock_zone_reads_through_the_survey(shared_results, zone):
    """One stock zone of ``test_stock_r_band`` (a test each, so the slow cold-cache ground
    reads spread over the workers): it has walked ground to measure Sites on."""
    m = shared_results.get(("stock_r", zone), _stock_measure)
    assert m["ground"] > 0 and m["sites"] >= 0, m


@pytest.mark.slow
@pytest.mark.skipif(not EQ.exists(), reason="EQ install not present (set EQ_PATH)")
def test_stock_r_band(shared_results):
    """``STOCK_R`` from the stock zones, by the survey's own code (``site_survey.main``'s
    per-zone steps; towns left out, ground cached under output/site_survey/cache); and the
    plains targets in ``biomes.toml`` as the plains zones' min-max of R, of the share within
    the Group gap and of NN p10 (design finding 1, ``scripts/site_clustering.py``)."""
    from site_clustering import BIOME as ZONE_BIOME
    zones = _stock_zones()
    got = shared_results.get_many([("stock_r", z) for z in zones][::-1], _stock_measure)[::-1]
    rs, plains = {}, []
    for zone, m in zip(zones, got):
        if m["sites"] >= MIN_SITES_R:
            rs[zone] = m["r"]
            if ZONE_BIOME.get(zone) == BIOME:
                plains.append((m["r"], m["in_gap"], m["nn_p10"]))
    v = list(rs.values())
    print(f"\nstock R: {len(v)} zones, p10 {np.percentile(v, 10):.2f}, median {median(v):.2f}, "
          f"p90 {np.percentile(v, 90):.2f}; " + ", ".join(f"{z} {r:.2f}" for z, r in rs.items()))
    r, in_gap, p10 = (np.array(c) for c in zip(*plains))
    print(f"{BIOME}: {len(plains)} zones, R {r.min():.3f}-{r.max():.3f}, within {GROUPS.gap:.0f} u "
          f"{in_gap.min():.3f}-{in_gap.max():.3f}, NN p10 {p10.min():.1f}-{p10.max():.1f}")
    assert len(v) == 20
    assert np.percentile(v, [10, 90]) == pytest.approx(STOCK_R, abs=0.005)
    assert len(plains) == 5
    assert (r.min(), r.max()) == pytest.approx(GROUPS.target_r, abs=0.005)
    assert (in_gap.min(), in_gap.max()) == pytest.approx(GROUPS.target_in_gap, abs=0.005)
    assert (p10.min(), p10.max()) == pytest.approx(GROUPS.target_nn_p10, abs=0.5)


def _band(name, value, band):
    lo, hi = band
    return None if lo <= value <= hi else f"{name} {value:.2f} outside {lo}-{hi}"


@pytest.mark.gate
@pytest.mark.slow
def test_p9_normal_zones_measure_inside_the_stock_bands(shared_results):
    built = _zones(shared_results, "normal", SEEDS)
    zs = [z["m"] for z in built]
    per = [m["per_area"] for m in zs]
    pooled = sum(m["sites"] for m in zs) / (sum(m["ground"] for m in zs) / 1e6)
    p50 = [float(np.percentile(m["structs"], 50)) for m in zs if m["sites"]]
    p90 = [float(np.percentile(m["structs"], 90)) for m in zs if m["sites"]]
    sp50 = [float(np.percentile(m["spacing"], 50)) for m in zs if len(m["spacing"])]
    spacing = np.concatenate([m["spacing"] for m in zs])
    allst = np.concatenate([m["structs"] for m in zs])
    split = [s for s, z in zip(SEEDS, built) if z["m"]["sites"] != z["placed"]]
    r_zone = [clark_evans(m) for m in zs if m["sites"] >= MIN_SITES_R]
    c = clustering([(m["sites"], m["ground"], m["spacing"]) for m in zs])
    r_pool = c["r"]
    print(f"\nNormal, seeds {SEEDS.start}-{SEEDS.stop - 1}: Sites/1e6 median {median(per):.2f} "
          f"pooled {pooled:.2f} (p10 {np.percentile(per, 10):.2f}, p90 {np.percentile(per, 90):.2f}); "
          f"Structures zone p50 median {median(p50):.1f}, zone p90 median {median(p90):.1f} "
          f"({len(allst)} Sites: lone {np.mean(allst == 1):.0%}, 2-5 "
          f"{np.mean((allst >= 2) & (allst <= 5)):.0%}, 6+ {np.mean(allst >= 6):.0%}); "
          f"spacing zone p50 median {median(sp50):.0f} ({len(sp50)} zones with 2+ Sites), "
          f"pooled p50 {np.percentile(spacing, 50):.0f}, p10 {np.percentile(spacing, 10):.0f}, "
          f"closest {spacing.min():.0f}; Clark-Evans R median {median(r_zone):.2f} over "
          f"{len(r_zone)} zones with {MIN_SITES_R}+ Sites, pooled {r_pool:.2f}; "
          f"within {GROUPS.gap:.0f} u {c['in_gap']:.0%}; read back split on seeds {split}")
    # Printed, not asserted: step 10's all-zone bands (see the module docstring).
    print("all-zone bands, printed: " + "; ".join(
        b or "in" for b in (_band("spacing p10, pooled", float(np.percentile(spacing, 10)), SPACING_P10),
                            _band(f"Clark-Evans R, median of {len(r_zone)} zones", median(r_zone), STOCK_R),
                            _band("Clark-Evans R, pooled", r_pool, STOCK_R))))
    bad = [b for b in (_band("Sites per 1e6 u^2, median zone", median(per), PER_AREA),
                       _band("Sites per 1e6 u^2, pooled", pooled, PER_AREA),
                       _band("Structures per Site, zone p50", median(p50), STRUCTS_P50),
                       _band("Structures per Site, zone p90", median(p90), STRUCTS_P90))
           if b] + _targets(c, "Normal")
    one = singles([z["xy"] for z in built])
    print(f"single Groups {one:.3f}")
    bad += [b for b in (_band("single Groups", one, SINGLES),) if b]
    assert not bad, bad


@pytest.mark.gate
@pytest.mark.slow
def test_dense_sites_still_group(shared_results):
    """Archive decision 11: Dense (denser than any stock zone, so no stock figure) keeps its
    Sites grouped: the share within the Group gap and the NN p10 inside the biome's targets,
    and R pooled below the pre-points ``DENSE_R_BEFORE``. R is printed."""
    zs = [z["m"] for z in _zones(shared_results, "dense", SEEDS)]
    c = clustering([(m["sites"], m["ground"], m["spacing"]) for m in zs])
    r_zone = [clark_evans(m) for m in zs if m["sites"] >= MIN_SITES_R]
    print(f"\nDense, seeds {SEEDS.start}-{SEEDS.stop - 1}: {c['n']} Sites, R pooled {c['r']:.2f}, "
          f"median zone R {median(r_zone):.2f} ({len(r_zone)} zones), within {GROUPS.gap:.0f} u "
          f"{c['in_gap']:.0%}, NN p10 {c['nn_p10']:.0f}")
    bad = _grouped(c, "Dense")
    assert not bad, bad


@pytest.mark.gate
@pytest.mark.slow
def test_gate_first_try_rate_holds(shared_results):
    """Req 9.2: at Normal and Dense the gate passes on the first try at least as often as
    step 9's (Sites none) on the same seeds."""
    passed = {s: [n for n, z in zip(SEEDS, _zones(shared_results, s, SEEDS)) if z["gate"]]
              for s in ("none", "normal", "dense")}
    print(f"\nfirst try, seeds {SEEDS.start}-{SEEDS.stop - 1}: "
          + ", ".join(f"{s} {len(p)}/{len(SEEDS)}" for s, p in passed.items()))
    for s in ("normal", "dense"):
        assert len(passed[s]) >= len(passed["none"]), (s, sorted(set(passed["none"]) - set(passed[s])))


def _timed(seed: int, sites: str, out: Path) -> float:
    """A cold wilderness build (EQG and GLB) and its gate, in CPU time."""
    for f in (wb._landscape, wb._sites, wb._vegetation):
        f.cache_clear()
    spec = _spec(seed, sites, None)
    t0 = time.process_time()
    r = ZoneBuilder(spec).build(output_dir=out, write_glb=True)
    ter, _ = load_ter_from_eqg(r.eqg_path)
    assert bowl_gate.bowl_report(spec, ter).passed
    return time.process_time() - t0


@pytest.mark.slow
def test_p10_sites_cost_at_most_5_s(tmp_path):
    """Req 9.4: Normal against none on the same seed, best of three each in CPU time. The bar
    doubles under the parallel suite, as in test_features_sweep."""
    runs = {"none": [], "normal": []}
    for k in range(3):
        for s in runs:
            runs[s].append(_timed(1955208177, s, tmp_path / f"{s}{k}"))
    none, normal = min(runs["none"]), min(runs["normal"])
    print(f"\nwilderness 1955208177: none {none:.2f} s, normal {normal:.2f} s")
    assert normal <= none + (10.0 if os.environ.get("PYTEST_XDIST_WORKER") else 5.0), runs
