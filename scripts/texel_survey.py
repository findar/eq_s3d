r"""Measure how big stock's textures are laid, by the race that built the zone (step 315, task 1).

The question (the user, 2026-12-06): giants are bigger than humans, so would their bricks be
bigger too? This reads the install (read only) and measures, per zone and per texture:

- **units per repeat** (``u_rep``, ``v_rep``): the world units one texture repeat spans along
  the texture's u (image x) and v (image y). Each face's UV map is solved as a Jacobian (the
  world vector per unit of u and per unit of v; a skewed or degenerate map is skipped) and the
  lengths are area-weighted medians over the texture's faces on one surface.
- **surface**: ``wall`` (normal within 17 deg of level), ``floor`` or ``ceiling`` (within 45
  deg of vertical; ``.s3d`` floors wind down, ``.ter`` floors are the side with more area, as
  ``texture_transition_survey`` reads them).
- **motif** (``nx``, ``ny``, ``motif``): where the texture's image has a countable repeat (a
  brick, a flagstone, a plank), how many fit across the image in x and in y, from the mean
  autocorrelation of its rows (x) and columns (y): the smallest lag whose peak reaches
  ``PEAK_SHARE`` of the best peak and ``MIN_PEAK`` of the zero lag. ``motif`` is the motif's
  world size, ``u_rep / nx`` by ``v_rep / ny``. A natural texture (rock, dirt, ice) shows no
  peak and is left blank. The autocorrelation misreads trim bands and noisy stone, so
  ``HAND`` holds counts made by eye off ``--dump``'s images for the main built textures; a
  hand count wins and is printed with ``*``.
- **builder race and H**: ``ZONES`` names who built each zone (the builders, not today's
  residents) and their race id; H is that race's default height in ``racedata.txt`` (the last
  two fields), as ``race_size_survey`` reads it. ``u_rep / H`` is the repeat over the
  builders' height.

Per zone: the area-weighted median repeat on walls and on floors, the texels per world unit
(the image width over its repeat), and the median motif size where any texture has one. Per
builder group (giant, dragon, god, big, human, small): the medians over its zones.

Usage::

    python scripts/texel_survey.py --eq-path F:\everquest_rof2
    python scripts/texel_survey.py --eq-path F:\everquest_rof2 --zones kael,qeynos --top 12
    python scripts/texel_survey.py --eq-path F:\everquest_rof2 --dump %TEMP%\texel --json out.json
"""

from __future__ import annotations

import argparse
import io
import json
import re
import struct
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from core.ter import FLAG_PASSABLE, TerFile  # noqa: E402
from core.wld import _parse_mesh  # noqa: E402

# Zone -> (builder group, builders, EQ race id). The group is what the table pools; the
# builders are who raised the walls (Kael's Kromzek storm giants, Skyshrine's dragons), not
# whoever lives there now.
ZONES: Dict[str, Tuple[str, str, int]] = {
    "kael":          ("giant", "storm giant (Kromzek)", 189),
    "skyshrine":     ("dragon", "dragon (Claws of Veeshan)", 49),
    "templeveeshan": ("dragon", "dragon", 49),
    "sleeper":       ("dragon", "dragon", 49),
    "veeshan":       ("dragon", "dragon", 49),
    "potactics":     ("god", "Rallos Zek's giants", 188),
    "bothunder":     ("god", "Karana's storm halls", 189),
    "hohonora":      ("god", "Mithaniel Marr's halls", 1),
    "oggok":         ("big", "ogre", 10),
    "qeynos":        ("human", "human", 1),
    "qeynos2":       ("human", "human", 1),
    "freportw":      ("human", "human", 1),
    "freportn":      ("human", "human", 1),
    "highkeep":      ("human", "human", 1),
    "befallen":      ("human", "human", 1),
    "qcat":          ("human", "human", 1),
    "halas":         ("human", "barbarian", 2),
    "erudnint":      ("human", "erudite", 3),
    "felwithea":     ("human", "high elf", 5),
    "neriaka":       ("human", "dark elf", 6),
    "cabeast":       ("human", "iksar", 128),
    "kaladima":      ("small", "dwarf", 8),
    "kaladimb":      ("small", "dwarf", 8),
    "thurgadina":    ("small", "dwarf (Coldain)", 8),
    "thurgadinb":    ("small", "dwarf (Coldain)", 8),
    "akanon":        ("small", "gnome", 12),
    "rivervale":     ("small", "halfling", 11),
    "velketor":      ("other", "natural ice cave", 1),
    "permafrost":    ("other", "ice giants' keep", 188),
}
GROUPS = ("giant", "dragon", "god", "big", "human", "small", "other")

# (zone, texture) -> (motifs across x, motifs down y), counted by eye over the whole image
# (step 315 task 1, off ``--dump``). A band texture's courses are scaled to the full height
# (Kaladim's 7 courses in the middle three quarters count as 9.3). Bricks: x along a course,
# y the courses; tiles and flagstones: both axes.
HAND: Dict[Tuple[str, str], Tuple[float, float]] = {
    ("kael", "blumarbbrk"): (2, 4), ("kael", "pupmarbbrkpl"): (2, 4),
    ("kael", "blumarbbrkplsm"): (2, 4), ("kael", "purpblutile"): (2, 2),
    ("kael", "purptileflo"): (2.5, 2.5), ("kael", "icecobbl"): (5, 5),
    ("skyshrine", "tow4brik"): (5, 8), ("skyshrine", "bludiabriksm"): (4, 9),
    ("skyshrine", "hextileflo2"): (2, 2), ("skyshrine", "hextileflo"): (2, 2),
    ("templeveeshan", "greendarktile"): (2, 2), ("templeveeshan", "redtile3"): (2, 2),
    ("sleeper", "blubrik"): (2, 4), ("sleeper", "gobtileflo"): (2, 2),
    ("sleeper", "slpwal3"): (5, 12), ("veeshan", "veflor2a"): (10, 10),
    ("potactics", "stwalltexpl"): (6, 16), ("potactics", "mnstwall"): (6, 16),
    ("potactics", "flrpc"): (1, 1),
    ("qeynos2", "citywal4"): (4.5, 7), ("kaladima", "palacewal3"): (4.5, 9.3),
    ("kaladima", "highbrick2"): (4.5, 10.7), ("freportw", "freewal0"): (5, 8),
    ("qcat", "bertw1"): (2, 4), ("qcat", "undrtil1"): (10, 10), ("qcat", "fount"): (10, 10),
    ("cabeast", "uwbrik1"): (4.5, 8), ("cabeast", "newfloor1"): (2, 2),
    ("befallen", "rnaflr04"): (2, 2), ("felwithea", "palette"): (2, 2),
    ("felwithea", "cityflr"): (2, 2), ("erudnint", "cityflr1"): (2, 2),
    ("thurgadina", "poorfloor"): (4, 4),
}

WALL_NZ = 0.3          # |normal z| under this: a wall (about 17 deg of level)
FLAT_NZ = 0.7          # |normal z| over this: a floor or a ceiling
MIN_DET = 1e-6         # a face's UV area under this is degenerate
MAX_SKEW = 0.5         # |cos| between dP/du and dP/dv over this: a sheared map, skipped
MIN_AREA_SHARE = 0.01  # a texture under this share of its surface's area is left out
MIN_LAG = 3            # the smallest motif counted, in pixels
MIN_PEAK = 0.25        # a motif's autocorrelation peak, over the zero lag
PEAK_SHARE = 0.8       # the smallest lag whose peak reaches this share of the best wins


def stem(name: str) -> str:
    s = name.lower().replace("\\", "/").rsplit("/", 1)[-1]
    s = re.sub(r"\.(bmp|dds|tga|png)$", "", s)
    return re.sub(r"_mdf$", "", s)


def race_heights(eq_path: Path) -> Dict[int, float]:
    """Race id -> default height (u), from ``racedata.txt``'s last two fields (male)."""
    out = {}
    f = eq_path / "racedata.txt"
    if not f.exists():
        return out
    for line in f.read_text(errors="replace").splitlines():
        parts = [p for p in line.strip().split("^") if p != ""]
        if len(parts) < 3:
            continue
        try:
            out.setdefault(int(parts[0]), float(parts[-2]))
        except ValueError:
            continue
    return out


# ---------------------------------------------------------------------------
# Faces: (positions (F,3,3), uvs (F,3,2), texture stem (F,), image name per stem)
# ---------------------------------------------------------------------------

def _s3d_faces(eq_path: Path, zone: str):
    from prop_catalogue import _Wld   # the WLD fragment walker
    arc = PfsArchive.from_file(eq_path / f"{zone}.s3d")
    data = arc.get(f"{zone}.wld")
    if data is None:
        raise FileNotFoundError(f"{zone}.s3d has no {zone}.wld")
    w = _Wld(data)
    P, T, X = [], [], []
    for i in range(1, len(w.frags)):
        fid, b, size = w.frags[i]
        if fid != 0x36:
            continue
        mesh = _parse_mesh(data, b, b + size, w.old)
        if mesh is None or not mesh.polygons or not mesh.uvs or not mesh.polygon_textures:
            continue
        try:
            bitmaps = w.material_bitmaps(b)
        except ValueError:
            continue
        v = np.asarray(mesh.vertices, float)
        uv = np.asarray(mesh.uvs, float)
        p = np.asarray(mesh.polygons, np.int64)
        tx = np.asarray(mesh.polygon_textures, np.int64)
        ok = (p[:, :3] < len(v)).all(1) & ((p[:, 3] & 0x10) == 0)
        names = [bm[0] if bm else "" for bm in bitmaps]
        t = np.array([names[k] if 0 <= k < len(names) else "" for k in tx], object)
        ok &= t != ""
        f = p[ok, :3]
        P.append(v[f])
        T.append(uv[f])
        X.append(t[ok])
    if not P:
        raise ValueError("no mesh")
    tex = np.concatenate(X)
    images = {stem(n): n for n in set(tex.tolist())}
    return (np.concatenate(P), np.concatenate(T), np.array([stem(n) for n in tex], object),
            images, arc, False)


def _ter_faces(eq_path: Path, zone: str):
    arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    ter = sorted(n for n in arc.list_files() if n.lower().endswith(".ter"))
    if not ter:
        raise ValueError("no .ter")
    t = TerFile.from_bytes(arc.get(ter[0]))
    rec = t.vertices.records
    v = np.stack([rec["x"], rec["y"], rec["z"]], 1).astype(float)
    uv = np.stack([rec["u"], rec["v"]], 1).astype(float)
    f = np.stack([t.column("v1"), t.column("v2"), t.column("v3")], 1).astype(np.int64)
    mat = t.column("material")
    images, names = {}, {}
    for m in t.materials:
        diffuse = next((p.value_s for p in m.properties if p.name == "e_TextureDiffuse0"), "")
        names[m.index] = stem(m.name)
        if diffuse:
            images[stem(m.name)] = diffuse
    tex = np.array([names.get(k, "") for k in mat], object)
    ok = (f < len(v)).all(1) & ((t.column("flags") & FLAG_PASSABLE) == 0) & (tex != "")
    f = f[ok]
    return v[f], uv[f], tex[ok], images, arc, True


def load_faces(eq_path: Path, zone: str):
    if (eq_path / f"{zone}.s3d").exists():
        return _s3d_faces(eq_path, zone)
    return _ter_faces(eq_path, zone)


def jacobian(P: np.ndarray, T: np.ndarray):
    """Per face: world units per u repeat, per v repeat, area, unit normal z, and a mask
    of faces whose UV map is usable (not degenerate, not sheared)."""
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
    d1, d2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    ok = np.abs(det) > MIN_DET
    det = np.where(ok, det, 1.0)
    # [e1 e2] = [Pu Pv] [[d1u d2u], [d1v d2v]]  ->  [Pu Pv] = [e1 e2] inv(D)
    pu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
    pv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
    lu, lv = np.linalg.norm(pu, axis=1), np.linalg.norm(pv, axis=1)
    cos = np.abs((pu * pv).sum(1)) / np.maximum(lu * lv, 1e-9)
    n = np.cross(e1, e2)
    area2 = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(area2, 1e-9)
    ok &= (cos < MAX_SKEW) & (area2 > 1e-6) & (lu > 0) & (lv > 0)
    return lu, lv, area2 / 2, nz, ok


def wmedian(values: np.ndarray, weights: np.ndarray) -> float:
    o = np.argsort(values)
    c = np.cumsum(weights[o])
    return float(values[o][np.searchsorted(c, c[-1] / 2)])


# ---------------------------------------------------------------------------
# Images: motif counts
# ---------------------------------------------------------------------------

def load_image(arc, name: str) -> Optional[np.ndarray]:
    from PIL import Image
    want = stem(name)
    for n in arc.list_files():
        if stem(n) == want and n.lower().endswith((".bmp", ".dds", ".tga", ".png")):
            try:
                return np.asarray(Image.open(io.BytesIO(arc.get(n))).convert("RGB"))
            except Exception:  # noqa: BLE001 - an unreadable image has no motif
                return None
    return None


def motif_count(lum: np.ndarray, axis: int) -> Optional[int]:
    """How many motifs fit across the image along *axis* (1: x, rows; 0: y, columns), or
    None when the image has no clear repeat (module docstring)."""
    a = lum - lum.mean(axis=axis, keepdims=True)
    n = a.shape[axis]
    power = np.abs(np.fft.rfft(a, axis=axis)) ** 2
    ac = np.fft.irfft(power.mean(axis=1 - axis), n=n)
    if ac[0] <= 0:
        return None
    ac = ac / ac[0]
    # Lags up to n / 2 inclusive (two motifs across); the circular autocorrelation is
    # symmetric about n / 2, so ac[n/2 + 1] is its right neighbour.
    half = ac[: n // 2 + 2]
    peaks = [k for k in range(MIN_LAG, n // 2 + 1)
             if half[k] >= half[k - 1] and half[k] >= half[k + 1] and half[k] >= MIN_PEAK]
    if not peaks:
        return None
    best = max(half[k] for k in peaks)
    lag = next(k for k in peaks if half[k] >= PEAK_SHARE * best)
    count = n / lag
    if count < 1.5 or abs(count - round(count)) > 0.25:
        return None          # not a whole number across a tiling image: not a motif
    return int(round(count))


def image_motif(img: Optional[np.ndarray]):
    if img is None:
        return None, None, None
    lum = img.astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    return motif_count(lum, 1), motif_count(lum, 0), img.shape[1]


# ---------------------------------------------------------------------------
# One zone
# ---------------------------------------------------------------------------

def survey_zone(args) -> Optional[dict]:
    eq_path, zone, dump = args
    try:
        P, T, tex, images, arc, floors_up = load_faces(eq_path, zone)
    except Exception as e:  # noqa: BLE001 - a zone that can't be read is reported
        return {"zone": zone, "error": str(e)}
    lu, lv, area, nz, ok = jacobian(P, T)
    flat = np.abs(nz) > FLAT_NZ
    floor_side = nz > 0 if floors_up else nz < 0
    surface = np.where(np.abs(nz) < WALL_NZ, "wall",
                       np.where(flat & floor_side, "floor", np.where(flat, "ceiling", "")))
    rows = []
    for surf in ("wall", "floor"):
        m = ok & (surface == surf)
        total = area[m].sum()
        if total <= 0:
            continue
        for name in np.unique(tex[m]):
            k = m & (tex == name)
            a = area[k].sum()
            if a < MIN_AREA_SHARE * total:
                continue
            img = load_image(arc, images.get(name, name))
            nx, ny, width = image_motif(img)
            hand = HAND.get((zone, name))
            if hand:
                nx, ny = hand
            u_rep, v_rep = wmedian(lu[k], area[k]), wmedian(lv[k], area[k])
            if dump and img is not None:
                from PIL import Image
                dump.mkdir(parents=True, exist_ok=True)
                Image.fromarray(img).save(dump / f"{zone}__{name}.png")
            rows.append({
                "surface": surf, "texture": name, "share": round(float(a / total), 3),
                "u_rep": round(u_rep, 1), "v_rep": round(v_rep, 1),
                "px": width, "nx": nx, "ny": ny, "hand": bool(hand),
                "motif_u": round(u_rep / nx, 1) if nx else None,
                "motif_v": round(v_rep / ny, 1) if ny else None,
            })
    return {"zone": zone, "rows": rows}


def zone_summary(r: dict, h: float) -> dict:
    out = {}
    for surf in ("wall", "floor"):
        rs = [x for x in r["rows"] if x["surface"] == surf]
        if not rs:
            continue
        w = np.array([x["share"] for x in rs])
        rep = np.array([(x["u_rep"] + x["v_rep"]) / 2 for x in rs])
        tpu = np.array([x["px"] / ((x["u_rep"] + x["v_rep"]) / 2) if x["px"] else np.nan
                        for x in rs])
        mot = [(max(x["motif_u"] or 0, x["motif_v"] or 0), x["share"]) for x in rs
               if x["motif_u"] or x["motif_v"]]
        good = np.isfinite(tpu)
        out[surf] = {
            "rep": round(wmedian(rep, w), 1),
            "rep_over_h": round(wmedian(rep, w) / h, 2),
            "texel_per_u": round(wmedian(tpu[good], w[good]), 1) if good.any() else None,
            "motif": round(wmedian(np.array([m for m, _ in mot]), np.array([s for _, s in mot])), 1)
            if mot else None,
            "motif_share": round(sum(s for _, s in mot), 2),
        }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eq-path", default=r"F:\everquest_rof2")
    ap.add_argument("--zones", default="", help="comma list (default: ZONES)")
    ap.add_argument("--top", type=int, default=6, help="textures per surface printed per zone")
    ap.add_argument("--dump", default="", help="write each measured texture's image here")
    ap.add_argument("--json", default="", help="write the rows and summaries here")
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args(argv)
    eq_path = Path(args.eq_path)
    zones = [z for z in args.zones.split(",") if z] or list(ZONES)
    heights = race_heights(eq_path)
    dump = Path(args.dump) if args.dump else None
    with ProcessPoolExecutor(args.jobs) as ex:
        results = list(ex.map(survey_zone, [(eq_path, z, dump) for z in zones]))

    by_group = defaultdict(list)
    out = []
    for r in results:
        zone = r["zone"]
        group, builders, rid = ZONES.get(zone, ("other", "?", 1))
        h = heights.get(rid, 6.0)
        if "error" in r:
            print(f"{zone}: {r['error']}")
            continue
        s = zone_summary(r, h)
        out.append({"zone": zone, "group": group, "builders": builders, "H": h,
                    "summary": s, "rows": r["rows"]})
        by_group[group].append((zone, h, s))
        print(f"\n== {zone}  ({group}: {builders}, H {h:g})")
        for surf, v in s.items():
            print(f"   {surf:5s} median repeat {v['rep']:6.1f} u ({v['rep_over_h']:.2f} H), "
                  f"{v['texel_per_u']} px/u, motif {v['motif']} u over {v['motif_share']:.0%} "
                  f"of the area")
        print(f"   {'surf':5s} {'texture':22s} {'share':>5s} {'u_rep':>6s} {'v_rep':>6s} "
              f"{'px':>4s} {'nx':>3s} {'ny':>3s} {'motif':>11s}")
        for surf in ("wall", "floor"):
            rs = sorted((x for x in r["rows"] if x["surface"] == surf),
                        key=lambda x: -x["share"])[: args.top]
            for x in rs:
                motif = (f"{'*' if x['hand'] else ''}{x['motif_u'] or '-'}x{x['motif_v'] or '-'}"
                         if (x["motif_u"] or x["motif_v"]) else "")
                print(f"   {surf:5s} {x['texture'][:22]:22s} {x['share']:5.2f} "
                      f"{x['u_rep']:6.1f} {x['v_rep']:6.1f} {x['px'] or 0:4d} "
                      f"{x['nx'] or '':>3} {x['ny'] or '':>3} {motif:>11s}")

    print("\n== by builder group (medians over the group's zones)")
    print(f"   {'group':7s} {'zones':>5s} {'H':>5s} {'wall rep':>9s} {'/H':>5s} "
          f"{'wall px/u':>9s} {'wall motif':>10s} {'floor rep':>9s} {'/H':>5s} {'floor motif':>11s}")
    for g in GROUPS:
        zs = by_group.get(g)
        if not zs:
            continue

        def med(surf, key):
            vals = [s[surf][key] for _z, _h, s in zs if surf in s and s[surf][key] is not None]
            return round(float(np.median(vals)), 2) if vals else None
        hs = float(np.median([h for _z, h, _s in zs]))
        print(f"   {g:7s} {len(zs):5d} {hs:5.1f} {med('wall', 'rep')!s:>9} "
              f"{med('wall', 'rep_over_h')!s:>5} {med('wall', 'texel_per_u')!s:>9} "
              f"{med('wall', 'motif')!s:>10} {med('floor', 'rep')!s:>9} "
              f"{med('floor', 'rep_over_h')!s:>5} {med('floor', 'motif')!s:>11}")
    print("\n== hand-counted motifs (HAND): world size along u x along v, and over H")
    for z in out:
        for x in z["rows"]:
            if x["hand"]:
                print(f"   {z['group']:6s} {z['zone']:13s} {x['surface']:5s} {x['texture']:16s} "
                      f"rep {x['u_rep']:5.1f}x{x['v_rep']:5.1f}  motif {x['motif_u']:5.1f}x"
                      f"{x['motif_v']:5.1f} u  {x['motif_u'] / z['H']:.2f}x{x['motif_v'] / z['H']:.2f} H")
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
