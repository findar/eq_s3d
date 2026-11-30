r"""Stock entrance gap: the open ground in front of a dungeon's way in, and the walk to it (step 42, task 1).

For each stock outdoor zone, the ways in are step 35's (``stock_outdoor_area.analyse``:
open walked floor stepping straight onto an interior, each kind classified there). The
ones counted are a dungeon's: in the open zones (``wild``) an interior of rock (cave mouth,
cliff opening, sinkhole, ravine) or a built one entered down ``ruin stairs``; a level
``door`` into a house is left out. In the outdoor dungeons (``odun``: crushbone, unrest...)
every way in counts, the zone's buildings being the dungeon. A way in is the
**player-facing opening** (where open floor meets covered floor), never the zoneline into
the dungeon's own zone: a way in whose interior holds a zoneline region (``DRNTP``, the
Blackburrow cave in qeytoqrg) is kept and marked ``zl``, its zoneline lying deeper inside.

Per way in:

- *outward*: from the covered walked faces within ``NEAR`` u of the way in to the open
  ones, in plan: the side the approach is on.
- *gap*: how far the walked ground runs straight out from the way in along *outward*
  before it ends (the zone's walkable edge: a Rim's foot, a cliff, water), read on the
  walked ground's ``PLAN`` u plan raster with holes filled (tree trunks, rocks). *gap_fan*
  and *gap_min*: the median and least of ``FAN`` rays spread +-``FAN_DEG`` degrees about
  it (how open the approach is either side). *box*: straight out to the walked ground's
  bounding box (the zone's extent).
- *walk*: from where the player arrives to the way in, straight-line in plan and over the
  walked ground (Dijkstra over the walk surface's faces, the traversal agent's rules).
  Arrivals are each zone-in point (EQEmu ``zone_points`` rows whose target is this zone,
  at their target x/y/z; a target of 999999 keeps the player's coordinate, so it has no
  place and is skipped) and the zone's safe point (``zone.safe_x/y/z``), each snapped to a
  walked face within ``SNAP`` u; one on no walked face (another network, a boat) is
  skipped. *nearest*: the shortest walk to the way in from any arrival.

The arrivals come from the local EQEmu server's database (``peq`` on ``F:\emu\server``,
read with ``mysql.exe`` and the credentials in its ``eqemu_config.json``): the client's
files carry the zonelines' regions but not where a zone-in lands. When the database
can't be reached the script reads the arrivals recorded in the style block (``--style``),
so it runs without the server.

The bands are over the *faced* ways in (``FACED``: at least two plan cells straight out);
one with less opens sideways onto a ledge, a ravine's floor or a courtyard wall and faces no
approach, as the generator's ways in all do. Every way in is printed. The **targets**
(``targets``) are the outdoor dungeons' (``odun``, the zones step 35 sized the outdoor
dungeon from): their p50 gap, and their p50 straight-line walk from the nearest arrival.

``--style styles/outdoor.json`` (the default) merges the ``entrance_gap`` block (p10/p50/p90
per group, the targets, and the arrivals read); ``--no-write`` only prints. ``--cache DIR``
is ``stock_outdoor_area``'s walk-surface cache; ``--json`` / ``--from-json`` keep and reread
the per-zone rows.

Usage::

    python scripts/entrance_gap_survey.py --eq-path F:\everquest_rof2 --cache %TEMP%\soa \
        --style styles/outdoor.json
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import stock_outdoor_area as soa  # noqa: E402

PLAN = 16.0          # plan raster cell (u)
NEAR = 48.0          # faces this close to a way in read its outward side (u)
FAN = 7              # rays per way in
FAN_DEG = 30.0       # their spread either side of outward (deg)
SNAP = 40.0          # an arrival this close (plan) to a walked face stands on it (u)
SNAP_DZ = 40.0       # ... and within this height of it (u)
GOAL = 48.0          # walked open faces this close to a way in (plan and height) are its threshold (u)
KEEP_BUILT = ("ruin stairs",)
#: A way in with less than this straight out (two plan cells) faces no approach: it opens
#: sideways onto a ledge, a ravine's floor or a courtyard wall. The generator's ways in face
#: open ground, so the bands are over the *faced* ones; every way in is printed.
FACED = 32.0
DEFAULT_CONFIG = Path(r"F:\emu\server\eqemu_config.json")
MYSQL = (r"C:\Program Files\MariaDB 10.11\bin\mysql.exe", "mysql")
NO_COORD = 999999.0


# --- measuring (pure; tests/test_entrance_gap_survey.py) ---------------------------------

def plan_mask(xy: np.ndarray, origin: np.ndarray, shape: tuple, cell: float = PLAN,
              tri: np.ndarray | None = None) -> np.ndarray:
    """Plan cells the walked ground covers, holes filled: its extent. ``tri`` (the walked
    triangles) are rasterised whole (a WLD terrain face can span several cells); else the
    points ``xy`` mark their cells."""
    m = np.zeros(shape, bool)
    if tri is not None:
        ij = np.array(sorted(soa.plan_cells(tri, origin, cell)), int).reshape(-1, 2)
    else:
        ij = np.floor((xy - origin) / cell).astype(int)
    ok = (ij >= 0).all(1) & (ij[:, 0] < shape[0]) & (ij[:, 1] < shape[1])
    m[ij[ok, 0], ij[ok, 1]] = True
    m = ndimage.binary_closing(m, iterations=1, border_value=0) | m
    return ndimage.binary_fill_holes(m)


def ray_run(mask: np.ndarray, origin: np.ndarray, at: np.ndarray, direction: np.ndarray,
            cell: float = PLAN, step: float = 4.0, start: float = 0.0) -> float:
    """How far a ray from ``at`` along ``direction`` stays on ``mask`` (u), from ``start``."""
    d = direction / max(np.linalg.norm(direction), 1e-9)
    t = start
    limit = cell * (mask.shape[0] + mask.shape[1])
    while t < limit:
        p = at + d * (t + step)
        i, j = np.floor((p - origin) / cell).astype(int)
        if not (0 <= i < mask.shape[0] and 0 <= j < mask.shape[1]) or not mask[i, j]:
            return float(t)
        t += step
    return float(t)


def box_run(lo: np.ndarray, hi: np.ndarray, at: np.ndarray, direction: np.ndarray) -> float:
    """Distance from ``at`` along ``direction`` to the edge of the box ``lo``-``hi``."""
    d = direction / max(np.linalg.norm(direction), 1e-9)
    ts = []
    for k in (0, 1):
        if d[k] > 1e-9:
            ts.append((hi[k] - at[k]) / d[k])
        elif d[k] < -1e-9:
            ts.append((lo[k] - at[k]) / d[k])
    return float(max(0.0, min(ts))) if ts else 0.0


def fan(direction: np.ndarray, n: int = FAN, spread: float = FAN_DEG) -> np.ndarray:
    a0 = math.atan2(direction[1], direction[0])
    angs = a0 + np.radians(np.linspace(-spread, spread, n))
    return np.stack([np.cos(angs), np.sin(angs)], 1)


def gap_of(mask, origin, at, outward, lo, hi, cell: float = PLAN) -> dict:
    """The gap's rays from a way in at ``at`` (plan) facing ``outward``: the straight-out
    ray (``gap``), the fan's median and least, and the straight-out ray to the box."""
    rays = fan(np.asarray(outward, float))
    runs = [ray_run(mask, origin, np.asarray(at, float), r, cell) for r in rays]
    boxes = [box_run(lo, hi, np.asarray(at, float), r) for r in rays]
    return {"gap": float(runs[len(runs) // 2]), "gap_fan": float(np.median(runs)),
            "gap_min": float(min(runs)), "box": float(boxes[len(boxes) // 2])}


def walk_lengths(cen: np.ndarray, nbr: dict, starts, goals: set, limit: float = math.inf) -> float:
    """The shortest walk (u, face centroid to centroid over ``nbr``) from any of ``starts``
    to any of ``goals``; inf when none is reached."""
    dist = {int(s): 0.0 for s in starts}
    heap = [(0.0, int(s)) for s in starts]
    while heap:
        d, f = heapq.heappop(heap)
        if f in goals:
            return d
        if d > dist[f] or d > limit:
            continue
        for g in nbr.get(f, ()):
            nd = d + float(np.linalg.norm(cen[f] - cen[g]))
            if nd < dist.get(g, math.inf):
                dist[g] = nd
                heapq.heappush(heap, (nd, g))
    return math.inf


def snap(points: np.ndarray, cen: np.ndarray, faces_idx: np.ndarray) -> list:
    """Each point's walked face (an index into ``cen``), or None when none is within
    ``SNAP`` u in plan and ``SNAP_DZ`` u in height."""
    tree = cKDTree(cen[faces_idx, :2])
    out = []
    for p in points:
        best = None
        for k in tree.query_ball_point(p[:2], SNAP):
            f = int(faces_idx[k])
            dz = abs(cen[f, 2] - p[2])
            if dz <= SNAP_DZ:
                dd = float(np.hypot(*(cen[f, :2] - p[:2]))) + dz
                if best is None or dd < best[0]:
                    best = (dd, f)
        out.append(None if best is None else best[1])
    return out


def counted(kind: str, group: str, built: bool) -> bool:
    """Is a way in of ``kind`` a dungeon's way in (see the module doc)?"""
    if group == "odun":
        return True
    return (not built) or kind in KEEP_BUILT


# --- arrivals -----------------------------------------------------------------------------

def arrivals_from_db(zones, config: Path = DEFAULT_CONFIG) -> dict | None:
    """``{zone: {"safe": [x, y, z], "zone_in": [[x, y, z], ...]}}`` from the EQEmu
    database, or None when it can't be read."""
    exe = next((m for m in MYSQL if shutil.which(m) or Path(m).exists()), None)
    if exe is None or not config.exists():
        return None
    db = json.loads(config.read_text())["server"]["database"]
    names = ",".join(f"'{z}'" for z in zones if z.isalnum())
    sql = (f"SELECT 's', z.short_name, z.safe_x, z.safe_y, z.safe_z FROM zone z "
           f"WHERE z.version = 0 AND z.short_name IN ({names}); "
           f"SELECT 'p', z.short_name, p.target_x, p.target_y, p.target_z FROM zone_points p "
           f"JOIN zone z ON z.zoneidnumber = p.target_zone_id AND z.version = 0 "
           f"WHERE p.version = 0 AND p.target_instance = 0 AND z.short_name IN ({names});")
    env = dict(__import__("os").environ, MYSQL_PWD=str(db.get("password", "")))
    try:
        r = subprocess.run([exe, "-h", str(db.get("host", "127.0.0.1")),
                            "-P", str(db.get("port", 3306)), "-u", str(db["username"]),
                            str(db["db"]), "-B", "-N", "-e", sql],
                           capture_output=True, text=True, env=env, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    out: dict = {}
    for line in r.stdout.splitlines():
        k, z, x, y, zz = line.split("\t")
        p = [float(x), float(y), float(zz)]
        a = out.setdefault(z, {"safe": None, "zone_in": []})
        if k == "s":
            a["safe"] = p
        elif max(abs(v) for v in p) < NO_COORD - 1 and p not in a["zone_in"]:
            a["zone_in"].append(p)
    return out


def to_mesh(p) -> np.ndarray:
    """An EQEmu (x, y, z) in the WLD mesh's frame: the server's x is the mesh's y."""
    return np.array([p[1], p[0], p[2]], float)


# --- per zone -----------------------------------------------------------------------------

def measure_zone(eq_path: Path, zone: str, group: str, cache: Path | None,
                 arrivals: dict | None) -> dict:
    r = soa.analyse(eq_path, zone, cache)
    d = soa.walk_data(eq_path, zone, cache)
    v, faces = d["verts"], d["faces"]
    tri = v[faces]
    cen = tri.mean(1)
    std = np.nonzero(d["standable"])[0]
    main = Counter(d["component"][std].tolist()).most_common(1)[0][0]
    walked = std[d["component"][std] == main]
    vmin, vmax = v.min(0), v.max(0)
    origin = vmin[:2] - soa.CELL
    shape = tuple((np.ceil((vmax[:2] - origin) / soa.CELL) + 2).astype(int))
    surf = soa.Surfaces(tri[d["solid"]], origin, shape)
    first, first_ground = surf.above(cen[walked], soa.ROOF_MIN, 5000.0)
    walked = walked[~(~np.isnan(first) & first_ground)]
    roof, roof_ground = surf.above(cen[walked], soa.ROOF_MIN, soa.ROOF_MAX)
    covered = ~np.isnan(roof) & ~roof_ground
    open_f, cov_f = walked[~covered], walked[covered]
    nbr: dict = defaultdict(list)
    for i, j in d["edges"]:
        nbr[int(i)].append(int(j))
        nbr[int(j)].append(int(i))
    xy = cen[walked, :2]
    lo, hi = xy.min(0), xy.max(0)
    porigin = lo - 2 * PLAN
    pshape = tuple((np.ceil((hi - porigin) / PLAN) + 3).astype(int))
    mask = plan_mask(xy, porigin, pshape, tri=tri[walked])
    open_tree, cov_tree = cKDTree(cen[open_f, :2]), cKDTree(cen[cov_f, :2]) if len(cov_f) else None

    arr = (arrivals or {}).get(zone) or {"safe": None, "zone_in": []}
    pts, labels = [], []
    if arr.get("safe"):
        pts.append(to_mesh(arr["safe"]))
        labels.append("safe")
    for p in arr.get("zone_in", []):
        pts.append(to_mesh(p))
        labels.append("zone_in")
    snapped = snap(np.array(pts), cen, walked) if pts else []
    starts = [(lab, f, p) for lab, f, p in zip(labels, snapped, pts) if f is not None]

    out = {"zone": zone, "group": group, "span": r["span"], "ways": [],
           "arrivals": len(pts), "arrivals_on_ground": len(starts)}
    walked_set = set(int(f) for f in walked)
    nbr_w = {f: [g for g in nbr.get(f, ()) if g in walked_set] for f in walked_set}
    for it in r["interiors"]:
        for w in it["ways"]:
            if not counted(w["kind"], group, it["built"]):
                continue
            at = np.array(w["at"], float)
            o = open_f[open_tree.query_ball_point(at[:2], NEAR)]
            c = cov_f[cov_tree.query_ball_point(at[:2], NEAR)] if cov_tree is not None else []
            if not len(o) or not len(c):
                continue
            outward = cen[o, :2].mean(0) - cen[c, :2].mean(0)
            if np.linalg.norm(outward) < 1e-6:
                continue
            g = gap_of(mask, porigin, at[:2], outward, lo, hi)
            goals = set(int(f) for f in open_f[open_tree.query_ball_point(at[:2], GOAL)]
                        if abs(cen[f, 2] - at[2]) <= GOAL)
            if not goals:                      # big faces: the nearest open face
                goals = {int(open_f[open_tree.query(at[:2])[1]])}
            walks = []
            for lab, f, p in starts:
                walk = walk_lengths(cen, nbr_w, [f], goals) if goals else math.inf
                walks.append({"from": lab, "straight": float(np.hypot(*(p[:2] - at[:2]))),
                              "walk": walk if math.isfinite(walk) else None})
            reach = [x for x in walks if x["walk"] is not None]
            near = min(reach, key=lambda x: x["walk"]) if reach else None
            out["ways"].append({
                "at": w["at"], "kind": w["kind"], "width": w["width"],
                "built": it["built"], "zl": it["zoneline"], "reach": it["reach"],
                "area": it["area"], "host_edge": bool(it["host"].get("edge")) if it["host"] else None,
                "outward": (outward / np.linalg.norm(outward)).tolist(), **g,
                "walks": walks,
                "nearest": None if near is None else {k: near[k] for k in ("from", "straight", "walk")},
            })
    return out


def _job(args):
    eq_path, zone, group, cache, arrivals = args
    try:
        return measure_zone(eq_path, zone, group, cache, arrivals)
    except Exception as e:  # a zone missing from this install
        return {"zone": zone, "group": group, "error": f"{type(e).__name__}: {e}"}


# --- report -------------------------------------------------------------------------------

def _pcts(vals):
    v = [x for x in vals if x is not None and math.isfinite(x)]
    if not v:
        return None
    return {f"p{q}": round(float(np.percentile(v, q)), 1) for q in (10, 50, 90)} | \
        {"min": round(float(min(v)), 1), "n": len(v)}


def summary(rows: list, faced: bool = True) -> dict:
    """Per group (``odun``, ``wild``, ``zl``: the ways in to a dungeon's own zone, ``all``),
    over the faced ways in (``FACED``) unless ``faced`` is False."""
    out = {}
    groups = {"odun": ("odun",), "wild": ("wild",), "zl": None, "all": ("odun", "wild")}
    for name, gs in groups.items():
        ways = [w for r in rows if "error" not in r for w in r["ways"]
                if (w["zl"] if gs is None else r["group"] in gs)
                and (not faced or w["gap"] >= FACED)]
        near = [w["nearest"] for w in ways if w["nearest"]]
        out[name] = {
            "ways": len(ways),
            "gap": _pcts([w["gap"] for w in ways]),
            "gap_fan": _pcts([w["gap_fan"] for w in ways]),
            "gap_min": _pcts([w["gap_min"] for w in ways]),
            "box": _pcts([w["box"] for w in ways]),
            "nearest_walk": _pcts([n["walk"] for n in near]),
            "nearest_straight": _pcts([n["straight"] for n in near]),
            "all_walks": _pcts([x["walk"] for w in ways for x in w["walks"]]),
        }
    return out


def targets(s: dict) -> dict:
    """The generator's targets (step 42 task 2): the outdoor dungeons' (``odun``, the zones
    step 35 sized the outdoor dungeon from) p50 faced gap, and their p50 straight-line walk
    from the nearest arrival (there, the safe point)."""
    o = s["odun"]
    return {"gap": o["gap"]["p50"], "spawn_walk": o["nearest_straight"]["p50"]}


def gap_block(rows: list, arrivals: dict, source: str) -> dict:
    s = summary(rows)
    zones = sorted(r["zone"] for r in rows if "error" not in r and r["ways"])
    n_all = sum(len(r["ways"]) for r in rows if "error" not in r)
    return {
        "source": f"scripts/entrance_gap_survey.py (step 42 task 1): {n_all} ways in over "
                  f"{len(zones)} stock outdoor zones, {s['all']['ways']} faced (gap >= "
                  f"{FACED:.0f} u); percentiles p10/p50/p90; arrivals from {source}",
        "zones": zones,
        "targets": targets(s),
        "groups": s,
        "arrivals": {z: arrivals[z] for z in sorted(arrivals) if z in {r['zone'] for r in rows}},
    }


def write_style(path: Path, block: dict) -> None:
    """Merge ``block`` into the style profile at ``path`` as ``entrance_gap``."""
    prof = json.loads(path.read_text()) if path.exists() else {}
    prof["entrance_gap"] = block
    path.write_bytes((json.dumps(prof, indent=2) + "\n").encode("utf-8"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--zones", help="comma list (default: every zone in step 35's survey)")
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--style", type=Path, default=ROOT / "styles" / "outdoor.json",
                    help="merge the `entrance_gap` block here; also where arrivals are "
                         "read from when the database is off")
    ap.add_argument("--no-write", action="store_true", help="print, don't merge the block")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--json", type=Path, help="write the per-zone rows here")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--from-json", type=Path,
                    help="read the per-zone rows from an earlier --json instead of measuring")
    args = ap.parse_args(argv)

    group = {z: "wild" for zs in soa.ZONES.values() for z in zs}
    group.update({z: "odun" for z in soa.ODUN})
    zones = args.zones.split(",") if args.zones else list(group)
    arrivals = arrivals_from_db(zones, args.config)
    source = "the EQEmu database (zone, zone_points)"
    if arrivals is None:
        prof = json.loads(args.style.read_text()) if args.style.exists() else {}
        arrivals = prof.get("entrance_gap", {}).get("arrivals", {})
        source = f"the arrivals recorded in {args.style.name} (database not reached)"
    print(f"arrivals: {source}; {sum(1 for z in zones if z in arrivals)} of {len(zones)} zones")
    if args.from_json:
        rows = json.loads(args.from_json.read_text())
    else:
        jobs = [(args.eq_path, z, group.get(z, "wild"), args.cache, arrivals) for z in zones]
        if args.workers > 1 and len(jobs) > 1:
            with ProcessPoolExecutor(args.workers) as ex:
                rows = list(ex.map(_job, jobs))
        else:
            rows = [_job(j) for j in jobs]
    if args.json:
        args.json.write_text(json.dumps(rows, indent=1))

    print(f"\n{'zone':13s} {'grp':4s} {'kind':13s} {'zl':2s} {'width':>5s} {'gap':>5s} "
          f"{'min':>5s} {'box':>5s}  nearest arrival: from straight walk")
    for r in rows:
        if "error" in r:
            print(f"{r['zone']:13s} error: {r['error']}")
            continue
        for w in r["ways"]:
            n = w["nearest"]
            ns = (f"{n['from']:7s} {n['straight']:6.0f} {n['walk']:6.0f}" if n else
                  f"- ({r['arrivals_on_ground']}/{r['arrivals']} arrivals on the ground)")
            print(f"{r['zone']:13s} {r['group']:4s} {w['kind']:13s} {'Z' if w['zl'] else '':2s} "
                  f"{w['width']:5.0f} {w['gap']:5.0f} {w['gap_min']:5.0f} {w['box']:5.0f}  {ns}")
    s = summary(rows)
    print(f"\np10/p50/p90 (min, n), faced ways in (gap >= {FACED:.0f} u)")
    for g, b in s.items():
        print(f"  {g}: {b['ways']} ways in")
        for k in ("gap", "gap_fan", "gap_min", "box", "nearest_walk", "nearest_straight", "all_walks"):
            q = b[k]
            print(f"    {k:16s} " + ("-" if q is None else
                  f"{q['p10']:6.0f} {q['p50']:6.0f} {q['p90']:6.0f}  (min {q['min']:.0f}, n {q['n']})"))
    block = gap_block(rows, arrivals, source)
    print(f"\ntargets: {block['targets']}")
    if not args.no_write:
        write_style(args.style, block)
        print(f"\nwrote the entrance_gap block to {args.style}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
