r"""Look for the marks stock EverQuest uses for a climbed surface and a slick one
(step 341, task 1, S-341-Req-1/2).

Reads the install (READ ONLY: nothing under ``--eq-path`` or ``--server`` is written) and,
when given, the EQEmu server's water maps. What it reads:

**Regions, ``.s3d`` (Classic-PoP).** Every zone ``<zone>.wld``'s 0x29 region-type
fragments. The type is a tag in the fragment's name (``WT_ZONE``, ``SLIP_ZONE``) or, under
a ``Z0001_ZONE``-style name, in its user-data string: ``WTN__`` water, ``LAN__`` lava,
``DRNTP`` a zone line, ``DRP__`` PvP, ``SLN__`` slime (water that hides what is under
it), ``VWN__`` v-water, and ``DRN__`` a plain region whose three flag letters (characters
31-33, after the 26 digits) say what it does: ``_S_`` is **slick**. A tag is read from the
user data first, then the name (:func:`s3d_region_kind`).

**Slick floors, ``.s3d``.** In each zone with a slick region: the up-facing faces (normal
z over :data:`UP`) with a point :data:`STAND` u over their centre inside a slick region
(the BSP point test, ``site_survey.region_of``): their area, the share of the zone's
up-facing area, their materials, and their WLD polygon flag values beside every other
up-facing face's (does a polygon flag mark slick?). In every zone: the up-facing area
drawn with an ice-looking material (:data:`ICE_MAT`) and its share inside a slick region.

**Climb, ``.s3d``.** Every WLD actor (0x14) in every ``.s3d``: its callback name, counted
(``LADDERCALLBACK`` is the climb mark, step 240), and the polygon flag values of the
ladder actors' meshes beside the rest (does a polygon flag mark a climb?).

**Regions and materials, ``.eqg`` (GoD on).** Every zone archive's binary ZON regions
(or an ``EQTZ`` zone's ``.dat`` areas), by the three-letter prefix the server and client
read (:func:`eqg_region_kind`: ``ASL`` is slick); every ``.ter`` and ``.mod``'s shaders,
material property names and polygon flag values, and the ladder models' (name holds
``LADDER``) beside the rest.

**Server** (``--server``): every ``maps/water/<zone>.wtr``'s region types (version 1, the
BSP leaves' ``special``; version 2, each box's type), the server's enum
(``zone/water_map.h``: 5 slime, 6 ice).

**Client**: whether ``eqgame.exe`` and ``EQGraphicsDX9.dll`` hold each tag as a string.

Usage::

    python scripts/climb_slick_survey.py --eq-path F:\everquest_rof2 --server F:\emu\server
    python scripts/climb_slick_survey.py --zones velketor kael --no-eqg
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from core.ter import TerFile  # noqa: E402
from core.wld import _parse_mesh  # noqa: E402
from core.zon import ZonFile  # noqa: E402
from site_survey import _frags, _name, _user_data, region_of  # noqa: E402

UP = 0.7              # a face whose unit normal's z is over this faces up
STAND = 2.0           # a floor is in a region when this far over its centre is (u)
ICE_MAT = re.compile(r"ICE|SNOW|FROST|GLACI|FROZ", re.I)
LADDER = re.compile(r"LADDER", re.I)
CLIMB_CALLBACK = "LADDERCALLBACK"
#: The ``DRN__`` user data's three flag letters: after the 5-letter tag and 26 digits.
FLAG_SLICE = slice(31, 34)
SLICK_FLAG = "_S_"
#: The EQG region prefixes, as zone-utilities' ``awater`` (``BuildAndWriteEQG``) and the
#: RoF2 client's strings read them.
EQG_PREFIX = {"AWT": "water", "ALV": "lava", "AVW": "vwater", "APK": "pvp",
              "ATP": "zoneline", "ASL": "slick", "APV": "generic"}
#: Tags looked for as whole strings in the client binaries.
CLIENT_TAGS = ("WT", "LA", "SL", "DRN", "DRP", "DRNTP", "AWT", "ALV", "AVW", "APK", "ATP",
               "ASL", "APV", "LADDER", "OBJ_LADDER", "LADDERCALLBACK", "SLIPPERY", "ICE",
               "CLIMB", "_S_")
CLIENT_FILES = ("eqgame.exe", "EQGraphicsDX9.dll")
WLD_OLD = 0x00015500


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------

def _tag_kind(t: str) -> Optional[str]:
    t = t.upper()
    if not t:
        return None
    if t.startswith("WTNTP"):
        return "water+zoneline"
    if t.startswith("LANTP"):
        return "lava+zoneline"
    if t.startswith("DRNTP") or t.startswith("TELEPORT"):
        return "zoneline"
    if t.startswith(("WTN_", "WT_", "WATER")):
        return "water"
    if t.startswith(("LAN_", "LA_", "LAVA")):
        return "lava"
    if t.startswith(("DRP_", "PKILL")):
        return "pvp"
    if t.startswith("SLN_"):
        return "slime"
    if t.startswith(("VWN_", "VWATER")):
        return "vwater"
    if t.startswith("SLIP"):
        return "slick"
    if t.startswith("DRN_"):
        return "slick" if t[FLAG_SLICE] == SLICK_FLAG else "drn"
    return None


def s3d_region_kind(name: str, user_data: str = "") -> Tuple[str, str]:
    """(kind, flag letters) of a 0x29 region-type fragment: the user data's tag first,
    then the name's; ``other`` when neither is a known tag. The flag letters are the
    ``DRN__``-style user data's characters 31-33 (``''`` when it has none)."""
    flags = user_data[FLAG_SLICE].upper() if len(user_data) >= 34 else ""
    for t in (user_data, name):
        k = _tag_kind(t)
        if k is not None:
            return k, flags
    return "other", flags


def eqg_region_kind(name: str) -> str:
    """The kind of an EQG region (ZON region or ``EQTZ`` area name) by its first three
    letters, case and all, as ``awater`` reads it; ``other`` when it is no known prefix."""
    return EQG_PREFIX.get(name[:3], "other")


# ---------------------------------------------------------------------------
# .s3d zones
# ---------------------------------------------------------------------------

def wld_regions(data: bytes):
    """(BSP nodes, {1-based region index: kind}, Counter of kinds, Counter of DRN flag
    letters) of a zone WLD."""
    nodes, kinds, count, flags = None, {}, Counter(), Counter()
    for fid, b, _size, s in _frags(data):
        if fid == 0x21:
            (n,) = struct.unpack_from("<I", data, b + 4)
            nodes = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("d", "<f4"),
                                                        ("r", "<u4"), ("l", "<u4"),
                                                        ("rt", "<u4")]), count=n, offset=b + 8)
        elif fid == 0x29:
            nref, _f, n = struct.unpack_from("<iII", data, b)
            ud = _user_data(data, b, n)
            kind, fl = s3d_region_kind(_name(s, nref), ud)
            count[kind] += 1
            if ud.upper().startswith("DRN__"):
                flags[fl] += 1
            for r in struct.unpack_from(f"<{n}I", data, b + 12):
                kinds[r + 1] = kind
    return nodes, kinds, count, flags


def wld_faces(data: bytes):
    """Every 0x36 mesh face of a WLD: (T, 3, 3) corners, polygon flag values, materials."""
    (version,) = struct.unpack_from("<I", data, 4)
    frags = list(_frags(data))
    tris, flags, mats = [], [], []
    for fid, b, size, s in frags:
        if fid != 0x36:
            continue
        m = _parse_mesh(data, b, b + size, version == WLD_OLD)
        if m is None or not m.polygons:
            continue
        names: List[str] = []
        (ml,) = struct.unpack_from("<i", data, b + 8)
        if 0 < ml <= len(frags) and frags[ml - 1][0] == 0x31:
            lb = frags[ml - 1][1]
            (n,) = struct.unpack_from("<I", data, lb + 8)
            for ref in struct.unpack_from(f"<{n}i", data, lb + 12):
                names.append(_name(s, struct.unpack_from("<i", data, frags[ref - 1][1])[0])
                             if 0 < ref <= len(frags) else "")
        v = np.asarray(m.vertices, np.float64)
        pol = np.asarray(m.polygons, np.int64)
        ok = (pol[:, :3] < len(v)).all(1)
        tex = (np.asarray(m.polygon_textures, np.int64)
               if len(m.polygon_textures) == len(m.polygons) else np.full(len(pol), -1))
        tris.append(v[pol[ok, :3]])
        flags.append(pol[ok, 3])
        mats.extend(names[t].upper() if 0 <= t < len(names) else "" for t in tex[ok])
    if not tris:
        return np.zeros((0, 3, 3)), np.zeros(0, np.int64), np.array([], str)
    return np.concatenate(tris), np.concatenate(flags), np.array(mats)


def up_faces(tri: np.ndarray):
    """(area, is up-facing) per face. WLD floors wind clockwise seen from above, so the
    cross product of a floor points down; either winding that is level enough counts."""
    cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = 0.5 * np.linalg.norm(cr, axis=1)
    nz = -cr[:, 2] / np.maximum(2 * area, 1e-12)
    return area, nz > UP


def slick_floors(tri, flags, mats, nodes, kinds) -> dict:
    """The up-facing faces standing in a slick region, measured (see the module note)."""
    area, up = up_faces(tri)
    slick_ids = [r for r, k in kinds.items() if k == "slick"]
    pts = tri.mean(1) + [0.0, 0.0, STAND]
    in_slick = np.zeros(len(tri), bool)
    if slick_ids and nodes is not None and up.any():
        in_slick[up] = np.isin(region_of(nodes, pts[up]), slick_ids)
    ice = up & np.array([bool(ICE_MAT.search(m)) for m in mats], bool)
    s = up & in_slick
    mat_area: Counter = Counter()
    for m, a in zip(mats[s], area[s]):
        mat_area[m] += float(a)
    return {
        "up_area": float(area[up].sum()),
        "slick_area": float(area[s].sum()),
        "slick_share": float(area[s].sum() / max(area[up].sum(), 1e-9)),
        "slick_mats": [m for m, _a in mat_area.most_common(5)],
        "slick_ice_share": float(area[s & ice].sum() / max(area[s].sum(), 1e-9)),
        "slick_flags": dict(Counter(int(f) for f in flags[s])),
        "floor_flags": dict(Counter(int(f) for f in flags[up & ~s])),
        "ice_area": float(area[ice].sum()),
        "ice_in_slick": float(area[ice & in_slick].sum() / max(area[ice].sum(), 1e-9)),
    }


def s3d_zone(eq_path: Path, zone: str) -> Optional[dict]:
    try:
        data = PfsArchive.from_file(eq_path / f"{zone}.s3d").get(f"{zone}.wld")
    except Exception:
        return None
    if not data:
        return None
    nodes, kinds, count, flags = wld_regions(data)
    out = {"zone": zone, "fmt": "s3d", "regions": dict(count), "drn_flags": dict(flags)}
    tri, pflags, mats = wld_faces(data)
    out.update(slick_floors(tri, pflags, mats, nodes, kinds))
    return out


def s3d_zones(eq_path: Path) -> List[str]:
    """Every ``<zone>.s3d`` holding a ``<zone>.wld`` (no ``_obj``/``_chr`` archives)."""
    return sorted(p.stem for p in eq_path.glob("*.s3d")
                  if "_" not in p.stem and not p.stem.lower().startswith("gequip"))


def wld_callbacks(data: bytes) -> Tuple[Counter, Counter, Counter]:
    """(callback names of every 0x14 actor, polygon flag values of the ladder actors'
    meshes, of every other actor's mesh). A ladder actor calls ``LADDERCALLBACK``."""
    (version,) = struct.unpack_from("<I", data, 4)
    frags = list(_frags(data))
    cbs, lad, rest = Counter(), Counter(), Counter()
    for fid, b, size, s in frags:
        if fid != 0x14:
            continue
        aflags, cb, nact, nref, _bd = struct.unpack_from("<IiIIi", data, b + 4)
        callback = _name(s, cb)
        cbs[callback] += 1
        p = b + 24 + (4 if aflags & 1 else 0) + (28 if aflags & 2 else 0)
        try:
            for _ in range(nact):
                lods, _u = struct.unpack_from("<II", data, p)
                p += 8 + 4 * lods
            refs = struct.unpack_from(f"<{nref}i", data, p)
        except struct.error:
            continue
        for r in refs:
            if not 0 < r <= len(frags) or frags[r - 1][0] != 0x2D:
                continue
            (mr,) = struct.unpack_from("<i", data, frags[r - 1][1] + 4)
            if 0 < mr <= len(frags) and frags[mr - 1][0] == 0x36:
                _f, mb, ms, _s = frags[mr - 1]
                m = _parse_mesh(data, mb, mb + ms, version == WLD_OLD)
                if m is not None:
                    tgt = lad if callback == CLIMB_CALLBACK else rest
                    tgt.update(f for *_v, f in m.polygons)
    return cbs, lad, rest


def s3d_archive_callbacks(path: Path) -> Tuple[Counter, Counter, Counter]:
    cbs, lad, rest = Counter(), Counter(), Counter()
    try:
        arc = PfsArchive.from_file(path)
    except Exception:
        return cbs, lad, rest
    for f in arc.files:
        if f.name.lower().endswith(".wld"):
            try:
                c, l, r = wld_callbacks(arc.get(f.name))
            except Exception:
                continue
            cbs += c
            lad += l
            rest += r
    return cbs, lad, rest


# ---------------------------------------------------------------------------
# .eqg zones
# ---------------------------------------------------------------------------

def eqg_archive(eq_path: Path, stem: str) -> Optional[dict]:
    """One ``.eqg``'s regions (if it is a zone), shaders, property names and polygon
    flags (ladder models apart)."""
    try:
        arc = PfsArchive.from_file(eq_path / f"{stem}.eqg")
    except Exception:
        return None
    names = {f.name.lower(): f.name for f in arc.files}
    out = {"zone": stem, "fmt": "eqg", "regions": Counter(), "slick": [],
           "shaders": Counter(), "props": Counter(), "flags": Counter(),
           "ladder_flags": Counter(), "ladder_shaders": Counter(), "ladder_props": Counter()}
    zon_bytes = next((arc.get(n) for k, n in names.items() if k.endswith(".zon")), None)
    if zon_bytes is None and (eq_path / f"{stem}.zon").exists():
        zon_bytes = (eq_path / f"{stem}.zon").read_bytes()
    out["is_zone"] = zon_bytes is not None
    if zon_bytes is not None:
        if zon_bytes[:4] == b"EQTZ":
            from core.terrain_dat import EqtzZone
            try:
                ez = EqtzZone.from_archive(
                    zon_bytes, lambda n: arc.get(names[n.lower()]) if n.lower() in names else None)
                regs = [(a.region_name, a.size) for t in ez.dat.tiles for a in t.areas]
                out["quad_flags"] = dict(Counter(int(f) for t in ez.dat.tiles for f in t.flags))
            except Exception:
                regs = []
        else:
            try:
                z = ZonFile.from_bytes(zon_bytes)
                regs = [(r.name, (2 * r.extend_x, 2 * r.extend_y, 2 * r.extend_z))
                        for r in z.regions]
            except Exception:
                regs = []
        for name, size in regs:
            k = eqg_region_kind(name)
            out["regions"][k] += 1
            if k == "slick":
                out["slick"].append([name, [round(float(x), 1) for x in size]])
    for k, n in names.items():
        if not k.endswith((".ter", ".mod")):
            continue
        try:
            t = TerFile.from_bytes(arc.get(n), k)
        except Exception:
            continue
        lad = bool(LADDER.search(k))
        for m in t.materials:
            (out["ladder_shaders"] if lad else out["shaders"])[m.shader] += 1
            for p in m.properties:
                (out["ladder_props"] if lad else out["props"])[p.name] += 1
        rec = t.polygons.records
        fl = rec["flags"] if rec is not None else np.array([p.flags for p in t.polygons])
        vals, cnt = np.unique(fl, return_counts=True)
        tgt = out["ladder_flags"] if lad else out["flags"]
        for v, c in zip(vals, cnt):
            tgt[int(v)] += int(c)
    for key in ("regions", "shaders", "props", "flags", "ladder_flags", "ladder_shaders",
                "ladder_props"):
        out[key] = dict(out[key])
    return out


# ---------------------------------------------------------------------------
# Server and client
# ---------------------------------------------------------------------------

def wtr_types(data: bytes) -> Tuple[int, Counter]:
    """(version, Counter of region types) of a server water map (``EQEMUWATER``):
    version 1 counts its BSP leaves' ``special``, version 2 its boxes' types."""
    if data[:10] != b"EQEMUWATER":
        raise ValueError("not a water map")
    (version,) = struct.unpack_from("<I", data, 10)
    (n,) = struct.unpack_from("<I", data, 14)
    out: Counter = Counter()
    if version == 1:
        node = np.dtype([("num", "<i4"), ("n", "<f4", 3), ("d", "<f4"), ("region", "<i4"),
                         ("special", "<i4"), ("l", "<i4"), ("r", "<i4")])
        a = np.frombuffer(data, node, count=n, offset=18)
        leaf = (a["l"] == 0) & (a["r"] == 0)
        out.update(int(v) for v in a["special"][leaf])
    elif version == 2:
        for i in range(n):
            out[struct.unpack_from("<I", data, 18 + 52 * i)[0]] += 1
    return version, out


def client_tags(data: bytes, tags: Iterable[str] = CLIENT_TAGS) -> Dict[str, bool]:
    """Does each tag stand in ``data`` as a whole NUL-terminated string?"""
    return {t: (b"\0" + t.encode() + b"\0") in data for t in tags}


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _s3d_job(args):
    eq, z = args
    return s3d_zone(Path(eq), z)


def _eqg_job(args):
    eq, z = args
    return eqg_archive(Path(eq), z)


def _cb_job(path):
    return s3d_archive_callbacks(Path(path))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--server", type=Path, default=None, help="EQEmu server folder (read only)")
    ap.add_argument("--zones", nargs="*", default=None, help=".s3d zones (default: all)")
    ap.add_argument("--no-eqg", action="store_true")
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--jobs", type=int, default=None)
    a = ap.parse_args(argv)
    eq = a.eq_path
    report: dict = {}
    zones = a.zones or s3d_zones(eq)
    with ProcessPoolExecutor(a.jobs) as ex:
        s3d = [r for r in ex.map(_s3d_job, [(str(eq), z) for z in zones]) if r]
        eqg = [] if a.no_eqg else [r for r in ex.map(
            _eqg_job, [(str(eq), p.stem) for p in sorted(eq.glob("*.eqg"))]) if r]
        cbs, lad, rest = Counter(), Counter(), Counter()
        if not a.zones:
            for c, l, r in ex.map(_cb_job, [str(p) for p in sorted(eq.glob("*.s3d"))]):
                cbs += c
                lad += l
                rest += r
    report["s3d"] = s3d
    report["eqg"] = eqg

    kinds = Counter()
    for r in s3d:
        kinds.update(r["regions"])
    print(f"== .s3d: {len(s3d)} zones; 0x29 region types by kind: {dict(kinds.most_common())}")
    flags = Counter()
    for r in s3d:
        flags.update(r["drn_flags"])
    print(f"   DRN__ flag letters: {dict(flags.most_common())}")
    print("   zone | slick regions | up area (u2) | slick floor (u2) share | ice-drawn floor "
          "(u2) in slick | slick mats | slick poly flags | other floor flags")
    for r in sorted(s3d, key=lambda r: -r["slick_area"]):
        if not r["regions"].get("slick") and r["ice_area"] < 2000:
            continue
        print(f"   {r['zone']} | {r['regions'].get('slick', 0)} | {r['up_area']:.0f} | "
              f"{r['slick_area']:.0f} {r['slick_share']:.2f} | {r['ice_area']:.0f} "
              f"{r['ice_in_slick']:.2f} | {','.join(r['slick_mats'])} | {r['slick_flags']} | "
              f"{dict(Counter(r['floor_flags']).most_common(4))}")
    slime = sorted(r["zone"] for r in s3d if r["regions"].get("slime"))
    print(f"   slime (SLN__) zones: {slime}")
    if cbs:
        print(f"== .s3d actors: callbacks {dict(cbs.most_common())}")
        print(f"   ladder-actor poly flags {dict(lad)}; other actors {dict(rest.most_common(6))}")
        report["callbacks"] = dict(cbs)
        report["ladder_poly_flags"] = dict(lad)
        report["actor_poly_flags"] = dict(rest)

    if eqg:
        zs = [r for r in eqg if r["is_zone"]]
        rk, sh, pr, fl, lfl, lsh, lpr, qf = (Counter() for _ in range(8))
        for r in eqg:
            rk.update(r["regions"])
            sh.update(r["shaders"])
            pr.update(r["props"])
            fl.update(r["flags"])
            lfl.update(r["ladder_flags"])
            lsh.update(r["ladder_shaders"])
            lpr.update(r["ladder_props"])
            qf.update(r.get("quad_flags", {}))
        print(f"== .eqg: {len(eqg)} archives, {len(zs)} zones; regions by kind {dict(rk.most_common())}")
        for r in zs:
            if r["slick"]:
                print(f"   slick (ASL) {r['zone']}: {len(r['slick'])} {r['slick'][:4]}")
        print(f"   shaders {dict(sh.most_common())}")
        print(f"   property names {dict(pr.most_common())}")
        print(f"   polygon flags {dict(fl.most_common())}; EQTZ quad flags {dict(qf.most_common())}")
        print(f"   ladder models: flags {dict(lfl)}; shaders {dict(lsh)}; props {dict(lpr)}")

    if a.server:
        wt = {}
        for p in sorted((a.server / "maps" / "water").glob("*.wtr")):
            try:
                v, c = wtr_types(p.read_bytes())
            except (ValueError, struct.error):
                continue
            wt[p.stem] = {"version": v, "types": {int(k): n for k, n in c.items()}}
        report["server_water"] = wt
        tot = Counter()
        for z in wt.values():
            tot.update({k: 1 for k in z["types"]})
        ice = sorted(z for z, r in wt.items() if 6 in r["types"])
        slime = sorted(z for z, r in wt.items() if 5 in r["types"])
        print(f"== server water maps: {len(wt)}; zones per type {dict(sorted(tot.items()))}")
        print(f"   type 6 (ice) in {len(ice)}: {ice}")
        print(f"   type 5 (slime) in {len(slime)}: {slime}")

    cl = {}
    for f in CLIENT_FILES:
        p = eq / f
        if p.exists():
            cl[f] = client_tags(p.read_bytes())
            print(f"== {f}: holds {[t for t, v in cl[f].items() if v]}")
    report["client"] = cl
    if a.json:
        a.json.write_text(json.dumps(report, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
