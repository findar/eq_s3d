r"""Catalogue the stock door models (step 55, task 1).

Stock zones' doors are EQEmu ``doors`` rows naming a model in the zone's own archives. This
survey reads every row of the local EQEmu database (``F:\emu\server``'s ``peq``, read only,
through MariaDB's ``mysql.exe``; or a saved ``--rows`` TSV of the same query), resolves each
door model to its entry in the prop catalogue (``rules/decor/catalogue.json``, built from the
client files), imports that model's mesh from the install and measures it.

A model goes into the door catalogue when it is one the export can hang as a swinging door:

- stock uses it with ``opentype`` 0 (the 90-degree swing every exported row writes) at least
  once, and its name or its prop tags say door (``DOOR``, ``GATE``, kind ``door``);
- it imports (static, its mesh matches the prop catalogue's hash);
- it is an upright slab hinged at its origin: turned a quarter-turn multiple (``turn``) so
  its widest plan axis runs to local ``-y``, it spans ``y`` from ``-width`` to the hinge at 0
  (within :data:`HINGE_SLACK` of the width), stands on ``z`` 0 (within :data:`FLOOR_SLACK`
  of its height), is at most :data:`MAX_THICKNESS` of its width thick with the hinge inside
  that thickness, and is at least :data:`MIN_UPRIGHT` of its width tall (not a hatch).

A model ``rules/doors/themes.toml`` lists under ``[wide]`` (step 173: a wide door for a giant's
or dragon's doorway) skips the first test, opentype and name, and the floor rule: it must still
import and be an upright slab hinged at its origin, but its foot may sit anywhere (the export
hangs a door by its top, so a door that stock pivots at mid-height stands the same).

Each entry keeps what the prop importer needs (``name``, ``source``, ``mesh_hash``,
``animation``), the measured canonical size (``width``, ``height``, ``thickness`` as the
``x`` interval after the turn, ``turn`` in EQ heading units of 512 a circle), its stock rows
per zone and opentype, and its ``themes``: the dungeon themes whose reference zones
(``rules/doors/themes.toml``) use it. Only zones whose own archives hold this same mesh
count toward its zones and themes.

Usage::

    python scripts/door_survey.py --eq-path F:\everquest_rof2
    python scripts/door_survey.py --eq-path F:\everquest_rof2 --rows doors.tsv

The output (``rules/doors/catalogue.json``) is metadata only: no mesh or texture bytes.
"""

from __future__ import annotations

import argparse
import collections
import csv
import io
import json
import math
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generators.decor.stock import Importer, NotImportable, load_catalogue  # noqa: E402

OUT = ROOT / "rules" / "doors" / "catalogue.json"
THEMES = ROOT / "rules" / "doors" / "themes.toml"
EMU_CONFIG = Path(r"F:\emu\server\eqemu_config.json")
MYSQL = Path(r"C:\Program Files\MariaDB 10.11\bin\mysql.exe")
QUERY = ("SELECT name, zone, opentype, COUNT(*) AS n FROM doors WHERE version=0 "
         "GROUP BY name, zone, opentype")

#: The hinge end may sit this share of the width off the origin (stock: PAWDOOR1 0.1 of 14).
HINGE_SLACK = 0.05
#: The model's foot may sit this share of its height off z 0 (stock: KURDOOR100 -0.8 of 20.8).
FLOOR_SLACK = 0.05
#: At most this thick for its width (a slab, not a crate).
MAX_THICKNESS = 0.35
#: At least this tall for its width (upright, not a floor hatch).
MIN_UPRIGHT = 0.5
#: The opentype every exported door row writes (a 90-degree swing, S-17 decision 9).
SWING = 0
_DOORISH = re.compile(r"DOOR|GATE")


def db_rows() -> List[dict]:
    """The stock doors rows grouped by (name, zone, opentype), read from the local EQEmu
    database. Read only: one SELECT."""
    cfg = json.loads(EMU_CONFIG.read_text(encoding="utf-8"))["server"]["database"]
    env = dict(os.environ, MYSQL_PWD=str(cfg["password"]))
    out = subprocess.run(
        [str(MYSQL), "-u", cfg["username"], "-h", cfg["host"], "-P", str(cfg["port"]),
         cfg["db"], "-B", "-e", QUERY],
        env=env, capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out), delimiter="\t"))


def file_rows(path: Path) -> List[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _zone_of_archive(archive: str) -> str:
    """``befallen_obj.s3d`` -> ``befallen``; ``sleeper_2_obj.s3d`` -> ``sleeper``;
    ``tox_obj2.s3d`` -> ``tox``."""
    stem = archive.lower().rsplit(".", 1)[0]
    stem = re.sub(r"_obj\d*$", "", stem)
    return re.sub(r"_\d+$", "", stem)


def resolve(name: str, zone: str, by_name: Dict[str, List[str]],
            props: Dict[str, dict]) -> Optional[str]:
    """The prop-catalogue key of the model a zone's doors row ``name`` loads: the entry of
    that name whose archives are the zone's own (a variant is keyed ``NAME@zone``)."""
    for key in by_name.get(name, ()):
        if any(_zone_of_archive(a) == zone for a in props[key]["archives"]):
            return key
    return None


def _turned(xs, ys, turn: int):
    """Plan coordinates turned so a model whose latch lies along ``turn``'s axis ends on
    local -y: turn 0 keeps -y, 128 takes +x, 256 takes +y, 384 takes -x."""
    if turn == 0:
        return xs, ys
    if turn == 128:          # latch on +x -> -y: (x, y) -> (y, -x)
        return [y for y in ys], [-x for x in xs]
    if turn == 256:
        return [-x for x in xs], [-y for y in ys]
    return [-y for y in ys], [x for x in xs]      # 384: latch on -x -> -y


def measure(ter, standing: bool = True) -> Optional[dict]:
    """The canonical door frame of a model, or None when it is not an upright slab hinged
    at its origin (``standing``: its foot on z 0, within :data:`FLOOR_SLACK`)."""
    xs = [v.x for v in ter.vertices]
    ys = [v.y for v in ter.vertices]
    zs = [v.z for v in ter.vertices]
    z0, z1 = min(zs), max(zs)
    for turn in (0, 128, 256, 384):
        tx, ty = _turned(xs, ys, turn)
        width = -min(ty)
        if width <= 0:
            continue
        t0, t1 = min(tx), max(tx)
        height = z1 - z0
        if abs(max(ty)) > HINGE_SLACK * width:
            continue
        if (t1 - t0) > MAX_THICKNESS * width or (t1 - t0) >= width:
            continue
        if not (t0 - HINGE_SLACK * width <= 0.0 <= t1 + HINGE_SLACK * width):
            continue
        if (standing and abs(z0) > FLOOR_SLACK * height) or height < MIN_UPRIGHT * width:
            continue
        return {"turn": turn, "width": round(width, 3), "height": round(z1, 3),
                "thickness": [round(t0, 3), round(t1, 3)], "z0": round(z0, 3)}
    return None


def load_themes(path: Path = THEMES) -> Dict[str, List[str]]:
    with open(path, "rb") as f:
        return {k: [z.lower() for z in v["zones"]] for k, v in tomllib.load(f)["themes"].items()}


def load_wide(path: Path = THEMES) -> List[str]:
    """The ``[wide]`` models: wide doors the door test would miss (step 173)."""
    with open(path, "rb") as f:
        return list(tomllib.load(f).get("wide", {}).get("models", []))


def survey(rows: Iterable[dict], eq_path: Path, props: Dict[str, dict],
           themes: Dict[str, List[str]], wide: Sequence[str] = ()) -> dict:
    by_name: Dict[str, List[str]] = collections.defaultdict(list)
    for key, e in props.items():
        by_name[e["name"].upper()].append(key)
    # (key) -> zone -> opentype -> rows
    used: Dict[str, Dict[str, collections.Counter]] = collections.defaultdict(
        lambda: collections.defaultdict(collections.Counter))
    counts = collections.Counter()
    for r in rows:
        name, zone, ot, n = r["name"].upper(), r["zone"].lower(), int(r["opentype"]), int(r["n"])
        counts["rows"] += n
        key = resolve(name, zone, by_name, props)
        if key is None:
            counts["rows_unresolved"] += n      # an .eqg zone's model, or none in its archives
            continue
        used[key][zone][ot] += n

    importer = Importer(eq_path, props)
    theme_of: Dict[str, List[str]] = collections.defaultdict(list)
    for theme, zones in sorted(themes.items()):
        for z in zones:
            theme_of[z].append(theme)
    models, rejected = {}, collections.Counter()
    for key in sorted(used):
        e = props[key]
        zones = used[key]
        listed = key in wide
        if not listed and not any(c[SWING] for c in zones.values()):
            continue
        if not listed and not (_DOORISH.search(e["name"].upper())
                               or e.get("tags", {}).get("kind") == "door"):
            rejected["not_a_door"] += 1
            continue
        try:
            stock = importer.get(key)
        except NotImportable:
            rejected["not_importable"] += 1
            continue
        frame = measure(stock.ter, standing=not listed)
        if frame is None:
            rejected["not_a_hinged_slab"] += 1
            continue
        model_themes = sorted({t for z in zones for t in theme_of.get(z, ())})
        models[key] = {
            "name": e["name"], "source": e["source"], "mesh_hash": e["mesh_hash"],
            "animation": e.get("animation", "static"), "archives": e["archives"],
            **frame,
            "zones": {z: {str(ot): n for ot, n in sorted(c.items())}
                      for z, c in sorted(zones.items())},
            "rows": sum(sum(c.values()) for c in zones.values()),
            "themes": model_themes,
        }
    counts.update({"models_used": len(used), "doors": len(models), **rejected})
    return {
        "format": 1,
        "about": "Stock RoF2 swinging-door models (step 55 task 1, scripts/door_survey.py): "
                 "canonical frame hinge at the origin, latch on -y, after 'turn' (512 a "
                 "circle); width, height and thickness in units at size 100.",
        "counts": dict(sorted(counts.items())),
        "models": models,
    }


def write(cat: dict, path: Path = OUT) -> None:
    lines = ["{"]
    head = {k: v for k, v in cat.items() if k != "models"}
    for k, v in head.items():
        lines.append(f"  {json.dumps(k)}: {json.dumps(v, sort_keys=True)},")
    lines.append('  "models": {')
    items = sorted(cat["models"].items())
    for i, (k, v) in enumerate(items):
        sep = "," if i < len(items) - 1 else ""
        lines.append(f"    {json.dumps(k)}: {json.dumps(v, sort_keys=True)}{sep}")
    lines += ["  }", "}"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--eq-path", required=True, type=Path)
    ap.add_argument("--rows", type=Path, help="a saved TSV of the query instead of the database")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    rows = file_rows(a.rows) if a.rows else db_rows()
    cat = survey(rows, a.eq_path, load_catalogue(), load_themes(), load_wide())
    write(cat, a.out)
    print(json.dumps(cat["counts"]))
    by_theme = collections.Counter(t for m in cat["models"].values() for t in m["themes"])
    print("models per theme:", dict(sorted(by_theme.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
