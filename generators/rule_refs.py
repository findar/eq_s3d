"""How the rule files connect, for the rule editor (``web/rules.html``).

The editor checks one file at a time with its own loader. This module reads every rule file at
once and says how they join up:

- where each name (a tag, look, role, layer, wall style ...) is defined and which files use it,
  read the way the editor's form reads a value's kind (the family template's ``kind``, then the
  family's ``keys``, then the keys every family shares: ``rule_registry.vocabulary``);
- what a file is for and where it sits in the order a dungeon is made (:data:`STAGES`);
- what a build has to ask for to use a file (a layer only runs in a theme that takes it), and
  edits that change no build (a role no room asks for, a layer no theme takes);
- names a file defines that other files still use, which a save must not remove
  (:func:`removed_in_use`).

Nothing here changes a build. The index is read once per set of file times, so a save (which
changes a file's time, and clears every ``functools`` cache: ``rule_schema.forget_cached_reads``)
reads it again.
"""

from __future__ import annotations

import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterator, List, Mapping, Optional, Sequence, Set, Tuple

from generators import rule_registry

RULES_ROOT = Path(__file__).resolve().parent.parent / "rules"

#: Each family's stage of making a dungeon and what its files decide. The families' ``order``
#: (their ``RULE_FAMILY``) follows the same order: graph, room types and tags, then each room's
#: size, shape, features and walls, corridors, materials, doors, lights and decor.
STAGES: Mapping[str, Tuple[str, str]] = {
    "topology": ("Room graph", "Which rooms a dungeon has and how they join: a theme's base rule set grows the graph, its layers add wings."),
    "purposes": ("Room types", "What each room of the graph is for (entrance, hub, climax), by theme."),
    "tags": ("Room tags", "Tags a room carries (ice, fire, water ...) and what each one changes."),
    "room_scales": ("Room size", "How big, tall, cluttered and finished each room type is, by race."),
    "shapes": ("Room shape", "The floor plans a room can take."),
    "room_recipes": ("Room features", "What stands in a room: pillars, pools, daises and where they go."),
    "walls": ("Walls", "How a room's walls are cut or built: masonry, hewn rock or natural cave."),
    "transitions": ("Corridors", "What stands in a corridor between two wall styles."),
    "materials": ("Materials", "Which floor and wall textures a room takes for what it needs (frozen, polished ...)."),
    "doors": ("Doors", "Which stock zones' door models each theme uses."),
    "lights": ("Lights", "Each room purpose's own light in a zone with Districts."),
    "decor": ("Decor", "The props that furnish a room, which models stand for them, and the theme and race layers."),
    "sites": ("Outdoor Sites", "Sites in outdoor zones: what they are, who built them, which biomes hold them."),
}

#: What a file is for when its first line doesn't say (``# rules/x.toml -- what it is``).
FILE_ABOUT: Mapping[str, str] = {
    "rooms/transitions.toml": "what stands in a corridor between two rooms' wall styles",
    "decor/tags.toml": "the stock model catalogue's tags: which models stand for which kinds",
    "materials/materials.toml": "looks, the roles rooms ask for, and which rooms ask for which role",
}

#: Guides beside the files, for the editor's links: (label, path from the repository root).
DOCS: Mapping[str, Sequence[Tuple[str, str]]] = {
    "topology": (("Topology rules guide", "docs/TOPOLOGY_RULES.md"), ("rules/topology/README.md", "rules/topology/README.md")),
    "decor": (("Decor rules guide", "docs/DECOR_RULES.md"), ("rules/decor/layers/README.md", "rules/decor/layers/README.md")),
}

#: Kinds whose names live in code or data outside the rule files (room types, themes, the
#: catalogue's kinds, texture sets ...): a use of one has nowhere to link to but "built in".
BUILT_IN = frozenset(rule_registry.core_names()) | {"texture_set", "door_model", "overlay"}

#: Kinds where a name nothing uses changes no build, so the editor warns about it.
NEEDS_A_USE = ("role", "look", "layer", "decor_layer", "tag")


# ---------------------------------------------------------------------------
# Reading a value's kind the way the editor's form does (web/src/autoform.ts hintFor, kindFor)
# ---------------------------------------------------------------------------

def _hint_for(hints: Mapping[str, Mapping[str, Any]], h: Sequence[str]) -> Dict[str, Any]:
    found: List[Tuple[int, Mapping[str, Any]]] = []
    for pattern, hint in hints.items():
        p = rule_registry.pattern_parts(pattern)
        if len(p) != len(h):
            continue
        stars = 0
        for a, b in zip(p, h):
            if a == b:
                continue
            if a == "*" and b != "[]":
                stars += 1
                continue
            break
        else:
            found.append((stars, hint))
    found.sort(key=lambda x: -x[0])
    out: Dict[str, Any] = {}
    for _, hint in found:
        out.update(hint)
    return out


def _own_key(h: Sequence[str]) -> str:
    for k in reversed(h):
        if k != "[]":
            return k
    return ""


Use = Tuple[str, str, str, str, bool]     # (kind, name, file, where, a table key)


def _uses(family: str, rel: str, data: Any, vocab: Mapping[str, Any]) -> Iterator[Use]:
    """Every name ``data`` (the file at ``rel``) uses, with its kind and where it stands."""
    hints = rule_registry.family(family).hints_for(rel.rpartition("/")[2])
    fam_keys = vocab["family_keys"].get(family, {})
    keys = vocab["keys"]

    def kind_of(h: Sequence[str]) -> Optional[str]:
        hint = _hint_for(hints, h)
        k = hint.get("kind") or fam_keys.get(_own_key(h)) or keys.get(_own_key(h))
        return None if not k or k in rule_registry.LOCAL_KINDS else k

    def where(h: Sequence[str]) -> str:
        out = ""
        for k in h:
            out += "[]" if k == "[]" else ("." if out else "") + k
        return out

    def walk(v: Any, h: List[str]) -> Iterator[Use]:
        if isinstance(v, dict):
            hint = _hint_for(hints, h) if h else {}
            if hint.get("type") == "map" and hint.get("kind"):
                for k in v:
                    yield hint["kind"], k, rel, where(h), True
            for k, x in v.items():
                yield from walk(x, h + [k])
        elif isinstance(v, list):
            if all(isinstance(x, str) for x in v):
                kind = kind_of(h)
                if kind:
                    for x in v:
                        yield kind, x, rel, where(h), False
            else:
                for x in v:
                    yield from walk(x, h + ["[]"])
        elif isinstance(v, str) and h:
            kind = kind_of(h)
            if kind:
                yield kind, v, rel, where(h), False

    yield from walk(data, [])


def _keys(data: Any, depth: int = 3) -> Set[str]:
    """Every table key in ``data`` down to ``depth`` tables deep: where a file names what it defines."""
    out: Set[str] = set()
    if depth and isinstance(data, dict):
        for k, v in data.items():
            out.add(k)
            out |= _keys(v, depth - 1)
    elif depth and isinstance(data, list):
        for x in data:
            out |= _keys(x, depth - 1)
    return out


def _defined_in(name: str, stem: str, data: Any) -> bool:
    return name == stem or name in _keys(data)


# ---------------------------------------------------------------------------
# The index of every rule file
# ---------------------------------------------------------------------------

def _signature() -> Tuple[Tuple[str, int], ...]:
    return tuple(sorted((p.relative_to(RULES_ROOT).as_posix(), p.stat().st_mtime_ns)
                        for p in RULES_ROOT.rglob("*.toml")))


def index() -> Dict[str, Any]:
    """The index for the files as they are now (read again when any file's time changes)."""
    return _index(_signature())


@lru_cache(maxsize=2)
def _index(_sig: Tuple[Tuple[str, int], ...]) -> Dict[str, Any]:
    from generators import rule_schema
    vocab = rule_registry.vocabulary()
    files = rule_schema.rule_files()
    data: Dict[str, Any] = {}
    for f in files:
        try:
            data[f.path] = tomllib.loads((RULES_ROOT / f.path).read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError):
            data[f.path] = None
    found: List[Use] = []
    for f in files:
        if data[f.path] is not None:
            found.extend(_uses(f.family, f.path, data[f.path], vocab))
    defines: Dict[str, List[Tuple[str, str]]] = {}      # file -> [(kind, name)]
    where_defined: Dict[Tuple[str, str], List[str]] = {}
    for fam in rule_registry.families():
        try:
            names = fam.names()
        except Exception:      # a broken file mustn't break the editor
            names = {}
        fam_files = [f.path for f in files if f.family == fam.name]
        for kind, vals in names.items():
            if kind in BUILT_IN:
                continue
            for name in vals:
                # A file named for it defines it (a layer, a rule set, a wall style); else
                # the files that hold it as a table key (looks.pale_marble, tags.ice).
                at = [rel for rel in fam_files if Path(rel).stem == name] or \
                     [rel for rel in fam_files if _defined_in(name, "", data.get(rel))]
                for rel in at:
                    defines.setdefault(rel, []).append((kind, name))
                    where_defined.setdefault((kind, name), []).append(rel)
    # A table keyed by names (looks, roles) where the file defines them is the definition, not a use.
    uses: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}
    for kind, name, rel, where, key in found:
        if key and rel in where_defined.get((kind, name), []):
            continue
        uses.setdefault((kind, name), []).append((rel, where))
    return {"vocab": vocab, "files": {f.path: f.family for f in files}, "data": data,
            "uses": uses, "defines": defines, "where": where_defined}


# ---------------------------------------------------------------------------
# What the editor shows beside a file
# ---------------------------------------------------------------------------

def about(rel: str, text: Optional[str] = None) -> str:
    """One line on what the file holds: its own first line's ``-- what it is``."""
    if rel in FILE_ABOUT:
        return FILE_ABOUT[rel]
    if text is None:
        try:
            text = (RULES_ROOT / rel).read_text(encoding="utf-8")
        except OSError:
            return ""
    first = text.split("\n", 1)[0]
    if " -- " not in first:
        return ""
    line = first.split(" -- ", 1)[1].strip()
    if "(" in line and line.rstrip(".").endswith(")"):
        line = line[: line.rfind("(")].strip()
    return line.rstrip(".")


def _theme_map() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, List[str]], Dict[str, List[str]]]:
    """(topology theme -> {base, layers}, decor layer -> themes, decor layer -> races)."""
    topo: Dict[str, Dict[str, Any]] = {}
    try:
        got = tomllib.loads((RULES_ROOT / "topology/themes.toml").read_text(encoding="utf-8"))
        topo = {k: v for k, v in got.items() if isinstance(v, dict) and "base" in v}
    except (OSError, tomllib.TOMLDecodeError):
        pass
    by_theme: Dict[str, List[str]] = {}
    by_race: Dict[str, List[str]] = {}
    try:
        got = tomllib.loads((RULES_ROOT / "decor/themes.toml").read_text(encoding="utf-8"))
        for k, v in got.items():
            if k == "races" and isinstance(v, dict):
                for race, t in v.items():
                    for layer in (t.get("layers", []) if isinstance(t, dict) else []):
                        by_race.setdefault(layer, []).append(race)
            elif isinstance(v, dict):
                for layer in v.get("layers", []):
                    by_theme.setdefault(layer, []).append(k)
    except (OSError, tomllib.TOMLDecodeError):
        pass
    return topo, by_theme, by_race


def _words(names: Sequence[str]) -> str:
    names = list(names)
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def reach(rel: str) -> Dict[str, Any]:
    """Which builds read the file: ``effect`` (one sentence), ``build`` (the viewer's address
    keys a build sets so the file takes effect) and ``unused`` (no build reads it)."""
    topo, decor_themes, decor_races = _theme_map()
    stem = Path(rel).stem
    if rel.startswith("topology/layers/"):
        themes = [t for t, v in topo.items() if stem in v.get("layers", [])]
        if not themes:
            return {"effect": f"No theme in topology/themes.toml takes the {stem} layer, so no build uses it yet.",
                    "build": {}, "unused": True}
        return {"effect": f"Builds of the {_words(themes)} theme{'s' if len(themes) > 1 else ''} take this layer.",
                "build": {"dungeon_theme": themes[0] if themes[0] != "default" else ""}, "unused": False}
    if rel.startswith("topology/") and rel != "topology/themes.toml":
        themes = [t for t, v in topo.items() if v.get("base") == stem]
        said = (f"Builds of the {_words(themes)} theme{'s' if len(themes) > 1 else ''} grow with this rule set, "
                "and any build that picks it as its Rule set." if themes
                else "Only a build that picks it as its Rule set grows with it: no theme uses it.")
        return {"effect": said, "build": {"rule_set": stem}, "unused": False}
    if rel.startswith("decor/layers/"):
        themes, races = decor_themes.get(stem, []), decor_races.get(stem, [])
        who = [f"the {_words(themes)} theme{'s' if len(themes) > 1 else ''}"] if themes else []
        who += [f"the {_words(races)} race{'s' if len(races) > 1 else ''}"] if races else []
        said = (f"Builds of {' and '.join(who)} take this layer, and any build that picks it under Decor rules."
                if who else "No theme or race in decor/themes.toml takes this layer, so only a build that "
                "picks it under Decor rules uses it.")
        build: Dict[str, str] = {"decor_layers": stem}
        if themes:
            build["dungeon_theme"] = themes[0]
        return {"effect": said, "build": build, "unused": False}
    fam = index()["files"].get(rel, "")
    if fam == "sites":
        return {"effect": "Outdoor zones with Sites read this file; a dungeon build doesn't.", "build": {}, "unused": False}
    if fam == "lights":
        return {"effect": "Zones with Districts read this file.", "build": {}, "unused": False}
    return {"effect": "Every dungeon build reads this file.", "build": {}, "unused": False}


def _defined_where(kind: str, name: str, ix: Mapping[str, Any]) -> List[str]:
    return ix["where"].get((kind, name), [])


def file_info(rel: str) -> Dict[str, Any]:
    """What the editor shows beside the file at ``rel``: its stage, what it is for, the names it
    defines and the files that use them, the names it uses and where each is defined, which
    builds read it and the edits in it that change no build."""
    ix = index()
    fam = ix["files"].get(rel, "")
    stage, stage_about = STAGES.get(fam, ("", ""))
    own = ix["defines"].get(rel, [])
    defines = []
    warnings: List[str] = []
    for kind, name in own:
        users = [{"file": f, "where": w} for f, w in ix["uses"].get((kind, name), [])]
        defines.append({"kind": kind, "name": name, "used_by": users})
        given = kind == "tag" and isinstance(((ix["data"].get(rel) or {}).get("tags") or {}).get(name), dict) \
            and "implied_by" in ix["data"][rel]["tags"][name]
        if kind in NEEDS_A_USE and not users and not given \
                and not (kind in ("layer", "decor_layer") and Path(rel).stem == name):
            warnings.append(_unused_line(kind, name))
    uses = []
    seen: Set[Tuple[str, str]] = set()
    data = ix["data"].get(rel)
    if data is not None:
        for kind, name, _f, where, _key in _uses(fam, rel, data, ix["vocab"]):
            if (kind, name) in seen:
                continue
            seen.add((kind, name))
            at = [f for f in _defined_where(kind, name, ix) if f != rel]
            if (kind, name) in own and not at:
                continue
            uses.append({"kind": kind, "name": name, "where": where,
                         "defined_in": at, "built_in": kind in BUILT_IN})
    r = reach(rel)
    if r["unused"]:
        warnings.insert(0, r["effect"])
    docs = [{"label": label, "path": path} for label, path in DOCS.get(fam, ())]
    docs.append({"label": f"The {fam} template", "path": f"rules/_templates/{fam}.toml"})
    return {"family": fam, "stage": stage, "stage_about": stage_about, "about": about(rel),
            "defines": defines, "uses": uses, "effect": r["effect"], "build": r["build"],
            "warnings": warnings, "docs": docs}


def _unused_line(kind: str, name: str) -> str:
    return {
        "role": f"No ask uses the {name} role, so no room gets it.",
        "look": f"No role or ask names the {name} look, so no room gets it.",
        "layer": f"No theme takes the {name} layer, so no build uses it.",
        "decor_layer": f"No theme or race takes the {name} decor layer; only a build that picks it uses it.",
        "tag": f"No rule gives or tests the {name} tag, so it changes nothing.",
    }.get(kind, f"Nothing uses the {name} {kind.replace('_', ' ')}.")


def listing() -> Dict[str, Dict[str, Any]]:
    """For the file list: each file's one-line ``about`` and whether any build reads it."""
    ix = index()
    out: Dict[str, Dict[str, Any]] = {}
    for rel in ix["files"]:
        out[rel] = {"about": about(rel), "unused": reach(rel)["unused"]}
    return out


def removed_in_use(rel: str, text: str) -> List[str]:
    """The names the file at ``rel`` defines on disk that ``text`` no longer defines while other
    files still use them, as loader-style lines (``file › where › field: found ..., expected ...``)."""
    try:
        new = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return []
    ix = index()
    stem = Path(rel).stem
    out = []
    for kind, name in ix["defines"].get(rel, []):
        if _defined_in(name, stem, new):
            continue
        others = sorted({f for f, _w in ix["uses"].get((kind, name), []) if f != rel})
        if others and not [f for f in _defined_where(kind, name, ix) if f != rel]:
            out.append(f"{Path(rel).name} › {name} › {kind}: found {name} removed while "
                       f"{_words(others)} still use{'s' if len(others) == 1 else ''} it, "
                       f"expected it kept until nothing uses it")
    return out
