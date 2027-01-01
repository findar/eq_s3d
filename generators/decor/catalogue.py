"""The decor catalogue: the models a build may place, each with its Tags (roadmap step 11, Req 3;
design "The catalogue").

Since S-465 the models are the asset packs' (``packs``): :func:`of_packs` makes the catalogue of
the packs a build reads, each model as :func:`from_pack` gives it. This module keeps the
vocabulary the decor rules check against (:data:`CATEGORIES`, :data:`KINDS` with their Category,
:data:`MOUNTS`, :data:`SETS`) and the shapes placement reads (:class:`Model`, :class:`Tags`,
:class:`Catalogue`). The stock catalogue (``rules/decor/catalogue.json``, its review
``tags.toml`` and ``scripts/prop_catalogue.py``) was deleted with the stock import in S-465
task 5; a pack's manifest is where a model's Tags are written now.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Tuple

DECOR_DIR = Path(__file__).resolve().parents[2] / "rules" / "decor"
#: The committed fixture pack (``scripts/make_fixture_pack.py``), whose catalogue :func:`shipped` is.
FIXTURE_PACK = Path(__file__).resolve().parents[2] / "packs" / "fixture"

#: Design finding 1's Categories (``scripts/decor_survey.CATEGORY_NAMES``).
CATEGORIES: Tuple[str, ...] = ("light", "container", "furniture", "hanging", "structure", "debris",
                               "plant", "other")
#: Every kind a recipe may ask for and a pack may name, with its Category.
KINDS: Dict[str, str] = {
    # light
    "torch": "light", "tiki": "light", "brazier": "light", "fire": "light", "candle": "light",
    "candelabra": "light", "chandelier": "light", "lantern": "light", "lamp": "light",
    "light_pole": "light", "glow": "light", "light": "light",
    # container
    "barrel": "container", "keg": "container", "crate": "container", "box": "container",
    "chest": "container", "urn": "container", "vase": "container", "jar": "container",
    "pot": "container", "sack": "container", "basket": "container", "bucket": "container",
    "container": "container",
    # furniture
    "table": "furniture", "desk": "furniture", "chair": "furniture", "stool": "furniture",
    "bench": "furniture", "couch": "furniture", "throne": "furniture", "bed": "furniture",
    "bookcase": "furniture", "shelf": "furniture", "dresser": "furniture", "rug": "furniture",
    "anvil": "furniture", "forge": "furniture", "loom": "furniture", "altar": "furniture",
    "podium": "furniture", "workbench": "furniture", "fur_stack": "furniture", "rack": "furniture",
    "furniture": "furniture",
    # hanging
    "banner": "hanging", "sign": "hanging", "hook": "hanging", "chain": "hanging",
    "shackle": "hanging", "rope": "hanging", "wall_gizmo": "hanging", "hanging": "hanging",
    # structure
    "pillar": "structure", "statue": "structure", "ladder": "structure", "cage": "structure",
    "door": "structure", "plank": "structure", "beam": "structure", "post": "structure",
    "tent": "structure", "cart": "structure", "boat": "structure", "fence": "structure",
    "fountain": "structure", "stair": "structure", "stocks": "structure", "gallows": "structure",
    "building": "structure", "machine": "structure", "structure": "structure",
    # debris
    "rock": "debris", "brick": "debris", "bones": "debris", "bone_pile": "debris",
    "skull": "debris", "web": "debris", "mushroom": "debris", "crystal": "debris",
    "stalactite": "debris", "slime": "debris", "book": "debris", "food": "debris",
    "tool": "debris", "weapon": "debris", "spike": "debris", "mound": "debris",
    "trophy": "debris", "log": "debris", "ice": "debris", "hay": "debris", "tableware": "debris",
    "gem": "debris", "corpse": "debris", "crystal_cluster": "debris", "debris": "debris",
    # plant
    "tree": "plant", "bush": "plant", "plant": "plant", "vine": "plant", "grass": "plant",
    "reed": "plant", "root": "plant", "cactus": "plant",
    # other
    "effect": "other", "lever": "other", "grate": "other", "creature": "other",
    "terrain": "other", "other": "other",
}
#: Where a Prop attaches (design finding 1's Mounts; ``raised`` stands on another object).
MOUNTS: Tuple[str, ...] = ("floor", "wall", "ceiling", "raised")
def _theme_sets() -> Tuple[str, ...]:
    """The Sets ``rules/decor/sets.toml`` gives a theme: what is held there whoever digs it."""
    themes = tomllib.loads((DECOR_DIR / "sets.toml").read_text(encoding="utf-8")).get("themes", {})
    return tuple(sorted({s for sets in themes.values() for s in sets}))


#: The cultures models belong to (Req 5); ``neutral`` fills any room.
CULTURES: Tuple[str, ...] = ("neutral", "gnoll", "goblin", "kobold", "froglok", "iksar", "ogre", "troll",
                             "dark_elf", "high_elf", "wood_elf", "dwarf", "gnome", "halfling",
                             "barbarian", "erudite", "human", "undead", "coldain", "vah_shir", "giant",
                             "dragon", "planar")
#: Every Set: the cultures, and a theme's own (S-509).
SETS: Tuple[str, ...] = CULTURES + tuple(s for s in _theme_sets() if s not in CULTURES)
#: A model's state (archive decision 25): a room's Props never mix ``ruined`` and ``pristine``;
#: ``unknown`` (a model that says nothing of it) goes with either.
UNKNOWN = "unknown"


@dataclass(frozen=True)
class Tags:
    """A model's Tags. ``era``, ``suits``, ``confidence``, ``why``, ``reviewed`` and ``note``
    were the stock catalogue's review; a pack's model leaves them empty."""

    category: str
    kind: str
    mount: str
    set: str
    era: str
    collision: str
    suits: Tuple[str, ...]
    use: str
    condition: str = UNKNOWN
    confidence: Mapping[str, float] = field(default_factory=dict)
    why: Mapping[str, str] = field(default_factory=dict)
    reviewed: Tuple[str, ...] = ()
    note: str = ""


@dataclass(frozen=True)
class Model:
    key: str
    name: str
    archive: str
    wld: str
    animation: str
    measured: Mapping[str, Any]
    observed: Optional[Mapping[str, Any]]
    placed: Mapping[str, int]
    textures: Tuple[Mapping[str, Any], ...]
    tags: Tags
    #: The open-ground screen (``scripts/prop_catalogue.py screen``, room-decor task 20): True
    #: when the wilderness Footprint gate takes the model on open ground at the scale placement
    #: gives it, False when it doesn't, None when unscreened (wall, ceiling, skeletal). Only
    #: True models stand at a Site.
    open_ground: Optional[bool] = None
    #: Which side of a wall model faces its wall (``scripts/prop_catalogue.py wallside``,
    #: room-decor task 13): ``side`` (``-x``, ``+x``, ``-y`` or ``+y`` of the model's own
    #: frame), ``n`` stock wall placements it was measured on, their ``share`` agreeing,
    #: stock's ``standoff`` (origin off the wall, p50) and the model's own ``back`` (its reach
    #: from the origin to that side), both model units. None for models that aren't wall Mounts.
    wall_side: Optional[Mapping[str, Any]] = None
    #: A floor or raised model's plan as the room gate reads it (``scripts/prop_catalogue.py
    #: outline``, room-decor task 23): the hull of its collidable triangles' plan, model units,
    #: about the middle of its plan (where placement centres it), counter-clockwise. None when
    #: unmeasured (wall, ceiling, skeletal) or when nothing of it collides.
    outline: Optional[Tuple[Tuple[float, float], ...]] = None
    #: How stock hangs a ceiling model (``scripts/prop_catalogue.py hang``, step 348): ``n``
    #: stock placements hanging from a ceiling, and the ``share`` of them stock turns upside
    #: down (a model drawn standing, like POECRYST503's crystals on their base). None for
    #: models that aren't ceiling Mounts.
    hang: Optional[Mapping[str, Any]] = None
    #: Whether stock stands a floor model floor to ceiling (``hang``, step 348): ``n`` upright
    #: stock placements on a floor, and the ``share`` of them whose top reaches the ceiling
    #: (WARRENSTALAG200, a dripstone column). None for models not measured.
    column: Optional[Mapping[str, Any]] = None
    #: Which side of a floor model is its front (``scripts/prop_catalogue.py front``, step 349):
    #: ``side`` (``-x``, ``+x``, ``-y`` or ``+y`` of the model's own frame), read from stock's
    #: placements by a wall (the side away from it; ``n`` of them, their ``share`` agreeing) or,
    #: where those don't settle it, from where a seat's back stands (``by``: ``wall`` or
    #: ``mesh``). None: unmeasured, its front is +x (step 10's decision 10).
    front: Optional[Mapping[str, Any]] = None
    #: Where its pack stands among the packs the catalogue was made of, 0 first: placement
    #: takes a later pack's model only where no earlier pack's will do
    #: (``placement._Chooser``).
    rank: int = 0

    @property
    def placed_total(self) -> int:
        return sum(self.placed.values())


@dataclass(frozen=True)
class Catalogue:
    models: Mapping[str, Model]
    kinds: Mapping[str, str]
    sets: Tuple[str, ...]

    def usable(self) -> Dict[str, Model]:
        """The models that may enter builds (``use = "yes"``, Req 3.4: every pack model is)."""
        return {k: m for k, m in self.models.items() if m.tags.use == "yes"}

    def find(self, use: Optional[str] = "yes", **want: str) -> Dict[str, Model]:
        """Models whose Tags equal every ``want`` (``kind="table", set="gnoll"``); ``suits``
        matches when the model's suits hold it."""
        out = {}
        for k, m in self.models.items():
            if use is not None and m.tags.use != use:
                continue
            if all((v in m.tags.suits) if f == "suits" else getattr(m.tags, f) == v
                   for f, v in want.items()):
                out[k] = m
        return out


def from_pack(m) -> Model:
    """A pack's model (``packs.PackModel``, S-465) as placement reads a catalogue entry: the facts
    the catalogue measured and observed in stock zones, taken from the pack's manifest, its kind's
    rules (``rules/packs.toml``) and its mesh. It has no stock counts (``placed``), so each model
    of a kind is as likely as the next; its usual scale is 1 (the loader gives it its real size).
    Its looks are its manifest's own (``observed.looks``), not read from stock zones."""
    return Model(
        key=m.key, name=m.key, archive="", wld="", animation="static", placed={}, textures=(),
        measured={"w": m.width, "d": m.depth, "h": m.height, "below": m.below,
                  "walk_in": m.walk_in},
        observed={"scale": [m.least_scale, 1.0, 1.0], "foot": [m.sink] * 3,
                  "looks": list(m.looks), **({"over": [m.over] * 3} if m.over is not None else {})},
        tags=Tags(category=m.category, kind=m.kind, mount=m.mount, set=m.set, era="",
                  collision=m.collision, suits=(), use="yes", condition=m.condition),
        open_ground=not m.indoors if m.mount in ("floor", "raised") else None, outline=m.outline,
        wall_side={"side": m.wall_side, "back": m.back} if m.mount == "wall" else None,
        hang={"n": 1, "share": 1.0} if m.upside_down else None, front={"side": m.front},
        column={"n": 1, "share": 1.0, "points": list(m.points)} if m.column else None)


def of_packs(models, order: Tuple[str, ...] = ()) -> Catalogue:
    """The catalogue of packs' models (``packs.PackModel`` by key): each :func:`from_pack`, the
    kinds :data:`KINDS` and the packs' own, the Sets ``neutral`` and the ones the models name.
    ``order``: the packs' names, best first, which gives each model its ``rank`` (a model of a
    pack it leaves out ranks first, as all do with none)."""
    sets = sorted({m.set for m in models.values()} - {"neutral"})
    rank = {name: i for i, name in enumerate(order)}
    return Catalogue(models={k: replace(from_pack(m), rank=rank.get(k.split(".", 1)[0], 0))
                             for k, m in models.items()},
                     kinds={**KINDS, **{m.kind: m.category for m in models.values()}},
                     sets=("neutral", *sets))


@lru_cache(maxsize=1)
def shipped() -> Catalogue:
    """The committed fixture pack's catalogue (``packs/fixture``), read once: what placement takes
    when it is given none. A build reads the packs it is pointed at (``builder.shelf``)."""
    from packs import load
    return of_packs(load(FIXTURE_PACK).models)


#: A wall model's side to its wall, as the model-frame unit vector pointing at the wall.
WALL_SIDES = {"-x": (-1.0, 0.0), "+x": (1.0, 0.0), "-y": (0.0, -1.0), "+y": (0.0, 1.0)}
