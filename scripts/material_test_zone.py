"""
scripts/material_test_zone.py
-----------------------------
Step 431 (S-431-Req-1, Req-2): the material test zone. One walkable dungeon with a room for
every wall, floor, ceiling and doorway material the rules and the texture library hold
(``generators/material_zone.py`` lists them and lays the rooms), built through the normal
pipeline (``pipeline.generate_validated``: the box backend, the walk gate, the
Format_Checker), so each texture looks exactly as it does in a generated zone. A material
added to the rules or the library shows up with no code change.

    python scripts/material_test_zone.py [--out DIR] [--theme T] [--material M]
                                         [--textures MODE] [--shortname arena] [--seed N]

It writes, under ``--out`` (default ``output/material_test``):

- ``<name>/v1/``: the build: ``<name>.eqg``, ``<name>.glb`` (the browser's), its
  ``.zone.json``, ``.spec.json``, ``.map.svg`` and ``maps/<name>.txt``, the in-game map,
  each room labelled with its material set;
- ``<name>/v1/export/<short>/``: the client files as an Export writes them (``<short>.eqg``,
  ``maps\\<short>*.txt``, ``<short>.sql``, ``INSTALL.txt``), the install notes ending with
  every room and where to ``#goto``.

And a gallery the page shows at ``/?gallery=<name>`` (``output/gallery/<name>/``): a tile per
room, cut out of the build with its ceiling off and labelled with its set and the pictures
its floor, walls and ceiling draw; a tile per ceiling material too, face up, since a room's
tile is seen from above. The whole build's GLB is in the gallery folder as ``zone.glb``
(every tile's label links to it); each room's id is its set's name, which the sidecar carries.

``--theme`` keeps the rooms of one theme (a set, its District variants and the doorways the
theme frames in); ``--material`` the rooms that show one Material_Name or library picture.
``--textures`` draws with one Texture_Mode (``library``, ``procedural``, ``placeholder``,
``ai``); the default is a generated zone's default rules, which need no API key.
Nothing is written to the EQ install or the server: the user copies the files in by hand.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.paths import OutputRoot, assert_output_allowed  # noqa: E402
from generators import material_zone as mz  # noqa: E402

DEFAULT_SEED = 431
DEFAULT_OUT = ROOT / "output" / "material_test"
GALLERY_ROOT = ROOT / "output" / "gallery"
#: Map labels: their colour (a pale gold, apart from the walls' black) and size.
MAP_LABEL_RGB = (200, 150, 30)
MAP_LABEL_SIZE = 2


def zone_name(theme: str = "", material: str = "") -> str:
    """The Build_Name: ``material_test``, plus the filter, made a plain name."""
    parts = ["material_test"] + [re.sub(r"[^a-z0-9_]", "_", p.lower()) for p in (theme, material) if p]
    return "_".join(parts)[:60]


@dataclass
class Result:
    name: str
    build_dir: Path
    export_dir: Path
    entries: List[mz.Entry]
    materials: List[str]
    seconds: float
    validated: bool
    reachable: str
    files: List[Path] = field(default_factory=list)
    gallery: Optional[Path] = None


# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------

def _drawn(manifest: Sequence[dict]) -> Dict[str, str]:
    """Each material's picture as the build drew it: its library PNG's stem, its recipe
    family, else its Texture_Mode."""
    out = {}
    for e in manifest:
        png = e.get("library_png")
        out[e["material"]] = (Path(png).stem if png else
                              e.get("texture_family") or e.get("texture_mode") or "?")
    return out


def _shows(entry: mz.Entry, drawn: Dict[str, str]) -> List[str]:
    """What the room shows, surface by surface: ``floor <picture>`` and so on."""
    bits = [f"{s} {drawn.get(m, '?')}" for s, m in zip(mz.SURFACES, entry.materials)]
    if entry.kind == "doorway":
        bits = [f"frame {drawn.get(entry.materials[3], '?')}"] + bits[1:2]
    if entry.kind == "foliage":
        bits = [f"tree {entry.note}"] + bits[:1]
    return bits


def tile_label(entry: mz.Entry, drawn: Dict[str, str]) -> str:
    return " · ".join([entry.key] + _shows(entry, drawn))


def label_map(build_dir: Path, name: str, spec) -> None:
    """Add each room's name to the in-game map (``maps/<name>.txt``, the Main_Band's layer:
    every floor is at 0), over its middle, so the client's map window names the rooms."""
    from generators.eqmap import (LABEL_LIFT, MapLabel, _map_point, format_map_layer,
                                  parse_map_layer)
    path = build_dir / "maps" / f"{name}.txt"
    if not path.is_file():
        return
    layer = parse_map_layer(path.read_text(encoding="ascii")).layer
    for room in spec.rooms:
        x, y, z = _map_point(room.center_x, room.center_y, room.floor_z + LABEL_LIFT)
        layer.labels.append(MapLabel(x, y, z, *MAP_LABEL_RGB, MAP_LABEL_SIZE, room.id))
    OutputRoot(build_dir).write_bytes(str(path), format_map_layer(layer).encode("ascii"))


def install_rooms(spec, entries: Sequence[mz.Entry], drawn: Dict[str, str]) -> str:
    """The rooms section INSTALL.txt ends with: each room, what it shows, and its
    ``#goto`` (the server's frame, ``sqlexport.to_server``; docs/LESSONS.md)."""
    from generators.sqlexport import to_server
    lines = ["", "Material test zone: the rooms, in walking order (each is named on the map).",
             "#goto the spot to stand in the middle of a room:"]
    for e, room in zip(entries, spec.rooms):
        sx, sy = to_server(room.center_x, room.center_y)
        lines.append(f"  {room.id:34s} #goto {sx:g} {sy:g} {room.floor_z + mz.SAFE_LIFT:g}")
        lines.append(f"      {', '.join(_shows(e, drawn))}")
    lines.append("")
    return "\r\n".join(lines)


# ---------------------------------------------------------------------------
# The gallery
# ---------------------------------------------------------------------------

#: The scale bar beside every swatch: one player tall (a human's H), a bright orange.
BAR_H, BAR_W = 6.0, 0.8
BAR_RGBA = (255, 120, 20, 255)


def _clip(poly, axis: int, value: float, keep_above: bool):
    """Sutherland-Hodgman: the part of polygon *poly* (rows of x, y, z, u, v) on one side
    of the plane ``coord[axis] = value``, its UVs carried along each cut edge."""
    import numpy as np
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp = (p[axis] - value) * (1 if keep_above else -1)
        dq = (q[axis] - value) * (1 if keep_above else -1)
        if dp >= 0:
            out.append(p)
        if (dp >= 0) != (dq >= 0):
            out.append(p + (q - p) * (dp / (dp - dq)))
    return np.array(out) if out else np.zeros((0, 5))


def clip_to_box(tris, box):
    """Triangles (n, 3, 5: x, y, z, u, v) cut to *box*, fanned back into triangles."""
    import numpy as np
    out = []
    for tri in tris:
        poly = tri
        for axis in range(3):
            poly = _clip(poly, axis, box[axis], True)
            if len(poly):
                poly = _clip(poly, axis, box[axis + 3], False)
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            out += [np.stack([poly[0], poly[k], poly[k + 1]]) for k in range(1, len(poly) - 1)]
    return np.array(out) if out else np.zeros((0, 3, 5))


def _glb_json(data: bytes):
    import struct
    n = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + n]), data[20 + n:]


def _with_json(doc, rest: bytes) -> bytes:
    import struct
    j = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    j += b" " * (-len(j) % 4)
    body = struct.pack("<II", len(j), 0x4E4F534A) + j + rest
    return struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body


def _samplers(glb: Path) -> Dict[str, dict]:
    """Each material's texture sampler in the build's GLB (pixel-art ones draw nearest)."""
    doc, _ = _glb_json(glb.read_bytes())
    out = {}
    for m in doc.get("materials", []):
        tex = (m.get("pbrMetallicRoughness") or {}).get("baseColorTexture")
        if tex is None:
            continue
        s = doc["textures"][tex["index"]].get("sampler")
        if s is not None:
            out[m["name"]] = doc["samplers"][s]
    return out


def swatch_glb(scene, sw: mz.Swatch, sampler: Optional[dict]) -> Optional[bytes]:
    """The swatch: its material's faces of the build (``scene``, trimesh) clipped to its box,
    turned to face the camera (-Y) and centred, with the one-player scale bar at its left.
    None when the build has no such face there."""
    import numpy as np
    import trimesh

    geom = scene.geometry.get(sw.material)
    if geom is None or not len(geom.faces):
        return None
    mesh = geom.copy()
    for node in scene.graph.nodes_geometry:
        transform, gname = scene.graph[node]
        if gname == sw.material:
            mesh.apply_transform(transform)
            break
    facing = mesh.face_normals @ np.array(sw.normal, float) > 0.5
    uv = np.asarray(mesh.visual.uv)
    tris = np.concatenate([mesh.vertices[mesh.faces[facing]], uv[mesh.faces[facing]]], axis=2)
    tris = clip_to_box(tris, sw.box)
    if not len(tris):
        return None
    turn = np.array(sw.turn, float)
    box = np.array(sw.box, float)
    mid = (box[:3] + box[3:]) / 2
    pts = (tris[:, :, :3].reshape(-1, 3) - mid) @ turn.T
    face = trimesh.Trimesh(pts, np.arange(len(pts)).reshape(-1, 3), process=False,
                           visual=trimesh.visual.TextureVisuals(
                               uv=tris[:, :, 3:].reshape(-1, 2), material=mesh.visual.material))
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    bar = trimesh.creation.box(extents=(BAR_W, BAR_W, BAR_H))
    bar.apply_translation((lo[0] - 1.5 - BAR_W / 2, lo[1] - BAR_W, lo[2] + BAR_H / 2))
    bar.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        name="player_height", baseColorFactor=BAR_RGBA, metallicFactor=0.0, roughnessFactor=1.0))
    out = trimesh.Scene()
    out.add_geometry(face, geom_name=sw.material)
    out.add_geometry(bar, geom_name="player_height")
    data = out.export(file_type="glb")
    if sampler is None:
        return data
    doc, rest = _glb_json(data)
    doc["samplers"] = [sampler]
    for t in doc.get("textures", []):
        t["sampler"] = 0
    return _with_json(doc, rest)


def write_gallery(gallery_dir: Path, name: str, spec, entries: Sequence[mz.Entry],
                  glb: Path, drawn: Dict[str, str], seed: int, filt: str) -> Path:
    """``gallery_dir/<name>/``: a face-on swatch per material (``material_zone.swatches``):
    a wall panel 2 H tall, a floor or ceiling patch 4 H square, a doorway frame from its
    corridor, each at real scale beside a one-player bar; ``zone.glb``, the whole build,
    and ``gallery.json`` (``web/src/gallery.ts``'s manifest, ``view: "face"``)."""
    import trimesh

    out = gallery_dir / name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copyfile(glb, out / "zone.glb")
    link = f"/api/gallery/{name}/zone.glb"
    scene = trimesh.load(str(glb), force="scene")
    samplers = _samplers(glb)
    tiles = []
    for sw in mz.swatches(spec):
        data = swatch_glb(scene, sw, samplers.get(sw.material))
        if data is None:
            continue
        file = f"{sw.material}.glb"
        (out / file).write_bytes(data)
        size = "2 H tall" if sw.surface == "wall" else ("4 H square" if sw.surface != "frame"
                                                         else "its doorway")
        tiles.append({"seed": seed, "focus": sw.room, "room": sw.room, "view": "face",
                      "label": f"{sw.material} · {drawn.get(sw.material, '?')} · "
                               f"{sw.surface}, {size}, room {sw.room} (bar: one player)",
                      "glb": file, "material": sw.material, "surface": sw.surface,
                      "zone": name, "link": link})
    manifest = {"name": name, "kind": "materials", "theme": filt, "seeds": str(seed),
                "searched": 1, "made": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "build_commit": _commit(), "tiles": tiles}
    (out / "gallery.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return out


def _commit() -> str:
    import subprocess
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "?"


# ---------------------------------------------------------------------------
# The build
# ---------------------------------------------------------------------------

def write(out: Optional[Path] = None, theme: str = "", material: str = "",
          shortname: Optional[str] = None, seed: int = DEFAULT_SEED, textures: str = "",
          gallery_dir: Optional[Path] = GALLERY_ROOT,
          entries: Optional[Sequence[mz.Entry]] = None) -> Result:
    """Build the zone into ``out`` and export it (module docstring). ``gallery_dir`` None
    writes no gallery. Raises ``ValueError`` when the filter keeps nothing, and the
    pipeline's ``GenerationFailed`` when the zone fails the walk gate or the format check."""
    from generators.export import export_build
    from generators.pipeline import generate_validated
    from generators.textures.factory import texture_mode

    out = Path(out) if out is not None else DEFAULT_OUT
    assert_output_allowed(out, os.environ.get("EQ_PATH") or None)
    out.mkdir(parents=True, exist_ok=True)
    if entries is None:
        entries = mz.select(mz.catalogue(), theme, material)
    entries = list(entries)
    name = zone_name(theme, material)
    spec = mz.build_spec(entries, name, seed)          # raises on an empty filter
    root = OutputRoot(out)
    if (out / name).exists():
        root.remove_tree(out / name)                   # a repeat run replaces its build
    t0 = time.monotonic()
    with texture_mode(textures or None):
        vb = generate_validated(lambda s: mz.build_spec(entries, name, seed),
                                zone_type="dungeon", zone_id=name, seed=seed, output_dir=out,
                                max_attempts=1, failure_log=None, verticality="flat")
    build_dir = Path(vb.build_dir)
    label_map(build_dir, name, vb.spec)
    exp = export_build(build_dir, shortname)
    if not exp.format.passed or not exp.sql_written:
        raise RuntimeError(f"{name}: the export failed its format check: {exp.format}")
    sidecar = json.loads((build_dir / f"{name}.zone.json").read_text(encoding="utf-8"))
    drawn = _drawn(sidecar.get("textures") or [])
    install = exp.dir / "INSTALL.txt"
    install.write_bytes(install.read_bytes() + install_rooms(vb.spec, entries, drawn).encode("ascii"))
    seconds = time.monotonic() - t0
    rep = vb.report
    res = Result(name=name, build_dir=build_dir, export_dir=exp.dir, entries=entries,
                 # The zone's own materials; a tree's bark and leaves are its model's.
                 materials=sorted({m["material"] for m in sidecar.get("textures") or []
                                   if m.get("texture_mode") != "vegetation"}),
                 seconds=seconds, validated=vb.validated,
                 reachable=f"{rep.reachable_rooms}/{rep.total_rooms}" if rep else "?",
                 files=sorted(p for p in build_dir.rglob("*") if p.is_file()))
    if gallery_dir is not None:
        res.gallery = write_gallery(Path(gallery_dir), name, vb.spec, entries,
                                    build_dir / f"{name}.glb", drawn, seed,
                                    " ".join(p for p in (theme, material) if p))
    return res


def main(argv: Optional[List[str]] = None) -> int:
    from generators.textures.factory import TEXTURE_MODES

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=None, help="where the build goes "
                    "(default output/material_test)")
    ap.add_argument("--theme", default="", help="only this theme's rooms")
    ap.add_argument("--material", default="", help="only the rooms showing this material "
                    "or library picture")
    ap.add_argument("--textures", default="", choices=("",) + TEXTURE_MODES,
                    help="draw every texture in one Texture_Mode (default: the default rules)")
    ap.add_argument("--shortname", default=None, help="zone the export takes over (default arena)")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED, help="texture seed")
    ap.add_argument("--no-gallery", action="store_true", help="write no browser gallery")
    ap.add_argument("--list", action="store_true", help="list the rooms and build nothing")
    args = ap.parse_args(argv)
    entries = mz.select(mz.catalogue(), args.theme, args.material)
    if args.list:
        for e in entries:
            print(f"{e.key:34s} {e.kind:8s} {' '.join(e.materials)}")
        print(f"{len(entries)} rooms, {len(mz.expected_materials(entries))} materials")
        return 0
    if not entries:
        ap.error("the filter keeps no room (see --list)")
    res = write(args.out, args.theme, args.material, args.shortname, args.seed, args.textures,
                None if args.no_gallery else GALLERY_ROOT, entries)
    print(f"{res.name}: {len(res.entries)} rooms, {len(res.materials)} materials, "
          f"walk {res.reachable}, built in {res.seconds:.0f} s")
    print(f"  build   {res.build_dir}")
    print(f"  client  {res.export_dir}")
    if res.gallery is not None:
        print(f"  gallery {res.gallery}  (open http://localhost:5180/?gallery={res.name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
