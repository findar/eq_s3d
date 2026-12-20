"""Check painted textures against their texture brief (the user, Dec 20, 2026): for each PNG,
its size, that it has no alpha, its four look measures against its look band, and its average
colour against the brief's. Standalone, so an artist can run it with only Python, NumPy and
Pillow: copy it next to a brief's ``slots.json`` and run

    python check_textures.py path/to/pngs
    python check_textures.py path/to/pngs --slots path/to/slots.json

The measures are the ones the generator grades its own textures by
(``generators/textures/conformance.look_stats``), on the PNG's stored 8-bit sRGB values as
they are (no linearising), at 256 x 256:

- Brightness: mean of luma L = 0.2126 R + 0.7152 G + 0.0722 B, with R, G, B in 0..1.
- Contrast: the standard deviation of L.
- Colour strength: mean HSV saturation (max - min) / max per pixel (0 where max is 0).
- Fine detail: the mean of |L(x+1, y) - L(x, y)| and of |L(x, y+1) - L(x, y)|, averaged.

A picture passes a measure when it lies inside its band (the 10th to 90th percentile of the
stock textures the band was measured from); a material whose brief says it keeps a measure of
its own is checked against its own target instead, within ``OWN_TOLERANCE`` points. A tile
must also meet itself where it repeats (``seams``). The average colour is a note, not a
failure: where it and the band disagree, the band wins."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LUMA = np.array([0.2126, 0.7152, 0.0722])
NAMES = {"lum_mean": "brightness", "lum_std": "contrast", "saturation": "colour strength",
         "edge_energy": "fine detail"}


def measures(rgb: np.ndarray) -> dict:
    f = rgb.astype(np.float64) / 255.0
    lum = f @ LUMA
    mx, mn = f.max(-1), f.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    edge = (np.abs(np.diff(lum, axis=1)).mean() + np.abs(np.diff(lum, axis=0)).mean()) / 2
    return {"lum_mean": float(lum.mean()), "lum_std": float(lum.std()),
            "saturation": float(sat.mean()), "edge_energy": float(edge)}


#: How far a material's own target may be missed, in points of each measure (absolute, so a
#: near-grey colour strength isn't held to a fraction of almost nothing).
OWN_TOLERANCE = {"lum_mean": 0.05, "lum_std": 0.02, "saturation": 0.05, "edge_energy": 0.008}
#: A seam: the mean change in brightness across a tile's wrapping edge, more than this many
#: times its own fine detail and more than ``SEAM_MIN``.
SEAM_RATIO, SEAM_MIN = 3.0, 0.03


def seams(lum: np.ndarray, repeats: str) -> list:
    """The tile's edges that won't meet themselves when it repeats as the brief says."""
    out = []
    detail = max((np.abs(np.diff(lum, axis=1)).mean() + np.abs(np.diff(lum, axis=0)).mean()) / 2, 1e-4)
    pairs = []
    if repeats in ("both", "across", "strips"):
        pairs.append(("left and right", np.abs(lum[:, 0] - lum[:, -1]).mean()))
    if repeats == "both":
        pairs.append(("top and bottom", np.abs(lum[0, :] - lum[-1, :]).mean()))
    for name, jump in pairs:
        if jump > SEAM_MIN and jump > SEAM_RATIO * detail:
            out.append(f"{name} edges don't meet when tiled (a jump of {jump * 100:.1f}% against "
                       f"{detail * 100:.1f}% inside)")
    return out


def check(path: Path, slot: dict, bands: dict, size: int):
    """``(problems, notes)`` for one picture: it passes when there are no problems."""
    out, notes = [], []
    img = Image.open(path)
    if img.size != (size, size):
        out.append(f"size {img.size[0]} x {img.size[1]}, wants {size} x {size}")
    if img.mode != "RGB" or "transparency" in img.info:
        out.append(f"mode {img.mode}{' with a transparent colour' if 'transparency' in img.info else ''}, "
                   f"wants RGB with no alpha")
    rgb = np.asarray(img.convert("RGB"))
    if rgb.shape[:2] != (size, size):
        # Measured at the brief's size, as the guide says.
        rgb = np.asarray(img.convert("RGB").resize((size, size), Image.LANCZOS))
    got = measures(rgb)
    band = bands[slot["look_profile"]] if slot.get("look_profile") else {}
    own = slot.get("own_targets") or {}
    for key, val in got.items():
        if key in own:
            t, tol = own[key], OWN_TOLERANCE[key]
            if abs(val - t) > tol:
                out.append(f"{NAMES[key]} {val * 100:.1f}%, its own target {t * 100:.1f}% "
                           f"(within {tol * 100:g} points)")
        elif key in band:
            lo, hi = band[key]["p10"], band[key]["p90"]
            if not lo <= val <= hi:
                out.append(f"{NAMES[key]} {val * 100:.1f}%, band {lo * 100:.1f} to {hi * 100:.1f}%")
    out += seams((rgb.astype(np.float64) / 255.0) @ LUMA, slot.get("repeats", "both"))
    want = slot.get("average_color")
    if want:
        mean = rgb.reshape(-1, 3).mean(axis=0)
        d = float(np.abs(mean - np.array(want)).max())
        tol = slot.get("color_tolerance", 24)
        if d > tol:
            # The band wins over the average colour: a note, not a failure.
            notes.append(f"average colour rgb{tuple(int(round(c)) for c in mean)}, the brief's "
                         f"rgb{tuple(want)} (off by {d:.0f} levels, more than {tol})")
    return out, notes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", help="folder of PNGs, named as the brief's files")
    ap.add_argument("--slots", default="", help="the brief's slots.json (default: beside this script)")
    a = ap.parse_args(argv)
    slots_path = Path(a.slots) if a.slots else Path(__file__).with_name("slots.json")
    doc = json.loads(slots_path.read_text(encoding="utf-8"))
    if "look_bands" not in doc or any(s.get("look_profile") and s["look_profile"] not in doc["look_bands"]
                                      for s in doc["slots"]):
        print("this slots.json has no look bands: write the brief again with scripts/texture_brief.py")
        return 2
    by_file = {s["file"].lower(): s for s in doc["slots"]}
    bands, size = doc["look_bands"], doc.get("tile_px", 256)
    bad = 0
    pngs = sorted(p for p in Path(a.folder).iterdir() if p.suffix.lower() == ".png")
    for png in pngs:
        slot = by_file.get(png.name.lower())
        if slot is None:
            print(f"? {png.name}: not in the brief")
            bad += 1
            continue
        problems, notes = check(png, slot, bands, size)
        print(("ok " if not problems else "NO ") + png.name
              + ("" if not problems else ": " + "; ".join(problems))
              + ("" if not notes else "  (note: " + "; ".join(notes) + ")"))
        bad += bool(problems)
    missing = sorted(set(by_file) - {p.name.lower() for p in pngs})
    for m in missing:
        print(f"- {m}: not delivered")
    print(f"{len(pngs) - bad} of {len(pngs)} pass; {len(missing)} not delivered")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
