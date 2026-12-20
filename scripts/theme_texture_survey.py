"""Measure each dungeon theme's stock zones' textures (the user, Dec 20, 2026: classify the
real zones into themes, so each theme's style guide and palette come from the zones it stands
for): per zone and per theme, the four look measures (``conformance.look_stats``) and a
palette; and which zones sit far from the rest of their theme, the ones to move or the
themes to split.

The theme of each zone is ``rules/doors/themes.toml`` [themes], the project's one list of
which stock zones stand for each theme. Reads the client's zone archives (never writes
them) and writes ``styles/theme_looks.json``; run it where the install is:

    python scripts/theme_texture_survey.py --eq-path F:\\everquest_rof2
    python scripts/theme_texture_survey.py --eq-path ... --check     # print, write nothing
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

THEMES_PATH = ROOT / "rules" / "doors" / "themes.toml"
OUT_PATH = ROOT / "styles" / "theme_looks.json"
KEYS = ("lum_mean", "lum_std", "saturation", "edge_energy")
#: Swatches per palette, and pixels sampled per texture for it.
SWATCHES, SAMPLE = 8, 512
#: A zone is far from its theme when its median look is this many of the theme's own spreads
#: (the median absolute deviation of its zones, per measure, floored) from the theme's median.
FAR = 3.0
MIN_SPREAD = {"lum_mean": 0.02, "lum_std": 0.01, "saturation": 0.04, "edge_energy": 0.004}


def theme_zones(path: Path = THEMES_PATH) -> Dict[str, List[str]]:
    """``{theme: [zone, ...]}`` from the door rules' [themes]."""
    import tomllib
    doc = tomllib.loads(path.read_text(encoding="utf-8"))
    return {t: list(v["zones"]) for t, v in doc["themes"].items()}


def palette(pixels: np.ndarray, n: int = SWATCHES, seed: int = 0) -> List[Tuple[List[int], float]]:
    """``[(rgb, share), ...]``, the *n* colours k-means finds in *pixels* (N x 3, 0..255),
    most common first."""
    px = np.asarray(pixels, dtype=np.float64)
    if len(px) == 0:
        return []
    rng = np.random.default_rng(seed)
    k = min(n, len(np.unique(px, axis=0)))
    centres = px[rng.choice(len(px), k, replace=False)]
    for _ in range(25):
        d = ((px[:, None, :] - centres[None]) ** 2).sum(-1)
        lab = d.argmin(1)
        new = np.array([px[lab == i].mean(0) if (lab == i).any() else centres[i] for i in range(k)])
        if np.allclose(new, centres):
            break
        centres = new
    share = np.bincount(lab, minlength=k) / len(px)
    order = np.argsort(-share)
    return [([int(round(c)) for c in centres[i]], round(float(share[i]), 3)) for i in order]


def summarise(images_by_zone: Dict[str, List[np.ndarray]], themes: Dict[str, List[str]]) -> Dict:
    """The survey from each zone's 256 x 256 textures: per zone its median look and texture
    count; per theme its look band over all its zones' textures, its palette, and the zones
    far from it."""
    from generators.textures.conformance import look_stats
    rng = np.random.default_rng(0)
    zones: Dict[str, Dict] = {}
    looks: Dict[str, List[Dict[str, float]]] = {}
    pixels: Dict[str, np.ndarray] = {}
    for zone, imgs in images_by_zone.items():
        if not imgs:
            continue
        ls = [look_stats(np.asarray(i, dtype=np.uint8)) for i in imgs]
        looks[zone] = ls
        zones[zone] = {"textures": len(ls),
                       "look": {k: round(float(np.median([l[k] for l in ls])), 3) for k in KEYS}}
        flat = [np.asarray(i, dtype=np.uint8).reshape(-1, 3) for i in imgs]
        pixels[zone] = np.concatenate([f[rng.choice(len(f), min(SAMPLE, len(f)), replace=False)] for f in flat])
    out_themes = {}
    for theme, members in themes.items():
        have = [z for z in members if z in looks]
        if not have:
            out_themes[theme] = {"zones": members, "measured": [], "missing": members}
            continue
        all_looks = [l for z in have for l in looks[z]]
        band = {k: {q: round(float(np.percentile([l[k] for l in all_looks], p)), 3)
                    for q, p in (("p10", 10), ("p50", 50), ("p90", 90))} for k in KEYS}
        meds = {k: np.array([zones[z]["look"][k] for z in have]) for k in KEYS}
        centre = {k: float(np.median(v)) for k, v in meds.items()}
        spread = {k: max(float(np.median(np.abs(v - centre[k]))), MIN_SPREAD[k]) for k, v in meds.items()}
        far = []
        for z in have:
            score = max(abs(zones[z]["look"][k] - centre[k]) / spread[k] for k in KEYS)
            if score > FAR:
                worst = max(KEYS, key=lambda k: abs(zones[z]["look"][k] - centre[k]) / spread[k])
                far.append({"zone": z, "score": round(score, 1), "measure": worst})
        out_themes[theme] = {"zones": members, "measured": have,
                             "missing": [z for z in members if z not in looks],
                             "textures": len(all_looks), "look": band,
                             "palette": palette(np.concatenate([pixels[z] for z in have])),
                             "far": sorted(far, key=lambda f: -f["score"])}
    shared = {}
    for theme, members in themes.items():
        for z in members:
            shared.setdefault(z, []).append(theme)
    return {"about": "Each dungeon theme's stock zones (rules/doors/themes.toml) measured: per theme "
                     "the look band over its zones' textures, a palette, and the zones far from the "
                     "rest of their theme. Written by scripts/theme_texture_survey.py.",
            "themes": out_themes, "zones": zones,
            "shared": {z: t for z, t in sorted(shared.items()) if len(t) > 1}}


def zone_images(eq_path: Path, zone: str) -> List[np.ndarray]:
    from analyzer.style_builder import _zone_images
    from core.pfs import PfsArchive
    path = next((eq_path / f"{zone}{ext}" for ext in (".s3d", ".eqg") if (eq_path / f"{zone}{ext}").exists()), None)
    return list(_zone_images(PfsArchive.from_file(path))) if path else []


def report(doc: Dict) -> str:
    lines = []
    for theme, t in doc["themes"].items():
        if not t.get("measured"):
            lines.append(f"{theme}: no zone readable ({', '.join(t['missing'])})")
            continue
        b = t["look"]
        lines.append(f"{theme}: {len(t['measured'])} zones, {t['textures']} textures; brightness "
                     f"{b['lum_mean']['p10'] * 100:.0f}-{b['lum_mean']['p90'] * 100:.0f}%, colour "
                     f"{b['saturation']['p10'] * 100:.0f}-{b['saturation']['p90'] * 100:.0f}%")
        for f in t["far"]:
            lines.append(f"    far: {f['zone']} ({f['measure']}, {f['score']} spreads)")
        if t["missing"]:
            lines.append(f"    not found: {', '.join(t['missing'])}")
    if doc["shared"]:
        lines.append("zones in more than one theme: " +
                     "; ".join(f"{z} ({', '.join(t)})" for z, t in doc["shared"].items()))
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", required=True)
    ap.add_argument("--check", action="store_true", help="print the survey, write nothing")
    a = ap.parse_args(argv)
    eq = Path(a.eq_path)
    themes = theme_zones()
    zones = sorted({z for zs in themes.values() for z in zs})
    doc = summarise({z: zone_images(eq, z) for z in zones}, themes)
    print(report(doc))
    if not a.check:
        OUT_PATH.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
        print(OUT_PATH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
