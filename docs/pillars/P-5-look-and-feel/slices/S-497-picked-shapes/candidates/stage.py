"""
What the two candidate scripts of S-497 task 8 share. No generator code uses this.

A shape is a list of :class:`Face` (one triangle with its picture laid on it). This module loads
the built zones, takes today's faces out of a zone and puts a candidate's in, checks that a shape
is closed, and lays out a sheet of stills.
"""

from __future__ import annotations

import glob
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

REPOSITORY = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPOSITORY))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from analyzer import still                                      # noqa: E402
from generators.zone_spec import ZoneSpec                       # noqa: E402

PACK = REPOSITORY / "packs" / "painted_all"


@dataclass(frozen=True)
class Face:
    """A triangle: its corners counter-clockwise from the front, where each sits on the picture
    (in tiles, v down the rows), and the picture's name."""

    corners: tuple
    uv: tuple
    picture: str


# Zones and pictures
# ---------------------------------------------------------------------------

def zone_of(base, theme):
    """The built zone of ``theme`` under ``base`` and its spec."""
    eqg = glob.glob(f"{base}/{theme}/*/v1/ev_{theme}.eqg")[0]
    return still.load(eqg), ZoneSpec.load(eqg[:-4] + ".spec.json")


def every_spec(base):
    """(theme, spec) of every zone under ``base``."""
    for path in sorted(glob.glob(f"{base}/*/*/v1/ev_*.spec.json")):
        yield Path(path).parts[-4], ZoneSpec.load(path)


def _picture_of(zone, name):
    """The picture called ``name``: the zone's own, else the pack's, else the painter's."""
    if name in zone.names:
        return zone.pictures[zone.names.index(name)]
    path = PACK / f"{name}.png"
    if path.exists():
        from PIL import Image
        return np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    from generators.textures.procedural import recipe_rgb
    return np.asarray(recipe_rgb(name, (96, 94, 100)), np.float32) / 255


def swapped(zone, gone, faces):
    """``zone`` with the faces marked in ``gone`` taken out and ``faces`` put in, each lit flat."""
    names, pictures = list(zone.names), list(zone.pictures)
    for name in sorted({f.picture for f in faces} - set(names)):
        pictures.append(_picture_of(zone, name))
        names.append(name)
    zone = zone.keep(~gone)
    if not faces:
        return replace(zone, names=tuple(names), pictures=tuple(pictures))
    corners = np.array([f.corners for f in faces], float)
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    material = np.array([names.index(f.picture) for f in faces], dtype=zone.material.dtype)
    return replace(zone, names=tuple(names), pictures=tuple(pictures),
                   corners=np.concatenate([zone.corners, corners]),
                   normals=np.concatenate([zone.normals, np.repeat(normal[:, None], 3, axis=1)]),
                   uv=np.concatenate([zone.uv, np.array([f.uv for f in faces], float)]),
                   material=np.concatenate([zone.material, material]))


def density(zone, mask):
    """Picture repeats to a unit on the faces in ``mask`` (the middle one's)."""
    values = []
    for i in np.nonzero(mask)[0]:
        corners, uv = zone.corners[i], zone.uv[i]
        edges = np.array([corners[1] - corners[0], corners[2] - corners[0]])
        steps = np.array([uv[1] - uv[0], uv[2] - uv[0]])
        values.append(np.linalg.svd(np.linalg.pinv(edges) @ steps)[1][:2].mean())
    return float(np.median(values))


def in_the_plane(corners, per_unit):
    """The uv of a face laid flat in its own plane, as rock is."""
    a, b, c = (np.array(p, float) for p in corners)
    normal = np.cross(b - a, c - a)
    normal /= max(np.linalg.norm(normal), 1e-9)
    across = np.cross((0.0, 0.0, 1.0), normal)
    if np.linalg.norm(across) < 0.25:
        across = np.cross((0.0, 1.0, 0.0), normal)
    across /= np.linalg.norm(across)
    up = np.cross(normal, across)
    return tuple((float(p @ across) * per_unit, -float(p @ up) * per_unit) for p in (a, b, c))


# The check
# ---------------------------------------------------------------------------

def _key(point):
    return tuple(round(float(v), 4) for v in point)


def _lies_on(point, face):
    """Whether ``point`` lies on the triangle ``face``, its edges included."""
    a, b, c = (np.array(p, float) for p in face)
    normal = np.cross(b - a, c - a)
    normal /= np.linalg.norm(normal)
    if abs((point - a) @ normal) > 1e-3:
        return False
    for p, q in ((a, b), (b, c), (c, a)):
        inward = np.cross(normal, q - p)
        inward /= np.linalg.norm(inward)
        if (point - p) @ inward < -1e-3:
            return False
    return True


def open_edges(faces):
    """(doubled, loose): whether two faces run the same way along an edge, and the edges with no
    partner, each as its two ends."""
    edges = {}
    for face in faces:
        for i in range(3):
            edge = (_key(face.corners[i]), _key(face.corners[(i + 1) % 3]))
            edges[edge] = edges.get(edge, 0) + 1
    loose = []
    for (p, q), count in edges.items():
        loose += [(p, q)] * max(0, count - edges.get((q, p), 0))
    return any(n > 1 for n in edges.values()), loose


def buried(edge, faces):
    """Whether an edge with no partner runs flat against another face of the shape, so nothing
    can be seen into through it."""
    a, b = (np.array(p, float) for p in edge)
    points = [a + (b - a) * t for t in (0.02, 0.25, 0.5, 0.75, 0.98)]
    return all(any(_lies_on(point, face.corners) for face in faces
                   if not any(_key(face.corners[i]) == edge[0]
                              and _key(face.corners[(i + 1) % 3]) == edge[1] for i in range(3)))
               for point in points)


def area_faults(faces):
    """Faces with no area."""
    out = []
    for face in faces:
        a, b, c = (np.array(p, float) for p in face.corners)
        if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
            out.append("a face with no area")
    return out


# The sheet
# ---------------------------------------------------------------------------

def sheet(rows, headings, path, size):
    """Labelled rows of pictures under column headings. A row is (label, [images or text])."""
    from PIL import Image, ImageDraw, ImageFont
    margin, gap, head = 80, 6, 44
    width, height = size
    out = Image.new("RGB", (margin + len(headings) * (width + gap),
                            head + len(rows) * (height + gap)), (235, 235, 235))
    pen = ImageDraw.Draw(out)
    big = ImageFont.truetype("arialbd.ttf", 52)
    small = ImageFont.truetype("arialbd.ttf", 24)
    for column, heading in enumerate(headings):
        pen.text((margin + column * (width + gap) + width / 2, head / 2), heading,
                 fill=(0, 0, 0), anchor="mm", font=small)
    y = head
    for label, images in rows:
        pen.text((margin / 2, y + height / 2), label, fill=(0, 0, 0), anchor="mm",
                 font=big if len(label) == 1 else small)
        for column, image in enumerate(images):
            x = margin + column * (width + gap)
            if isinstance(image, str):
                pen.text((x + width / 2, y + height / 2), image, fill=(60, 60, 60),
                         anchor="mm", font=small)
            else:
                out.paste(Image.fromarray(image), (x, y))
        y += height + gap
    out.save(path)
