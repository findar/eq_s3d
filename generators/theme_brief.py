"""A theme's brief as data (re-architecture phase 4d step 1, S-469): ``brief.json`` and
``props.json``, written beside the texture brief (``generators/textures/brief.py``) by
``scripts/texture_brief.py``. The format is ``docs/BRIEF_FORMAT.md``; :data:`FORMAT` is its number.

``brief.json`` holds the theme's colours and words and where they hold, as its file has them
(``rules/themes/<theme>.toml``, read through ``ai.themes``, S-486), the two faded levels as the
code fades a District's colours and the Purpose's light, the room types
the sampled plans take, the Prop art style (``styles/art_style.json``) and the texture sheet's
style guide. ``props.json`` holds each kind of Prop the theme's decor rules ask for in those
plans: each room through the decor rules' own lookups, as placement asks them (its recipes,
``[[when]]`` recipes included, its POIs' Dressings, and each plan's corridor recipe), with the
kind's category, mounts and defaults from ``rules/packs.toml`` and its stock row from the art style.

It gathers from the code as it is and changes nothing a build reads. Two runs on one machine
write the same bytes: no date, commit or path, every set sorted, every float rounded.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
ART_STYLE_FILE = ROOT / "styles" / "art_style.json"
TEXTURE_SHEET_FILE = ROOT / "styles" / "texture_sheet.json"

#: The format number: up when a field is removed or renamed or its meaning or unit changes.
FORMAT = 1
#: The other files of the brief's folder, by what they are.
FILES = {"textures": "slots.json", "props": "props.json", "pack": "pack.toml", "templates": "templates/",
         "check": "check_textures.py", "readme": "brief.md", "layouts": "layouts/",
         "structure": "structure/"}
#: The names of the condition levels, 0 to 2 (``semantics.VARIANTS``, with level 0 named).
LEVELS = ("as built", "abandoned", "ruined")


def _dump(data: Any) -> str:
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# brief.json
# ---------------------------------------------------------------------------

def _colour(rgb: Sequence[int], words: str) -> Dict[str, Any]:
    return {"rgb": [int(c) for c in rgb], "words": words}


def colours(theme: str) -> Tuple[Dict[str, Any], str, Dict[str, Any]]:
    """The theme's colours, where they hold, and the floor's and wall's faded levels.

    The colours and where they hold are the theme's file's (``ai.themes.themes()``, found by
    name): every role the file lists, in the order of ``ai.themes.ROLES``, and its
    ``colours_hold`` as written. The faded levels are the floor and the wall as
    ``semantics._apply_district_materials`` registers them for a worn District: that is the
    code that fades, not a table of themes. A theme whose file lists no colours, a name no
    file has, and no theme each give ``{}``, ``""`` and ``{}``."""
    from ai import themes as theme_files
    found = next((t for t in theme_files.themes() if t.name == theme), None)
    listed = found.colours if found is not None else {}
    own = {role: _colour(*listed[role]) for role in theme_files.ROLES if role in listed}
    if not own:
        return {}, "", {}
    from generators import semantics
    faded = {}
    for level in (1, 2):
        name = semantics.VARIANTS[level]
        faded[name] = {base: _colour(semantics._desaturate(listed[base].rgb, level),
                                     f"{name}, faded: {listed[base].words}")
                       for base in ("floor", "wall") if base in listed}
    return own, found.colours_hold, faded


def light(theme: str) -> Dict[str, List[float]]:
    """The Purpose's own light at each level, 0 to 1 (``rules/lights/districts.toml``)."""
    from generators import semantics
    if theme not in semantics.PURPOSE_LIGHTS:
        return {}
    return {LEVELS[level]: [round(float(c), 4) for c in semantics.purpose_light(theme, level)]
            for level in range(len(LEVELS))}


def brief(specs: Sequence[Any], plan: Mapping[str, Any], title: str) -> Dict[str, Any]:
    """``brief.json``'s fields. ``plan``: ``zone_type``, ``rule_set``, ``theme``, ``race``,
    ``seeds``, ``rooms`` as the command was given them."""
    theme = plan.get("theme", "") or ""
    own, hold, faded = colours(theme)
    room_types = sorted({r.semantic_type for s in specs for r in s.rooms if r.semantic_type})
    return {
        "format": FORMAT,
        "title": title,
        **{k: plan.get(k, "") or "" for k in ("zone_type", "rule_set", "theme", "race")},
        "seeds": int(plan.get("seeds", 0)),
        "rooms": int(plan.get("rooms", 0)),
        "colours": own,
        "colours_hold": hold,
        "faded": faded,
        "light": light(theme),
        "room_types": room_types,
        "art_style": _json(ART_STYLE_FILE),
        "texture_style": _json(TEXTURE_SHEET_FILE)["style"],
        "files": dict(FILES),
    }


# ---------------------------------------------------------------------------
# props.json
# ---------------------------------------------------------------------------

def _named(where: Tuple[str, str, str]) -> str:
    return f"{where[0]} {where[1]}"


class _Asks:
    """Each kind asked for: the mounts, whether first named, the rooms asking, the entries asking."""

    def __init__(self) -> None:
        self.mounts: Dict[str, set] = {}
        self.first: Dict[str, bool] = {}
        self.rooms: Dict[str, set] = {}
        self.by: Dict[str, set] = {}

    def kinds(self, kinds: Sequence[str], at: str, where: str, room: Any) -> None:
        from generators.decor.rules import mount_of
        for i, kind in enumerate(kinds):
            self.mounts.setdefault(kind, set()).add(mount_of(at))
            self.first[kind] = self.first.get(kind, False) or i == 0
            self.rooms.setdefault(kind, set()).add(room)
            self.by.setdefault(kind, set()).add(where)

    def line(self, rules: Any, line: Any, room: Any) -> None:
        if not line.group:
            self.kinds(line.kinds, line.at, _named(line.where), room)
            return
        for i, m in enumerate(rules.groups[line.group].members):
            where = m.where if m.where[0] else ("rooms.toml", f"groups.{line.group}", f"members[{i}]")
            self.kinds(m.kinds, m.at, _named(where), room)


def props(specs: Sequence[Any], plan: Mapping[str, Any]) -> Dict[str, Any]:
    """``props.json``'s fields: what the decor rules ask of each sampled room and corridor."""
    from ai import schema
    from generators.builder import decor_layers_of
    from generators.conditions import room_facts
    from generators.decor.rules import load_decor
    from generators.semantics import room_race
    from generators.tags import room_tags
    from packs.rules import load_rules

    loaded: Dict[Tuple[str, ...], Any] = {}

    def rules_for(layers: Tuple[str, ...]) -> Any:
        if layers not in loaded:
            loaded[layers] = load_decor(schema.RULES_DECOR_DIR, layers=layers)
        return loaded[layers]

    asks, looks = _Asks(), set()
    for n, spec in enumerate(specs):
        for room in spec.rooms:
            theme = room.room_theme or spec.dungeon_theme or ""
            race = room_race(spec, room) or ""
            rules = rules_for(decor_layers_of(spec, room.room_theme or None))
            tags = room_tags(spec, room, {}, race)
            looks.update(tags)
            room_type, kind = room.semantic_type or "", room.kind or ""
            facts = room_facts(theme=theme, race=race, zone_type=spec.zone_type, kind=kind,
                               room_type=room_type, tags=tags)
            weights = rules.weights_for(spec.zone_type, race, theme, kind, room_type)
            first = rules.defining(room_type)
            # The defining set is placed with its kind's Weights left out, as placement does.
            own = rules.weights_for(spec.zone_type, race, theme, "", room_type)
            at = (n, room.id)
            for recipe in rules.recipe_for(room_type, kind, "room", spec.zone_type, facts):
                for line in recipe.lines:
                    w = own if line is first else weights
                    if line.chance > 0 and rules.factor(line, w) > 0:
                        asks.line(rules, line, at)
            # Dressing is drawn at its count as written (placement's ``dressing``).
            for poi in room.pois:
                for line in rules.dressing_for(poi.purpose):
                    if line.chance > 0:
                        asks.line(rules, line, at)
        if spec.corridors:
            rules = rules_for(decor_layers_of(spec))
            weights = rules.weights_for(spec.zone_type, spec.dungeon_race or "", spec.dungeon_theme or "",
                                        source="corridor")
            for recipe in rules.recipe_for(source="corridor", zone_type=spec.zone_type):
                for line in recipe.lines:
                    if line.chance > 0 and rules.factor(line, weights) > 0:
                        asks.line(rules, line, (n, "corridors"))

    zone = specs[0] if specs else None
    base = rules_for(decor_layers_of(zone) if zone is not None else ())
    packs = load_rules()
    art = _json(ART_STYLE_FILE)
    order = list(dict.fromkeys(k.category for k in packs.kinds.values()))
    entries = []
    for kind in asks.mounts:
        info = packs.kinds.get(kind)
        entries.append({
            "kind": kind,
            "category": info.category if info else "",
            "mounts": sorted(asks.mounts[kind]),
            "mount_default": info.mount if info else "",
            "solid": bool(info.solid) if info else True,
            "first_choice": asks.first[kind],
            "rooms": len(asks.rooms[kind]),
            "asked_by": sorted(asks.by[kind]),
            "stock": art["kinds"].get(kind),
        })
    entries.sort(key=lambda e: (order.index(e["category"]) if e["category"] in order else len(order),
                                e["kind"]))
    from generators.decor.rules import layers_for
    theme, race = plan.get("theme", "") or "", plan.get("race", "") or ""
    return {
        "format": FORMAT,
        **{k: plan.get(k, "") or "" for k in ("zone_type", "theme", "race")},
        "seeds": int(plan.get("seeds", 0)),
        "rooms": int(plan.get("rooms", 0)),
        "decor_layers": list(layers_for(theme, race, (), schema.RULES_DECOR_DIR)),
        "sets": list(base.sets.sets_for(plan.get("zone_type", "") or "", race, theme)),
        "looks": sorted(looks),
        "limits": asdict(packs.limits),
        "units": {"u_per_m": art["scale"]["u_per_m"], "player_u": art["scale"]["player_u"]},
        "props": entries,
    }


def write(specs: Iterable[Any], out_dir: Path, plan: Mapping[str, Any], title: str) -> Tuple[Path, Path]:
    """Write ``brief.json`` and ``props.json`` into ``out_dir``; their paths."""
    specs = list(specs)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = (out_dir / "brief.json", out_dir / "props.json")
    for path, data in zip(paths, (brief(specs, plan, title), props(specs, plan))):
        path.write_text(_dump(data), encoding="utf-8", newline="\n")
    return paths
