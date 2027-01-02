"""
scripts/list_pieces.py
----------------------
The list behind the decorations page (``web/decorations.html``, S-511): every piece of the packs
a decorated build reads that a build can draw. ``web/vite.config.ts`` runs it while developing
and for a build, so the list is never committed.

    python scripts/list_pieces.py                 # the list, as JSON
    python scripts/list_pieces.py --out <folder>  # list.json and the models, copied there

Standard library only: the Pages job builds the site with no package installed. So the packs'
names, the metre and the runner words are written here, and
``tests/test_decoration_gallery.py`` holds them to the code's.
"""

from __future__ import annotations

import argparse
import json
import shutil
import struct
import tomllib
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
PACKS_HOME = ROOT / "packs"

#: The packs of Props a build reads, best first (``generators.builder.PROP_PACKS``).
PACKS = ("painted_props", "made_props", "fixture")
STAND_INS = "fixture"
#: Units are feet (``scene.METRES_PER_UNIT``).
METRES_PER_UNIT = 0.3048
#: A rug whose name says so is a runner, drawn from its own pool, and in raw rock one of hides
#: first (``generators.decor.placement.RUNNER``, ``HIDE``).
RUNNER, HIDE = "runner", "hide"
NEUTRAL = "neutral"


def _toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8-sig"))


def _kind_mounts() -> dict:
    rules = _toml(ROOT / "rules" / "packs.toml")
    return {kind: of.get("mount", rules["defaults"]["mount"])
            for kinds in rules["kinds"].values() for kind, of in kinds.items()}


def _need(piece: dict) -> tuple:
    """What a room asks for that this piece answers: its kind and where it goes."""
    kind = piece["kind"]
    if kind == "rug" and RUNNER in piece["name"]:
        kind = "hide runner" if HIDE in piece["name"] else "runner"
    return kind, piece["mount"]


def pieces() -> list:
    """Each pack's pieces, without those an earlier pack always replaces: a build takes a later
    pack's model only where no earlier one will do (``placement._Chooser``), and an earlier
    neutral piece, or one of the same set, of the same kind and place always will."""
    mounts = _kind_mounts()
    out: list = []
    for pack in PACKS:
        data = _toml(PACKS_HOME / pack / "pack.toml")
        head = data["pack"]
        taken: dict = {}
        for piece in out:
            taken.setdefault(_need(piece), set()).add(piece["style"])
        for name, m in data["models"].items():
            piece = {
                "name": name, "pack": pack, "kind": m["kind"],
                "style": m.get("set", head.get("set", NEUTRAL)),
                "mount": m.get("mount", mounts[m["kind"]]),
                "file": f"{pack}/{m.get('file', f'{name}.glb')}",
                "scale": m.get("scale", head.get("scale", 1.0)),
                "front": m.get("front", head.get("front", "+z")),
                "upside_down": m.get("upside_down", False),
                "stand_in": pack == STAND_INS,
            }
            if not taken.get(_need(piece), set()) & {NEUTRAL, piece["style"]}:
                out.append(piece)
    return out


def listing() -> dict:
    return {"metres_per_unit": METRES_PER_UNIT, "pieces": pieces()}


def files_of(model: Path) -> list:
    """A glTF file and the files it names beside it."""
    data = model.read_bytes()
    if data[:4] == b"glTF":
        data = data[20:20 + struct.unpack_from("<I", data, 12)[0]]
    doc = json.loads(data)
    named = [e.get("uri") for kind in ("buffers", "images") for e in doc.get(kind, ())]
    return [model, *(model.parent / unquote(u) for u in named
                     if u and not u.startswith("data:"))]


def write(out: Path) -> int:
    """``list.json`` and every listed model's files in ``out``; the number of pieces."""
    got = listing()
    for file in {piece["file"] for piece in got["pieces"]}:
        for source in files_of(PACKS_HOME / file):
            dest = out / source.relative_to(PACKS_HOME)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
    out.mkdir(parents=True, exist_ok=True)
    (out / "list.json").write_text(json.dumps(got, separators=(",", ":")), encoding="utf-8")
    return len(got["pieces"])


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, help="write list.json and the models into this folder")
    args = ap.parse_args(argv)
    if args.out:
        write(args.out)
    else:
        print(json.dumps(listing()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
