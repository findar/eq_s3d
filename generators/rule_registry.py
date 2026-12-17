"""Rule families that register themselves with the rule editor.

Each loader module that reads rule files under ``rules/`` declares its family next to its
loader, as a module-level ``RULE_FAMILY`` (or a tuple ``RULE_FAMILIES``)::

    RULE_FAMILY = RuleFamily(
        name="materials", title="Material roles", order=110,
        files=lambda: [MATERIALS_FILE],
        check=lambda staged, name: load_materials(staged / name),
        names=lambda: {"look": look_names(), "role": role_names()},
        keys={"look": "look", "looks": "look", "role": "role"},
    )

The editor (``generators/rule_schema.py``) finds every such module by reading the
``generators`` package's source for ``RULE_FAMILY``, so a new family needs no edit anywhere
else, and ``tests/test_rule_registry.py`` fails when a rule file under ``rules/`` belongs to no
family. A family's ``names`` are the names it defines (tags, looks, roles ...); its ``keys`` say
which TOML keys take which kind of name, so the editor can suggest them as you type.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

GENERATORS = Path(__file__).resolve().parent
_MARKERS = ("\nRULE_FAMILY = ", "\nRULE_FAMILY: ", "\nRULE_FAMILIES = ", "\nRULE_FAMILIES: ")


def _no_names() -> Mapping[str, Sequence[str]]:
    return {}


@dataclass(frozen=True)
class RuleFamily:
    """One kind of rule file and how the editor lists, checks and helps write it.

    - ``files``: the files, from the loader's own paths (a renamed file follows its loader).
    - ``check``: loads one file from a staged copy of its folder (``staged / name``) and raises
      the loader's ``RuleSetError`` (or any ``ValueError``) when it doesn't take it.
    - ``owns``: optional, whether a path under ``rules/`` (relative, ``rooms/x.toml``) is this
      family's even before it exists; default: it is one of ``files()``.
    - ``form``: the name of a form schema in ``rule_schema.schemas()``, if it has one.
    - ``names`` / ``keys``: the names this family defines, by kind, and the TOML keys
      (anywhere in any rule file) that take a name of each kind.
    - ``order``: where it sits in the editor's list (lower first).
    """
    name: str
    title: str
    files: Callable[[], Sequence[Path]]
    check: Callable[[Path, str], Any]
    form: Optional[str] = None
    names: Callable[[], Mapping[str, Sequence[str]]] = _no_names
    keys: Mapping[str, str] = field(default_factory=dict)
    order: int = 100
    owns: Optional[Callable[[str], bool]] = None
    #: How its files' forms read (``rules.ts`` builds a form from the file's own data):
    #: a path pattern -> a hint. A pattern is the dotted path of a value with ``*`` for
    #: any name and ``[]`` for any element of a list (``looks.*``, ``ask[]``,
    #: ``roles.*.by[].looks``), optionally led by a file name and a colon
    #: (``themes.toml:themes.*``). A hint may give ``label``, ``help`` (one line on what
    #: it does), ``kind`` (the kind of name a string or list takes), ``values`` (a closed
    #: list), ``keys`` (the fields a table may add), ``new`` (what an added entry starts as)
    #: and ``type`` (``number``, ``int``, ``bool``, ``text``, ``names`` for a value that
    #: may be missing).
    hints: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    #: The files edited as text only, by name (a topology rule set is a graph rewrite).
    text_only: Callable[[str], bool] = lambda name: False

    def form_for(self, name: str) -> Optional[str]:
        """The form a file of this family opens in: its family's own schema, ``auto`` (built
        from the file's data and :attr:`hints`), or None for text."""
        if self.form:
            return self.form
        return None if self.text_only(name) else "auto"

    def template(self) -> Dict[str, Dict[str, Any]]:
        """The family's template, ``rules/_templates/<name>.toml``: every field its files take,
        by path pattern, with its type, help and pick list (see :func:`template_fields`)."""
        return template_fields(self.name)

    def new_files(self) -> List[Dict[str, str]]:
        """What "New file" can start in this family: each ``[[new_file]]`` of its template, a
        ``label``, the ``folder`` under ``rules/`` its loader reads every file of, and the
        ``text`` a new file starts as (``{name}`` is the new file's name without ``.toml``)."""
        return template_new_files(self.name)

    def hints_for(self, name: str) -> Dict[str, Mapping[str, Any]]:
        """The hints that apply to the file called ``name``: the template's fields (and any
        ``hints`` the family still gives in code), the family-wide ones, then the file's; a
        table's ``keys`` default to the fields the template lists under it, so the form shows
        every field a table takes, set or not."""
        merged: Dict[str, Dict[str, Any]] = {k: dict(v) for k, v in self.hints.items()}
        for k, v in self.template().items():
            merged[k] = {**merged.get(k, {}), **v}
        out = {k: v for k, v in merged.items() if ":" not in k}
        for k, v in merged.items():
            if k.split(":", 1)[0] == name:
                bare = k.split(":", 1)[1]
                out[bare] = {**out.get(bare, {}), **v}
        return with_keys(out)


TEMPLATES = GENERATORS.parent / "rules" / "_templates"
#: What a template field may say (``tests/test_rule_templates.py`` refuses anything else).
FIELD_ATTRS = ("label", "type", "help", "kind", "values", "min", "max", "step", "keys", "new", "unit", "marks")
#: What a number field counts in (``unit``): the editor shows it beside the box and explains it.
#: H: the race's body height; u: world units; box: a room shape's own -1 to 1 space; deg:
#: degrees; x: a multiplier, 1 no change; weight: against its siblings, shown as a percent;
#: chance and share: 0 to 1, shown as a percent; count: how many; scale: a 0 to 10 Scale value.
FIELD_UNITS = ("H", "u", "box", "deg", "x", "weight", "chance", "share", "count", "scale")

#: Pick lists a rule file draws from itself, which the editor fills (web/src/autoform.ts namesOf):
#: graph_kind is Area, a room kind or one of the file's own kinds; match_node, replace_node and
#: start_node are the ids of the enclosing rule's (or set's) nodes; file_rule the file's rule names.
LOCAL_KINDS = ("graph_kind", "match_node", "replace_node", "start_node", "file_rule")
#: A field's ``type``; ``a|b`` is a field that takes either (``int|range``: a count or a range).
#: ``pair`` is ``[u, v]`` where each is a number or a ``[low, high]`` band (a shape's points).
FIELD_TYPES = ("text", "int", "number", "bool", "range", "names", "numbers", "pair", "table", "map",
               "list")


@lru_cache(maxsize=None)
def _template_data(name: str) -> str:
    path = TEMPLATES / f"{name}.toml"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def template_new_files(name: str) -> List[Dict[str, str]]:
    import tomllib
    data = tomllib.loads(_template_data(name))
    return [{"label": str(n.get("label", "file")), "folder": str(n["folder"]), "text": str(n.get("text", ""))}
            for n in data.get("new_file", []) if isinstance(n, dict) and n.get("folder")]


@lru_cache(maxsize=None)
def _template(name: str) -> Tuple[Tuple[str, Tuple[Tuple[str, Any], ...]], ...]:
    import tomllib
    data = tomllib.loads(_template_data(name))
    fields = data.get("fields", {})
    return tuple((k, tuple(v.items())) for k, v in fields.items())


def template_fields(name: str) -> Dict[str, Dict[str, Any]]:
    """The fields of family ``name``'s template, ``rules/_templates/<name>.toml``, by path
    pattern: ``*`` for any entry's name, ``[]`` for any element of a list, a leading
    ``file.toml:`` for one file's own. Empty when the family has no template."""
    import copy
    return {k: copy.deepcopy(dict(v)) for k, v in _template(name)}


def pattern_parts(pattern: str) -> List[str]:
    """``roles.*.by[].looks`` as ``["roles", "*", "by", "[]", "looks"]``."""
    out: List[str] = []
    for seg in pattern.split(".") if pattern else ():
        head = seg.rstrip("[]")
        if head:
            out.append(head)
        out += ["[]"] * ((len(seg) - len(head)) // 2)
    return out


def with_keys(hints: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Give each ``table`` (and the file's top, pattern ``""``) the ``keys`` its template lists
    under it, in order, unless it names its own."""
    split = {k: pattern_parts(k) for k in hints}
    for k, h in hints.items():
        if h.get("type") not in ("table", None) or "keys" in h:
            continue
        p = split[k]
        kids = [q[-1] for q in split.values()
                if len(q) == len(p) + 1 and q[:-1] == p and q[-1] not in ("*", "[]")]
        if kids and h.get("type") == "table":
            h["keys"] = list(dict.fromkeys(kids))
    top = [q[0] for q in split.values() if len(q) == 1 and q[0] not in ("*", "[]")]
    if top and "" not in hints and not any(q == ["*"] for q in split.values()):
        hints[""] = {"type": "table", "keys": list(dict.fromkeys(top))}
    return hints


def _modules() -> List[str]:
    """The ``generators`` modules whose source declares a rule family."""
    out = []
    for p in sorted(GENERATORS.rglob("*.py")):
        if p.name == "rule_registry.py" or "__pycache__" in p.parts:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except OSError:
            continue
        if any(m in text for m in _MARKERS):
            rel = p.relative_to(GENERATORS.parent).with_suffix("")
            out.append(".".join(rel.parts).removesuffix(".__init__"))
    return out


@lru_cache(maxsize=1)
def families() -> Tuple[RuleFamily, ...]:
    """Every registered family, in the editor's order. Two families of one name is an error."""
    found: Dict[str, RuleFamily] = {}
    for mod_name in _modules():
        mod = importlib.import_module(mod_name)
        got = list(getattr(mod, "RULE_FAMILIES", ()))
        if getattr(mod, "RULE_FAMILY", None) is not None:
            got.append(mod.RULE_FAMILY)
        for fam in got:
            if not isinstance(fam, RuleFamily):
                raise TypeError(f"{mod_name}: RULE_FAMILY must be a RuleFamily, not {type(fam).__name__}")
            if fam.name in found:
                raise ValueError(f"two rule families named {fam.name!r} ({mod_name})")
            found[fam.name] = fam
    return tuple(sorted(found.values(), key=lambda f: (f.order, f.name)))


def family(name: str) -> RuleFamily:
    for f in families():
        if f.name == name:
            return f
    raise KeyError(name)


# ---------------------------------------------------------------------------
# Names the editor suggests
# ---------------------------------------------------------------------------

#: Keys any rule file may use for the names every family shares (room types, themes ...).
CORE_KEYS: Mapping[str, str] = {
    "type": "room_type", "types": "room_type", "room_type": "room_type",
    "theme": "theme", "themes": "theme", "district_theme": "theme",
    "race": "race", "races": "race", "district_race": "race",
    "kind": "room_kind", "kinds": "room_kind",
    "element": "element", "zone_type": "zone_type",
}


def core_names() -> Dict[str, Tuple[str, ...]]:
    """The names every family shares: room types and kinds, themes, races, elements, zone types."""
    from ai.schema import VALID_DUNGEON_RACES, VALID_DUNGEON_THEMES, VALID_ZONE_TYPES
    from generators.semantics import ROOM_TYPES
    from generators.topology.graph import ROOM_KINDS
    out: Dict[str, Tuple[str, ...]] = {
        "room_type": tuple(sorted(ROOM_TYPES)), "room_kind": tuple(ROOM_KINDS),
        "theme": tuple(VALID_DUNGEON_THEMES), "race": tuple(VALID_DUNGEON_RACES),
        "zone_type": tuple(dict.fromkeys([*VALID_ZONE_TYPES, "outdoor"])),
    }
    try:
        from ai.schema import VALID_ELEMENTAL_TINTS
        out["element"] = tuple(v for v in VALID_ELEMENTAL_TINTS if v)
    except ImportError:
        pass
    return out


def vocabulary() -> Dict[str, Any]:
    """What the editor suggests as you type: ``names`` (kind -> every name the families
    define), ``keys`` (a TOML key -> the kind of name it takes, in any rule file) and
    ``family_keys`` (family -> its own keys, which win in its own files: ``kind`` is a room
    kind in most files but a Feature kind in the room recipes). A family whose names can't be
    read (its file is mid-edit and broken) adds none, rather than failing the listing."""
    names: Dict[str, set] = {k: set(v) for k, v in core_names().items()}
    family_keys: Dict[str, Dict[str, str]] = {}
    for fam in families():
        try:
            got = fam.names()
        except Exception:       # a broken file mustn't break the editor's listing
            got = {}
        for kind, vals in got.items():
            names.setdefault(kind, set()).update(v for v in vals if isinstance(v, str) and v)
        if fam.keys:
            family_keys[fam.name] = dict(fam.keys)
    return {"names": {k: sorted(v) for k, v in sorted(names.items())},
            "keys": {**CORE_KEYS, "tag": "tag", "tags": "tag", "wing": "wing", "wings": "wing",
                     "look": "look"},
            "family_keys": family_keys}
