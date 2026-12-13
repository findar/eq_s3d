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
#: A tile's box past the room's walls (u), to take in its doorways.
TILE_PAD = 24.0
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

def _room_box(room, pad: float = TILE_PAD):
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    return [x0 - pad, y0 - pad, z0 - 2.0, x1 + pad, y1 + pad, z1 + 2.0]


def ceiling_tile(glb: Path, room, out: Path) -> int:
    """The room's ceiling, turned face up so the tile (seen from above) shows it. Returns the
    triangles kept (0 writes nothing)."""
    import numpy as np
    import trimesh

    (x0, y0, _), (x1, y1, z1) = room.bounds
    scene = trimesh.load(str(glb), force="scene")
    cut = trimesh.Scene()
    kept = 0
    for node in scene.graph.nodes_geometry:
        transform, gname = scene.graph[node]
        mesh = scene.geometry[gname].copy()
        mesh.apply_transform(transform)
        if not len(mesh.faces):
            continue
        mid = mesh.triangles_center
        keep = ((mid[:, 0] > x0) & (mid[:, 0] < x1) & (mid[:, 1] > y0) & (mid[:, 1] < y1)
                & (np.abs(mid[:, 2] - z1) < 0.5) & (mesh.face_normals[:, 2] < -0.5))
        if not keep.any():
            continue
        mesh.update_faces(keep)
        mesh.remove_unreferenced_vertices()
        mesh.invert()
        cut.add_geometry(mesh, node_name=node, geom_name=gname)
        kept += int(keep.sum())
    if kept:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(cut.export(file_type="glb"))
    return kept


def write_gallery(gallery_dir: Path, name: str, spec, entries: Sequence[mz.Entry],
                  glb: Path, drawn: Dict[str, str], seed: int, filt: str) -> Path:
    """``gallery_dir/<name>/``: a tile per room and per ceiling material, ``zone.glb`` and
    ``gallery.json`` (``web/src/gallery.ts``'s manifest)."""
    from scripts.feature_gallery import cut_glb

    out = gallery_dir / name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copyfile(glb, out / "zone.glb")
    link = f"/api/gallery/{name}/zone.glb"
    tiles = []
    for e, room in zip(entries, spec.rooms):
        file = f"{room.id}.glb"
        kept = cut_glb(glb, _room_box(room), room.floor_z, out / file)
        tiles.append({"seed": seed, "focus": room.id, "room": room.id,
                      "label": tile_label(e, drawn), "glb": file, "triangles": kept,
                      "zone": name, "link": link})
    seen = set()
    for e, room in zip(entries, spec.rooms):
        ceiling = room.ceiling_material
        if ceiling in seen:
            continue
        seen.add(ceiling)
        file = f"ceiling_{ceiling}.glb"
        kept = ceiling_tile(glb, room, out / file)
        if kept:
            tiles.append({"seed": seed, "focus": room.id, "room": room.id,
                          "label": f"{ceiling} (ceiling, face up) · {drawn.get(ceiling, '?')}",
                          "glb": file, "triangles": kept, "zone": name, "link": link})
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
                 materials=sorted({m["material"] for m in sidecar.get("textures") or []}),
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
