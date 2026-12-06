r"""Measure how stock dungeons draw natural ground meeting a built floor (material kinds
step 278, task 2).

Step 247's survey (``scripts/texture_transition_survey.py``) found that built spaces cut
hard at a doorway and open ground blends. This one asks the narrower question the user's
rule turns on (``docs/LESSONS.md``, "A texture blend respects what the two materials
are"): where a built floor (tile, slab, planks, cobble) meets natural ground (dirt, rock,
sand, snow) in a Classic-Kunark-Velious dungeon, how is the line drawn?

**Kinds, by eye.** Stock texture names don't say what a texture is made of, so each zone's
floor textures were looked at (read from the install into a scratch folder, never into
the repo) and kinded in :data:`KINDS`: ``built``, ``natural``, or ``covered`` (built art
with natural matter painted over it: dirt drifted on tile, snow on a keep's bricks, moss on
slabs, broken tiles). A texture not listed (water, trim, an unclear picture) is left out of
every pair.

**Mesh** (``.s3d`` zone mesh, as step 247 reads it: visible faces, welded to 0.01 u).
Ground is a face within ``WALL_DEG`` of level (floor or steep, not wall). A **seam** is a
shared edge between two ground faces of different textures; its class is the pair of
kinds, ``B|N``, ``C|N``, ``B|C`` (``B|B`` and ``N|N`` are counted for scale). Per class:

- ``len``: seam length (u);
- ``crease``: the share of it folding more than ``CREASE_DEG`` (on a slope break: the
  tiled floor ends where rough ground rises);
- ``axis``: the share within ``AXIS_DEG`` of a world axis (a ruled line: a tile course);
- chains (step 247's :func:`seam_chains`): ``threshold`` (wall to wall within 40 u: a
  doorway), ``walled`` (wall to wall, wider: across a room), ``open``, ``loop`` (an
  island: a patch of one inside the other), as shares of the length;
- ``lift``: the share of the seam length with a placed object within ``NEAR`` u, over the
  share of ground area with one (above 1: objects gather on the line: rubble, a pile).

Per zone: ``covered_area``, the share of built-or-covered ground area that is covered;
``covered_meets``, of the length where built-or-covered meets natural, the share on a
covered texture (the painted cause carries the line); ``covered_band``, the share of
covered faces' seam length that runs to plain built (a covered tile laid as a band between
built and natural, rather than as a whole floor).

Usage::

    python scripts/material_kind_survey.py --eq-path F:\everquest_rof2
    python scripts/material_kind_survey.py --eq-path F:\everquest_rof2 --json %TEMP%\kinds.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Dict, Optional

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from texture_transition_survey import (  # noqa: E402
    AXIS_DEG, CREASE_DEG, NEAR, WALL_DEG, edge_pairs, face_normals, load_s3d, seam_chains)

_COS_WALL = math.cos(math.radians(WALL_DEG))

B, N, C = "built", "natural", "covered"

#: Each surveyed zone's floor textures by kind, from looking at the pictures (2026-12-05).
#: Classic first, then Kunark and Velious. Era from ``prop_catalogue.ZONE_ERA``.
KINDS: Dict[str, Dict[str, str]] = {
    # Classic
    "befallen": {"rnaflr04": B, "rnaxwl02": B, "rock": N},
    "permafrost": {"permkeepf1": C, "permkeepf1a": C, "permkeepf1abl": C,
                   "snowb": N, "cavefl": N, "permrock2": N, "permrock3": N, "coldmnt1": N},
    "hole": {"marbfloor2": B, "marble2": B, "floor3": B, "newfloor": C, "cityfloor2": C,
             "newdirt": N, "rock": N, "watrock1": N, "naturalstone": N},
    "guktop": {"gukf1b": B, "gukf1bl": B, "gukf3": B, "gukf3a": B, "gukmarble1": B,
               "gukf3wide1": C, "gukf3wide2": C, "gukf3wide3": C,
               "gukdirt1": N, "mud": N, "gukf1a": N, "gukf1": N, "mush": N,
               "gukroundrock1": N, "gukroundrock2": N},
    "gukbottom": {"gukf1b": B, "gukf1bl": B, "gukf3": B, "gukf3a": B, "gukmarble1": B,
                  "gukf3wide1": C, "gukf3wide2": C, "gukf3wide3": C,
                  "gukdirt1": N, "mud": N, "gukf1a": N, "gukf1": N, "mush": N,
                  "gukroundrock1": N, "gukroundrock2": N, "gukroundrock2tran1": N,
                  "gukroundrock2tran2": N},
    "runnyeye": {"tile": B, "plank": B, "dirtwood2": C, "vertdirtwood2": C, "barfloor": C,
                 "slimefloordrt": C, "slimecoblestone": C, "1dirt": N, "mud": N},
    "cazicthule": {"tile": B, "marbl10": B, "1dirt": N, "grass": N},
    # Kunark
    "chardok": {"greytileflo": B, "tileflo1": B, "blakmarb": B, "wooddarkhoz": B,
                "wooddark": B, "goldwood": B, "greytileflodirt": C, "greytileflodirt2": C,
                "cavedirt": N, "orangerock3": N},
    "sebilis": {"sebbrikfloor2": B, "dirtfloor2": B, "senobrikfloor2": B, "gazfloor": B,
                "sebfloor": N, "dirt": N, "dirtfloor1": N, "cavewall1": N, "dirtslime": N},
    "kaesora": {"kaeflor1": B, "kaeflor2": B, "kaemar02": B, "kaefloa0": N, "kaeroca0": N},
    "kurn": {"kurnfloor1": B, "skurnmarble1": B, "kurntilestairs": B,
             "cavedirt1": N, "cavedirt2": N, "ktowfr": N},
    "droga": {"drowod01": B, "drowod02": B, "drotrm01": B, "drowal03": B,
              "droflr01": N, "droroc01": N},
    # Velious
    "crystal": {"crapcobflo2": B, "gobtileflo": B, "crystalfloor2": N, "cavefloortest": N,
                "cavebridges": N, "cavetransition1": N, "cavewaldeco": N, "cavewaldeco2": N,
                "snow_flo": N, "mountainwalls": N},
}

CLASSES = ("B|N", "C|N", "B|C", "B|B", "N|N")
_LETTER = {B: "B", N: "N", C: "C"}
_ORDER = {"B": 0, "C": 1, "N": 2}


def _share(num, den) -> Optional[float]:
    return round(float(num / den), 3) if den > 1e-9 else None


def pair_class(ka: Optional[str], kb: Optional[str]) -> Optional[str]:
    """``B|N``-style class of two kinds (``C|C`` counts as ``B|B``), None if either is
    unkinded."""
    if ka is None or kb is None:
        return None
    a, b = sorted((_LETTER[ka], _LETTER[kb]), key=_ORDER.get)
    return "B|B" if a + b == "CC" else f"{a}|{b}"


def measure_zone(eq_path: Path, zone: str, detail: bool = False) -> dict:
    kinds = KINDS[zone]
    m = load_s3d(eq_path, zone)
    vis = m.tex != ""
    faces, tex, verts = m.faces[vis], m.tex[vis], m.verts
    nrm, area = face_normals(verts, faces)
    up = nrm[:, 2] * (1.0 if m.floors_up else -1.0)
    ground = up > _COS_WALL
    wall = np.abs(nrm[:, 2]) <= _COS_WALL
    kind = np.array([kinds.get(t) for t in tex], object)
    vedges, pairs = edge_pairs(faces)
    a, b = pairs[:, 0], pairs[:, 1]
    elen = np.linalg.norm(verts[vedges[:, 0]] - verts[vedges[:, 1]], axis=1)
    gg = ground[a] & ground[b] & (tex[a] != tex[b])
    cls = np.array([pair_class(kind[i], kind[j]) if g else None
                    for i, j, g in zip(a, b, gg)], object)
    cosd = np.einsum("ij,ij->i", nrm[a], nrm[b]).clip(-1, 1)
    fold = np.degrees(np.arccos(cosd))
    d = verts[vedges[:, 1]] - verts[vedges[:, 0]]
    bearing = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90.0
    axis = (bearing <= AXIS_DEG) | (bearing >= 90.0 - AXIS_DEG)
    wall_vertex = np.zeros(len(verts), bool)
    wall_vertex[faces[wall].ravel()] = True
    from decor_survey import placements
    placed = placements(eq_path, zone)
    objs = np.array([(o.x, o.y, o.z) for o in placed], float).reshape(-1, 3)
    tree = cKDTree(objs) if len(objs) else None
    near_area = None
    if tree is not None and ground.any():
        cen = verts[faces[ground]].mean(1)
        near = np.isfinite(tree.query(cen, distance_upper_bound=NEAR)[0])
        near_area = float(area[ground][near].sum() / area[ground].sum())
    row = {"zone": zone, "ground_area": round(float(area[ground].sum()), 1)}
    for c in CLASSES:
        sel = cls == c
        ln = float(elen[sel].sum())
        r = {"len": round(ln, 1)}
        if ln > 0 and c in ("B|N", "C|N", "B|C"):
            r["crease"] = _share(elen[sel & (fold > CREASE_DEG)].sum(), ln)
            r["axis"] = _share(elen[sel & axis].sum(), ln)
            ch = seam_chains(vedges[sel], elen[sel], verts, wall_vertex)
            for k in ("threshold", "walled", "open", "loop"):
                r[k] = _share(ch[k], ln)
            if tree is not None and near_area:
                mid = 0.5 * (verts[vedges[sel, 0]] + verts[vedges[sel, 1]])
                hit = np.isfinite(tree.query(mid, distance_upper_bound=NEAR)[0])
                r["lift"] = round(float(elen[sel][hit].sum() / ln) / near_area, 2)
        row[c] = r
    laid = ground & np.isin(kind, [B, C])
    row["covered_area"] = _share(area[laid & (kind == C)].sum(), area[laid].sum())
    bn, cn = row["B|N"]["len"], row["C|N"]["len"]
    row["covered_meets"] = _share(cn, bn + cn)
    c_any = (cls == "C|N") | (cls == "B|C")
    row["covered_band"] = _share(elen[cls == "B|C"].sum(), elen[c_any].sum())
    if detail:
        top = {}
        for i, j, c, ln in zip(a, b, cls, elen):
            if c in ("B|N", "C|N", "B|C"):
                k = "|".join(sorted((tex[i], tex[j])))
                top[k] = top.get(k, 0.0) + float(ln)
        row["top_pairs"] = sorted(((k, round(v, 1)) for k, v in top.items()),
                                  key=lambda kv: -kv[1])[:8]
        if tree is not None:
            sel = (cls == "B|N") | (cls == "C|N")
            mid = 0.5 * (verts[vedges[sel, 0]] + verts[vedges[sel, 1]])
            got: Dict[str, int] = {}
            for hits in tree.query_ball_point(mid, NEAR):
                for h in hits:
                    got[placed[h].name] = got.get(placed[h].name, 0) + 1
            row["near_objects"] = sorted(got.items(), key=lambda kv: -kv[1])[:6]
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eq-path", type=Path, default=None)
    ap.add_argument("--zones", default="", help="comma list (default: every zone in KINDS)")
    ap.add_argument("--detail", action="store_true", help="per zone: the top kinded pairs")
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args(argv)
    eq = a.eq_path or os.environ.get("EQ_PATH")
    if eq is None or not Path(eq).is_dir():
        ap.error("set --eq-path or EQ_PATH")
    zones = [z.strip() for z in a.zones.split(",") if z.strip()] or list(KINDS)
    rows = [measure_zone(Path(eq), z, a.detail) for z in zones]
    hdr = ("zone", "B|N u", "C|N u", "B|C u", "crease", "axis", "thresh", "walled", "open",
           "loop", "lift", "cov_area", "cov_meets", "cov_band")
    print(" ".join(f"{h:>10s}" for h in hdr))
    for r in rows:
        bn = r["B|N"]
        vals = [r["zone"], bn["len"], r["C|N"]["len"], r["B|C"]["len"]] + [
            bn.get(k) for k in ("crease", "axis", "threshold", "walled", "open", "loop", "lift")
        ] + [r["covered_area"], r["covered_meets"], r["covered_band"]]
        print(" ".join(f"{'-' if v is None else v!s:>10s}" for v in vals))
        if a.detail:
            print("           C|N:", {k: v for k, v in r["C|N"].items()})
            print("           top:", r["top_pairs"])
            print("           near:", r.get("near_objects"))
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1))
        print(f"wrote {a.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
