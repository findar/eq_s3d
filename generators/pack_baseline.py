"""
generators/pack_baseline.py
---------------------------
How far an accepted art pack has got (S-483-Req-6): for one zone of every dungeon theme, at
a pinned seed, the surface materials the pack draws and the ones the generator still draws.

``themes()`` are the dungeon themes' names, from the theme files (``ai.themes.themes()``):
no theme is named here. ``plan(theme)`` is the theme's pinned zone: a dungeon of the rooms
and seed in ``styles/pack_baseline.json`` (``seed`` for every theme, but for one the table
``seeds`` names, whose common seed fails a gate with the pack). ``row(theme, pack)`` makes
that zone's spec and its mesh inside ``builder.asked_pack(pack)`` and sorts the mesh's
materials by what draws them, with ``factory.pack_source``: the question the build's
Texture_Manifest answers, so the row's names are the built zone's own
(``tests/test_pack_baseline.py`` builds each and compares).

The mesh is made because the spec alone does not name every material: a covered floor, a
drop's sill and a hidden wall join the spec's materials while the mesh is laid, and a railed
well's clear panel is the mesh's alone. No texture is drawn, no Prop is placed, no gate is
run and nothing is written: a row costs one plan and one mesh, a third more than the plan.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional, Tuple

from ai import themes as theme_files
from ai.expand import plan_to_spec
from ai.schema import ZonePlan

from .backends import backend_for
from .builder import asked_pack, assign_texel_densities, hidden_base, name_for_packs
from .liquid_looks import apply_liquid_looks
from .textures.factory import pack_source

#: The pinned zones: ``{"rooms": n, "seed": n, "seeds": {theme: n}}``.
BASELINE_FILE = Path(__file__).resolve().parent.parent / "styles" / "pack_baseline.json"
ZONE_TYPE = "dungeon"


def pinned() -> dict:
    """``styles/pack_baseline.json``, read on each call: the rooms, the seed every theme
    takes and the themes with a seed of their own."""
    doc = json.loads(BASELINE_FILE.read_text(encoding="utf-8"))
    rooms, seed, seeds = doc.get("rooms"), doc.get("seed"), doc.get("seeds", {})
    whole = lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0  # noqa: E731
    if not (whole(rooms) and whole(seed) and isinstance(seeds, dict)
            and all(isinstance(k, str) and whole(v) for k, v in seeds.items())):
        raise ValueError(f"{BASELINE_FILE}: wants a whole 'rooms' and 'seed', and 'seeds' "
                         "a table of whole seeds by theme")
    return {"rooms": rooms, "seed": seed, "seeds": dict(seeds)}


def themes() -> List[str]:
    """The dungeon themes' names, in the theme files' order."""
    return [t.name for t in theme_files.themes()]


def _theme(theme: str) -> str:
    if theme not in themes():
        raise ValueError(f"theme {theme!r} is not one of {', '.join(themes())}")
    return theme


def seed_of(theme: str) -> int:
    """The seed of ``theme``'s pinned zone: its own in the table, else the common one."""
    doc = pinned()
    return doc["seeds"].get(_theme(theme), doc["seed"])


def controls(theme: str) -> dict:
    """The Controls of ``theme``'s pinned zone, as ``/api/generate`` takes them and a link
    spells them (the seed rides beside them, ``seed_of``)."""
    return {"zone_type": ZONE_TYPE, "dungeon_theme": _theme(theme),
            "room_count": pinned()["rooms"]}


def plan(theme: str) -> ZonePlan:
    """The plan of ``theme``'s pinned zone."""
    return ZonePlan.from_controls(controls(theme))


def mesh_materials(spec) -> List[str]:
    """The names of the materials of ``spec``'s mesh, sorted: the zone's TER as
    ``ZoneBuilder.build`` makes it (its ladders chosen, its liquids' looks and its texel
    densities set, then the zone type's backend), with nothing drawn and nothing written.
    ``spec.materials`` gains what laying the mesh adds (a covered floor, a sill, a hidden
    wall)."""
    if spec.wilderness is None:
        from . import ladders
        ladders.choose(spec)
    apply_liquid_looks(spec)
    assign_texel_densities(spec)
    ter = backend_for(spec.zone_type).build(spec, "ter_pack_baseline", 2)
    if ter is None:
        raise RuntimeError(f"the {spec.zone_type} backend built no mesh")
    return sorted({m.name for m in ter.materials})


def drawn(spec) -> Tuple[List[str], List[str]]:
    """``(the materials of ``spec``'s mesh a pack draws, the ones none does)``, each sorted,
    in the build that is running (inside ``builder.asked_pack``; outside it no pack draws).
    A hidden wall is its wall, a carved band or a doorway frame its wall's picture and a
    covered floor its floor's, as the build's Texture_Manifest says (``pack_source``); a
    material the spec does not hold (a railed well's clear panel) is drawn by no pack."""
    painted: List[str] = []
    not_painted: List[str] = []
    for name in mesh_materials(spec):
        found = None
        if name in spec.materials:          # a liquid is asked for by what it is drawn as
            asked = name_for_packs(hidden_base(name) or name, spec.materials[name].texture)
            found = pack_source(asked)
        (painted if found is not None else not_painted).append(name)
    return painted, not_painted


def row(theme: str, pack: Optional[str]) -> dict:
    """One row of the baseline: ``theme``, its pinned zone's ``controls`` and ``seed`` (what
    a link to the zone carries), the ``pack`` asked, and the zone's surface materials by who
    draws them: ``painted`` (the pack) and ``not_painted`` (the generator), two sorted lists
    of names that share none. A pack that is not offered or a theme that is not one is a
    ``ValueError`` naming it."""
    seed = seed_of(theme)
    with asked_pack(pack):
        spec = plan_to_spec(plan(theme), seed=seed)     # inside: its walls' bands (Req-2)
        painted, not_painted = drawn(spec)
    return {"theme": theme, "controls": controls(theme), "seed": seed, "pack": pack or "",
            "painted": painted, "not_painted": not_painted}
