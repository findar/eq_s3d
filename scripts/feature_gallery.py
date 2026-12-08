"""One feature kind across many seeds, side by side (step 342, S-342-Req-2).

    python scripts/feature_gallery.py fissure --theme lava_forge --seeds 1-40 --max 12
    python scripts/feature_gallery.py basin --theme temple --seeds 1-40

Builds each seed through the server's own generate path (``server/app.py`` ``_generate``, the
real pipeline, the same body a look link sends), kept warm (step 342 task 3): a seed built
before by this checkout's code is not built again, and each tile's link opens at once on a
server running the same code. In each build it finds the rooms that carry the feature (see
``KINDS``), cuts the room with its doorways out of the build's GLB (its ceiling left off, so
the tile looks in from above), and writes the tiles and ``gallery.json`` to
``output/gallery/<name>/``. The page shows it at ``/?gallery=<name>``; each tile links to the
whole build focused on it (``focus=``, task 1).

A seed whose build fails its gate is skipped (a pinned seed is never swapped).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

#: Region features: a pool's regions are named ``<PREFIX>_<form>_<n>[_<k>]`` (generators/
#: semantics.py place_lava; the stem is ``<form>_<n>``).
REGION_KINDS = ("fissure", "basin", "slime", "pool", "lava")
#: Room features (the layout report's ``features`` per room, generators/room_features.py).
ROOM_KINDS = ("sunken", "pit", "island", "footbridge", "plinth", "pillar")
#: Everything else this script can find: a breach (a District link broken through a wall,
#: the layout's transitions), a water column (a stair shape, the layout's connectors) and a
#: hidden wall (the sidecar's ``hidden_walls``).
OTHER_KINDS = ("breach", "water_column", "hidden_wall")
KINDS = REGION_KINDS + ROOM_KINDS + OTHER_KINDS

#: What a cut takes round its room, for the doorways and the corridor's first steps (u).
DOOR_PAD = 40.0
#: A room's box under and over its floor (web/src/scene.ts FOCUS_BELOW and FOCUS_ABOVE).
BELOW, ABOVE = 80.0, 260.0
#: A point's or corridor's half size in plan (scene.ts FOCUS_POINT_HALF and FOCUS_PAD).
POINT_HALF, CORR_PAD = 150.0, 60.0

STEM_RE = re.compile(r"^[A-Z]{2,4}_([a-z]+)_(\d+)")


def parse_seeds(text: str) -> list[int]:
    """``1-40`` or ``1,5,9-12``."""
    out: list[int] = []
    for part in text.split(","):
        a, _, b = part.strip().partition("-")
        out.extend(range(int(a), int(b) + 1) if b else [int(a)])
    return out


# ---- Where a room is (web/src/scene.ts roomBox, in Python) ----

def _plan(sc: dict, rid: str):
    rooms = {r["id"]: r for r in sc.get("rooms") or []}
    if rid not in rooms:
        return None
    rings = (((sc.get("layout") or {}).get("rooms") or {}).get(rid) or {}).get("outline") or []
    pts = [p for ring in rings for p in ring if len(p) >= 2]
    if len(pts) >= 3:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)
    c = rooms[rid]["center"]
    others = [((r["center"][0] - c[0]) ** 2 + (r["center"][1] - c[1]) ** 2) ** 0.5
              for r in rooms.values() if r["id"] != rid]
    rad = max(30.0, min(120.0, min(others) * 0.45 if others else 80.0))
    return c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad


def room_box(sc: dict, rid: str):
    """A room's box [x0, y0, z0, x1, y1, z1]: its plan, BELOW to ABOVE its floor, cut at the
    rooms stacked over and under it."""
    plan = _plan(sc, rid)
    if plan is None:
        return None
    rooms = {r["id"]: r for r in sc.get("rooms") or []}
    floor = rooms[rid]["center"][2]
    lo, hi = floor - BELOW, floor + ABOVE
    for oid, r in rooms.items():
        p = _plan(sc, oid)
        if oid == rid or p is None:
            continue
        if not (plan[0] < p[2] and p[0] < plan[2] and plan[1] < p[3] and p[1] < plan[3]):
            continue
        z = r["center"][2]
        if z > floor + 1:
            hi = min(hi, z - 2)
        elif z < floor - 1:
            lo = max(lo, (z + floor) / 2)
    return [plan[0], plan[1], lo, plan[2], plan[3], hi]


def room_at(sc: dict, p) -> str | None:
    """The room whose box holds the point, its floor nearest."""
    best, best_dz = None, float("inf")
    for r in sc.get("rooms") or []:
        b = room_box(sc, r["id"])
        if b and all(b[k] <= p[k] <= b[k + 3] for k in range(3)):
            dz = abs(p[2] - r["center"][2])
            if dz < best_dz:
                best, best_dz = r["id"], dz
    return best


def _grow(box, pad):
    return [box[0] - pad, box[1] - pad, box[2], box[3] + pad, box[4] + pad, box[5]]


def _point_box(p):
    return [p[0] - POINT_HALF, p[1] - POINT_HALF, p[2] - BELOW,
            p[0] + POINT_HALF, p[1] + POINT_HALF, p[2] + ABOVE]


# ---- The feature in a build ----

def find(sc: dict, kind: str) -> list[dict]:
    """Each place ``kind`` stands in a build's sidecar: ``focus`` (the page's focus= value),
    ``room`` (the room it is in, or None), ``box`` (what the cut keeps) and ``floor``."""
    rooms = {r["id"]: r for r in sc.get("rooms") or []}
    layout = sc.get("layout") or {}
    hits: list[dict] = []

    def in_room(focus, rid, extra=None):
        box = room_box(sc, rid)
        if box is None:
            return
        if extra is not None:
            box = [min(box[k], extra[k]) for k in range(3)] + [max(box[k], extra[k]) for k in range(3, 6)]
        hits.append({"focus": focus, "room": rid, "box": _grow(box, DOOR_PAD),
                     "floor": rooms[rid]["center"][2]})

    if kind in REGION_KINDS:
        stems: dict[str, list] = {}
        for r in sc.get("regions") or []:
            m = STEM_RE.match(r["name"])
            if m and m.group(1) == kind:
                stems.setdefault(f"{m.group(1)}_{m.group(2)}", []).append(r)
        for stem, regs in sorted(stems.items(), key=lambda kv: int(kv[0].rsplit("_", 1)[1])):
            lo = [min(r["center"][k] - r["extent"][k] for r in regs) for k in range(3)]
            hi = [max(r["center"][k] + r["extent"][k] for r in regs) for k in range(3)]
            mid = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2]]
            rid = room_at(sc, mid)
            if rid is None:
                hits.append({"focus": stem, "room": None, "box": _point_box(mid), "floor": hi[2]})
            else:
                in_room(stem, rid, lo + hi)
    elif kind in ROOM_KINDS:
        for rid, rec in (layout.get("rooms") or {}).items():
            if kind in (rec.get("features") or []) and rid in rooms:
                in_room(rid, rid)
    elif kind == "breach":
        for t in layout.get("transitions") or []:
            if t.get("form") == "breach" and "x" in t:
                p = [t["x"], t["y"], t["z"]]
                rid = t.get("breach_into") or room_at(sc, p)
                if rid in rooms:
                    in_room(f"{p[0]:.0f},{p[1]:.0f},{p[2]:.0f}", rid, _point_box(p))
                else:
                    hits.append({"focus": f"{p[0]:.0f},{p[1]:.0f},{p[2]:.0f}", "room": None,
                                 "box": _point_box(p), "floor": p[2]})
    elif kind == "water_column":
        corridors = {c["id"]: c for c in sc.get("corridors") or []}
        for cid, conn in (layout.get("connectors") or {}).items():
            if "water_column" not in (conn.get("kind"), conn.get("stair")) or cid not in corridors:
                continue
            a, b = rooms.get(corridors[cid]["from_room"]), rooms.get(corridors[cid]["to_room"])
            if not a or not b:
                continue
            box = [min(a["center"][0], b["center"][0]) - CORR_PAD, min(a["center"][1], b["center"][1]) - CORR_PAD,
                   min(a["center"][2], b["center"][2]) - BELOW, max(a["center"][0], b["center"][0]) + CORR_PAD,
                   max(a["center"][1], b["center"][1]) + CORR_PAD, max(a["center"][2], b["center"][2]) + ABOVE]
            hits.append({"focus": cid, "room": None, "box": box,
                         "floor": min(a["center"][2], b["center"][2])})
    elif kind == "hidden_wall":
        for w in sc.get("hidden_walls") or []:
            r = w.get("rect") or []
            if len(r) == 6:
                p = [(r[0] + r[3]) / 2, (r[1] + r[4]) / 2, r[2]]
                hits.append({"focus": f"{p[0]:.0f},{p[1]:.0f},{p[2]:.0f}", "room": w.get("room"),
                             "box": _point_box(p), "floor": r[2]})
    return hits


# ---- The cut ----

def cut_glb(glb: Path, box, floor: float, out: Path) -> int:
    """Write the triangles of ``glb`` whose middles stand in ``box`` to ``out``, leaving the
    ceilings off (a face looking down, over the floor) so the tile looks in from above.
    Returns the triangles kept (0 writes nothing)."""
    import numpy as np
    import trimesh

    scene = trimesh.load(str(glb), force="scene")
    cut = trimesh.Scene()
    kept = 0
    for node in scene.graph.nodes_geometry:
        transform, name = scene.graph[node]
        mesh = scene.geometry[name].copy()
        mesh.apply_transform(transform)
        if not len(mesh.faces):
            continue
        mid = mesh.triangles_center
        inside = np.all((mid >= np.array(box[:3])) & (mid <= np.array(box[3:])), axis=1)
        ceiling = (mesh.face_normals[:, 2] < -0.5) & (mid[:, 2] > floor + 8.0)
        keep = inside & ~ceiling
        if not keep.any():
            continue
        mesh.update_faces(keep)
        mesh.remove_unreferenced_vertices()
        cut.add_geometry(mesh, node_name=node, geom_name=name)
        kept += int(keep.sum())
    if kept:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(cut.export(file_type="glb"))
    return kept


# ---- The builds ----

def build(app, seed: int, controls: dict):
    """One seed through the server's generate path, warm (a build this code made before is
    answered, not built again). None when the gate refuses the pinned seed."""
    from fastapi import HTTPException
    req = app.GenerateRequest(mode="controls", controls=controls, seed=seed, warm=True)
    try:
        return app._generate(req, app.new_zone_id(), 1)
    except HTTPException as exc:
        print(f"  seed {seed}: no build ({exc.status_code}: {exc.detail})", flush=True)
        return None


def page_link(controls: dict, seed: int, focus: str) -> str:
    q = {"mode": "controls", **{k: v for k, v in controls.items() if k != "decor"},
         "seed": seed, "generate": 1, "focus": focus}
    return "/?" + urlencode(q, safe=":,")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("kind", choices=KINDS)
    ap.add_argument("--theme", default="", help="the dungeon theme (dungeon_theme)")
    ap.add_argument("--seeds", default="1-40")
    ap.add_argument("--max", type=int, default=12, help="the most tiles")
    ap.add_argument("--per-seed", type=int, default=1, help="the most tiles one seed gives (spread over seeds)")
    ap.add_argument("--rooms", type=int, default=12, help="room_count")
    ap.add_argument("--verticality", default="moderate")
    ap.add_argument("--name", default=None, help="the gallery's name (default <kind>_<theme>)")
    args = ap.parse_args(argv)

    import server.app as app

    name = args.name or "_".join(p for p in (args.kind, args.theme) if p)
    if not app._safe_segment(name):
        ap.error(f"gallery name {name!r} is not one plain path segment")
    out = app.OUTPUT_DIR.parent / "gallery" / name
    controls = {"zone_type": "dungeon", "layout": "graph", "verticality": args.verticality,
                "room_count": args.rooms, "dungeon_theme": args.theme, "decor": "none"}
    tiles: list[dict] = []
    searched = 0
    t0 = time.monotonic()
    for seed in parse_seeds(args.seeds):
        if len(tiles) >= args.max:
            break
        searched += 1
        t = time.monotonic()
        got = build(app, seed, controls)
        if got is None:
            continue
        build_dir = app.OUTPUT_DIR / got.id / f"v{got.version}"
        sc = json.loads((build_dir / f"{got.id}.zone.json").read_text(encoding="utf-8"))
        hits = find(sc, args.kind)
        print(f"  seed {seed}: {got.id} {time.monotonic() - t:5.1f}s, {len(hits)} {args.kind}", flush=True)
        for hit in hits[:max(1, args.per_seed)]:
            if len(tiles) >= args.max:
                break
            file = f"s{seed}_{re.sub(r'[^A-Za-z0-9_]', '_', hit['focus'])}.glb"
            kept = cut_glb(build_dir / f"{got.id}.glb", hit["box"], hit["floor"], out / file)
            if not kept:
                continue
            tiles.append({"seed": seed, "focus": hit["focus"], "room": hit["room"],
                          "label": f"seed {seed} · {hit['room'] or hit['focus']}"
                                   + (f" · {hit['focus']}" if hit["room"] and hit["focus"] != hit["room"] else ""),
                          "glb": file, "triangles": kept, "zone": got.id,
                          "link": page_link(controls, seed, hit["focus"])})
    manifest = {"name": name, "kind": args.kind, "theme": args.theme, "seeds": args.seeds,
                "searched": searched, "made": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "build_commit": app.BUILD_INFO["short"], "tiles": tiles}
    out.mkdir(parents=True, exist_ok=True)
    (out / "gallery.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"{len(tiles)} tiles of {args.kind} over {searched} seeds in {time.monotonic() - t0:.0f}s: "
          f"{out / 'gallery.json'}; open /?gallery={name}")
    return 0 if tiles else 1


if __name__ == "__main__":
    sys.exit(main())
