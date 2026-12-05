r"""Measure how stock zones lay their lava (step 246, task 1, S-246-Req-1).

Reads each zone's ``<zone>.wld`` (READ ONLY: the install is never written) and its BSP
lava regions (0x21 tree, 0x29 region types tagged ``LA...``: ``LAN_``, ``LA_ZONE``,
``LAVA``, in the fragment's name or its user data, as ``site_survey.region_kind`` reads
water and zonelines). Per zone:

- **surface**: the up-facing faces with a point just under them inside a lava region,
  by area (u^2); the share drawn with a lava-looking material and the share that is
  passable (the WLD 0x10 flag: the client sinks into it rather than standing on it).
- **falls**: lava-material faces that are steep (more than 45 degrees): a lavafall or a
  seep down a wall, the lava's source; by area.
- **pools**: the surface rastered on a ``CELL`` grid and split into connected pieces;
  per piece its area, its width (twice the widest inscribed radius) and its length
  (area / width). A piece longer than ``CHANNEL`` widths is a channel, else a pool.
- **bank**: per piece, how far the solid walkable floor round it (within ``RING`` u of
  its edge, outside the lava) stands over the lava surface, median (u).
- **bed**: under each surface cell, the first solid up-facing face below it, and how far
  down (u), median; ``none`` when nothing is under it within 200 u.
- **region**: how far the lava region reaches over and under the surface (u), median
  over the pieces' centres, read by stepping the BSP point test.
- **share**: per piece, its area over the area of lava plus walkable floor within
  ``ROOM`` u of its centre (a stand-in for "the room it is in"), median.

Usage::

    python scripts/lava_survey.py --eq-path F:\everquest_rof2
    python scripts/lava_survey.py --eq-path F:\everquest_rof2 --zones soldungb soltemple
"""

from __future__ import annotations

import argparse
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from core.wld import _parse_mesh  # noqa: E402
from prop_catalogue import _Wld  # noqa: E402
from site_survey import _frags, _name, _user_data, region_of  # noqa: E402

#: Classic to PoP dungeons and outdoor zones with lava regions in the install (a scan of
#: every ``.s3d`` for ``LA`` region tags), dungeons first.
ZONES = ("soldunga", "soldungb", "soltemple", "soldungc", "solrotower", "veeshan",
         "templeveeshan", "necropolis", "fearplane", "pofire", "skyfire")
CELL = 2.0          # plan raster for the lava surface (u)
CHANNEL = 3.0       # a piece this many widths long is a channel
RING = 12.0         # the bank is read this far from the lava's edge (u)
ROOM = 80.0         # the "room" round a piece is this radius (u)
MIN_PIECE = 16.0    # pieces smaller than this (u^2) are slivers, skipped
WLD_PASSABLE = 0x10
LAVA_MAT = ("LAVA", "MAGMA", "MOLT", "FIRE", "EMBER")


def lava_tag(name: str, user_data: str) -> bool:
    """Is a 0x29 region-type fragment lava? Its tag is in its name or, under a
    ``Z0001_ZONE``-style name, in its user data."""
    for t in (name.upper(), user_data.upper()):
        if t.startswith("LA"):
            return True
    return False


def lava_regions(data: bytes):
    """(BSP nodes, set of 1-based lava region indices)."""
    nodes, lava = None, set()
    for fid, b, _size, s in _frags(data):
        if fid == 0x21:
            (n,) = struct.unpack_from("<I", data, b + 4)
            nodes = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("d", "<f4"),
                                                        ("r", "<u4"), ("l", "<u4"),
                                                        ("rt", "<u4")]), count=n, offset=b + 8)
        elif fid == 0x29:
            nref, _flags, n = struct.unpack_from("<iII", data, b)
            if lava_tag(_name(s, nref), _user_data(data, b, n)):
                lava.update(r + 1 for r in struct.unpack_from(f"<{n}I", data, b + 12))
    return nodes, lava


def zone_faces(data: bytes):
    """Every zone triangle: (T, 3, 3) corners, passable flags, material names."""
    w = _Wld(data)
    tris, passable, mats = [], [], []
    for fid, b, size in w.frags[1:]:
        if fid != 0x36:
            continue
        m = _parse_mesh(w.data, b, b + size, w.old)
        if m is None or not m.polygons:
            continue
        names = []
        (mat_list,) = w.i32(b + 8)
        if mat_list > 0:
            try:
                _f, lb, _s = w.frag(mat_list, 0x31)
                (n,) = w.i32(lb + 12 - 4)
                names = [w.name(w.frag(ref, 0x30)[1]) for ref in w.i32(lb + 12, n)]
            except ValueError:
                names = []
        tex = m.polygon_textures if len(m.polygon_textures) == len(m.polygons) else None
        v = np.array(m.vertices, dtype=np.float64)
        for k, (a, b2, c, flag) in enumerate(m.polygons):
            if max(a, b2, c) >= len(v):
                continue
            tris.append(v[[a, b2, c]])
            passable.append(bool(flag & WLD_PASSABLE))
            t = tex[k] if tex is not None else -1
            mats.append(names[t].upper() if 0 <= t < len(names) else "")
    return (np.array(tris, dtype=np.float64).reshape(-1, 3, 3), np.array(passable, bool),
            np.array(mats))


def _up(tri: np.ndarray):
    """(area, up component of the unit normal) per face. WLD floors wind down, so the
    normal is flipped to point up for a floor."""
    cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = 0.5 * np.linalg.norm(cr, axis=1)
    nz = -cr[:, 2] / np.maximum(2 * area, 1e-12)
    return area, nz


def _raster(tri: np.ndarray, cell: float):
    """Cells (i, j) whose centre lies in a triangle's plan, with that triangle's z there."""
    out = {}
    for t in tri:
        lo = np.floor(t[:, :2].min(0) / cell).astype(int)
        hi = np.floor(t[:, :2].max(0) / cell).astype(int)
        if (hi - lo + 1).prod() > 250000:
            continue
        ii, jj = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1),
                             indexing="ij")
        px, py = (ii.ravel() + 0.5) * cell, (jj.ravel() + 0.5) * cell
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = t
        det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if abs(det) < 1e-12:
            continue
        w1 = ((y2 - y3) * (px - x3) + (x3 - x2) * (py - y3)) / det
        w2 = ((y3 - y1) * (px - x3) + (x1 - x3) * (py - y3)) / det
        w3 = 1 - w1 - w2
        ins = (w1 >= -1e-9) & (w2 >= -1e-9) & (w3 >= -1e-9)
        z = w1 * z1 + w2 * z2 + w3 * z3
        for i, j, zz in zip(ii.ravel()[ins], jj.ravel()[ins], z[ins]):
            out.setdefault((int(i), int(j)), []).append(float(zz))
    return out


def measure(eq_path: Path, zone: str) -> dict:
    data = PfsArchive.from_file(eq_path / f"{zone}.s3d").get(f"{zone}.wld")
    nodes, lava = lava_regions(data)
    tri, passable, mats = zone_faces(data)
    area, nz = _up(tri)
    cen = tri.mean(1)
    lava_mat = np.array([any(k in m for k in LAVA_MAT) for m in mats])
    up = nz > 0.7
    reg_below = region_of(nodes, cen - [0, 0, 0.5])
    in_lava = np.isin(reg_below, list(lava)) if lava else np.zeros(len(tri), bool)
    surface = up & (in_lava | (lava_mat & passable))
    falls = lava_mat & (np.abs(nz) < 0.707) & (area > 0)
    floor = up & ~passable & ~surface & ~lava_mat
    out = {"zone": zone, "regions": len(lava),
           "surface": float(area[surface].sum()),
           "surface_lavamat": float(area[surface & lava_mat].sum() / max(area[surface].sum(), 1e-9)),
           "surface_passable": float(area[surface & passable].sum() / max(area[surface].sum(), 1e-9)),
           "falls": float(area[falls].sum()),
           "mats": sorted({m for m in mats[surface]}, key=lambda m: -area[surface & (mats == m)].sum())[:4]}
    if not surface.any():
        return out
    sc = _raster(tri[surface], CELL)
    keys = np.array(list(sc.keys()))
    lz = np.array([max(v) for v in sc.values()])
    i0, j0 = keys.min(0)
    shape = keys.max(0) - keys.min(0) + 1
    grid = np.zeros(shape, bool)
    zg = np.full(shape, np.nan)
    grid[keys[:, 0] - i0, keys[:, 1] - j0] = True
    zg[keys[:, 0] - i0, keys[:, 1] - j0] = lz
    lab, n = ndimage.label(grid)
    dist = ndimage.distance_transform_edt(grid) * CELL
    # Solid floor faces and every solid up-facing face (bed search), rastered once.
    fl = _raster(tri[floor & (area > 0)], CELL)
    solid_up = _raster(tri[up & ~passable & ~surface & (area > 0)], CELL)
    pieces = []
    ring_r = int(RING / CELL)
    steep_c, steep_a, steep_top = cen[falls], area[falls], tri[falls][:, :, 2].max(1)
    for k in range(1, n + 1):
        m = lab == k
        a = float(m.sum() * CELL * CELL)
        if a < MIN_PIECE:
            continue
        width = 2 * float(dist[m].max())
        length = a / max(width, 1e-9)
        zs = zg[m]
        surf_z = float(np.nanmedian(zs))
        ii, jj = np.nonzero(m)
        # bank: solid floor cells in a ring outside the piece
        dil = ndimage.binary_dilation(m, iterations=ring_r) & ~grid
        bi, bj = np.nonzero(dil)
        bank = []
        for i, j in zip(bi + i0, bj + j0):
            zz = fl.get((int(i), int(j)))
            if zz:
                cand = [z for z in zz if surf_z - 4 <= z <= surf_z + 60]
                if cand:
                    bank.append(min(cand) - surf_z)
        # bed: first solid up face under the surface
        beds = []
        for i, j in list(zip(ii + i0, jj + j0))[::7]:
            zz = solid_up.get((int(i), int(j)))
            top = zg[i - i0, j - j0]
            under = [top - z for z in (zz or []) if 0.05 < top - z < 200]
            beds.append(min(under) if under else np.nan)
        # region reach over and under the surface at the piece's deepest cell
        c = np.unravel_index(np.argmax(np.where(m, dist, -1)), m.shape)
        px, py = (c[0] + i0 + 0.5) * CELL, (c[1] + j0 + 0.5) * CELL
        zs_probe = zg[c] + np.arange(-60, 60.5, 0.5)
        pts = np.column_stack([np.full_like(zs_probe, px), np.full_like(zs_probe, py), zs_probe])
        inr = np.isin(region_of(nodes, pts), list(lava))
        over = under = np.nan
        if inr.any():
            mid = np.searchsorted(zs_probe, zg[c] - 0.5)
            if inr[mid]:
                hi = mid
                while hi + 1 < len(inr) and inr[hi + 1]:
                    hi += 1
                lo = mid
                while lo - 1 >= 0 and inr[lo - 1]:
                    lo -= 1
                over, under = zs_probe[hi] - zg[c], zg[c] - zs_probe[lo]
        # share of the "room": lava over lava + floor within ROOM of the centre
        r = int(ROOM / CELL)
        ci, cj = c[0] + i0, c[1] + j0
        lava_n = floor_n = 0
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1):
                if di * di + dj * dj > r * r:
                    continue
                key = (ci + di, cj + dj)
                gi, gj = key[0] - i0, key[1] - j0
                if 0 <= gi < shape[0] and 0 <= gj < shape[1] and grid[gi, gj] \
                        and abs(zg[gi, gj] - surf_z) < 20:
                    lava_n += 1
                elif any(abs(z - surf_z) < 30 for z in fl.get(key, ())):
                    floor_n += 1
        # lava-drawn steep faces round the piece: its sides (under the bank) and a fall
        # or seep (reaching over the bank: the lava's source)
        fi = np.floor(steep_c[:, :2] / CELL).astype(int) - [i0, j0]
        ok = (fi[:, 0] >= 0) & (fi[:, 0] < shape[0]) & (fi[:, 1] >= 0) & (fi[:, 1] < shape[1])
        near = np.zeros(len(fi), bool)
        wide = ndimage.binary_dilation(m, iterations=ring_r)
        near[ok] = wide[fi[ok, 0], fi[ok, 1]]
        bank_z = surf_z + (float(np.median(bank)) if bank else 0.0)
        sides = float(steep_a[near & (steep_top <= bank_z + 4)].sum())
        source = float(steep_a[near & (steep_top > bank_z + 4)].sum())
        pieces.append({"area": a, "width": width, "length": length,
                       "sides": sides, "source": source,
                       "channel": length >= CHANNEL * width,
                       "bank": float(np.median(bank)) if bank else np.nan,
                       "bed": float(np.nanmedian(beds)) if np.isfinite(beds).any() else np.nan,
                       "over": float(over), "under": float(under),
                       "share": lava_n / max(lava_n + floor_n, 1)})
    out["pieces"] = pieces
    return out


def _q(vals, qs=(10, 50, 90), fmt="{:.1f}"):
    v = np.array([x for x in vals if np.isfinite(x)])
    if not len(v):
        return "-"
    return "/".join(fmt.format(x) for x in np.percentile(v, qs))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--zones", nargs="*", default=list(ZONES))
    a = ap.parse_args(argv)
    allp = []
    print("zone regions surface(u2) lavamat passable falls(u2) pools channels | "
          "area width bank bed over under share (p10/p50/p90) | mats")
    for z in a.zones:
        r = measure(a.eq_path, z)
        ps = r.get("pieces", [])
        allp += [dict(p, zone=z) for p in ps]
        print(f"{z} {r['regions']} {r['surface']:.0f} {r['surface_lavamat']:.2f} "
              f"{r['surface_passable']:.2f} {r['falls']:.0f} "
              f"{sum(not p['channel'] for p in ps)} {sum(p['channel'] for p in ps)} | "
              f"{_q([p['area'] for p in ps], fmt='{:.0f}')} {_q([p['width'] for p in ps])} "
              f"{_q([p['bank'] for p in ps])} {_q([p['bed'] for p in ps])} "
              f"{_q([p['over'] for p in ps])} {_q([p['under'] for p in ps])} "
              f"{_q([p['share'] for p in ps], fmt='{:.2f}')} | "
              f"sided {sum(p['sides'] > 20 for p in ps)} sourced {sum(p['source'] > 20 for p in ps)} | "
              f"{','.join(r['mats'])}")
    big = [p for p in allp if p["area"] >= 100]
    print(f"ALL pieces>=100u2: {len(big)}; channels {sum(p['channel'] for p in big)}; "
          f"width {_q([p['width'] for p in big])}; bank {_q([p['bank'] for p in big])}; "
          f"bed {_q([p['bed'] for p in big])}; over {_q([p['over'] for p in big])}; "
          f"under {_q([p['under'] for p in big])}; share {_q([p['share'] for p in big], fmt='{:.2f}')}; "
          f"lava-drawn sides {sum(p['sides'] > 20 for p in big)}; "
          f"a fall or seep {sum(p['source'] > 20 for p in big)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
