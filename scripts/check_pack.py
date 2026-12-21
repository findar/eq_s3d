"""
scripts/check_pack.py
---------------------
Check asset packs (``packs/``: what a pack is, and what its ``pack.toml`` may say)::

    python scripts/check_pack.py <folder> ...               # every fault; exits 1 on one
    python scripts/check_pack.py --recipes <folder> ...     # and the recipes they can't fill

A good pack's models are listed with their sizes: a player is 6 units, 1.83 metres, tall. A pack is
refused for what ``packs.load`` refuses, and for what needs more than the pack to see:

- a model for the floor or a table that would trap a player on open ground (the wilderness gate's
  measure) and isn't marked ``indoors = true``;
- a ``looks`` that is no room tag;
- a model the EverQuest export can't write.

``--recipes`` names each line of ``rules/decor/rooms.toml`` and its layers that no model of these
packs, together, can fill in every room: a kind and Mount with only models of a Set other than
``neutral`` is empty in the rooms of the rest. A Site's lines need one not marked ``indoors``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Set, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from core.ter import TerFile  # noqa: E402
from exporters import eq  # noqa: E402
from packs import NEUTRAL, Fault, Pack, PackError, PackModel, load  # noqa: E402
from scene import METRES_PER_UNIT, Mesh, Model, Scene  # noqa: E402


def ter_of(pack: Pack, model: PackModel) -> TerFile:
    """The model as the EverQuest export writes it."""
    none = np.zeros((0, 3))
    world = Model("world", "world", Mesh(none, none, none[:, :2], none, none[:, 0], none[:, 0]))
    files = eq.entries(Scene("pack", world, [model.model], textures={
        m.texture: pack.textures[m.texture] for m in model.model.materials if m.texture}))
    name = f"{model.model.name}.mod"
    return TerFile.from_bytes(files[name], name=name)


def faults(pack: Pack) -> List[Fault]:
    """What ``packs.load`` can't see is wrong with it."""
    from generators.tags import tag_names
    from prop_catalogue import open_ground

    out, tags = [], tag_names()
    for model in pack.models.values():
        name = model.key.partition(".")[2]
        out += [Fault(name, "looks", f"{look!r} is no room tag: there are {', '.join(tags)}")
                for look in model.looks if look not in tags]
        try:
            ter = ter_of(pack, model)
        except Exception as e:      # noqa: BLE001 - whatever it is, the model can't be exported
            out.append(Fault(name, "file", f"the EverQuest export can't write it: {e}"))
            continue
        if model.mount in ("floor", "raised") and not model.indoors and not open_ground(ter, 1.0):
            out.append(Fault(name, "indoors", "a player could get stuck in or under it on open "
                                              "ground: write indoors = true"))
    return out


def recipe_gaps(packs: Sequence[Pack]) -> List[str]:
    """Each recipe line these packs leave empty in some room, as ``file: entry field: wants``."""
    from generators.decor.rules import MOUNTS_FILLING, asks, layer_names, load_decor

    have: Dict[bool, Set[Tuple[str, str]]] = {
        site: {(m.kind, m.mount) for p in packs for m in p.models.values()
               if m.set == NEUTRAL and not (site and m.indoors)} for site in (False, True)}
    out: Dict[str, None] = {}
    for layers in ((), *((name,) for name in layer_names())):
        for (file, entry, field), kinds, mount in asks(load_decor(layers=layers)):
            filled = have[entry.startswith("sites.")]
            if not any((k, m) in filled for k in kinds for m in MOUNTS_FILLING[mount]):
                out[f"{file}: {entry} {field}: no {' or '.join(kinds)} for the {mount}"] = None
    return list(out)


def report(pack: Pack) -> None:
    print(f"{pack.name}: {len(pack.models)} models, {len(pack.textures)} pictures; "
          f"{pack.licence}, by {pack.author}, from {pack.source}"
          f"{'' if pack.may_commit else '; keep it out of a public repository'}")
    for m in pack.models.values():
        size = (m.width, m.depth, m.height + m.below)
        print(f"  {m.key.partition('.')[2]:<24} {m.kind + ', ' + m.mount:<24} {m.set:<10} "
              f"{' x '.join(f'{v:.1f}' for v in size):>18} u "
              f"{' x '.join(f'{v * METRES_PER_UNIT:.2f}' for v in size):>18} m "
              f"{len(m.model.mesh.triangles):>6} triangles")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="+", type=Path)
    ap.add_argument("--recipes", action="store_true",
                    help="also name the recipe lines these packs together can't fill")
    args = ap.parse_args(argv)
    good, bad = [], 0
    for folder in args.folder:
        try:
            pack = load(folder)
        except PackError as e:
            print(e)
            bad += len(e.faults)
            continue
        found = faults(pack)
        report(pack)
        for warning in pack.warnings:
            print(f"  warning: {warning}")
        for fault in found:
            print(f"  {fault}")
        bad += len(found)
        good.append(pack)
    if args.recipes:
        gaps = recipe_gaps(good)
        print("\n".join(gaps + [f"{len(gaps)} recipe lines have no model"]))
        bad += len(gaps)
    print(f"{bad} faults" if bad else "good")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
