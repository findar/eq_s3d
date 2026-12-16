"""Materials by tag (rule design change 4): ``rules/materials/materials.toml``.

A zone's theme or element and a District's Purpose pick a room's floor and wall
(``generators/semantics.py``). This family acts on the tags a room carries beyond
those, its graph node's own and what they imply (``generators/tags.py``): the most
specific ``[[when]]`` entry that holds gives the room a look, a named palette, as
``<race>_<look>_<surface>`` materials. A room with no such tag keeps its materials,
so a zone whose rooms carry no tags of their own builds as before.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, FrozenSet, Mapping, Optional, Sequence, Tuple

from generators.topology.ruleset import RuleSetError, _Checker, _is_number, _one_of, _read_toml, _show

MATERIALS_FILE = Path(__file__).resolve().parent.parent / "rules" / "materials" / "materials.toml"
SURFACES: Tuple[str, ...] = ("floor", "wall")
WHEN_KEYS: Tuple[str, ...] = ("theme", "race", "zone_type", "element", "kind", "type", "tag", "wing")

Palette = Mapping[str, Tuple[Tuple[int, int, int], str]]


@dataclass(frozen=True)
class Look:
    name: str
    palette: Palette            # surface -> (colour, description)


@dataclass(frozen=True)
class Entry:
    when: Tuple[Any, ...]
    look: str
    surfaces: Tuple[str, ...]


@dataclass(frozen=True)
class MaterialRules:
    looks: Mapping[str, Look]
    entries: Tuple[Entry, ...]

    def entry_for(self, facts: Mapping[str, Any]) -> Optional[Entry]:
        """The most specific entry that holds for a room's ``facts``, else None."""
        from generators.conditions import most_specific
        got = most_specific([(e.when, e) for e in self.entries], facts)
        return got[0] if got else None


def _palettes() -> Mapping[str, Palette]:
    """The palettes a look may be ``like``: every theme's, element's and Purpose's."""
    from generators import semantics
    out: Dict[str, Palette] = {}
    out.update(semantics.PURPOSE_PALETTES)
    out.update(semantics._TINT_PALETTES)
    return out


def _colour(chk: _Checker, raw: Any, where: str, fld: str) -> Optional[Tuple[int, int, int]]:
    if (isinstance(raw, list) and len(raw) == 3 and all(_is_number(v) and not isinstance(v, bool)
                                                         and 0 <= v <= 255 for v in raw)):
        return tuple(int(v) for v in raw)      # type: ignore[return-value]
    chk.fail(where, fld, raw, "three numbers 0 to 255, like [150, 165, 180]")
    return None


def _look(chk: _Checker, name: str, raw: Any, palettes: Mapping[str, Palette]) -> Optional[Look]:
    where = f"looks.{name}"
    tbl = chk.table(raw, "looks", name, '{ like = "ice_keep" }')
    if tbl is None:
        return None
    chk.keys(tbl, where, ("like",) + SURFACES)
    if "like" in tbl:
        if any(s in tbl for s in SURFACES):
            chk.fail(where, "like", tbl["like"], "like alone, or floor and wall alone, not both")
            return None
        like = tbl["like"]
        if like not in palettes:
            chk.fail(where, "like", like, _one_of(sorted(palettes)))
            return None
        return Look(name, dict(palettes[like]))
    pal: Dict[str, Tuple[Tuple[int, int, int], str]] = {}
    for s in SURFACES:
        if s not in tbl:
            chk.fail(where, s, "nothing", f'like = "<palette>", or a {s} table: {{ color = [r, g, b], about = "..." }}',
                     raw=True)
            continue
        st = chk.table(tbl[s], where, s, '{ color = [r, g, b], about = "..." }')
        if st is None:
            continue
        chk.keys(st, f"{where}.{s}", ("color", "about"), required=("color", "about"))
        colour = _colour(chk, st.get("color"), f"{where}.{s}", "color") if "color" in st else None
        about = st.get("about", "")
        if "about" in st and (not isinstance(about, str) or not about.strip()):
            chk.fail(f"{where}.{s}", "about", about, "a few words on what the texture shows")
            continue
        if colour is not None and about:
            pal[s] = (colour, about)
    return Look(name, pal) if len(pal) == len(SURFACES) else None


def parse_materials(data: Mapping[str, Any], file: str = MATERIALS_FILE.name) -> MaterialRules:
    """Check ``materials.toml``'s tables; raises ``RuleSetError`` with every failure."""
    from generators.conditions import parse_when
    chk = _Checker(file)
    chk.keys(data, "top level", ("looks", "when"))
    palettes = _palettes()
    looks: Dict[str, Look] = {}
    raw_looks = chk.table(data.get("looks", {}), "top level", "looks", "[looks.<name>]") or {}
    for name, body in raw_looks.items():
        got = _look(chk, name, body, palettes)
        if got is not None:
            looks[name] = got
    entries = []
    arr = chk.array(data.get("when", []), "top level", "when", '[[when]] tables: when = { tag = "ice" }, look = "ice"')
    for i, body in enumerate(arr or ()):
        where = f"when.{i + 1}"
        if not isinstance(body, dict):
            chk.fail("when", str(i + 1), _show(body), 'a table: when = { tag = "ice" }, look = "ice"', raw=True)
            continue
        chk.keys(body, where, ("when", "look", "surfaces"), required=("when", "look"))
        conds = parse_when(chk, body.get("when", {}), where, WHEN_KEYS)
        if isinstance(body.get("when"), dict) and not body["when"]:
            chk.fail(where, "when", "an empty table", "at least one condition, like { tag = \"ice\" }", raw=True)
        look = body.get("look")
        if "look" in body and look not in raw_looks:
            chk.fail(where, "look", look, _one_of(sorted(raw_looks)) if raw_looks else "a [looks.<name>] name")
        surfaces = body.get("surfaces", list(SURFACES))
        if (not isinstance(surfaces, list) or not surfaces
                or any(s not in SURFACES for s in surfaces) or len(set(surfaces)) != len(surfaces)):
            chk.fail(where, "surfaces", surfaces, f"a list of {', '.join(SURFACES)}, each once")
            surfaces = list(SURFACES)
        entries.append(Entry(tuple(conds), str(look), tuple(surfaces)))
    chk.raise_if_failed()
    return MaterialRules(looks, tuple(entries))


def load_materials(path=MATERIALS_FILE) -> MaterialRules:
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk)
    chk.raise_if_failed()
    return parse_materials(data, path.name)


@lru_cache(maxsize=1)
def default_materials() -> MaterialRules:
    return load_materials()


def own_tags(spec, room) -> FrozenSet[str]:
    """The tags *room* carries beyond its zone's and District's: its node's own and what they
    imply, less those its zone's theme, race and element or its District's Purpose and race
    already give it (those pick its materials already)."""
    from generators.semantics import room_race
    from generators.tags import default_tags
    rules = default_tags()
    base = dict(theme=getattr(spec, "dungeon_theme", "") or "", race=getattr(spec, "dungeon_race", "") or "",
                element=getattr(spec, "elemental_tint", "") or "",
                district_theme=getattr(room, "room_theme", "") or "", district_race=room_race(spec, room) or "")
    own = tuple(getattr(room, "tags", ()) or ())
    if not own:
        return frozenset()
    return rules.gather(**base, own=own) - rules.gather(**base)


def apply_tag_materials(spec, rules: Optional[MaterialRules] = None) -> int:
    """Give each room its tag look's floor and wall (``MaterialRules``), registering the
    materials on first use. Returns how many rooms changed."""
    from generators.conditions import room_facts
    from generators.semantics import SHADER_OPAQUE, material_name, room_race, texture_scale, texture_set
    rules = rules or default_materials()
    if not rules.entries:
        return 0
    changed = 0
    for room in spec.rooms:
        extra = own_tags(spec, room)
        if not extra:
            continue
        race = room_race(spec, room) or ""
        facts = room_facts(theme=room.room_theme or spec.dungeon_theme or "", race=race,
                           zone_type=spec.zone_type or "", element=spec.elemental_tint or "",
                           kind=room.kind or "", room_type=room.semantic_type or "", tags=extra)
        entry = rules.entry_for(facts)
        look = rules.looks.get(entry.look) if entry else None
        if look is None:
            continue
        if texture_scale(race) == texture_scale(spec.dungeon_race):
            race = spec.dungeon_race        # named as the zone's, as a District's are
        for surface in entry.surfaces:
            name = material_name(texture_set(spec.zone_type, race, look.name), surface)
            if name not in spec.materials:
                colour, about = look.palette[surface]
                spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=colour, description=about)
            setattr(room, f"{surface}_material", name)
        changed += 1
    return changed
