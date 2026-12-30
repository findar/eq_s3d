"""
generators/semantics.py
------------------------
The content / semantic layer (Step 1 — single district).

Turns the geometric room graph into a *place*: each room is assigned a semantic
TYPE drawn from the zone's ARCHETYPE arc, coherent with the pacing graph
(role + graph_depth) that layout.py already computes. The archetype, together
with an inhabiting RACE (whose body height sizes the rooms) and an optional ELEMENTAL
TINT (lava/ice/water region + light overlay), is realised through the EXISTING
pipeline — shape/proportion bias, region volumes, lighting mood, elevation
character, and per-room material (palette) selection. No new art is placed;
props / spawns / boss are emitted as *suggestions* only (RoomSpec fields).

This is a graph-LABELLING step layered on top of _apply_pacing, not a new
geometry backend. It is deterministic given the layout's RNG, so "randomness is
a feature" holds (fresh seed → different assignment).

Design & sources: docs/RESEARCH.md "Content / semantic layer — dungeon theme
vocabulary & districts". The room-type vocabulary and archetypes are grounded in
real EQ dungeons (Sebilis, Guk, Najena, Cazic-Thule, Kael Drakkel, Permafrost)
but intentionally generalised to high-fantasy / real-world analogues.
"""

from __future__ import annotations

import colorsys
import math
import random
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Set, Tuple

from ai.themes import HOLDS as _THEME_HOLDS, themes as _theme_files
from core.ter import SHADER_ALPHA, SHADER_OPAQUE

from .zone_spec import DistrictSpec, ZoneSpec, RoomSpec, RegionSpec, LightSpec


# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RoomType:
    """
    A semantic room type and its deterministic realization rules.

      footprint   — multiplier on room width/depth (proportion bias, composed
                    with the pacing role scale).
      aspect      — >1 stretches the room along its longer axis (processional
                    halls); 1.0 keeps it square.
      ceiling     — multiplier on room height (ceiling mood).
      sink        — floor-height bias (negative = sunken, positive = raised),
                    consumed as an elevation-character hint. In units of the
                    pre-stock-scale human room (``SINK_PER_H`` turns it into H).
      light       — base light (r,g,b) 0-1 + intensity multiplier for the mood.
      region      — elemental region kind to flood the room with, or "".
      props       — set-dressing suggestions (data only).
      encounter   — encounter/spawn intent note (data only).
    """
    name: str
    footprint: float = 1.0
    aspect: float = 1.0
    ceiling: float = 1.0
    sink: float = 0.0
    light: Tuple[float, float, float] = (1.0, 0.55, 0.15)
    intensity: float = 1.0
    region: str = ""
    props: Tuple[str, ...] = ()
    encounter: str = ""


# Torch-orange is the dungeon baseline (matches layout._add_room_lights).
_WARM = (1.0, 0.55, 0.15)
_COLD = (0.45, 0.6, 0.85)
_FIRE = (1.0, 0.45, 0.12)
_ARCANE = (0.7, 0.45, 0.95)
_GREEN = (0.5, 0.75, 0.55)
# The cave Purpose's mood: blue-grey rock light, and a brighter crystal glow
# (cold with an arcane edge) in its climax.
_CAVE = (0.5, 0.58, 0.72)
_CRYSTAL = (0.6, 0.72, 1.0)

# The realizable room-type catalogue. Keyed by type name.
ROOM_TYPES: Dict[str, RoomType] = {
    # --- connective / neutral ---
    "entry_hall":    RoomType("entry_hall", footprint=1.1, ceiling=1.05, light=_WARM, intensity=1.0,
                              props=("entrance banners", "worn threshold"),
                              encounter="light guard presence"),
    "gatehouse":     RoomType("gatehouse", footprint=1.0, ceiling=1.0, light=_WARM, intensity=0.95,
                              props=("portcullis frame", "guard alcoves"),
                              encounter="gate sentries"),
    "passage":       RoomType("passage", footprint=0.85, ceiling=0.9, light=_WARM, intensity=0.7,
                              props=("sconces",), encounter="patrol"),
    "warren":        RoomType("warren", footprint=0.8, ceiling=0.8, light=_WARM, intensity=0.6,
                              props=("nest bedding", "bone litter", "food cache"),
                              encounter="swarming den creatures"),
    "guard_post":    RoomType("guard_post", footprint=0.9, ceiling=0.95, light=_WARM, intensity=0.85,
                              props=("weapon racks", "watch brazier"),
                              encounter="alert guards"),
    # --- martial ---
    "barracks":      RoomType("barracks", footprint=1.15, aspect=1.4, ceiling=0.95, light=_WARM, intensity=0.85,
                              props=("bunk rows", "foot lockers", "weapon racks"),
                              encounter="off-duty soldiers"),
    "armory":        RoomType("armory", footprint=1.0, ceiling=0.95, light=_WARM, intensity=0.8,
                              props=("weapon stands", "armor racks", "supply crates"),
                              encounter="quartermaster + guards"),
    "prison_cell":   RoomType("prison_cell", footprint=0.65, ceiling=0.8, light=_WARM, intensity=0.5,
                              props=("barred cells", "chains", "straw"),
                              encounter="jailers; captive NPCs"),
    "storeroom":     RoomType("storeroom", footprint=0.8, ceiling=0.85, light=_WARM, intensity=0.6,
                              props=("stacked crates", "barrels", "sacks"),
                              encounter="vermin; a lone watchman"),
    "battle_arena":  RoomType("battle_arena", footprint=1.6, ceiling=1.5, sink=-20.0, light=_WARM, intensity=1.0,
                              props=("sand floor", "spectator tiers", "weapon racks"),
                              encounter="champion duel; crowd of combatants"),
    # --- sacred / ritual ---
    "shrine":        RoomType("shrine", footprint=1.05, ceiling=1.15, light=_ARCANE, intensity=0.8,
                              props=("altar", "offering bowls", "candles"),
                              encounter="acolytes at prayer"),
    "sacrifice_chamber": RoomType("sacrifice_chamber", footprint=1.1, aspect=1.2, ceiling=1.2, sink=-10.0,
                              light=_ARCANE, intensity=0.75,
                              props=("blood altar", "restraint slab", "braziers"),
                              encounter="cultists mid-ritual"),
    "ritual_chamber": RoomType("ritual_chamber", footprint=1.3, aspect=1.2, ceiling=1.3,
                              light=_ARCANE, intensity=0.9,
                              props=("summoning circle", "ritual braziers", "raised dais"),
                              encounter="ritual in progress; boss"),
    "ossuary":       RoomType("ossuary", footprint=1.0, ceiling=0.9, light=_COLD, intensity=0.55,
                              props=("bone racks", "skull niches", "sarcophagi"),
                              encounter="risen dead"),
    # --- arcane ---
    "laboratory":    RoomType("laboratory", footprint=1.0, ceiling=1.0, light=_ARCANE, intensity=0.8,
                              props=("alchemy benches", "specimen jars", "arcane apparatus"),
                              encounter="apprentices; failed experiments"),
    "summoning_hall": RoomType("summoning_hall", footprint=1.25, ceiling=1.25, light=_ARCANE, intensity=0.85,
                              props=("binding circle", "rune pillars", "brazier ring"),
                              encounter="summoned guardians"),
    # --- earthen / industrial ---
    "forge":         RoomType("forge", footprint=1.1, ceiling=1.1, light=_FIRE, intensity=1.0, region="lava",
                              props=("great forge", "anvils", "slag channels"),
                              encounter="smiths; fire-tied guardian"),
    "collapsed_gallery": RoomType("collapsed_gallery", footprint=0.9, ceiling=0.8, sink=-15.0,
                              light=_WARM, intensity=0.55,
                              props=("rubble", "broken supports", "cave-in debris"),
                              encounter="scavengers in the ruin"),
    # --- water ---
    "flooded_gallery": RoomType("flooded_gallery", footprint=1.2, ceiling=1.05, sink=-25.0,
                              light=_COLD, intensity=0.6, region="water",
                              props=("waterline stains", "island platform", "submerged debris"),
                              encounter="amphibious dwellers"),
    "sump":          RoomType("sump", footprint=0.9, ceiling=0.85, sink=-30.0, light=_COLD, intensity=0.5,
                              region="water",
                              props=("standing water", "pump works", "slime"),
                              encounter="things that lurk in the water"),
    # --- climactic / terminal ---
    "throne":        RoomType("throne", footprint=1.6, aspect=1.5, ceiling=1.5, sink=8.0,
                              light=_WARM, intensity=1.0,
                              props=("raised throne dais", "banners", "honor guard"),
                              encounter="the ruler; boss"),
    "vault":         RoomType("vault", footprint=1.3, ceiling=1.4, sink=-20.0, light=_WARM, intensity=0.7,
                              props=("treasure hoard", "reinforced door", "ward runes"),
                              encounter="vault guardian; boss"),
    "inner_sanctum": RoomType("inner_sanctum", footprint=1.5, aspect=1.3, ceiling=1.5,
                              light=_ARCANE, intensity=0.95,
                              props=("central altar", "pillar ring", "focal idol"),
                              encounter="high priest / archon; boss"),
    "dragon_lair":   RoomType("dragon_lair", footprint=1.8, ceiling=1.6, sink=-10.0,
                              light=_COLD, intensity=0.85,
                              props=("hoard pile", "scorched/frozen floor", "bones"),
                              encounter="the dragon; boss"),
    # --- natural cave (the ``cave`` Purpose, step 21) ---
    "cave_mouth":    RoomType("cave_mouth", footprint=1.2, ceiling=0.85, light=_CAVE, intensity=0.75,
                              props=("daylight spill", "rock fall", "moss"),
                              encounter="cave dwellers at the threshold"),
    "cavern":        RoomType("cavern", footprint=1.35, ceiling=1.3, light=_CAVE, intensity=0.55,
                              props=("stalagmites", "dripstone columns", "boulders"),
                              encounter="cave beasts"),
    "grotto":        RoomType("grotto", footprint=0.75, ceiling=0.8, light=_CAVE, intensity=0.45,
                              props=("fungus clusters", "dripping water", "loose scree"),
                              encounter="a lurking den creature"),
    "crystal_grotto": RoomType("crystal_grotto", footprint=1.1, ceiling=1.3, light=_CRYSTAL, intensity=1.0,
                              props=("crystal clusters", "glowing geode", "mirror pool"),
                              encounter="crystal guardian; boss"),
}


@dataclass(frozen=True)
class Archetype:
    """
    A dungeon archetype: an ordered progression arc of room types plus
    role-specific overrides. The arc is sampled by graph depth so shallow rooms
    get early-arc types and deep rooms late-arc types.

      entrance_type — type for the entrance room.
      climax_type   — type for the climax/boss room.
      hub_type      — type for crossroads rooms.
      arc           — ordered mid types, shallow → deep, for standard/deadends.
      tint          — default elemental tint ("" = none).
    """
    name: str
    entrance_type: str
    climax_type: str
    hub_type: str
    arc: Tuple[str, ...]
    tint: str = ""


def _purpose_tables():
    """``rules/rooms/purposes.toml``'s theme tables, read plainly at import: other modules read
    ``ARCHETYPES`` while ``ai`` is still importing, before the rule checker can load. Every
    use that matters checks the file in full through :func:`purposes`.

    With them, the file's ``default``: the theme a zone with no theme is built as, and whose
    table a theme with a file and no table takes. A file that names none, or one with no
    table, gives its first table's name: this read never refuses (``parse_purposes`` does)."""
    path = Path(__file__).resolve().parent.parent / "rules" / "rooms" / "purposes.toml"
    with open(path, "rb") as f:
        data = tomllib.load(f)
    tables = data.get("purposes", {})
    default = data.get("default")
    if not (isinstance(default, str) and default in tables):
        default = next(iter(tables), "")
    return tables, default


#: ``DEFAULT_ARCHETYPE``: the purposes file's ``default`` (step 481).
_PURPOSE_TABLES, DEFAULT_ARCHETYPE = _purpose_tables()

_PURPOSES = None


def purposes():
    """``rules/rooms/purposes.toml`` (rule design change 3): every Purpose's entrance, climax and
    hub types, arc, tint and kind map, and the ``[[purpose]]`` entries that change a kind's
    types by race, tag or theme. Read once."""
    global _PURPOSES
    if _PURPOSES is None:
        from generators.purposes import load_purposes
        _PURPOSES = load_purposes(room_types=tuple(ROOM_TYPES))
    return _PURPOSES


def _archetypes(tables: Mapping[str, Mapping], default: str, names: Sequence[str] = ()) -> Dict[str, Archetype]:
    """The file's tables as Archetypes, in the file's order; then each of ``names`` that has
    no table, in the order given: the ``default``'s Archetype under that name (step 481). A
    name that has a table keeps its own."""
    out = {
        name: Archetype(name, entrance_type=t.get("entrance", "passage"), climax_type=t.get("climax", "passage"),
                        hub_type=t.get("hub", "passage"), arc=tuple(t.get("arc", ())), tint=t.get("tint", ""))
        for name, t in tables.items()
    }
    for name in names:
        if name not in out:
            out[name] = replace(out[default], name=name)
    return out


#: Purpose -> its Archetype. Every table of the purposes file, then each theme that has a file
#: (``ai.themes``, by ``place``) and no table. Built here, in the module's body, so
#: ``generators.districts`` finds a setting's theme when it builds its pair tables.
ARCHETYPES: Dict[str, Archetype] = _archetypes(_PURPOSE_TABLES, DEFAULT_ARCHETYPE,
                                               [t.name for t in _theme_files()])


# ---------------------------------------------------------------------------
# Room kinds -> room types (graph layout engine; graph-layout Req 7.4)
#
# Rules set kinds, themes set types. A room grown by a rule set carries a kind
# (generators/topology/graph.py ROOM_KINDS); each theme maps it here to one or
# more of its room types. A kind with several types is sampled by graph depth
# like the archetype arc (shallow rooms take the first). ``entrance``, ``hub``
# and ``deep`` come from the archetype itself (entrance / hub / climax type: a
# fortress's deep end is its throne room); the rest are per theme. A kind a
# theme doesn't map (a set's own extra kind) falls back to the arc assignment,
# and the sidecar notes it (``unmapped_kinds``). Classic rooms carry no kind,
# so none of this touches them.
# ---------------------------------------------------------------------------

_THEME_KIND_TYPES: Dict[str, Dict[str, Tuple[str, ...]]] = {
    name: {k: tuple(v) for k, v in (t.get("kinds") or {}).items()} for name, t in _PURPOSE_TABLES.items()}


def kind_types(archetype: str, race: str = "", tags=(), element: str = "") -> Dict[str, Tuple[str, ...]]:
    """The theme's kind -> room types map (an unknown theme is the default's), with the
    ``[[purpose]]`` entries of ``rules/rooms/purposes.toml`` that hold for ``race``, ``tags``
    and ``element`` applied."""
    arch = ARCHETYPES.get((archetype or "").lower(), ARCHETYPES[DEFAULT_ARCHETYPE])
    return purposes().kind_types(arch.name, race=race if race != "default" else "",
                               tags=tags, element=element)


def _room_kind_types(theme: str, race: str, room: RoomSpec, element: str = "",
                     district_theme: str = "", base: Optional[Dict[str, Tuple[str, ...]]] = None):
    """A room's kind map: its theme's, changed by the ``[[purpose]]`` entries that hold for its
    race and tags (zone, District and its graph node's). ``base`` when no entry could apply."""
    if not purposes().entries and base is not None:
        return base
    from generators.tags import default_tags
    tags = default_tags().gather(theme=theme, race=race if race != "default" else "", element=element,
                                 district_theme=district_theme, own=getattr(room, "tags", ()) or ())
    return kind_types(theme, race, tags, element)


def unmapped_kinds(archetype: str, kinds) -> List[str]:
    """The room kinds in *kinds* the theme has no type for (sorted, unique)."""
    mapped = kind_types(archetype)
    return sorted({k for k in kinds if k and k not in mapped})


# ---------------------------------------------------------------------------
# Race-sized rooms (verticality step 7, Requirement 10; design "Race-sized
# rooms", finding 8). The ONE place a room-graph zone's rooms and corridors
# get their size, for both layout engines.
#
# Each race has a body height H: its default height in the client's
# racedata.txt (world units; the human is 6 u, the walk agent's player
# height). Every room's height and footprint side sit in a band of multiples
# of H, the same for every race (task 16 measured stock rooms against the race
# that lives in them; the user chose stock scale, 2026-11-04):
#
#   room height     [2.5 H, 10 H]   human 15-60 u, dragon 53-210 u
#   footprint side  [8 H, 26 H]     human 48-156 u, dragon 168-546 u
#
# A Size_Class picks a point in the class band (``ROOM_SIDE_BAND``, 8-20 H;
# ``CLASS_POSITION``: tiny at the minimum, huge at the maximum),
# geometrically, so each class step is the same ratio. A room's height
# steps by the same ratio about its race's own centre (``ROOM_HEIGHT_CENTRE``,
# step 397: a medium human room 3 H, a gnoll's 5.5 H), inside the height
# band. The plan's Size
# control shifts that point (``SIZE_SHIFT``), still inside the band. Each
# room's footprint is then drawn round that side in stock's proportions
# (``room_footprint``; random placement task 11): small alcoves, long
# galleries and big halls up to ``ROOM_SIDE_LIMIT``'s 26 H (stock's p95 is
# 24-26 H; a human's 156 u is still under a dragon's 168 u minimum). Corridors are a fixed multiple of H (stock corridors are
# 12-28 u for humans, about 2-5 H wide). The measured whole-zone floor area no
# longer sizes room-graph rooms; a zone's total size follows from its room
# count and its rooms' classes.
# ---------------------------------------------------------------------------

#: Body height H (u) per race: racedata.txt's default height (finding 8).
RACE_HEIGHT: Dict[str, float] = {
    "default": 6.0,     # human (HUM); the walk agent's 6 u player
    "goblin": 6.0,
    "froglok": 5.0,
    "kobold": 5.0,
    "lizardman": 6.0,
    "gnoll": 6.0,
    "sarnak": 9.0,
    "troll": 8.0,
    "ogre": 9.0,
    "giant": 22.0,      # frost giant (Kael Drakkel)
    "dragon": 21.0,     # DRA (Nagafen, Veeshan's Peak)
}
DEFAULT_RACE_HEIGHT = RACE_HEIGHT["default"]

#: A race's hall length default (district races step 31, archive decisions 2-3): what
#: a District carrying that race of its own multiplies the plan's Hall length by
#: (``layout.LayoutGenerator``; Requirement 5). No race carries one (hall lengths step
#: 393, archive decision 2): giants had 3.0, provisional, from one zone (Kael, an outdoor
#: city, measured with a chamber split scaled to the giant's H). It ran a giant District's
#: halls at 20 H door to door (p50) where a giant zone's run 7-8 H and stock dungeons'
#: halls 15 H, and the user read them as long strips (P-7-174).
RACE_HALL_LENGTH: Dict[str, float] = {}


def race_hall_length(race: str) -> float:
    """The hall length default of a District carrying *race* (1: none)."""
    return RACE_HALL_LENGTH.get((race or "").lower(), 1.0)

#: Room height band and the Size_Classes' side band, as multiples of H.
ROOM_HEIGHT_BAND: Tuple[float, float] = (2.5, 10.0)
ROOM_SIDE_BAND: Tuple[float, float] = (8.0, 20.0)
#: Every room's footprint side (width and depth), as multiples of H: the
#: class band with its top opened for stock's big halls (``room_bands``).
ROOM_SIDE_LIMIT: Tuple[float, float] = (ROOM_SIDE_BAND[0], 26.0)

#: Size_Class -> position in the bands (0 the minimum, 1 the maximum).
CLASS_POSITION: Dict[str, float] = {
    "tiny": 0.0, "small": 0.25, "medium": 0.5, "large": 0.75, "huge": 1.0,
}
#: The plan's Size control: a shift of every room's band position (clamped
#: to the band, so a race's rooms stay its own).
SIZE_SHIFT: Dict[str, float] = {
    "small": -0.125, "medium": 0.0, "large": 0.125, "huge": 0.25,
}

#: Corridor width and height, as multiples of H: 3 H wide (18 u for a human,
#: inside stock's 12-28 u) and as tall as the lowest room (2.5 H, 15 u: over
#: the 6 u player and never above a room's ceiling at a doorway).
CORRIDOR_WIDTH_H = 3.0
CORRIDOR_HEIGHT_H = ROOM_HEIGHT_BAND[0]
#: The corridor band V11 checks (multiples of H; stock 2-5 H wide).
CORRIDOR_WIDTH_BAND: Tuple[float, float] = (2.0, 5.0)
CORRIDOR_HEIGHT_BAND: Tuple[float, float] = ROOM_HEIGHT_BAND

#: A room type's floor sink/raise (``RoomType.sink``) is in units of a human
#: room as it was before stock scale (121 u, 20 H); this turns it into H.
#: A -30 u sump sinks 1.25 H (7.5 u for a human, 27.5 u for a giant).
SINK_PER_H = 1.0 / 24.0


def body_height(race: str) -> float:
    """The race's body height H in world units (the default race: a human)."""
    return RACE_HEIGHT.get((race or "default").lower(), DEFAULT_RACE_HEIGHT)


def room_race(spec: ZoneSpec, room: RoomSpec) -> str:
    """The race that sizes everything in *room* (district races Req 4): its
    District's own race, else the zone's (``spec.dungeon_race``, returned as it
    is, so a zone whose Districts carry no race reads exactly what it did)."""
    for d in spec.districts or ():
        if d.id == room.district:
            return d.race or spec.dungeon_race
    return spec.dungeon_race


def corridor_race(spec: ZoneSpec, cor, rooms: Optional[Dict[str, RoomSpec]] = None) -> str:
    """The race that sizes *cor*: the smaller (by H) of its two rooms' races,
    as the layout sizes it (a goblin hole into a giant hall); the zone's when
    neither end is a room of the spec."""
    if rooms is None:
        rooms = {r.id: r for r in spec.rooms}
    races = [room_race(spec, rooms[i]) for i in (cor.from_room, cor.to_room) if i in rooms]
    if not races:
        return spec.dungeon_race
    return min(races, key=body_height)


def race_scale(race: str) -> float:
    """H over a human's: what the topology rules' ``race_scale`` condition
    reads (``great_hall`` at >= 1.4: sarnak, ogres, giants, dragons)."""
    return body_height(race) / DEFAULT_RACE_HEIGHT


#: How a builder's textures grow with its body (S-315 design "The rule", from stock's
#: brick courses: giant and dragon 8.1 u against a human's 3.0 u): the UV density of
#: every room-graph material is the theme's times ``texture_scale`` of its race.
TEXTURE_SCALE_EXP = 0.75
#: The ``race_scale`` from which the library takes the pack's big-motif variant of a
#: small-motif texture (``textures.library.LARGE``): the ``great_hall`` threshold.
LARGE_MOTIF_SCALE = 1.4


def texture_scale(race: str) -> float:
    """World units per texture repeat, as a multiple of a human's, for surfaces *race*
    built: ``max(1, (H / 6) ** 0.75)`` (giant 2.65, dragon 2.56, ogre 1.36, troll 1.24;
    small races clamp to 1: stock's dwarf and gnome bricks are human-sized)."""
    return max(1.0, race_scale(race) ** TEXTURE_SCALE_EXP)


def set_race(tex_set: str) -> str:
    """The race word a Texture_Set starts with (``giant`` of ``giant_fortress``), else ""
    (an un-raced set: a city's, or a zone with no race)."""
    word = (tex_set or "").split("_", 1)[0]
    return word if word in RACE_HEIGHT and word != "default" else ""


def race_material(spec: ZoneSpec, name: str, race: str) -> str:
    """Room-graph material *name* (``<set>_<surface>``) for surfaces *race* built: the
    same look under *race*'s word, or the zone's where *race* scales as the zone's race does
    (``giant_fortress_wall`` for a goblin in an un-raced zone: ``fortress_wall``), added to ``spec.materials`` at *name*'s shader, colour and
    description when it isn't there. *name* itself where the two scale alike
    (``texture_scale``), and for a city, whose sets carry no race."""
    tex_set, _, surface = name.rpartition("_")
    if spec.zone_type == "city" or not tex_set:
        return name
    have = set_race(tex_set) or spec.dungeon_race
    if texture_scale(race) == texture_scale(have):
        return name
    if texture_scale(race) == texture_scale(spec.dungeon_race):
        race = spec.dungeon_race          # the zone's name, as a District of it is named
    key = tex_set[len(set_race(tex_set)):].lstrip("_")
    out = material_name(texture_set(spec.zone_type, race, key), surface)
    if out not in spec.materials:
        src = spec.materials[name]
        spec.add_material(out, f"{out}.dds", shader=src.shader, color=src.color,
                          description=src.description)
    return out


def band_position(size: Optional[str], shift: float = 0.0) -> float:
    """A Size_Class's position in the bands, after the Size control's shift,
    clamped to [0, 1]. An unknown or missing class is medium."""
    t = CLASS_POSITION.get(size or "medium", CLASS_POSITION["medium"]) + shift
    return min(1.0, max(0.0, t))


def _band_at(band: Tuple[float, float], t: float, h: float) -> float:
    lo, hi = band
    return h * lo * (hi / lo) ** min(1.0, max(0.0, t))


def room_side(race: str, t: float) -> float:
    """Footprint side (u) at band position ``t`` for ``race``."""
    return _band_at(ROOM_SIDE_BAND, t, body_height(race))


#: Each race's room height centre, in H: what a medium room stands at (race height and
#: finish step 397, S-397-Req-1; step 394 design, "Profile values (step 395)"): stock's
#: median room, raised to 3 H where stock is lower (the user, 2026-12-09: part way to
#: stock, about 3 H, then a look). The dragon keeps the band's geometric middle (5 H),
#: where every race stood before. A race not named takes the human's.
ROOM_HEIGHT_CENTRE: Dict[str, float] = {
    "default": 3.0, "goblin": 3.0, "gnoll": 5.5, "kobold": 3.7, "troll": 4.6, "ogre": 4.6,
    "froglok": 3.3, "lizardman": 3.0, "sarnak": 4.4, "giant": 6.5, "dragon": 5.0,
}
#: How far one band position moves a room's height: the band's own ratio (10 H / 2.5 H),
#: so each Size_Class step is the same x1.41 it always was, now about the race's centre.
ROOM_HEIGHT_RATIO = ROOM_HEIGHT_BAND[1] / ROOM_HEIGHT_BAND[0]


#: Each race's size mix (size mix and door places step 401, S-401-Req-1; step 394 design,
#: "Profile values (step 395)", field 2): stock's biggest room's area over its median
#: room's. A raced zone's huge room is its great hall, at the footprint band's top
#: (``ROOM_SIDE_LIMIT``, 26 H; Oggok's is 50 H across) and drawn at full size
#: (``room_footprint``); the classes under it sink toward the band's floor until a medium
#: room is the mix under it in area (``class_side``) and draw without the upward tail
#: (``class_spread``): a few great halls and many small rooms. They sink no further than
#: ``SIZE_MIX_DEPTH`` (a medium room 9.2 H: stock's p10 room is 9 H). A built floor's whole
#: tiles (S-311) round the rest. Together they hold our zones' mix near 3-5 where stock's
#: runs 4-19. A race not named (no race: the human builder, whose zone is every un-raced
#: one; the dragon) keeps the class band and draw as they were (``room_side``).
SIZE_MIX: Dict[str, float] = {
    "goblin": 8.3, "gnoll": 4.5, "kobold": 4.5, "troll": 15.5, "ogre": 15.5,
    "froglok": 7.7, "lizardman": 19.2, "sarnak": 5.0, "giant": 4.1,
}
#: How far a raced zone's classes under the great hall may sink: a medium room's side is
#: the band floor times (great hall / floor) ** (1 - SIZE_MIX_DEPTH) at most this deep.
SIZE_MIX_DEPTH = 0.875
#: Each race's share of doors within 0.2 of their wall's middle in stock (step 401,
#: S-401-Req-2; field 7; random places read 0.2), and the chance a door is drawn at its
#: wall's middle (``DOOR_MIDDLE``) that brings our builds' share nearest it, read off the
#: mesh by step 394's measure over seeds 1-20, moderate, 12 rooms. The rest are drawn off
#: the middle (``layout.LayoutGenerator._race_door_across``). Our builds read about 0.30
#: centred with every door off its middle (the reading counts openings that are no
#: corridor's door: room layouts and outlines split a chamber), so a race under that (the
#: giant's 0.17) draws none at the middle and stays near 0.3; one at today's share (the
#: sarnak's 0.47) keeps every door at it. A race not named keeps every door at its middle.
DOOR_CENTRED: Dict[str, float] = {
    "goblin": 0.30, "gnoll": 0.30, "kobold": 0.30, "troll": 0.37, "ogre": 0.37,
    "froglok": 0.30, "lizardman": 0.38, "sarnak": 0.47, "giant": 0.17,
}
DOOR_MIDDLE: Dict[str, float] = {
    "goblin": 0.2, "gnoll": 0.2, "kobold": 0.2, "troll": 0.7, "ogre": 0.7,
    "froglok": 0.2, "lizardman": 0.7, "sarnak": 1.0, "giant": 0.0,
}


#: Each race's doorway width at its room, in H (door width and ceiling step 406,
#: S-406-Req-1; step 394 design, "Profile values (step 395)", field 6): stock's median
#: doorway. Its corridor stays ``CORRIDOR_WIDTH_H`` wide; its mouth (``geometry.room_mouths``)
#: splays from the corridor out to this width on the room's wall plane, half the difference
#: each side, and the room's door is cut that wide (``geometry.room_doors``). A race not
#: named (no race: the human builder, whose zone is every un-raced one; the dragon) keeps
#: today's doors: a rough passage's mouth drawn in ``geometry.MOUTH_SPLAY``, any other square.
DOOR_WIDTH_H: Dict[str, float] = {
    "goblin": 4.7, "gnoll": 4.1, "kobold": 4.3, "troll": 4.7, "ogre": 4.7,
    "froglok": 4.5, "lizardman": 3.3, "sarnak": 5.0, "giant": 4.0,
}


def door_width_h(race: str) -> Optional[float]:
    """The race's doorway width in H (``DOOR_WIDTH_H``); None for a race with no row."""
    return DOOR_WIDTH_H.get((race or "").lower())


#: Each race's roof (door width and ceiling step 406, S-406-Req-2; step 394 design, "Profile
#: values (step 395)", field 9): ``flat`` keeps the wall style's own ceiling (stock's flat
#: races: their ceiling spread under 0.4 and under a quarter of rooms domed); ``varied`` draws
#: each room's ceiling fall from ``VARIED_FALL``, its rises and falls ``VARIED_SCALE_H`` apart
#: (stock's spread 0.4 or more); ``domed`` lifts
#: a share ``DOME_CHANCE`` of rooms over their middle by ``DOME_FALL`` of the room's height at
#: the walls (``outline.add_relief``'s ``dome``; stock's a quarter of rooms or more domed). A
#: race not named keeps the style's ceiling, as a flat race does.
CEILING: Dict[str, str] = {
    "goblin": "flat", "kobold": "flat", "lizardman": "flat",
    "gnoll": "varied", "froglok": "varied", "sarnak": "varied",
    "troll": "domed", "ogre": "domed", "giant": "domed",
}
#: A varied race's ceiling fall, over the room's height, and how far apart (in H) its rises
#: and falls are: rough's spacing, so a hewn room's roof moves within it too (headroom keeps
#: ``wall_styles.MIN_HEAD_H``).
VARIED_FALL: Tuple[float, float] = (0.75, 1.0)
VARIED_SCALE_H = 5.0
#: The share of a domed race's rooms drawn domed, and how far a dome's roof falls at the walls,
#: over the room's height.
DOME_CHANCE = 0.5
DOME_FALL: Tuple[float, float] = (0.4, 0.55)
#: The varied races whose roof falls in stock's shape (roof variety step 429, S-429-Req-1;
#: stock Upper Guk and Chardok measured in the step 429 commit): highest near the room's
#: middle, falling smoothly to its ends and leaning to one side (``outline.shaped_fall``), by
#: a share of the room's height drawn from this band (headroom still keeps
#: ``wall_styles.MIN_HEAD_H``, which stops most of a sarnak's falls first). A varied race not
#: named (gnoll) keeps the noise's fall.
SHAPED_FALL: Dict[str, Tuple[float, float]] = {
    "froglok": (0.45, 0.6), "sarnak": (0.9, 1.0),
}


def ceiling_profile(race: str) -> str:
    """The race's roof (``CEILING``): ``flat``, ``varied`` or ``domed``; ``flat`` with no row."""
    return CEILING.get((race or "").lower(), "flat")


def door_middle_chance(race: str) -> float:
    """The chance a door of *race*'s is drawn at its wall's middle (``DOOR_MIDDLE``; 1: a
    race with no profile row)."""
    return DOOR_MIDDLE.get((race or "").lower(), 1.0)


def class_spread(race: str, spread: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """The footprint draw's spread (``room_footprint``) for a Size_Class room of *race*'s:
    *spread* (the engine's) for a race with no ``SIZE_MIX`` row; else its downward ln sd
    both ways and no offset, since a raced zone's great halls are its classes
    (``class_side``), not the draw's long upward tail: its many small rooms stay small."""
    if (race or "").lower() not in SIZE_MIX:
        return spread
    return (spread[0], spread[0], 0.0)


def class_side(size: Optional[str], race: str, shift: float = 0.0) -> float:
    """Footprint side (u) of a Size_Class ``size`` room for ``race`` after the Size control's
    ``shift``: ``room_side`` at the class's band position for a race with no ``SIZE_MIX``
    row. Else a curve from the band's floor F (tiny) to the great hall G (huge, at the
    footprint band's top): ``F * (G / F) ** (position ** k)``, ``k`` putting a medium room at G over the mix's root
    in area (no deeper than ``SIZE_MIX_DEPTH``); the shift steps as it does in the class
    band; the side kept inside the footprint band (``ROOM_SIDE_LIMIT``)."""
    import math
    mix = SIZE_MIX.get((race or "").lower())
    if mix is None:
        return room_side(race, band_position(size, shift))
    lo, hi = ROOM_SIDE_BAND
    s0, s1 = ROOM_SIDE_LIMIT
    floor = s0
    hall = s1
    # (hall / floor) ** (2 * (1 - 0.5 ** k)) = mix: the medium's depth under the hall.
    depth = min(SIZE_MIX_DEPTH, math.log(mix) / (2.0 * math.log(hall / floor)))
    k = math.log(1.0 - depth) / math.log(0.5)
    pos = CLASS_POSITION.get(size or "medium", CLASS_POSITION["medium"])
    side = floor * (hall / floor) ** (pos ** k) * (hi / lo) ** shift
    return body_height(race) * min(s1, max(s0, side))


def room_height_centre(race: str) -> float:
    """The race's room height centre in H (``ROOM_HEIGHT_CENTRE``)."""
    return ROOM_HEIGHT_CENTRE.get((race or "default").lower(), ROOM_HEIGHT_CENTRE["default"])


def room_height(race: str, t: float) -> float:
    """Room height (u) at band position ``t`` for ``race``: the race's centre at the
    medium position (0.5), each class step the band's ratio to the quarter, kept inside
    ``ROOM_HEIGHT_BAND`` (a human's tiny and small rooms both stand at its 2.5 H floor)."""
    lo, hi = ROOM_HEIGHT_BAND
    t = min(1.0, max(0.0, t))
    k = room_height_centre(race) * ROOM_HEIGHT_RATIO ** (t - 0.5)
    return body_height(race) * min(hi, max(lo, k))


def room_bands(race: str) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """``((side_min, side_max), (height_min, height_max))`` in u."""
    h = body_height(race)
    return ((ROOM_SIDE_LIMIT[0] * h, ROOM_SIDE_LIMIT[1] * h),
            (ROOM_HEIGHT_BAND[0] * h, ROOM_HEIGHT_BAND[1] * h))


# ---------------------------------------------------------------------------
# Pillared rooms stand taller (step 436, S-436-Req-1). The user, 2026-12-12, of goblin warren
# seed 1 room_8: "room8 height is insufficient. if we have any kind of pillar we should have
# taller ceilings." A room's Features are stood in it last (``room_layouts.apply_features``),
# after its size and walls, so the lift comes then: its plain height (what the room had
# without the lift) is kept in its layout record, so dressing the room again starts from it
# and the walls' relief is drawn by it (``plain_height``).
# ---------------------------------------------------------------------------

#: A pillared room's height over the same room's without its pillars: one Size_Class step of
#: the height band (``ROOM_HEIGHT_RATIO`` to the quarter, x1.41), so a medium room with pillars
#: stands as a large one does. Stock gives no lift of its own: over 18 Classic-PoP dungeons
#: (``room_feature_survey``'s free-standing solids reaching 0.75 of their chamber's headroom,
#: ``race_size_survey``'s headroom p50) a pillared chamber's headroom over its zone's plain
#: chambers' is 0.4-1.7, median about 1 (step 436's commit), where stock's few pillars stand in
#: rooms already tall for other reasons; the user asked for the lift (2026-12-12).
PILLAR_LIFT = ROOM_HEIGHT_RATIO ** 0.25
#: A boulder reads as a pillar's stump when its top stands this share of the room's plain
#: height over the floor or higher (goblin warren seed 1 room_8's two boulders stood 0.64 of its
#: 15 u); under the lift it is a rock on the floor again (0.64 / 1.41 = 0.45).
STUMP_SHARE = 0.5


def plain_height(room: RoomSpec, record: Optional[Mapping]) -> float:
    """``room``'s height without its pillar lift: the height its layout record keeps
    (``record["pillar_lift"]``: ``[plain, lifted]``) while the room still stands at the lifted
    height; a room sized again since (a resize) by the same ratio; else its height."""
    kept = (record or {}).get("pillar_lift")
    if not kept:
        return room.height
    plain, lifted = kept
    return plain if room.height == lifted else room.height * plain / lifted


def pillared(room: RoomSpec, plain: float) -> bool:
    """Whether ``room`` stands a pillar: a pillar Feature, a plinth (it carries a statue or a
    centrepiece, so what stands on it reaches well over its own top: human fortress seed 1
    room_5's two plinths, 7.5 and 6 u in a 15 u room, read cramped, the user 2026-12-16), or a
    boulder whose top reaches ``STUMP_SHARE`` of the room's ``plain`` height (it reads as a
    pillar's stump)."""
    return any(f.kind in ("pillar", "plinth")
               or (f.kind == "boulder" and f.height >= STUMP_SHARE * plain)
               for f in room.features)


def _above_limit(spec: ZoneSpec, room: RoomSpec, top: float) -> float:
    """The highest ``room``'s ceiling may stand: a ``SLAB`` under every room over its footprint
    whose floor is at or over ``top`` (its ceiling now), and under every corridor leg over it
    there (a stair's upper leg, a Bridge, a hall on the Level above), so each keeps its slab
    (``topology.embed.SLAB``). A leg's floor is the route's (flat at either end's height, the
    climb on its carry leg: ``geometry.MeshBuilder._waypoint_zs``); a leg under the room's floor
    is left out, and one climbing past ``top`` over the footprint holds the ceiling where it is.
    The leg out of a door of this room is left out. A pool or a floor cut sunk under such a
    room's floor keeps ``LAVA_ROOM_CLEAR`` over the ceiling too (S-507): its bed was seated
    over this room as it stood then (``_below_limit``)."""
    from .geometry import MeshBuilder
    from .room_features import CUT_KINDS
    from .routing import corridor_route
    from .topology.embed import SLAB
    limit = float("inf")
    (x0, y0, _), (x1, y1, _) = room.bounds
    for r in spec.rooms:
        if r.id == room.id:
            continue
        (rx0, ry0, _), (rx1, ry1, _) = r.bounds
        if min(x1, rx1) <= max(x0, rx0) or min(y1, ry1) <= max(y0, ry0):
            continue
        if r.floor_z >= top - 1e-6:
            limit = min(limit, r.floor_z - SLAB)
    floors = {r.id: r.floor_z for r in spec.rooms}
    pits = [(p.room, p.rim, p.bed) for p in lava_pools(spec, strict=False)] if has_pools(spec) else []
    pits += [(r.id, f.plan, r.floor_z + f.height) for r in spec.rooms for f in r.features if f.kind in CUT_KINDS]
    for rid, rim, bed in pits:
        if rid == room.id or floors[rid] < top - 1e-6:
            continue
        xs, ys = [q[0] for q in rim], [q[1] for q in rim]
        if min(x1, max(xs)) > max(x0, min(xs)) and min(y1, max(ys)) > max(y0, min(ys)):
            limit = min(limit, max(top, bed - LAVA_ROOM_CLEAR))
    by_id = {r.id: r for r in spec.rooms}
    for c in spec.corridors:
        if c.from_room not in by_id or c.to_room not in by_id:
            continue
        try:
            route = corridor_route(c, by_id)
        except Exception:       # a corridor the router can't read: no lift under it
            return top
        pts = list(route.waypoints)
        zs, _carry = MeshBuilder._waypoint_zs(pts, None if route.carry < 0 else route.carry,
                                              c.from_z, c.to_z)
        legs = list(range(len(pts) - 1))
        if c.from_room == room.id:
            legs = legs[1:]
        if c.to_room == room.id:
            legs = legs[:-1]
        side = c.width / 2
        for k in legs:
            (ax, ay), (bx, by) = pts[k], pts[k + 1]
            cx0, cx1 = min(ax, bx) - side, max(ax, bx) + side
            cy0, cy1 = min(ay, by) - side, max(ay, by) + side
            if not (min(x1, cx1) > max(x0, cx0) and min(y1, cy1) > max(y0, cy0)):
                continue
            lo, hi = min(zs[k], zs[k + 1]), max(zs[k], zs[k + 1])
            if hi + c.height <= room.floor_z + 1e-6:
                continue                        # under the room
            limit = min(limit, lo - SLAB if lo >= top - 1e-6 else top)
    return limit


def pillar_lift(spec: ZoneSpec, room: RoomSpec, plain: float) -> float:
    """How far (u) ``room``, ``plain`` tall without a lift, stands taller for its pillars
    (S-436-Req-1): to ``PILLAR_LIFT`` times ``plain``, no higher than its race's band
    (``ROOM_HEIGHT_BAND``) or a ``SLAB`` under what stands over it (``_above_limit``). None
    in an outdoor dungeon, whose rooms stand as high as the hill's cover allows."""
    if spec.zone_type == "outdoor_dungeon" or not pillared(room, plain):
        return 0.0
    want = min(plain * PILLAR_LIFT, ROOM_HEIGHT_BAND[1] * body_height(room_race(spec, room)))
    top = room.floor_z + plain
    return max(0.0, min(room.floor_z + want, _above_limit(spec, room, top)) - top)


def retype_ceiling(spec: ZoneSpec, room: RoomSpec, was: str) -> None:
    """``room``'s height once its type changed from ``was`` to its ``semantic_type`` after it
    was built (S-459 task 6: the climax moved to the far end, ``layout._climax_to_far_end``,
    takes the boss room's type): the type's ceiling mood (``RoomType.ceiling``, which
    ``_apply_shape`` multiplied in) goes with the type, so a climax moved onto a low-ceilinged
    room stands as tall as the boss room's type stands it, and the room it left no taller than
    its new type's. Kept inside its race's band; raised no higher than a ``SLAB`` under what
    stands over it (``_above_limit``), lowered no lower than the tallest corridor into it.
    None in an outdoor dungeon, whose rooms stand as high as the hill's cover allows, nor in
    an unthemed zone (no type to trade)."""
    if spec.zone_type == "outdoor_dungeon" or not was or not room.semantic_type:
        return
    old = ROOM_TYPES.get(was, ROOM_TYPES["passage"]).ceiling
    new = ROOM_TYPES.get(room.semantic_type, ROOM_TYPES["passage"]).ceiling
    if old == new:
        return
    h = body_height(room_race(spec, room))
    want = room.height * new / old
    if want > room.height:
        want = min(want, ROOM_HEIGHT_BAND[1] * h,
                   _above_limit(spec, room, room.floor_z + room.height) - room.floor_z)
        room.height = max(room.height, want)
        return
    doors = [c.height + max(0.0, (c.from_z if c.from_room == room.id else c.to_z) - room.floor_z)
             for c in spec.corridors if room.id in (c.from_room, c.to_room)]
    room.height = min(room.height, max(want, ROOM_HEIGHT_BAND[0] * h, *doors))


# ---------------------------------------------------------------------------
# Room footprints in stock's proportions (random placement task 11, Req 8)
#
# Stock chambers (48 zones; archive decision 5) agree across built, cave and
# enclosed-city zones: side over the zone's median side is p5/p25/p75/p95
# 0.66/0.84/1.30/2.1 (skewed: a long tail of big halls), aspect (long/short)
# p50 about 1.25, p90 1.8, a quarter of rooms over 1.5 and the odd hall at 3.
# ``room_footprint`` draws a room's side round its class side with a split
# log-normal (``spread``: the ln sd below and above) and its aspect from
# ``ASPECT_QUANTILES``. The engines' own spread (the graph engine's class
# mix, the classic engine's pacing roles) adds to the draw's, so each engine
# passes the share that brings its zones to stock's.
# ---------------------------------------------------------------------------

#: The aspect's quantile function, as (quantile, aspect) knots joined
#: linearly: p50 1.28 and p90 1.9 as drawn; the band's floor and top square a
#: few rooms, bringing zones to about stock's 1.25 and 1.8 (seeds 2000-2039).
ASPECT_QUANTILES: Tuple[Tuple[float, float], ...] = (
    (0.0, 1.0), (0.5, 1.28), (0.7, 1.5), (0.9, 1.9), (0.97, 2.4), (1.0, 3.3),
)


def draw_aspect(u: float) -> float:
    """The aspect at quantile ``u`` in [0, 1] (``ASPECT_QUANTILES``)."""
    pts = ASPECT_QUANTILES
    for (q0, a0), (q1, a1) in zip(pts, pts[1:]):
        if u <= q1:
            return a0 + (a1 - a0) * (u - q0) / (q1 - q0)
    return pts[-1][1]


def room_footprint(side: float, race: str, rng,
                   spread: Tuple[float, float, float]) -> Tuple[float, float]:
    """(width, depth) of a room round ``side`` (u) for ``race``: its side
    (sqrt of the area) times exp(c + z * sd), z a standard normal, sd
    ``spread[0]`` below the median and ``spread[1]`` above, and ``c``
    (``spread[2]``) the engine's offset that keeps its zones' median side
    where the classes put it (the skewed draw lifts a zone's); its aspect from
    ``draw_aspect``, the long axis along x or y at even odds. Both axes stay
    in the race's footprint band: a short side under the band's floor is
    raised to it and the room keeps its aspect (a small room is a little
    bigger, not squarer), the long side up to the band's top.

    Three rng draws: the side's normal, the aspect's quantile, the axis.
    """
    import math
    (s0, s1), _h = room_bands(race)
    z = rng.gauss(0.0, 1.0)
    a = draw_aspect(rng.random())
    along_x = rng.random() < 0.5
    sd = spread[0] if z < 0 else spread[1]
    if side >= s1 - 1e-6:
        # A raced zone's great hall at the band's top (``class_side``, step 401): drawn at
        # full size, its long side the band's top, half its drawn aspect in log (a hall,
        # not a gallery).
        long_, short = s1, max(s0, s1 / math.sqrt(a))
        return (long_, short) if along_x else (short, long_)
    area = (side * math.exp(spread[2] + z * sd)) ** 2
    short = max(s0, math.sqrt(area / a))
    long_ = min(s1, short * a)
    short = min(short, long_)
    return (long_, short) if along_x else (short, long_)


def corridor_size(race: str) -> Tuple[float, float]:
    """``(width, height)`` of the race's corridors, in u."""
    h = body_height(race)
    return CORRIDOR_WIDTH_H * h, CORRIDOR_HEIGHT_H * h


def cap_footprint(room: RoomSpec, side: float, aspect: float) -> None:
    """Shrink ``room``'s footprint, about its centre, to sides of at most
    ``side`` and a long/short ratio of at most ``aspect`` (the long side
    gives way); a room already inside both is left alone."""
    long_, short = max(room.width, room.depth), min(room.width, room.depth)
    long_ = min(long_, side)
    short = min(short, long_)
    long_ = min(long_, short * aspect)
    if room.width >= room.depth:
        room.width, room.depth = long_, short
    else:
        room.width, room.depth = short, long_


def fit_to_band(room: RoomSpec, race: str) -> None:
    """Clamp ``room``'s width, depth and height into ``race``'s bands. The
    last step of sizing: the role and room-type biases (and the classic
    engine's gaussian spread) can push a room past either end."""
    (s0, s1), (h0, h1) = room_bands(race)
    room.width = min(s1, max(s0, room.width))
    room.depth = min(s1, max(s0, room.depth))
    room.height = min(h1, max(h0, room.height))


# Elemental tint → (region kind, light tint rgb, light intensity mult). The
# region kind maps to the existing RegionSpec kinds (water→AWT_, lava→ALV_,
# ice→AWT_ treated as water by the client but tinted cold here).
_TINTS: Dict[str, Tuple[str, Tuple[float, float, float], float]] = {
    "lava":  ("lava",  (1.0, 0.4, 0.1),  1.1),
    "ice":   ("water", (0.55, 0.7, 0.95), 0.85),
    "water": ("water", (0.45, 0.6, 0.85), 0.85),
}


# ---------------------------------------------------------------------------
# Assignment — graph labelling on top of the pacing graph
# ---------------------------------------------------------------------------

def label_rooms(spec: ZoneSpec,
                rooms: List[RoomSpec],
                rng: random.Random,
                archetype: str = "",
                race: str = "",
                tint: Optional[str] = None,
                overrides: Optional[Dict[str, str]] = None,
                districts: Optional[Sequence[DistrictSpec]] = None,
                dais_rooms: Optional[Set[str]] = None) -> None:
    """
    Phase 1 — assign each room a semantic type + theme and realise the parts
    that affect GEOMETRY (shape / proportion / ceiling / floor-height) plus the suggestion fields. Call AFTER _apply_pacing (rooms must have
    role + graph_depth) and BEFORE re-separate / elevation, so the biased shapes
    are resolved for overlaps and elevation builds on the sunk/raised floors.

    *rooms* is the working list (not yet appended to spec). Zone-level theme
    fields are recorded on *spec*.

    *archetype* selects the arc (defaults deterministically if unknown).
    *race* sizes the floor sink (its body height). *tint* overrides the archetype's
    default elemental tint ("" to force none; None to use the archetype default).
    *overrides* maps room.id → semantic_type for plan-driven assignment.

    *districts* (two or more, districts spec Req 2.2): each room takes its
    types from its own District's Purpose (``room.district`` -> the District
    with that id) by in-District depth; *archetype* is then unused and
    ``spec.dungeon_theme`` is District 0's Purpose. ``None`` or one District
    is the single-District path, unchanged.
    """
    if not rooms:
        return
    if districts is not None and len(districts) >= 2:
        _label_districted(spec, rooms, rng, districts, race, tint, overrides or {}, dais_rooms or set())
        return

    arch =ARCHETYPES.get((archetype or "").lower(), ARCHETYPES[DEFAULT_ARCHETYPE])
    effective_tint = arch.tint if tint is None else tint

    spec.dungeon_theme = arch.name
    spec.dungeon_race = (race or "default").lower()
    spec.elemental_tint = effective_tint

    overrides = overrides or {}
    max_depth = max((r.graph_depth for r in rooms), default=0)

    base_kmap = kind_types(arch.name)

    for r in rooms:
        kmap = _room_kind_types(arch.name, spec.dungeon_race, r, effective_tint, base=base_kmap)
        # Choose the semantic type: the plan's override wins, then the theme's
        # map of the room's kind (graph layouts), else the arc by role/depth.
        if r.id in overrides and overrides[r.id] in ROOM_TYPES:
            type_name = overrides[r.id]
        elif r.kind and r.kind in kmap:
            type_name = _pick_by_depth(kmap[r.kind], r, max_depth, rng)
            if r.id in (dais_rooms or ()):
                type_name = _dais_typed(kmap[r.kind], type_name, r.kind)
        else:
            type_name = _type_for_room(arch, r, max_depth, rng)
            if r.id in (dais_rooms or ()) and r.role not in ("entrance", "climax", "hub"):
                type_name = _dais_typed(arch.arc, type_name, r.kind)
        rt = ROOM_TYPES.get(type_name, ROOM_TYPES["passage"])

        r.semantic_type = type_name
        r.room_theme = arch.name
        # The boss room is the pacing climax (on a grown layout the engine
        # names the rules' deep end as the climax).
        r.boss = r.role == "climax"

        # Suggestion fields (data only — never placed geometry).
        r.prop_hints = list(rt.props)
        r.encounter_intent = rt.encounter

        # Realize shape / proportion / ceiling / elevation character + race.
        _apply_shape(r, rt, race)


def realize_semantics(spec: ZoneSpec, rng: random.Random,
                      districts: Optional[Sequence[DistrictSpec]] = None,
                      thresholds: Optional[Sequence[Tuple[int, int]]] = None) -> None:
    """
    Phase 2 — realise the parts that depend on final room geometry and on the
    spec being fully assembled: per-room material (palette) selection, elemental
    region volumes, and lighting mood. Call AFTER rooms (and their pacing
    lights, if any) are appended to the spec.

    *districts* defaults to ``spec.districts``. With two or more, each room
    takes its District's palette (variant included) and light mood, and each
    of *thresholds* (``(parent side, child side)`` indices into ``spec.rooms``,
    as ``Partition.thresholds``) gets ends that differ in material set and in
    light (districts spec Req 2.4, umbrella 23.5). With none or one District
    this is the single-District path, unchanged.
    """
    if not spec.rooms:
        return
    if districts is None:
        districts = spec.districts
    if len(districts) >= 2:
        _realize_districted(spec, districts, thresholds or ())
        return
    tint = spec.elemental_tint
    for room in spec.rooms:
        rt = ROOM_TYPES.get(room.semantic_type, ROOM_TYPES["passage"])
        _apply_materials(spec, room, rt, tint)
    _apply_tag_materials(spec)
    _apply_regions_and_lights(spec, tint)


def assign_semantics(spec: ZoneSpec,
                     edges: List[Tuple[int, int]],
                     rng: random.Random,
                     archetype: str = "",
                     race: str = "",
                     tint: Optional[str] = None,
                     overrides: Optional[Dict[str, str]] = None) -> None:
    """
    Convenience: run both phases against rooms already appended to *spec*. Used
    by callers (e.g. tests, hand-authored specs) that assemble the spec first.
    Note: shape bias runs here too, so overlaps/elevation are the caller's
    responsibility if called late.
    """
    label_rooms(spec, spec.rooms, rng, archetype=archetype, race=race,
                tint=tint, overrides=overrides)
    realize_semantics(spec, rng)


def _type_for_room(arch: Archetype, room: RoomSpec, max_depth: int,
                   rng: random.Random) -> str:
    """Pick a room type from the archetype arc, anchored by role + depth."""
    if room.role == "entrance":
        return arch.entrance_type
    if room.role == "climax":
        return arch.climax_type
    if room.role == "hub":
        return arch.hub_type

    # standard / deadend: sample the arc by normalised depth so shallow rooms
    # get early-arc types and deep rooms late-arc types. A small jitter keeps
    # neighbours from being identical without breaking the depth ordering.
    arc = arch.arc
    if not arc:
        return "passage"
    return _pick_by_depth(arc, room, max_depth, rng)


def _pick_by_depth(arc: Tuple[str, ...], room: RoomSpec, max_depth: int,
                   rng: random.Random) -> str:
    """One type of *arc* by the room's normalised graph depth, with a small
    jitter. A one-type arc draws nothing from *rng*."""
    return _pick_at(arc, room.graph_depth, max_depth, rng)


def _arc_at(arch: Archetype, depth: int, max_depth: int) -> str:
    """The archetype's arc type at a normalised depth, with no jitter (draws nothing)."""
    arc = arch.arc or ("passage",)
    frac = (depth / max_depth) if max_depth > 0 else 0.0
    return arc[int(round(frac * (len(arc) - 1)))]


def _pick_at(arc: Tuple[str, ...], depth: int, max_depth: int,
             rng: random.Random) -> str:
    """:func:`_pick_by_depth` at an explicit depth (a District's in-District depth)."""
    if len(arc) == 1:
        return arc[0]
    frac = (depth / max_depth) if max_depth > 0 else 0.0
    idx = int(round(frac * (len(arc) - 1)))
    jitter = rng.choice([-1, 0, 0, 1])
    idx = max(0, min(len(arc) - 1, idx + jitter))
    return arc[idx]


def _dais_typed(options: Sequence[str], picked: str, kind: Optional[str]) -> str:
    """The type a room the layout drew a dais room takes (S-427-Req-2): ``picked`` (the depth
    pick from ``options``) when its recipe puts up a dais (``room_layouts``: its type's, else
    its ``kind``'s), else the nearest of ``options`` to it whose recipe does (the deeper on a
    tie), else ``picked``. It draws nothing, so no other room's type moves. The layout drew the
    room for a dais at the odds its kind's types put one up (``room_layouts.dais_odds``), and
    sized it so: typed after, it would otherwise take a type with none about as often."""
    from .room_layouts import DAIS, load_layouts
    layouts = load_layouts()

    def has(t: str) -> bool:
        return any(a.kind == DAIS and a.chance > 0 for a in layouts.recipe_for(t, kind or "")[1])

    if has(picked) or picked not in options:
        return picked
    at = list(options).index(picked)
    best = sorted((abs(i - at), -i) for i, t in enumerate(options) if has(t))
    return options[-best[0][1]] if best else picked


#: The least step (u) from a passage's roof up to a room's that reads as a step.
ROOF_STEP_LEAST = 1.0


def _apply_shape(room: RoomSpec, rt: RoomType, race: str) -> None:
    """
    Compose the semantic-type shape bias with the pacing role scale already on
    the room. Keeps floors flat/walkable — only footprint, aspect, ceiling, and
    floor height change.

    A room grown by a rule set (it carries a ``kind``) has its footprint area
    from its Size_Class (graph-layout Req 6.1: rules own size), so the type
    keeps only its PROPORTION: the aspect pull is applied, then the
    footprint is renormalised to the area the room came with (the type's
    footprint multiplier drops out). Ceiling mood and floor sink still apply.

    The race is already in every room's size (both engines size rooms from
    the race's bands, step 7 task 17), so it is never applied here; the
    layout clamps the biased room back into the bands (``fit_to_band``). The
    floor sink is in H (``SINK_PER_H``), so a giant's sunken arena sinks
    proportionally. *race* is the room's (``room_race``: a District's own,
    else the zone's).
    """
    # Footprint + aspect: a processional room drawn squarer than its type's
    # aspect is pulled halfway (in log) toward it along its longer axis, its
    # area kept (random placement task 11: the footprint draw already gives
    # stock's aspects, so the type's hint weights it, not a stretch on top).
    fw = rt.footprint
    fd = rt.footprint
    have = max(room.width, room.depth) / max(1e-9, min(room.width, room.depth))
    if rt.aspect > have:
        k = (rt.aspect / have) ** 0.25
        if room.width >= room.depth:
            fw, fd = fw * k, fd / k
        else:
            fw, fd = fw / k, fd * k
    if room.kind:
        k = (fw * fd) ** -0.5
        fw *= k
        fd *= k

    room.width = room.width * fw
    room.depth = room.depth * fd
    room.height = room.height * rt.ceiling
    # A roof a hair over its passage's shows as a strip of wall across the ceiling
    # (S-493-Req-8): it is level with it instead. The passage is as tall as the lowest room.
    passage = corridor_size(race)[1]
    if passage < room.height < passage + ROOF_STEP_LEAST:
        room.height = passage

    # Elevation character: nudge the floor height (sunken/raised), in H. This
    # is a hint on the base floor_z; _assign_elevation still runs afterward
    # over the graph.
    if rt.sink:
        room.floor_z += rt.sink * SINK_PER_H * body_height(race)


def texture_set(zone_type: str, race: str = "", key: str = "") -> str:
    """The Texture_Set a room-graph material belongs to (placeholder textures
    spec Req 1.3-1.4): a dungeon's race (unless unset or ``default``) then the
    theme or tint *key*, or ``dungeon`` for shared surfaces; a city is ``city``,
    followed by the *key* for a themed room."""
    if zone_type == "city":
        words = ["city", key]
    else:
        race = "" if (race or "").lower() == "default" else race
        words = [race, key or zone_type or "dungeon"]
    return "_".join(w.lower() for w in words if w)


def material_name(tex_set: str, surface: str) -> str:
    """Material_Name ``<Texture_Set>_<Surface>``, e.g. ``gnoll_temple_wall``."""
    return f"{tex_set}_{surface}"


def _material_variant(spec: ZoneSpec, base: str, theme: str, tint: str) -> str:
    """Material_Name for a themed/tinted room surface, e.g. 'gnoll_temple_wall'."""
    key = tint if tint else theme
    return material_name(texture_set(spec.zone_type, spec.dungeon_race, key), base)


# Per-theme / per-tint palette deltas layered on the base dungeon palette.
# (r,g,b) 0-255 + a short texture-description hint. Zero new art: distinct
# material NAMES yield distinct procedural DDS keyed on name/colour/description.
# The values are the theme files' (``rules/themes/<name>.toml``, read by ``ai.themes``): a
# theme a folder of the setting ``EQ_S3D_THEMES`` adds is in the tables too.
def _file_palettes(hold: str) -> Dict[str, Dict[str, Tuple[Tuple[int, int, int], str]]]:
    """``{theme: {role: ((r, g, b), words)}}`` of the theme files whose colours hold in
    *hold* (``ai.themes.HOLDS``), in the files' ``place`` order. A theme with no colours
    is in no table."""
    return {t.name: {role: (tuple(c.rgb), c.words) for role, c in t.colours.items()}
            for t in _theme_files() if t.colours and t.colours_hold == hold}


_THEME_PALETTES: Dict[str, Dict[str, Tuple[Tuple[int, int, int], str]]] = (
    _file_palettes(_THEME_HOLDS[0]))
# Elemental tints override the archetype palette where present: a tint wears the colours
# of the theme whose file names it (``tint``).
_TINT_PALETTES: Dict[str, Dict[str, Tuple[Tuple[int, int, int], str]]] = {
    t.tint: _THEME_PALETTES[t.name] for t in _theme_files()
    if t.tint and t.name in _THEME_PALETTES
}


def _apply_materials(spec: ZoneSpec, room: RoomSpec, rt: RoomType, tint: str) -> None:
    """
    Point the room at themed floor/wall material variants, registering them in
    spec.materials on first use. Ceiling keeps the base (shared) material.
    """
    theme = spec.dungeon_theme
    palette = _TINT_PALETTES.get(tint) or _THEME_PALETTES.get(theme)
    if not palette:
        return  # no themed palette → keep base materials

    for base in ("floor", "wall"):
        if base not in palette:
            continue
        name = _material_variant(spec, base, theme, tint)
        if name not in spec.materials:
            color, desc = palette[base]
            spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE,
                              color=color, description=desc)
        if base == "floor":
            room.floor_material = name
        else:
            room.wall_material = name
    _apply_theme_ceiling(spec, room, theme, tint)


def _apply_theme_ceiling(spec: ZoneSpec, room: RoomSpec, theme: str, tint: str) -> None:
    """A theme whose recipe names a ceiling of its own (a temple's barrel vault,
    ``styles/texture_recipes.json``) roofs its rooms with it; any other keeps the
    base (shared) ceiling. Its colour is the recipe's own."""
    from .textures.recipes import resolve
    name = _material_variant(spec, "ceiling", theme, tint)
    recipe = resolve(name)
    if recipe is None or recipe.source != "theme" or recipe.family != "vault":
        return
    if name not in spec.materials:
        color = tuple(recipe.params.get("color") or (128, 120, 108))
        spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=color,
                          description=f"{theme} vaulted ceiling")
    room.ceiling_material = name


def _apply_tag_materials(spec: ZoneSpec) -> None:
    """A room's own tags' looks (``rules/materials/materials.toml``, ``generators.materials``)
    over its zone's or District's materials; a room with no tags of its own keeps them."""
    from generators.materials import apply_door_surrounds, apply_tag_materials
    apply_tag_materials(spec)
    apply_door_surrounds(spec)


def _apply_regions_and_lights(spec: ZoneSpec, tint: str) -> None:
    """
    Emit elemental region volumes for rooms whose type requests one, and re-tint
    each room's light to its semantic mood. Lighting replaces
    layout._add_room_lights' output for themed zones so the mood reflects the
    room type, not just depth.
    """
    tint_region, tint_rgb, tint_imult = _TINTS.get(tint, ("", None, 1.0))

    for i, room in enumerate(spec.rooms):
        rt = ROOM_TYPES.get(room.semantic_type, ROOM_TYPES["passage"])

        # --- region: a room whose type requests an elemental volume gets one. ---
        if rt.region:
            _add_room_region(spec, room, rt.region, i)

        # --- lighting mood: type base light × type intensity, fades a little
        #     with depth, overridden by the elemental tint where set. ---
        base_r, base_g, base_b = _room_light(room, rt)
        intensity = rt.intensity
        if tint_rgb is not None and rt.region:
            # Only rooms actually carrying the tint region take the tint light.
            base_r, base_g, base_b = tint_rgb
            intensity *= tint_imult
        fade = max(0.5, 1.0 - room.graph_depth * 0.05)
        intensity *= fade
        if room.role == "entrance":
            intensity = max(intensity, 0.95)

        lamp = (base_r * intensity, base_g * intensity, base_b * intensity)
        if spec.zone_type == "dungeon":
            lamp = soften_lamp(_clamp(lamp))
        _set_room_light(spec, room, i, *lamp)


#: How much of its colour a dungeon room's lamp loses: the owner's pick of 2026-12-26 from
#: five lights (step 504, letter b). The kind of room still shows in the hue, and more of the
#: theme's own stone does.
LAMP_COLOUR_LOSS = 0.5
#: How much red, green and blue each add to how bright a colour is to the eye.
_EYE_WEIGHTS = (0.2126, 0.7152, 0.0722)


def _eye_brightness(rgb: Sequence[float]) -> float:
    """How bright a colour (red, green, blue) is to the eye."""
    return sum(weight * channel for weight, channel in zip(_EYE_WEIGHTS, rgb))


def soften_lamp(rgb: Sequence[float]) -> Tuple[float, ...]:
    """A dungeon room's lamp colour *rgb* (each channel 0 to 1) with the hue it has, less
    colour by :data:`LAMP_COLOUR_LOSS`, and as bright to the eye as before. No channel of the
    result passes the brightest of *rgb*."""
    brightest = max(rgb)
    if brightest <= 0.0:
        return tuple(rgb)
    # Moving each channel toward the brightest keeps the hue but brightens the colour ...
    paler = tuple(channel + (brightest - channel) * LAMP_COLOUR_LOSS for channel in rgb)
    # ... so the whole of it is turned down again.
    turn_down = _eye_brightness(rgb) / _eye_brightness(paler)
    return tuple(channel * turn_down for channel in paler)


#: The themes whose rooms are never torch-lit: those whose file says ``torchlit = false``
#: (``rules/themes/<name>.toml``, read by ``ai.themes``; the cave).
_UNLIT_THEMES = frozenset(t.name for t in _theme_files() if not t.torchlit)


def _room_light(room: RoomSpec, rt: RoomType) -> Tuple[float, float, float]:
    """The room's base light: its Room_Type's, except that a room of a Purpose that is not
    torch-lit (``_UNLIT_THEMES``: a cave zone's room, or a cave District's) never is. A
    shared type there that lights ``_WARM`` (warren, collapsed_gallery, passage) takes
    ``_CAVE`` instead, at the type's own intensity (district-looks Requirement 3)."""
    if room.room_theme in _UNLIT_THEMES and rt.light == _WARM:
        return _CAVE
    return rt.light


#: How deep a flooded room's water stands over its floor, in H: about knee to waist on
#: the room's race (3.6 u for a human). Shallow on purpose: the water ends at each
#: doorway, where the corridor floor meets the room's floor, so a deep pool would show
#: a wall of water across the opening.
FLOOD_DEPTH_H = 0.6
#: How far the water region reaches below the floor, so feet on the floor are inside it.
FLOOD_FOOT = 2.0
#: The flooded room's visible water surface (``liquid_`` is a liquid surface class).
FLOOD_MATERIAL = "liquid_water"
FLOOD_COLOR = (58, 104, 128)


def flood_level(room: RoomSpec, spec: ZoneSpec) -> Optional[float]:
    """The water line of a room whose Room_Type floods it with water, else None. It is
    read from the room's floor as it stands, so the water follows a floor moved after
    the semantic pass (``settle_floods``, the mesh's water surface), and kept under every
    floor it touches (``flood_levels``, step 318): None when that leaves the room dry."""
    return flood_levels(spec).get(room.id)


#: A dry floor beside a flooded room stands at least this far over its water (u, step 318):
#: a door's floor the water stays under (a ledge), and the far end of a corridor the water
#: runs up (its shore inside the corridor).
FLOOD_FREEBOARD = 1.0
#: Water capped shallower than this over the room's floor (u) is no flood: the room is dry.
FLOOD_MIN_DEPTH = 1.0


def _floods(room: RoomSpec) -> bool:
    rt = ROOM_TYPES.get(room.semantic_type)
    return rt is not None and rt.region == "water"


def flood_levels(spec: ZoneSpec) -> Dict[str, float]:
    """Each flooded room's water line (room id -> line), kept under every floor it touches
    (step 318, S-318-Req-1; the user, 2026-12-06: "the water level should never be above any
    directly adjacent floor ... the entryway should either be some kind of water or a floor
    and the rest of the room significantly below it").

    A room's line starts at its race's depth (``_water_line``) and at each door
    (``geometry._corridor_openings``) the water is one of:

    * under the door's floor by ``FLOOD_FREEBOARD``: a ledge the room is entered from;
    * over it and under the corridor's far end by ``FLOOD_FREEBOARD``: entered by water, the
      mesh floods the corridor up to its shore (``geometry.corridor_water_line``);
    * over it with the corridor's far end also under water in a flooded room at the same
      line: the corridor joins two pools, flooded through.

    Each line is the highest at or under its start that fits every door, lowered together
    until they settle (a pool's partner may be lowered, or go dry); a room left under
    ``FLOOD_MIN_DEPTH`` of water is dry (left out)."""
    rooms = [r for r in spec.rooms if _floods(r)]
    if not rooms:
        return {}
    level = {r.id: _water_line(r, spec) for r in rooms}
    if not spec.corridors:
        return level
    from .geometry import _corridor_openings
    doors = {}
    for r in rooms:
        doors[r.id] = []
        for cor, end, *_rest, floor in _corridor_openings(r, spec):
            far = cor.to_z if end == "from" else cor.from_z
            other = cor.to_room if end == "from" else cor.from_room
            doors[r.id].append((floor, far, other))
    lift = FLOOD_FREEBOARD - 1e-9
    floor_of = {r.id: r.floor_z for r in rooms}
    for _ in range(4 * len(rooms) + 4):
        moved = False
        for rid in sorted(level):
            w0 = level[rid]

            def fits(w, rid=rid):
                for f, far, other in doors[rid]:
                    if w <= f - lift:
                        continue                        # a ledge
                    if f < w and far >= w + lift:
                        continue                        # entered by water up to a shore
                    if f < w and far < w and abs(level.get(other, math.inf) - w) < 1e-6:
                        continue                        # two pools joined at one line
                    return False
                return True

            lines = {w0} | {f - FLOOD_FREEBOARD for f, _far, _o in doors[rid]}                 | {far - FLOOD_FREEBOARD for _f, far, _o in doors[rid]}                 | {level[o] for _f, _far, o in doors[rid] if o in level}
            # The least line is under every door's floor (a ledge at each), so one fits.
            w = max(x for x in lines if x <= w0 + 1e-9 and fits(x))
            if w < floor_of[rid] + FLOOD_MIN_DEPTH:
                del level[rid]
                moved = True
            elif w < w0 - 1e-9:
                level[rid] = w
                moved = True
        if not moved:
            break
    return level


def _water_line(room: RoomSpec, spec: ZoneSpec) -> float:
    """The room's water line at its own race's depth (``room_race``: water in a goblin room of a
    giant zone is goblin deep; the zone's race when no District carries one)."""
    return room.floor_z + FLOOD_DEPTH_H * body_height(room_race(spec, room))


def _flood_region(region: RegionSpec, room: RoomSpec, level: float) -> None:
    """Fit a water region to the whole room, from just under its floor to the water line."""
    bottom = room.floor_z - FLOOD_FOOT
    region.center_x, region.center_y = room.center_x, room.center_y
    region.extent_x, region.extent_y = room.width / 2.0, room.depth / 2.0
    region.center_z = (bottom + level) / 2.0
    region.extent_z = (level - bottom) / 2.0


#: The steepest a corridor may slope once a flooded room sinks (rise / run): the layout's
#: ``max_grade``, under the walk gate's 40 degrees.
FLOOD_SINK_GRADE = 0.5


def sink_floods(spec: ZoneSpec) -> None:
    """Sink each flooded room that its doors meet too high for its water (step 318,
    S-318-Req-1: "a floor and the rest of the room significantly below it"). The Room_Type's
    sink (``RoomType.sink``) is a hint the elevation pass may undo, so a flooded room often
    sits level with its doors and its water would stand over them. Here the room and its
    corridors' ends at it go down by what its water needs: each door's corridor then runs down
    into the water from a floor ``FLOOD_FREEBOARD`` over it (entered by water,
    ``flood_levels``).

    A room sinks only when every door is a plain ramp (no stair, Bridge, drop, U-route, angled
    line or cave throat) that stays within ``FLOOD_SINK_GRADE`` on the leg carrying its rise, no
    Bridge crosses it, the sink is at most its type's own, and the room clears whatever lies below
    (``_below_limit``); a door into another flooded room at the same floor (two pools) asks
    for nothing. Else the room stays and ``flood_levels`` caps its water."""
    if not spec.corridors:
        return
    from .routing import corridor_route
    from .layout import slope_run
    by_id = {r.id: r for r in spec.rooms}
    for room in spec.rooms:
        rt = ROOM_TYPES.get(room.semantic_type)
        if rt is None or rt.region != "water" or rt.sink >= 0:
            continue
        if any(c.bridge == room.id for c in spec.corridors):
            continue
        h = body_height(room_race(spec, room))
        depth = _water_line(room, spec) - room.floor_z
        most = -rt.sink * SINK_PER_H * h
        doors = [(c, "from") for c in spec.corridors if c.from_room == room.id]             + [(c, "to") for c in spec.corridors if c.to_room == room.id]
        need = 0.0
        for cor, end in doors:
            far = cor.to_z if end == "from" else cor.from_z
            other = by_id.get(cor.to_room if end == "from" else cor.from_room)
            if other is not None and _floods(other) and abs(other.floor_z - room.floor_z) < 1e-6                     and abs(far - room.floor_z) < 1e-6:
                continue                                    # two pools at one floor
            need = max(need, room.floor_z + depth + FLOOD_FREEBOARD - far)
        if need <= 1e-6 or need > most + 1e-6:
            continue
        new = room.floor_z - need
        (x0, y0, _), (x1, y1, _) = room.bounds
        if new < _below_limit(spec, room, (x0, y0, x1, y1)):
            continue
        ok = True
        for cor, end in doors:
            # An angled corridor's line (``entry``) was graded on the floors as they stood.
            if cor.steps or cor.bridge or getattr(cor, "drop", 0) or cor.side or cor.entry \
                    or cor.from_room == cor.to_room:
                ok = False
                break
            route = corridor_route(cor, by_id)
            pts = list(route.waypoints)
            legs = [math.hypot(bx - ax, by - ay) for (ax, ay), (bx, by) in zip(pts, pts[1:])]
            if sum(legs) <= cor.width + 1e-6:
                ok = False                  # a cave's throat: its two rooms share one floor
                break
            # The run the rise slopes over as built, the one measure every grade cap takes
            # (``layout.slope_run``, step 260): a door's end stays flat to the wall plane
            # (step 351: the whole leg let a 22 u ramp rise 12.1 u).
            run = slope_run(route, cor.width)
            far = cor.to_z if end == "from" else cor.from_z
            if abs(far - new) > run * FLOOD_SINK_GRADE + 1e-6:
                ok = False
                break
        if not ok:
            continue
        top = room.floor_z + room.height
        for light in spec.lights:
            if x0 <= light.x <= x1 and y0 <= light.y <= y1 and room.floor_z <= light.z <= top:
                light.z -= need
        for cor, end in doors:
            if end == "from":
                cor.from_z = new
            else:
                cor.to_z = new
        room.floor_z = new


def settle_floods(spec: ZoneSpec) -> None:
    """Re-seat each flooded room's water region on the room's final floor. The layout
    moves floors after the semantic pass (the relax after a split, ``_fit_floors``);
    the water surface is built from the final floor, so the region follows it. The water
    stands over no door's floor (``flood_level``, step 318); a room whose doors leave it
    too little water is dry, its region dropped."""
    sink_floods(spec)
    flooded, dry = {}, set()
    levels = flood_levels(spec)
    for room in spec.rooms:
        key = (round(room.center_x, 3), round(room.center_y, 3))
        level = levels.get(room.id)
        if level is not None:
            flooded[key] = (room, level)
        elif _floods(room):
            dry.add(key)
    keep = []
    for region in spec.regions:
        key = (round(region.center_x, 3), round(region.center_y, 3))
        hit = flooded.get(key)
        if region.kind == "water" and hit is not None and not is_pool(region):
            _flood_region(region, *hit)
        elif region.kind == "water" and key in dry and region.id.startswith(("water_", MIRE_PREFIX)):
            continue
        keep.append(region)
    spec.regions[:] = keep
    settle_lava(spec)


def _add_flood_material(spec: ZoneSpec) -> None:
    if FLOOD_MATERIAL not in spec.materials:
        spec.add_material(FLOOD_MATERIAL, f"{FLOOD_MATERIAL}.dds", shader=SHADER_ALPHA,
                          color=FLOOD_COLOR, description="still dark cave water surface")


def _add_room_region(spec: ZoneSpec, room: RoomSpec, kind: str, idx: int) -> bool:
    """Flood the lower part of a room with an elemental region volume. Water fills the
    whole room to its water line and gets a visible surface (``FLOOD_MATERIAL``, built
    over the room's floor by the mesh). Lava is a pool sunk in the floor (``place_lava``,
    step 246); False when the room has no room for one. Other kinds keep a pool volume in
    the room's middle."""
    if kind == "water":
        # A sump's water may be slime (step 328): its flood's id says so (``MIRE_PREFIX``).
        slime = sump_slime(spec, room)
        region = RegionSpec(id=f"{MIRE_PREFIX if slime else kind + '_'}{idx}", kind=kind,
                            center_x=0.0, center_y=0.0, center_z=0.0)
        _flood_region(region, room, _water_line(room, spec))
        spec.regions.append(region)
        if slime:
            _add_slime_material(spec)
        else:
            _add_flood_material(spec)
        return True
    if kind == "lava":
        return place_lava(spec, room, f"lava_{idx}")
    ext_x = room.width * 0.38
    ext_y = room.depth * 0.38
    ext_z = max(8.0, room.height * 0.18)
    spec.regions.append(RegionSpec(
        id=f"{kind}_{idx}",
        kind=kind,
        center_x=room.center_x,
        center_y=room.center_y,
        center_z=room.floor_z + ext_z,
        extent_x=ext_x,
        extent_y=ext_y,
        extent_z=ext_z,
    ))
    return True


# ---------------------------------------------------------------------------
# Lava pools (step 246, S-246-Req-1; design: docs/pillars/P-5-look-and-feel/slices/
# S-246-lava-pools/design.md)
# ---------------------------------------------------------------------------
#
# A lava room's lava is a pit in its floor: a convex pool or channel, a passable lava sheet
# sunk under the floor, a solid bed under it and a vent cone for its source. Everything the
# mesh and the gate read comes back from its regions (``lava_pools``): boxes inside the
# pool from the bed up to the sheet, the lava's own volume as stock's are.

#: The lava sheet (``liquid_`` is a liquid surface class, so it may be passable).
LAVA_MATERIAL = "liquid_lava"
LAVA_COLOR = (226, 92, 24)
#: A channel's chance (stock's Classic dungeons: 15 channels of 33 pieces).
LAVA_CHANNEL_CHANCE = 0.45
LAVA_POOL_ASPECT = (1.0, 1.6)
LAVA_CHANNEL_ASPECT = (3.0, 4.5)
#: The share of the room's floor the pool aims for (stock p50 0.27 to 0.60, kept under it).
LAVA_SHARE = (0.25, 0.45)
#: The pool is never narrower than this, in H (stock's narrowest p10: 12 u).
LAVA_MIN_WIDTH_H = 2.0
LAVA_SHRINK = 0.85
#: The rim: this many points round the ellipse, each radius jittered this much.
LAVA_POINTS = 14
LAVA_JITTER = 0.12
#: The sheet this far under the floor, in H (stock: 10 to 24 u), and the bed under it.
LAVA_SURFACE_H = (1.5, 3.0)
LAVA_BED_H = 2.5
LAVA_MIN_SURFACE_H = 1.0
LAVA_MIN_BED_H = 1.0
#: The bed is at least this far under the floor (u): past the gate's room floor band
#: (``analyzer.traverse.FLOOR_Z_TOL``, 8 u), so it is no room's floor.
LAVA_MIN_DROP = 10.0
#: What lies under the pool keeps this clear of the bed: a room, a corridor (u).
LAVA_ROOM_CLEAR = 6.0
LAVA_CORRIDOR_CLEAR = 2.0
#: A quarter of the Core stays floor, so the gate's walk from the Core has a start.
LAVA_CORE_FREE = 0.25
#: The regions are strips this deep across the pool (u); its two end strips this deep.
LAVA_STRIP = 3.0
LAVA_STRIP_END = 1.0
#: The bank between the pool and the room's walls, in H: room to walk round behind it.
LAVA_BANK_H = 1.0
#: The way round the pool between the doors stays this far from the lava, in H: a
#: corridor's clear width (``room_layouts.SPINE_HALF_H``).
LAVA_WAY_H = 1.0
#: Candidate centres tried per size.
LAVA_TRIES = 40
#: The deepest a pool's regions reach under its room's floor (u), the tallest race's.
LAVA_DEEPEST = (LAVA_SURFACE_H[1] + LAVA_BED_H) * max(RACE_HEIGHT.values())


@dataclass(frozen=True)
class LavaPool:
    """One pool as its regions give it back: its ``stem`` (``lava_<n>``), its convex rim
    (counter-clockwise from above), the sheet's height, the bed's, and its room's id."""
    stem: str
    rim: Tuple[Tuple[float, float], ...]
    surface: float
    bed: float
    room: str
    kind: str = "lava"      # "water": a flooded room's sunk pool (``POOL_PREFIX``, step 318)
    form: str = "lava"      # its stem's prefix (``pool_form``): lava, fissure, pool, basin, slime


#: A water pool's regions (step 318): ``pool_<n>`` and ``pool_<n>_<k>``, kind ``water``,
#: laid like a lava pool's (``place_lava``).
POOL_PREFIX = "pool_"
#: A water pool's sheet stands this far under the room's floor (u): a ledge a swimmer climbs
#: out onto (the walk gate's swims take a lip within its 3 u step of the water line).
POOL_LEDGE = 2.0
#: Its bed this far under the sheet, in H (over a player's height: swum), at least
#: ``POOL_MIN_DEPTH`` u.
POOL_DEPTH_H = 1.5
POOL_MIN_DEPTH = 6.0
#: The share of the room's floor a water pool aims for: most of the room is the pool, the
#: floor round it the ledge at the doors and the way between them.
POOL_SHARE = (0.4, 0.6)
#: A water pool is as often a long channel as a lava one is.
POOL_CHANNEL_CHANCE = LAVA_CHANNEL_CHANCE
#: A water pool may be this narrow, in H (a lava pool's is ``LAVA_MIN_WIDTH_H``): a pool a
#: player swims across, kept where a wider one leaves no way between the doors.
POOL_MIN_WIDTH_H = 1.0

# The lava set (step 328 task 3, S-328-Req-3; S-320 design "The build"): a lavafall down a
# doorless wall into a forge's pool (mesh only, ``geometry._add_lavafall``), an island with a
# footbridge in a big pool (``lava_islands``), and a channel under a corridor's Bridge.
#: A forge pool's lavafall: this chance, where a doorless wall stands within this reach of the
#: rim (H), this wide along the wall (H).
LAVAFALL_CHANCE = 0.5
LAVAFALL_REACH_H = 2.0
LAVAFALL_WIDTH_H = (2.0, 4.0)
#: A pool's island: in these rooms of these themes, at this chance, in a pool this share of
#: the room's floor or more as built (the design's 0.35 is the share drawn; a built pool
#: shrinks to keep the ways, 0.05 to 0.27 of the floor, so this is about its upper half);
#: this across (H), with lava this wide round it (H) bar its footbridge, which is this wide
#: (H) and lands toward the doors.
ISLAND_ROOMS = ("forge", "vault")
ISLAND_THEMES = tuple(t.name for t in _theme_files() if t.islands)   # ``islands = true``
ISLAND_CHANCE = 0.3
ISLAND_SHARE = 0.15
ISLAND_ACROSS_H = (2.0, 3.5)
ISLAND_MOAT_H = 1.0
FOOTBRIDGE_H = 2.0
#: The footbridge is drawn this far past the rim (u), then cut at the rim, so it ends on the
#: floor's own edge; its deck is this thick (u).
FOOTBRIDGE_LAND = 1.0
FOOTBRIDGE_DECK = 1.0
#: A forge a corridor's Bridge crosses: this chance its pool is a channel under the deck.
CHANNEL_BRIDGE_CHANCE = 0.6
#: The channel shows past each side of the deck by this share of the slot's open margin (at
#: most an H), so it is seen from the deck (step 339); its half width is tried at these
#: multiples of the deck's and that (its rim's jitter can take some), and it is never
#: shorter than this many times its width.
CHANNEL_SHOW = 0.5
CHANNEL_UNDER_GROW = (1.25, 1.12, 1.0)
CHANNEL_UNDER_ASPECT = 2.0
#: It runs under at least this share of the slot's length.
CHANNEL_UNDER_SLOT = 0.6


# ---------------------------------------------------------------------------
# Pools of every kind (step 328, S-328-Req-1; design: docs/pillars/P-7-engaging/slices/
# S-320-floor-features/design.md "The build")
# ---------------------------------------------------------------------------
#
# Step 246's pool grows into a family of floor cuts, each read back from its regions. A
# pool's form is its stem's prefix: ``lava`` (step 246), ``fissure`` (a glowing crack, lava
# 1 u down on a bed 2 u down: a step, never a hole), ``pool`` (sunk water: a flooded room's,
# step 318, or a shrine's or a grotto's), ``basin`` (flush water, waded) and ``slime``
# (water drawn green, flush or sunk). The rates are ``FLOOR_POOLS``.

#: A flush water basin's regions (``basin_<n>``), a slime pool's (``slime_<n>``, kind water,
#: ``SLIME_MATERIAL``) and a glowing fissure's (``fissure_<n>``, kind lava).
BASIN_PREFIX = "basin_"
SLIME_PREFIX = "slime_"
FISSURE_PREFIX = "fissure_"
#: The water pools' stems: read as pools (``is_pool``), never as a room's flood.
WATER_POOL_PREFIXES = (POOL_PREFIX, BASIN_PREFIX, SLIME_PREFIX)
#: A sump's flood drawn as slime (``sump_slime``): its region's id (kind water, whole room).
MIRE_PREFIX = "mire_"
#: Slime's sheet (``liquid_`` is a liquid surface class, so it may be passable). Slime has
#: no EQG region of ours: it rides ``water``, so the player swims in it (S-320 open question).
SLIME_MATERIAL = "liquid_slime"
SLIME_COLOR = (92, 128, 36)

#: A flush pool's sheet (a basin's, a flush slime pool's) this far under the floor, in H
#: (stock: 1 u), and its bed, in H; each no deeper than its cap (u), so the bed is inside a
#: step (``analyzer.traverse`` ``max_step_up``, 3 u): the player wades in and steps out.
FLUSH_SHEET_H, FLUSH_SHEET_MAX = 0.15, 1.0
FLUSH_BED_H, FLUSH_BED_MAX = 0.5, 2.5
#: A glowing fissure's sheet and bed under the floor (u): a step, never a hole.
FISSURE_SHEET = 1.0
FISSURE_BED = 2.0
#: A fissure's width (u) and length (H); it shortens to fit, never under ``FISSURE_MIN_H``.
FISSURE_WIDTH = (1.5, 2.0)
FISSURE_LENGTH_H = (4.0, 8.0)
FISSURE_MIN_H = 3.0
#: Fissures in a room that takes them (``FLOOR_POOLS``).
FISSURE_COUNT = (1, 3)
# A fissure is a crack (step 339, S-339-Req-1; the user, 2026-12-07: "cracks would be good to
# be more naturally shaped like a crack vs a straight line"): a jagged line of straight pieces,
# each turning off the last, narrowing to both ends, now and then forked. Each piece is a
# convex pool of its own (its regions ``<stem>_<j>s<k>``, ``fissure_segment``), the hull of
# two squares at its ends, so every pool reader reads it as before; the pieces of one crack
# share its stem and overlap at their joints, where the mesh leaves out their inner sides.
#: A crack's pieces, and how far each turns off the last (degrees, either way).
FISSURE_SEGMENTS = (3, 5)
FISSURE_KINK = (15.0, 45.0)
#: A crack zigzags: the next turn goes back the other way this often.
FISSURE_ZIGZAG = 0.7
#: Its width at its two ends, a share of its widest (in its middle).
FISSURE_TAPER = 0.35
#: A fork: this chance, off an inner joint, this share of the crack's length, turned this far
#: off the crack (degrees), starting this share of the crack's width there.
FISSURE_FORK_CHANCE = 0.35
FISSURE_FORK_LENGTH = (0.25, 0.45)
FISSURE_FORK_ANGLE = (30.0, 60.0)
FISSURE_FORK_WIDTH = 0.7
#: The most region boxes a crack's pieces lay along their length, all told.
FISSURE_MAX_BOXES = 32
#: A giant's forge cuts its lava straight (the user, 2026-12-07: "straight line would be
#: interesting in a room a giant might be working with lava"): a channel of one width along a
#: wall's line, in these rooms of this race.
STRAIGHT_CUT_RACES = ("giant",)
STRAIGHT_CUT_ROOMS = ("forge",)
#: A feature pool's outline follows how its room is built (step 339, S-339-Req-2; the user,
#: 2026-12-07: "in more well shaped districts the basins would be uniformly shaped and less
#: well shaped would also carry that over (hand dug pit"): the room's wall style's form
#: (``room_layouts.FORM_OF_COMPLEX``, as its solids take). A built room's is regular, a
#: rectangle this often, else round on this many points; a rough room's an uneven dug pit, this
#: many points each this uneven; a hewn room's the jittered ellipse it always was.
BUILT_RECT_CHANCE = 0.6
BUILT_ROUND_POINTS = 16
DUG_POINTS = (7, 9)
DUG_JITTER = 0.3
#: A sunk slime pool's bed under its sheet, in H (stock 8 to 22 u).
SLIME_DEPTH_H = (1.5, 3.0)
#: A flush slime pool's chance over a sunk one (stock: 5 flush, 3 sunk).
SLIME_FLUSH_CHANCE = 0.6
#: A feature pool's size across (u, stock p10 to p90) and its narrowest, in H; never more
#: than ``FEATURE_POOL_SHARE`` of the room's floor.
FEATURE_POOL_SIZE = {"pool": (16.0, 48.0), "basin": (12.0, 30.0), "slime": (12.0, 37.0)}
FEATURE_POOL_MIN_H = {"pool": 2.0, "basin": 1.5, "slime": 1.5}
FEATURE_POOL_SHARE = 0.3
#: The themes whose collapsed galleries and caverns crack with lava (a lava District):
#: those whose file says ``lava = true`` (``rules/themes/<name>.toml``).
LAVA_DISTRICTS = tuple(t.name for t in _theme_files() if t.lava)


def _floor_pools(any_theme: Dict[str, Tuple[Tuple[str, float, Tuple[str, ...]], ...]]
                 ) -> Dict[str, Tuple[Tuple[str, float, Tuple[str, ...]], ...]]:
    """``any_theme``'s rows with each theme file's ``[[pools]]`` rows put in (the themes in
    their ``place`` order, a file's rows in its order): a row goes in its room type's list
    just before the first any-theme row of its form, or at the end when there is none, with
    the theme's name as its one theme."""
    out = {room: list(rows) for room, rows in any_theme.items()}
    for theme in _theme_files():
        for pool in theme.pools:
            rows = out.setdefault(pool.room, [])
            at = next((i for i, (form, _chance, themes) in enumerate(rows)
                       if form == pool.form and not themes), len(rows))
            rows.insert(at, (pool.form, pool.chance, (theme.name,)))
    return {room: tuple(rows) for room, rows in out.items()}


#: Floor features cut as pools (S-320 design "The features, their themes and rates"):
#: room type -> ((form, chance, themes), ...). An entry with themes holds only in them, and
#: comes before the same form's entry for any theme. A room takes at most one form besides
#: its Room_Type's own (a forge's lava). The chance scales with the Features control and
#: the room's ``structure`` Scale, as a ``rules/rooms/layouts.toml`` line's does. The rows
#: here hold in any theme, or in a lava one; a row that holds in one theme is a ``[[pools]]``
#: row of that theme's file (``_floor_pools``).
FLOOR_POOLS: Dict[str, Tuple[Tuple[str, float, Tuple[str, ...]], ...]] = _floor_pools({
    "forge":             (("fissure", 0.4, ()),),
    "collapsed_gallery": (("fissure", 0.4, LAVA_DISTRICTS),),
    "cavern":            (("fissure", 0.4, LAVA_DISTRICTS),),
    "shrine":            (("pool", 0.15, ()), ("basin", 0.15, ())),
    "inner_sanctum":     (("pool", 0.2, ()), ("basin", 0.2, ())),
    "grotto":            (("pool", 0.25, ()),),
    "crystal_grotto":    (("pool", 0.5, ()),),     # the mirror pool
    "warren":            (("slime", 0.1, ()),),
})
#: A sump's water is slime this often in the themes whose file says ``sump_slime = true``
#: (the sump's flood, or its pool).
SUMP_SLIME = (0.4, tuple(t.name for t in _theme_files() if t.sump_slime))


def pool_form(stem: str) -> str:
    """A pool's form, from its stem (``lava``, ``fissure``, ``pool``, ``basin``, ``slime``)."""
    return stem.split("_", 1)[0]


def pool_outline(spec: ZoneSpec, room: RoomSpec) -> Optional[str]:
    """The form a feature pool's outline takes in ``room`` (step 339): its wall style's
    (``room_layouts.FORM_OF_COMPLEX`` of its record's complex: ``square`` built, ``cut``
    hewn, ``rough``), or None when the room has no record."""
    from .room_layouts import FORM_OF_COMPLEX
    record = ((spec.layout or {}).get("rooms") or {}).get(room.id) or {}
    return FORM_OF_COMPLEX.get(record.get("complex"))


def is_pool(rg: RegionSpec) -> bool:
    """Whether region ``rg`` is a pool sunk in a room's floor: lava (step 246: a pool, a
    channel, a fissure) or a water pool (``WATER_POOL_PREFIXES``: step 318's, and step 328's
    basins and slime)."""
    return rg.kind == "lava" or (rg.kind == "water" and rg.id.startswith(WATER_POOL_PREFIXES))


def _theme_of(spec: ZoneSpec, room: RoomSpec) -> str:
    return room.room_theme or spec.dungeon_theme or ""


def sump_slime(spec: ZoneSpec, room: RoomSpec) -> bool:
    """Whether ``room``'s water is slime (``SUMP_SLIME``): a sump in a slimy theme, drawn
    from the zone's seed and the room, so every pass agrees."""
    chance, themes = SUMP_SLIME
    if room.semantic_type != "sump" or _theme_of(spec, room) not in themes:
        return False
    return random.Random(f"slime:{spec.seed}:{room.id}").random() < chance


def _add_slime_material(spec: ZoneSpec) -> None:
    if SLIME_MATERIAL not in spec.materials:
        spec.add_material(SLIME_MATERIAL, f"{SLIME_MATERIAL}.dds", shader=SHADER_ALPHA,
                          color=SLIME_COLOR, description="thick green slime, still and scummed")


def floor_pool_form(spec: ZoneSpec, room: RoomSpec, seed: int, density: str = "normal",
                    scale: int = 5) -> Optional[str]:
    """The floor feature pool ``room`` takes (``FLOOR_POOLS``), or None: one draw from the
    seed and the room over its forms' chances, each scaled by the Features control and the
    room's ``structure`` Scale (``scale``, 5 as written)."""
    from .room_layouts import AS_WRITTEN, DENSITIES
    options = FLOOR_POOLS.get(room.semantic_type)
    if not options:
        return None
    theme = _theme_of(spec, room)
    if spec.elemental_tint == "lava" and theme not in LAVA_DISTRICTS:
        theme_lava = True
    else:
        theme_lava = theme in LAVA_DISTRICTS
    k = DENSITIES.get(density, (1.0, 1.0))[0] * scale / AS_WRITTEN
    seen, total = set(), 0.0
    u = random.Random(f"floor:{seed}:{room.id}").random()
    for form, chance, themes in options:
        if form in seen:
            continue
        if themes and not (theme in themes or (themes == LAVA_DISTRICTS and theme_lava)):
            continue
        seen.add(form)
        total += min(1.0, chance * k)
        if u < min(total, 1.0):
            return form
    return None


def has_pools(spec: ZoneSpec) -> bool:
    """Whether any region in ``spec`` is a pool (``is_pool``)."""
    return any(is_pool(rg) for rg in spec.regions)


def lava_stem(region_id: str) -> str:
    """A lava region's pool: ``lava_<n>`` of ``lava_<n>`` or ``lava_<n>_<k>``."""
    return "_".join(region_id.split("_")[:2])


def _hull(points) -> List[Tuple[float, float]]:
    """The convex hull of plan points, counter-clockwise (monotone chain)."""
    pts = sorted(set((round(float(x), 6), round(float(y), 6)) for x, y in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: List[Tuple[float, float]] = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 1e-12:
            lower.pop()
        lower.append(p)
    upper: List[Tuple[float, float]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 1e-12:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _lava_groups(spec: ZoneSpec) -> Dict[str, List[RegionSpec]]:
    groups: Dict[str, List[RegionSpec]] = {}
    for rg in spec.regions:
        if is_pool(rg):
            groups.setdefault(lava_stem(rg.id), []).append(rg)
    return groups


def _host(spec: ZoneSpec, rim, top: float, strict: bool) -> Optional[RoomSpec]:
    """The room a pool lies in: its plan holds the rim's middle; strictly, the room with the
    nearest floor over the sheet, else the one with the nearest floor either way."""
    cx = sum(p[0] for p in rim) / len(rim)
    cy = sum(p[1] for p in rim) / len(rim)
    best, gap = None, None
    for r in spec.rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        if not (x0 <= cx <= x1 and y0 <= cy <= y1):
            continue
        d = r.floor_z - top
        if strict and d < -1e-6:
            continue
        d = d if strict else abs(d)
        if gap is None or d < gap:
            best, gap = r, d
    return best


def lava_pools(spec: ZoneSpec, strict: bool = True) -> List[LavaPool]:
    """Every lava pool in the spec, read from its regions: the rim is the convex hull of its
    boxes' plan corners, the sheet their top, the bed their bottom. A lava region that is
    not a pool sunk under a room's floor (a floor-up box from before step 246) is no pool.
    ``strict=False`` also finds a pool whose room's floor moved over or under it."""
    out = []
    for stem, group in _lava_groups(spec).items():
        # A crack's pieces (step 339) are a pool each, under the crack's one stem.
        pieces: Dict[int, List[RegionSpec]] = {}
        for b in group:
            pieces.setdefault(fissure_segment(b.id, stem), []).append(b)
        for _j, boxes in sorted(pieces.items()):
            corners = [(b.center_x + sx * b.extent_x, b.center_y + sy * b.extent_y)
                       for b in boxes for sx in (-1, 1) for sy in (-1, 1)]
            rim = _hull(corners)
            if len(rim) < 3:
                continue
            top = max(b.center_z + b.extent_z for b in boxes)
            bed = min(b.center_z - b.extent_z for b in boxes)
            room = _host(spec, rim, top, strict)
            if room is None:
                continue
            out.append(LavaPool(stem, tuple(rim), top, bed, room.id, boxes[0].kind, pool_form(stem)))
    return out


def fissure_segment(region_id: str, stem: str) -> int:
    """Which piece of its crack a pool region is (step 339): ``<stem>_<j>s<k>`` is piece
    ``j``'s box ``k``; ``<stem>`` and ``<stem>_<k>`` are piece 0's (every other pool's)."""
    rest = region_id[len(stem) + 1:]
    head, sep, _k = rest.partition("s")
    return int(head) if sep and head.isdigit() else 0


def pool_stems(pools) -> List[str]:
    """Each stem in ``pools`` once, in order: a crack's pieces share theirs (step 339)."""
    return list(dict.fromkeys(p.stem for p in pools))


def lava_slots(room: RoomSpec, spec: ZoneSpec) -> List[Tuple[float, float, float, float]]:
    """Each lava pool's plan box in ``room``: what Features and POIs keep out of."""
    out = []
    if not has_pools(spec):
        return out
    for p in lava_pools(spec):
        if p.room == room.id:
            xs, ys = [q[0] for q in p.rim], [q[1] for q in p.rim]
            out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


def _poly_area(poly) -> float:
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]])))


def _floor_area(room: RoomSpec) -> float:
    """``room``'s floor in plan (u²): its Outline's Cells, else its Box."""
    if room.outline is None:
        return room.width * room.depth
    o = room.outline
    return sum(_poly_area([o.verts[i] for i in cell]) for cell in o.cells)


def _ray_exit(rim, c, d) -> Optional[Tuple[float, float]]:
    """Where the ray from ``c`` (inside the convex ``rim``) along the unit ``d`` leaves it."""
    best = None
    n = len(rim)
    for i in range(n):
        a, b = rim[i], rim[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = ((a[0] - c[0]) * ey - (a[1] - c[1]) * ex) / den
        u = ((a[0] - c[0]) * d[1] - (a[1] - c[1]) * d[0]) / den
        if t > 1e-9 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best):
            best = t
    return None if best is None else (c[0] + d[0] * best, c[1] + d[1] * best)


def lava_islands(spec: ZoneSpec, room: RoomSpec) -> list:
    """``room``'s islands (step 328, S-328-Req-3): for each of its lava pools that holds one,
    (the ``island`` Feature, its ``footbridge`` Feature). Both are read from the pool and the
    room, never stored, so an edit that moves or removes a pool moves or removes its island.

    An island stands in a ``lava`` pool of a forge or vault in a lava forge (``ISLAND_ROOMS``,
    ``ISLAND_THEMES``) whose pool is ``ISLAND_SHARE`` of its floor or more, at
    ``ISLAND_CHANCE`` drawn from the pool's stem: ``ISLAND_ACROSS_H`` across, lava at least
    ``ISLAND_MOAT_H`` round it and clear of the vent, its top floor at the room's height where
    its footbridge lands. The footbridge is ``FOOTBRIDGE_H`` wide (at most the island's
    width), straight from the island toward the nearest door to the rim and
    ``FOOTBRIDGE_LAND`` onto the floor: its deck flush with the floor at both ends. An
    island's and a footbridge's ``height`` is their top over the room's floor; the island's
    ``steps_side`` names its pool's stem. The footbridge is cut at the rim: it ends on the
    edge the floor stops at, so the two meet edge to edge and the gate holds its end."""
    import math

    import numpy as np

    from .geometry import room_doors, vent_plan
    from .room_features import FOOTBRIDGE, ISLAND, Feature, solid_plan
    if room.semantic_type not in ISLAND_ROOMS or _theme_of(spec, room) not in ISLAND_THEMES:
        return []
    if not has_pools(spec):
        return []
    pools = [p for p in lava_pools(spec) if p.room == room.id and p.form == "lava"]
    if not pools:
        return []
    h = body_height(room_race(spec, room))
    floor = _floor_area(room)
    extra = list(room.outline.extra_doors) if room.outline is not None else []
    doors = room_doors(room, spec) + extra
    (bx0, by0, _), (bx1, by1, _) = room.bounds
    mids = []
    for side, c0, c1 in doors:
        c = (c0 + c1) / 2
        mids.append({"S": (c, by0), "N": (c, by1), "W": (bx0, c), "E": (bx1, c)}[side])
    out = []
    for pool in pools:
        rng = random.Random(f"island:{pool.stem}:{room.id}")
        if rng.random() >= ISLAND_CHANCE or _poly_area(pool.rim) < ISLAND_SHARE * floor:
            continue
        across = rng.uniform(*ISLAND_ACROSS_H) * h
        rim = list(pool.rim)
        n = len(rim)
        cx, cy = sum(p[0] for p in rim) / n, sum(p[1] for p in rim) / n
        vent = vent_plan(pool.rim, h)
        if vent is not None:
            # Away from the vent: the island's middle moves off it along the vent's line.
            (mx, my), rb, _rt = vent
            dx, dy = cx - mx, cy - my
            dl = math.hypot(dx, dy) or 1.0
            need = rb + across / 2 + ISLAND_MOAT_H * h
            if math.hypot(cx - mx, cy - my) < need:
                cx, cy = mx + dx / dl * need, my + dy / dl * need
        if not bool(_in_convex(rim, np.array([cx]), np.array([cy]))[0]):
            continue
        inner = min(_seg_dist_2d(cx, cy, rim[i], rim[(i + 1) % n]) for i in range(n))
        across = min(across, 2 * (inner - ISLAND_MOAT_H * h))
        if across < ISLAND_ACROSS_H[0] * h:
            continue
        # The footbridge: toward the nearest door, from the island's middle out past the rim.
        target = min(mids, key=lambda m: math.hypot(m[0] - cx, m[1] - cy)) if mids else (bx0, by0)
        dx, dy = target[0] - cx, target[1] - cy
        dl = math.hypot(dx, dy)
        if dl < 1e-6:
            continue
        d = (dx / dl, dy / dl)
        exit_ = _ray_exit(rim, (cx, cy), d)
        if exit_ is None:
            continue
        width = min(FOOTBRIDGE_H * h, across * 0.9)
        ex, ey = exit_[0] + d[0] * FOOTBRIDGE_LAND, exit_[1] + d[1] * FOOTBRIDGE_LAND
        if vent is not None:
            (mx, my), rb, _rt = vent
            if _seg_dist_2d(mx, my, (cx, cy), (ex, ey)) < rb + width / 2:
                continue
        top = room.outline.rise_at(ex, ey) if room.outline is not None and room.outline.lift else 0.0
        nx, ny = -d[1] * width / 2, d[0] * width / 2
        deck = [(cx - nx, cy - ny), (ex - nx, ey - ny), (ex + nx, ey + ny), (cx + nx, cy + ny)]
        deck = _clip_convex(_hull(deck), rim)
        if len(deck) < 3:
            continue
        island = Feature(ISLAND, solid_plan("cut", cx, cy, across, rng), height=round(top, 4),
                         steps_side=pool.stem)
        out.append((island, Feature(FOOTBRIDGE, deck, height=round(top, 4), steps_side=pool.stem)))
    return out


def _clip_convex(poly, clip) -> List[Tuple[float, float]]:
    """``poly`` cut to the convex counter-clockwise ``clip`` (Sutherland-Hodgman)."""
    out = list(poly)
    n = len(clip)
    for i in range(n):
        a, b = clip[i], clip[(i + 1) % n]

        def inside(p, a=a, b=b):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

        def cross(p, q, a=a, b=b):
            ex, ey = b[0] - a[0], b[1] - a[1]
            sp = ex * (p[1] - a[1]) - ey * (p[0] - a[0])
            sq = ex * (q[1] - a[1]) - ey * (q[0] - a[0])
            t = sp / (sp - sq)
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

        src, out = out, []
        for k in range(len(src)):
            p, q = src[k], src[(k + 1) % len(src)]
            if inside(q):
                if not inside(p):
                    out.append(cross(p, q))
                out.append(q)
            elif inside(p):
                out.append(cross(p, q))
        if not out:
            return []
    return out


def _seg_dist_2d(px: float, py: float, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    ll = dx * dx + dy * dy
    t = 0.0 if ll < 1e-18 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / ll))
    return ((px - a[0] - t * dx) ** 2 + (py - a[1] - t * dy) ** 2) ** 0.5


def _in_convex(poly, xs, ys):
    """Which plan points (arrays) lie inside the convex counter-clockwise ``poly``."""
    import numpy as np
    inside = np.ones(np.shape(xs), bool)
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        inside &= (bx - ax) * (ys - ay) - (by - ay) * (xs - ax) >= -1e-9
    return inside


def _chord(poly, axis: int, v: float):
    """The span of the convex ``poly`` along the other axis at ``axis`` = v, or None."""
    lo, hi = None, None
    n = len(poly)
    o = 1 - axis
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[axis] - v) * (b[axis] - v) > 0 or a[axis] == b[axis]:
            if a[axis] == b[axis] == v:
                for p in (a, b):
                    lo = p[o] if lo is None else min(lo, p[o])
                    hi = p[o] if hi is None else max(hi, p[o])
            continue
        t = (v - a[axis]) / (b[axis] - a[axis])
        w = a[o] + t * (b[o] - a[o])
        lo = w if lo is None else min(lo, w)
        hi = w if hi is None else max(hi, w)
    return None if lo is None else (lo, hi)


def _strips(poly, axis: int):
    """Boxes over the convex ``poly``: strips ``LAVA_STRIP`` deep along ``axis``, each the
    widest span the pool holds over the strip's whole depth (x0, y0, x1, y1). The two end
    strips are ``LAVA_STRIP_END`` deep and take their inner edge's span, standing that
    little past the hull at their corners, so the pool keeps its full width."""
    import math
    vs = [p[axis] for p in poly]
    v0, v1 = min(vs), max(vs)
    end = min(LAVA_STRIP_END, (v1 - v0) / 3)
    m0, m1 = v0 + end, v1 - end
    n = max(1, math.ceil((m1 - m0) / LAVA_STRIP - 1e-9))
    cuts = [(v0, m0, m0, m0)]
    cuts += [(m0 + (m1 - m0) * k / n, m0 + (m1 - m0) * (k + 1) / n) * 2 for k in range(n)]
    cuts += [(m1, v1, m1, m1)]
    out = []
    for a, b, ra, rb in cuts:
        ca, cb = _chord(poly, axis, ra), _chord(poly, axis, rb)
        if ca is None or cb is None:
            continue
        lo, hi = max(ca[0], cb[0]), min(ca[1], cb[1])
        if hi - lo < 0.5:
            continue
        out.append((lo, a, hi, b) if axis == 1 else (a, lo, b, hi))
    return out


def straight_cut(spec: ZoneSpec, room: RoomSpec) -> bool:
    """Whether ``room``'s fissures are straight cuts (step 339): a giant's forge."""
    return (room.semantic_type in STRAIGHT_CUT_ROOMS
            and (room_race(spec, room) or "").lower() in STRAIGHT_CUT_RACES)


def crack_path(rng: random.Random, width: float, length: float, straight: bool = False):
    """A crack's pieces about the origin, long along +x (step 339): ``[(a, b, wa, wb)]``, each
    piece from ``a`` to ``b`` and its width at each end. A jagged line of
    ``FISSURE_SEGMENTS`` pieces ``length`` long in all, each turning ``FISSURE_KINK`` off the
    last (zigzagging back ``FISSURE_ZIGZAG`` of the time), ``width`` wide in its middle and
    ``FISSURE_TAPER`` of that at its ends; at ``FISSURE_FORK_CHANCE`` a fork off an inner
    joint. ``straight``: one piece of one width (a giant's cut)."""
    import math
    if straight:
        return [((-length / 2, 0.0), (length / 2, 0.0), width, width)]
    n = rng.randint(*FISSURE_SEGMENTS)
    runs = [rng.uniform(0.7, 1.3) for _ in range(n)]
    total = sum(runs)
    runs = [r * length / total for r in runs]
    heading, sign = 0.0, rng.choice((-1.0, 1.0))
    headings, pts = [], [(0.0, 0.0)]
    for k, run in enumerate(runs):
        if k:
            if rng.random() < FISSURE_ZIGZAG:
                sign = -sign
            heading += sign * math.radians(rng.uniform(*FISSURE_KINK))
        headings.append(heading)
        x, y = pts[-1]
        pts.append((x + run * math.cos(heading), y + run * math.sin(heading)))

    def wide(s: float) -> float:
        return width * (FISSURE_TAPER + (1 - FISSURE_TAPER) * math.sin(math.pi * min(max(s, 0.0), 1.0)))

    along = [0.0]
    for run in runs:
        along.append(along[-1] + run)
    widths = [wide(s / length) for s in along]
    out = [(pts[k], pts[k + 1], widths[k], widths[k + 1]) for k in range(n)]
    if n >= 3 and rng.random() < FISSURE_FORK_CHANCE:
        j = rng.randint(1, n - 1)
        off = headings[j - 1] + rng.choice((-1.0, 1.0)) * math.radians(rng.uniform(*FISSURE_FORK_ANGLE))
        fork = rng.uniform(*FISSURE_FORK_LENGTH) * length
        w0, w1 = widths[j] * FISSURE_FORK_WIDTH, width * FISSURE_TAPER
        legs = 2 if fork > length / n else 1
        a = pts[j]
        for k in range(legs):
            h = off + (k and rng.choice((-1.0, 1.0)) * math.radians(rng.uniform(*FISSURE_KINK)) * 0.5)
            b = (a[0] + fork / legs * math.cos(h), a[1] + fork / legs * math.sin(h))
            out.append((a, b, w0 + (w1 - w0) * k / legs, w0 + (w1 - w0) * (k + 1) / legs))
            a = b
    # About the origin: the middle of its extent.
    xs = [q[0] for a, b, _wa, _wb in out for q in (a, b)]
    ys = [q[1] for a, b, _wa, _wb in out for q in (a, b)]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [((a[0] - mx, a[1] - my), (b[0] - mx, b[1] - my), wa, wb) for a, b, wa, wb in out]


def crack_pieces(path, cx: float, cy: float, turn: float, scale: float = 1.0, spacing: float = 0.0):
    """``crack_path``'s pieces laid at (cx, cy), turned ``turn`` radians and their lengths
    scaled by ``scale``: ``[(rim, boxes)]``, each piece's convex rim (the hull of a square at
    each end, as wide across the piece as the crack is there) and its region boxes (x0, y0,
    x1, y1): those two squares and others between, at most ``spacing`` apart (their side when
    0), so the rim read back from the boxes (``lava_pools``) is the rim drawn. A piece along an
    axis at one width is one box."""
    import math
    c, s = math.cos(turn), math.sin(turn)

    def at(p):
        return (cx + scale * (p[0] * c - p[1] * s), cy + scale * (p[0] * s + p[1] * c))

    out = []
    for a, b, wa, wb in path:
        pa, pb = at(a), at(b)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        run = math.hypot(dx, dy)
        if run < 1e-9:
            continue
        k = abs(dx) / run + abs(dy) / run           # a square this wide across the piece
        sa, sb = wa / k, wb / k
        if abs(wa - wb) < 1e-9 and (abs(dx) < 1e-6 or abs(dy) < 1e-6):
            half = sa / 2
            boxes = [(min(pa[0], pb[0]) - half, min(pa[1], pb[1]) - half,
                      max(pa[0], pb[0]) + half, max(pa[1], pb[1]) + half)]
        else:
            gap = max(spacing, 1.5 * min(sa, sb))
            n = max(1, math.ceil(run / gap - 1e-9))
            boxes = []
            for i in range(n + 1):
                t = i / n
                x, y, half = pa[0] + dx * t, pa[1] + dy * t, (sa + (sb - sa) * t) / 2
                boxes.append((x - half, y - half, x + half, y + half))
        rim = _hull([(bx[i], bx[j]) for bx in boxes for i in (0, 2) for j in (1, 3)])
        out.append((rim, boxes))
    return out


def _below_limit(spec: ZoneSpec, room: RoomSpec, box) -> float:
    """The lowest the bed may go under ``box`` (x0, y0, x1, y1): over every room and
    corridor leg under the room's floor there, with their clearances."""
    limit = -float("inf")
    x0, y0, x1, y1 = box
    for r in spec.rooms:
        if r.id == room.id:
            continue
        (rx0, ry0, rz0), (rx1, ry1, rz1) = r.bounds
        if min(x1, rx1) <= max(x0, rx0) or min(y1, ry1) <= max(y0, ry0):
            continue
        if rz0 < room.floor_z - 1e-6:
            limit = max(limit, rz1 + LAVA_ROOM_CLEAR)
    from .routing import corridor_route
    by_id = {r.id: r for r in spec.rooms}
    for c in spec.corridors:
        if c.from_room not in by_id or c.to_room not in by_id:
            continue
        try:
            pts = list(corridor_route(c, by_id).waypoints)
        except Exception:       # a corridor the router can't read keeps clear by its rooms
            continue
        # Each leg's own box: its run, and its width across (a corridor leaving this
        # room starts at its wall, which the pool's bank keeps off).
        side = c.width / 2 + LAVA_CORRIDOR_CLEAR
        under = False
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            along_x = abs(bx - ax) >= abs(by - ay)
            px, py = (LAVA_CORRIDOR_CLEAR, side) if along_x else (side, LAVA_CORRIDOR_CLEAR)
            cx0, cx1 = min(ax, bx) - px, max(ax, bx) + px
            cy0, cy1 = min(ay, by) - py, max(ay, by) + py
            if min(x1, cx1) > max(x0, cx0) and min(y1, cy1) > max(y0, cy0):
                under = True
                break
        if not under:
            continue
        lo = min(c.from_z, c.to_z)
        if lo < room.floor_z - 1e-6:
            limit = max(limit, max(c.from_z, c.to_z) + c.height + LAVA_CORRIDOR_CLEAR)
    return limit


def _lava_grid(spec: ZoneSpec, room: RoomSpec, extra_doors=None, stem: str = ""):
    """The room's plan grid (``room_layouts.RoomGrid``) with what's there taken: Bridge
    slots, Features and POIs (a room an edit adds lava to may be dressed already). The
    room's other pools (not ``stem``) cut its floor as the built room's do (step 328: a
    forge's fissures beside its lava)."""
    import numpy as np
    from scipy.ndimage import binary_dilation
    from .geometry import _bridge_slots, room_doors
    from .room_layouts import BODY_RADIUS, CELL, RoomGrid
    h = body_height(room_race(spec, room))
    doors = room_doors(room, spec, extra_doors)
    if room.outline is not None:
        doors += [tuple(d) for d in room.outline.extra_doors if tuple(d) not in doors]
    others = [p.rim for p in lava_pools(spec) if p.room == room.id and p.stem != stem]         if has_pools(spec) else []
    grid = RoomGrid(room, doors, _bridge_slots(room, spec), h, others)
    for f in room.features:
        grid.taken |= grid.footprint(f.plan)
    for p in room.pois:
        r = 2 * BODY_RADIUS
        grid.taken |= grid.rect((p.x - r, p.y - r, p.x + r, p.y + r))
    if grid.taken.any():
        grid.taken = binary_dilation(grid.taken, iterations=max(1, int(np.ceil(BODY_RADIUS / CELL))))
    return grid, doors, h


def _throat_cells(grid, floor, t):
    """The floor cells of Throat ``t`` on ``grid``, read at least a cell across, as the outline
    gate reads a Throat at least ``THROAT_READ`` across (``analyzer.traverse``): a Throat a
    sliver thin (0.25 u between a door's Throat and the Core, cave graph dramatic 21 seed 0's
    room_7, S-391) holds no cell centre, so a pool over it read as keeping it joined."""
    from .room_layouts import CELL
    px = max(0.0, CELL - (t[2] - t[0])) / 2
    py = max(0.0, CELL - (t[3] - t[1])) / 2
    return floor & grid.rect((t[0] - px, t[1] - py, t[2] + px, t[3] + py))


def _wide_ways(grid, floor, strips, h: float, throats=()):
    """``joined(cells, core)``: which doors (and whether the Core) a corridor's clear width
    joins with ``cells`` lava: the floor ``LAVA_WAY_H`` from the lava and a body from the
    walls, each door's strip always open. As a tuple of component marks, renumbered in
    door order, so the bare room's answer can be compared with the pool's."""
    import math

    import numpy as np
    from scipy.ndimage import binary_dilation, label
    from .room_layouts import BODY_RADIUS, CELL
    k_wall = int(math.ceil(BODY_RADIUS / CELL)) + 1
    walled = binary_dilation(np.pad(~floor, 1, constant_values=True), iterations=k_wall)[1:-1, 1:-1]
    open_ = (floor & ~walled) | strips
    k_pool = max(1, int(math.ceil(LAVA_WAY_H * h / CELL)))

    def joined(cells, core):
        free = open_ & ~(binary_dilation(cells, iterations=k_pool) if cells.any() else cells)
        lab, _n = label(free)
        marks = [int(lab[c]) for c in grid.door_cells]
        core_marks = set(np.unique(lab[core & free]).tolist()) - {0}
        names: Dict[int, int] = {}
        out = tuple(names.setdefault(m, len(names)) if m else -1 for m in marks)
        out += (tuple(sorted(names[m] for m in core_marks if m in names)),)
        for t in throats:
            # Whether the throat still reaches the Core.
            out += (bool(set(np.unique(lab[t & free]).tolist()) & core_marks),)
        return out
    return joined


def _lava_depth(spec: ZoneSpec, room: RoomSpec, poly, drop_h: float, h: float):
    """The (surface, bed) heights of a pool over plan ``poly`` in ``room``, ``drop_h`` H
    under the floor, kept clear of whatever lies under it (``_below_limit``); None when
    the pit can't sink deep enough."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    limit = _below_limit(spec, room, (min(xs), min(ys), max(xs), max(ys)))
    total = min((drop_h + LAVA_BED_H) * h, room.floor_z - limit)
    surface_drop = min(drop_h * h, max(LAVA_MIN_SURFACE_H * h, total - LAVA_BED_H * h))
    if total < max(LAVA_MIN_DROP, (LAVA_MIN_SURFACE_H + LAVA_MIN_BED_H) * h)             or total - surface_drop < LAVA_MIN_BED_H * h:
        return None
    return room.floor_z - surface_drop, room.floor_z - total


def _pool_depth(spec: ZoneSpec, room: RoomSpec, poly, h: float):
    """A water pool's (surface, bed) over plan ``poly`` (step 318): the sheet ``POOL_LEDGE``
    under the floor, the bed ``POOL_DEPTH_H`` H under that, kept clear of whatever lies under
    it (``_below_limit``); None when it can't sink ``POOL_MIN_DEPTH`` under the sheet and past
    ``LAVA_MIN_DROP`` under the floor."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    limit = _below_limit(spec, room, (min(xs), min(ys), max(xs), max(ys)))
    surface = room.floor_z - POOL_LEDGE
    bed = max(surface - max(POOL_DEPTH_H * h, POOL_MIN_DEPTH), limit)
    if surface - bed < POOL_MIN_DEPTH - 1e-9 or room.floor_z - bed < LAVA_MIN_DROP - 1e-9:
        return None
    return surface, bed


def _flush_depth(spec: ZoneSpec, room: RoomSpec, poly, h: float):
    """A flush pool's (surface, bed) over plan ``poly`` (a basin, a flush slime pool): the
    sheet ``FLUSH_SHEET_H`` and the bed ``FLUSH_BED_H`` under the floor, each capped so the
    bed is a step down; None when what lies under it is nearer."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    limit = _below_limit(spec, room, (min(xs), min(ys), max(xs), max(ys)))
    surface = room.floor_z - min(FLUSH_SHEET_H * h, FLUSH_SHEET_MAX)
    bed = room.floor_z - min(FLUSH_BED_H * h, FLUSH_BED_MAX)
    return None if bed < limit else (surface, bed)


def _fissure_depth(spec: ZoneSpec, room: RoomSpec, poly):
    """A fissure's (surface, bed): ``FISSURE_SHEET`` and ``FISSURE_BED`` under the floor."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    limit = _below_limit(spec, room, (min(xs), min(ys), max(xs), max(ys)))
    bed = room.floor_z - FISSURE_BED
    return None if bed < limit else (room.floor_z - FISSURE_SHEET, bed)


def _sunk_depth(spec: ZoneSpec, room: RoomSpec, poly, h: float, depth_h: float):
    """``_pool_depth`` with the bed ``depth_h`` H under the sheet (a sunk slime pool)."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    limit = _below_limit(spec, room, (min(xs), min(ys), max(xs), max(ys)))
    surface = room.floor_z - POOL_LEDGE
    bed = max(surface - max(depth_h * h, POOL_MIN_DEPTH), limit)
    if surface - bed < POOL_MIN_DEPTH - 1e-9 or room.floor_z - bed < LAVA_MIN_DROP - 1e-9:
        return None
    return surface, bed


def place_lava(spec: ZoneSpec, room: RoomSpec, stem: str, extra_doors=None, kind: str = "lava") -> bool:
    """Seat a lava pool (or channel) named ``stem`` in ``room`` as it stands (design "The
    pool's shape"): its regions go on the spec, and ``LAVA_MATERIAL`` with them. False,
    with nothing added, when even the smallest pool doesn't fit or can't sink.

    ``kind="water"``: a flooded room's water pool (step 318, a ``POOL_PREFIX`` stem): larger
    (``POOL_SHARE``), its sheet a ledge under the floor and its bed deep (``_pool_depth``),
    its regions water, ``FLOOD_MATERIAL`` its sheet.

    The stem's prefix is the pool's form (``pool_form``, step 328): ``fissure`` a thin glowing
    crack a step deep; and in a room that doesn't flood, ``pool`` a sunk water pool, ``basin``
    a flush one, ``slime`` a flush or sunk slime pool, each its own size (``FEATURE_POOL_SIZE``).
    A ``slime`` stem in a flooded room is its water pool drawn as slime (``sump_slime``)."""
    import math

    import numpy as np
    from scipy.ndimage import binary_dilation, distance_transform_edt
    from .outline import _core_rect
    from .room_layouts import BODY_RADIUS, CELL

    form = pool_form(stem)
    water = kind == "water"
    # A flooded room's pool (step 318), whatever its sheet is drawn as; else a feature pool.
    feature = water and not _floods(room)
    rng = random.Random(f"lava:{stem}:{room.id}:{round(room.center_x, 1)}:{round(room.center_y, 1)}")
    channel = rng.random() < (POOL_CHANNEL_CHANCE if water else LAVA_CHANNEL_CHANCE)
    aspect = rng.uniform(*(LAVA_CHANNEL_ASPECT if channel else LAVA_POOL_ASPECT))
    share = rng.uniform(*(POOL_SHARE if water else LAVA_SHARE))
    min_w = POOL_MIN_WIDTH_H if water else LAVA_MIN_WIDTH_H
    drop_h = rng.uniform(*LAVA_SURFACE_H)
    phase = rng.uniform(0.0, 2 * math.pi / LAVA_POINTS)
    radii = [rng.uniform(1 - LAVA_JITTER, 1 + LAVA_JITTER) for _ in range(LAVA_POINTS)]
    across = None           # a feature pool's size across (u)
    flush = False
    slime_h = 0.0
    if feature:
        # A water feature is a pool, never a channel (stock: 21 water channels to 100 pools).
        channel = False
        aspect = rng.uniform(*LAVA_POOL_ASPECT)
        across = rng.uniform(*FEATURE_POOL_SIZE.get(form, FEATURE_POOL_SIZE["pool"]))
        min_w = FEATURE_POOL_MIN_H.get(form, FEATURE_POOL_MIN_H["pool"])
        flush = form == "basin" or (form == "slime" and rng.random() < SLIME_FLUSH_CHANCE)
        slime_h = rng.uniform(*SLIME_DEPTH_H)
    fissure_w = fissure_l = 0.0
    if form == "fissure":
        fissure_w = rng.uniform(*FISSURE_WIDTH)
        fissure_l = rng.uniform(*FISSURE_LENGTH_H)
    # A forge a Bridge crosses: its pool a channel under the deck (step 328), drawn last so
    # every other room's pool draws as before.
    decks, under_aspect = [], None
    if not water and form == "lava":
        from .geometry import bridge_layout
        rooms_by_id = {r.id: r for r in spec.rooms}
        decks = [bl for bl in (bridge_layout(c, rooms_by_id) for c in spec.corridors if c.bridge == room.id)
                 if bl is not None]
        if decks and rng.random() < CHANNEL_BRIDGE_CHANCE:
            under_aspect = rng.uniform(*LAVA_CHANNEL_ASPECT)

    grid, doors, h = _lava_grid(spec, room, extra_doors, stem)
    # The room's other pools: the grid cuts them by cell centres, which a fissure can slip
    # between, so each try is also held clear of their rims (``_clear_of``).
    others = [p.rim for p in lava_pools(spec) if p.room == room.id and p.stem != stem] \
        if has_pools(spec) else []
    floor = grid.floor
    if not floor.any():
        return False
    margin = max(1, int(round(LAVA_BANK_H * h / CELL)))
    inner = ~binary_dilation(np.pad(~floor, 1, constant_values=True), iterations=margin)[1:-1, 1:-1]
    strips = np.zeros(floor.shape, bool)
    for d in doors:
        strips |= grid.rect(grid.door_clear(d))
    strips &= floor
    # The lava keeps off each door's strip, what's taken and the wall's own margin; the
    # entrance keeps its middle (the spawn) clear too.
    allowed = floor & inner & ~strips & ~grid.taken & ~grid.by_wall
    if room.role == "entrance":
        allowed &= ~grid.spine
    if not allowed.any():
        return False
    (x0, y0, _), (x1, y1, _) = room.bounds
    core = room.outline.core if room.outline is not None else \
        _core_rect((x0, y0, x1, y1), max([c1 - c0 for _s, c0, c1 in doors], default=0.0))
    core_cells = floor & grid.rect(core)
    # Every pool keeps each of the Outline's throats (one per door, Tunnel or slot) joined as
    # it was: the outline gate walks from the Core to every one (``analyzer.traverse``). Water
    # only until step 330: a lava pool cut an L's inner throat off its Core (mine_delve 30).
    throats = [_throat_cells(grid, floor, t) for t in room.outline.throats] \
        if room.outline is not None else []
    joined = _wide_ways(grid, floor, strips, h, throats)
    base = joined(np.zeros(floor.shape, bool), core_cells)
    # A room already failing the grid's own pocket test (an odd Outline) is held to the
    # wide ways alone.
    stays = grid.doors_stay_joined(np.zeros(floor.shape, bool))
    # A water pool lies toward the room's far end, away from its doors (a sump's low end),
    # so a wide dry floor stays at the doors: the middles farthest from them are tried first.
    far = None
    if water:
        far = distance_transform_edt(~strips).ravel() if strips.any() else np.zeros(floor.size)
    area = float(floor.sum()) * CELL * CELL
    angles = [phase + 2 * math.pi * k / LAVA_POINTS for k in range(LAVA_POINTS)]
    # A feature pool's outline by how its room is built (step 339, ``pool_outline``): a built
    # room's basin regular, a rough room's an uneven dug pit, a hewn room's as before.
    outline = pool_outline(spec, room) if feature else None
    shaped = random.Random(f"outline:{stem}:{room.id}")
    if outline == "square":
        outline = "rect" if shaped.random() < BUILT_RECT_CHANCE else "round"
    dug_n = shaped.randint(*DUG_POINTS)
    dug_phase = shaped.uniform(0.0, 2 * math.pi)
    dug_radii = [shaped.uniform(1 - DUG_JITTER, 1 + DUG_JITTER) for _ in range(dug_n)]
    dug_angles = [dug_phase + 2 * math.pi * k / dug_n for k in range(dug_n)]

    def outline_at(cx: float, cy: float, sa: float, sb: float):
        """The pool's rim about (cx, cy), half lengths (sa, sb) along x and y."""
        if outline == "rect":
            k = math.sqrt(math.pi) / 2          # the ellipse's area
            return [(cx - sa * k, cy - sb * k), (cx + sa * k, cy - sb * k),
                    (cx + sa * k, cy + sb * k), (cx - sa * k, cy + sb * k)]
        if outline == "round":
            return _hull([(cx + sa * math.cos(2 * math.pi * k / BUILT_ROUND_POINTS),
                           cy + sb * math.sin(2 * math.pi * k / BUILT_ROUND_POINTS))
                          for k in range(BUILT_ROUND_POINTS)])
        if outline == "rough":
            return _hull([(cx + sa * r * math.cos(t), cy + sb * r * math.sin(t))
                          for r, t in zip(dug_radii, dug_angles)])
        return _hull([(cx + sa * r * math.cos(t), cy + sb * r * math.sin(t))
                      for r, t in zip(radii, angles)])

    # A channel that finds no way through the room is tried as a pool.
    if form == "fissure":
        aspects = [fissure_l * h / fissure_w]
    else:
        aspects = [aspect, rng.uniform(*LAVA_POOL_ASPECT)] if channel else [aspect]
    # The narrowest the pool's regions may be across (u).
    narrow = fissure_w * 0.5 if form == "fissure" else min_w * h

    def sizes(asp):
        """The pool's half lengths (along, across) to try, largest first."""
        if form == "fissure":
            a, b, scale = fissure_l * h / 2, fissure_w / 2, 1.0
            while 2 * a * scale >= FISSURE_MIN_H * h:
                yield a * scale, b
                scale *= LAVA_SHRINK
            return
        if across is None:
            a = math.sqrt(share * area * asp / math.pi)
            b = a / asp
        else:
            a, b = across / 2 * math.sqrt(asp), across / 2 / math.sqrt(asp)
            cap = math.sqrt(FEATURE_POOL_SHARE * area / (math.pi * a * b))
            if cap < 1.0:
                a, b = a * cap, b * cap
        scale = 1.0
        while 2 * b * scale >= min_w * h:
            yield a * scale, b * scale
            scale *= LAVA_SHRINK

    def depth_of(poly):
        if form == "fissure":
            return _fissure_depth(spec, room, poly)
        if water and (not feature or form == "pool"):
            return _pool_depth(spec, room, poly, h)
        if feature and flush:
            return _flush_depth(spec, room, poly, h)
        if feature:
            return _sunk_depth(spec, room, poly, h, slime_h)
        return _lava_depth(spec, room, poly, drop_h, h)

    def search(where, line=None, axis=None, under=None, need=None, ways=None, fixed=None, cover=None,
               spots=None, accept=None):
        """The first pool (its boxes, (surface, bed)) whose cells all lie in ``where``, or None.
        ``line``: only middles in these cells, long along x (``axis``) or y, at the aspects
        ``under``, reaching under the plan box ``need`` (a channel under a Bridge's deck);
        ``ways``: (``joined``, its bare answer) to hold instead of the room's own. ``fixed``:
        the half lengths to try instead of ``sizes``; ``cover``: (lo, hi) the pool's span
        across its length must reach past (a channel showing either side of a deck).
        ``spots``: the plan middles to try, in order, instead of the grid's (a built basin's
        on its room's axes, ``_axis_spots``); ``accept(cells)``: a last say on each pool found."""
        held, bare = ways if ways is not None else (joined, base)
        dist = distance_transform_edt(where)

        def centres(reach: float) -> list:
            if spots is not None:
                # Each given middle whose nearest cell stands ``reach`` clear, as the grid's do.
                out = []
                for sx, sy in spots:
                    i = int(np.clip(np.searchsorted(grid.xs, sx), 0, len(grid.xs) - 1))
                    j = int(np.clip(np.searchsorted(grid.ys, sy), 0, len(grid.ys) - 1))
                    i = min((i - 1, i), key=lambda k: abs(grid.xs[max(k, 0)] - sx)) if i > 0 else i
                    j = min((j - 1, j), key=lambda k: abs(grid.ys[max(k, 0)] - sy)) if j > 0 else j
                    if dist[i, j] * CELL >= reach - CELL:
                        out.append((sx, sy))
                return out
            # Up to LAVA_TRIES middles at least ``reach`` from what the lava keeps off, drawn
            # over the whole room (not only its widest spot, where a pool can cut the ways).
            ok = np.flatnonzero(dist.ravel() * CELL >= reach)
            if line is not None:
                ok = ok[line.ravel()[ok]]
            first = np.zeros(0, int)
            if far is not None:
                # A water pool's farthest middles from the doors first, then the rest as lava's.
                order = ok[np.argsort(-far[ok], kind="stable")]
                first, ok = order[:LAVA_TRIES], np.sort(order[LAVA_TRIES:])
            if len(ok) > LAVA_TRIES:
                ok = np.asarray(sorted(rng.sample(ok.tolist(), LAVA_TRIES)))
            ok = ok[np.argsort(-dist.ravel()[ok], kind="stable")]
            return [(float(grid.xs[i]), float(grid.ys[j])) for i, j in
                    (np.unravel_index(int(k), dist.shape) for k in np.concatenate([first, ok]))]

        for asp in (aspects if under is None else under):
            for a, b in (sizes(asp) if fixed is None else fixed):
                for along_x in ((True, False) if axis is None else (axis,)):
                    sa, sb = (a, b) if along_x else (b, a)
                    for cx, cy in centres(min(sa, sb) * (1 - LAVA_JITTER)):
                        poly = outline_at(cx, cy, sa, sb)
                        if cover is not None:
                            k = 1 if along_x else 0
                            if min(q[k] for q in poly) > cover[0] or max(q[k] for q in poly) < cover[1]:
                                continue
                            # And runs under the slot, not past its end (step 339).
                            lo, hi = (need[0], need[2]) if along_x else (need[1], need[3])
                            run = (min(max(q[1 - k] for q in poly), hi) - max(min(q[1 - k] for q in poly), lo))
                            if run < CHANNEL_UNDER_SLOT * (hi - lo):
                                continue
                        if need is not None and not (min(q[0] for q in poly) < need[2] and
                                                     max(q[0] for q in poly) > need[0] and
                                                     min(q[1] for q in poly) < need[3] and
                                                     max(q[1] for q in poly) > need[1]):
                            continue
                        cells = _in_convex(poly, grid.gx, grid.gy)
                        cells = binary_dilation(cells) if cells.any() else cells
                        if not cells.any() or (cells & ~where).any():
                            continue
                        if core_cells.any() and (core_cells & ~cells).sum() < LAVA_CORE_FREE * core_cells.sum():
                            continue
                        if held(cells, core_cells) != bare or (stays and not grid.doors_stay_joined(cells)):
                            continue
                        # The regions' strips across its narrow way (along its length, so a
                        # channel's boxes run long): the pool as built, never under the narrowest.
                        boxes = _strips(poly, 1 if along_x else 0)
                        k = 1 if along_x else 0
                        if not boxes or (max(bx[k + 2] for bx in boxes) - min(bx[k] for bx in boxes)
                                         < narrow):
                            continue
                        if not _clear_of([poly], others):
                            continue
                        depth = depth_of(poly)
                        if depth is None or (accept is not None and not accept(cells)):
                            continue
                        return boxes, depth
        return None

    if form == "fissure":
        return _seat_crack(spec, room, stem, grid, allowed, core_cells, joined, base, stays,
                           fissure_w, fissure_l * h, h, rng, others)

    found = None
    for bl in (decks if under_aspect is not None else ()):
        # Under the deck: its middle on the deck's line across the room, long along the
        # Bridge, passing under the deck's slot, where only this channel may lie (the grid
        # keeps every slot taken, as Features keep out of it).
        line = np.abs((grid.gy if bl.along_x else grid.gx) - bl.cross) <= CELL
        reach = max(1, int(np.ceil(BODY_RADIUS / CELL))) + 1
        under_slot = binary_dilation(grid.rect(bl.slot), iterations=reach)
        where = (floor & inner & ~strips & ~grid.by_wall) & (allowed | under_slot)
        if room.role == "entrance":
            where &= ~grid.spine
        # Under a slot it may reach a door's Throat: each stays joined, as a water pool's does.
        held = _wide_ways(grid, floor, strips, h, [_throat_cells(grid, floor, t) for t in room.outline.throats])             if room.outline is not None else joined
        # Wide enough to show past the deck on both sides, in the slot's open margins (step
        # 339: a channel no wider than the deck lay hidden under it, lava_forge seed 2), and
        # as long as the room lets it be, shorter down to ``CHANNEL_UNDER_ASPECT``.
        show = min(bl.margin, h) * CHANNEL_SHOW
        a_cap = ((x1 - x0) if bl.along_x else (y1 - y0)) / 2 - LAVA_BANK_H * h
        fixed = []
        for b in [(bl.hw + show) * k for k in CHANNEL_UNDER_GROW]:
            a = min(b * under_aspect, a_cap)
            while a >= CHANNEL_UNDER_ASPECT * b:
                fixed.append((a, b))
                a *= LAVA_SHRINK
        found = search(where, line, bl.along_x, [under_aspect], bl.slot,
                       (held, held(np.zeros(floor.shape, bool), core_cells)), fixed,
                       (bl.cross - bl.hw - show, bl.cross + bl.hw + show)) if fixed else None
        if found is not None:
            break
    if found is None and outline in ("rect", "round"):
        # A built room's basin sits square in it (step 371, S-371-Req-1): on its middle, else on
        # one of its axes, equally far from two facing walls; none that fits, no basin.
        # A room whose recipe stands a dais (a shrine's, at its far end) keeps the floor the dais
        # would stand on in the bare room, its steps and a body round them (``_dais_room``): the
        # basin off it, on the dais's axis first, so the two line up.
        dais = _dais_room(spec, room, extra_doors, stem)
        spots = _axis_spots(room, grid, far, None if dais is None else dais[1])
        reach = max(1, int(math.ceil(BODY_RADIUS / CELL))) + 1
        # A Feature the recipe stands on the room's middle (an inner sanctum's altar) keeps it:
        # the basin on an axis beside it, lined up with it (``_centre_box``).
        middle = _centre_box(spec, room, h)
        free = allowed & ~binary_dilation(grid.rect(middle), iterations=reach) if middle is not None else allowed
        if dais is not None:
            # At the basin's full size only: a smaller basin rather lets the dais shrink.
            full = next(iter(sizes(aspects[0])), None)
            if full is not None:
                found = search(free & ~binary_dilation(grid.rect(dais[0]), iterations=reach),
                               fixed=[full], spots=spots)
        if dais is not None and found is None:
            # Else wherever the dais still stands somewhere, smaller or against another wall.
            found = search(free, spots=spots,
                           accept=lambda cells: _dais_room(spec, room, extra_doors, stem, cells) is not None)
        if found is None and middle is not None:
            found = search(free, spots=spots)
        if found is None:
            found = search(allowed, spots=spots)
        if found is None:
            return False
    if found is None:
        found = search(allowed)
    if found is None:
        return False
    boxes, (surface, bed) = found
    for k, (bx0, by0, bx1, by1) in enumerate(boxes):
        spec.regions.append(RegionSpec(
            id=stem if k == 0 else f"{stem}_{k}", kind=kind,
            center_x=(bx0 + bx1) / 2, center_y=(by0 + by1) / 2, center_z=(bed + surface) / 2,
            extent_x=(bx1 - bx0) / 2, extent_y=(by1 - by0) / 2, extent_z=(surface - bed) / 2))
    if water and form == "slime":
        _add_slime_material(spec)
    elif water:
        _add_flood_material(spec)
    elif LAVA_MATERIAL not in spec.materials:
        spec.add_material(LAVA_MATERIAL, f"{LAVA_MATERIAL}.dds", shader=SHADER_OPAQUE,
                          color=LAVA_COLOR, description="molten lava, glowing orange crust")
    return True


#: A built basin's middles along one of its room's axes: at most this many, nearest the middle
#: first (step 371).
AXIS_TRIES = 40


def _dais_room(spec: ZoneSpec, room: RoomSpec, extra_doors=None, stem: str = "", cells=None):
    """Where ``room``'s recipe (``room_layouts.load_layouts``) would stand its dais in the room
    as it is, without the pool ``stem`` (``room_layouts._dais``, drawn or not), or with the
    grid ``cells`` taken (a pool there, kept a body off): (its plan box grown by its steps'
    run, the wall it stands against), or None when it asks none or none fits (step 371)."""
    from .room_layouts import FORM_OF_COMPLEX, _dais, _steps_run, load_layouts
    from .room_features import DAIS
    record = ((spec.layout or {}).get("rooms") or {}).get(room.id) or {}
    _name, asks = load_layouts().recipe_for(room.semantic_type, record.get("kind", room.kind))
    ask = next((a for a in asks if a.kind == DAIS), None)
    if ask is None:
        return None
    grid, _doors, _h = _lava_grid(spec, room, extra_doors, stem)
    if cells is not None:
        import math

        from scipy.ndimage import binary_dilation
        from .room_layouts import BODY_RADIUS, CELL
        grid.taken |= binary_dilation(cells, iterations=max(1, int(math.ceil(BODY_RADIUS / CELL))) + 1)
    feat = _dais(grid, ask, FORM_OF_COMPLEX.get(record.get("complex"), "square"), random.Random(0))
    if feat is None:
        return None
    xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
    run = _steps_run(feat.height)
    side = feat.steps_side
    box = (min(xs) - (run if side == "W" else 0.0), min(ys) - (run if side == "S" else 0.0),
           max(xs) + (run if side == "E" else 0.0), max(ys) + (run if side == "N" else 0.0))
    return box, {"N": "S", "S": "N", "E": "W", "W": "E"}[side]


def _centre_box(spec: ZoneSpec, room: RoomSpec, h: float):
    """The plan box of the Feature ``room``'s recipe stands on its middle (``at = "centre"``,
    an inner sanctum's altar plinth: ``side_h`` H square, drawn or not), or None (step 371)."""
    from .room_layouts import load_layouts
    record = ((spec.layout or {}).get("rooms") or {}).get(room.id) or {}
    _name, asks = load_layouts().recipe_for(room.semantic_type, record.get("kind", room.kind))
    ask = next((a for a in asks if a.at == "centre"), None)
    if ask is None:
        return None
    (x0, y0, _), (x1, y1, _) = room.bounds
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, ask.side_h * h / 2
    return (cx - r, cy - r, cx + r, cy + r)


def _axis_spots(room: RoomSpec, grid, far=None, wall: Optional[str] = None) -> List[Tuple[float, float]]:
    """Where a built room's basin may sit square in it (step 371, S-371-Req-1), best first:
    the room's middle, then along its axes (the middle lines between its facing walls), the
    axis running toward ``wall`` first (the wall its dais stands against, ``_dais_room``), so
    the basin lines up with the dais; along each, nearest the middle first, the side farther
    from the doors (``far``) before its mirror. A shaped room's Core middle and axes follow its
    box's when they differ."""
    import numpy as np
    from .room_layouts import CELL
    (x0, y0, _), (x1, y1, _) = room.bounds
    middles = [((x0 + x1) / 2, (y0 + y1) / 2)]
    if room.outline is not None:
        c = room.outline.core
        m = ((c[0] + c[2]) / 2, (c[1] + c[3]) / 2)
        if max(abs(m[0] - middles[0][0]), abs(m[1] - middles[0][1])) > CELL / 2:
            middles.append(m)
    # Along x first (y fixed on the middle) toward a dais on the E or W wall; with no dais, along
    # the room's long axis first.
    along = (wall in "EW") if wall is not None else (x1 - x0 >= y1 - y0)
    axes = (True, False) if along else (False, True)

    def farness(x: float, y: float) -> float:
        if far is None:
            return 0.0
        i = int(np.abs(grid.xs - x).argmin())
        j = int(np.abs(grid.ys - y).argmin())
        return float(far[i * len(grid.ys) + j])
    out = list(middles)
    for mx, my in middles:
        for along_x in axes:
            lo, hi = (x0, x1) if along_x else (y0, y1)
            mid = mx if along_x else my
            for k in range(1, AXIS_TRIES + 1):
                pair = [(mx + d, my) if along_x else (mx, my + d) for d in (k * CELL, -k * CELL)
                        if lo < mid + d < hi]
                out.extend(sorted(pair, key=lambda p: -farness(*p)))
    return out


def _seat_crack(spec: ZoneSpec, room: RoomSpec, stem: str, grid, allowed, core_cells, joined, base,
                stays: bool, width: float, length: float, h: float, rng: random.Random,
                others: Sequence = ()) -> bool:
    """A fissure seated in ``room`` as a crack (step 339, ``crack_path``): its pieces' cells all
    in ``allowed``, clear of the room's other pools (``others``, ``_clear_of``), the Core kept
    free and the ways joined as a pool keeps them
    (``place_lava``), tried at up to ``LAVA_TRIES`` middles at two turns, shortened by
    ``LAVA_SHRINK`` down to ``FISSURE_MIN_H``. A giant's forge cuts it straight, along one of
    the room's axes (``straight_cut``). Its regions: piece ``j``'s box ``k`` is
    ``<stem>_<j>s<k>`` (piece 0's ``<stem>`` and ``<stem>_<k>``, as any pool's)."""
    import math

    import numpy as np
    from scipy.ndimage import binary_dilation, distance_transform_edt
    from .room_layouts import CELL
    straight = straight_cut(spec, room)
    shape = random.Random(f"crack:{stem}:{room.id}")
    path = crack_path(shape, width, length, straight)
    base_turn = (shape.choice((0.0, math.pi / 2)) if straight
                 else shape.uniform(0.0, math.pi))
    turns = (base_turn, base_turn + math.pi / 2)
    full = sum(math.dist(a, b) for a, b, _wa, _wb in path)
    spacing = full / FISSURE_MAX_BOXES
    dist = distance_transform_edt(allowed)
    ok = np.flatnonzero(dist.ravel() * CELL >= width)
    if len(ok) > LAVA_TRIES:
        ok = np.asarray(sorted(rng.sample(ok.tolist(), LAVA_TRIES)))
    ok = ok[np.argsort(-dist.ravel()[ok], kind="stable")]
    centres = [np.unravel_index(int(k), dist.shape) for k in ok]
    scale = 1.0
    while length * scale >= FISSURE_MIN_H * h - 1e-9:
        for i, j in centres:
            cx, cy = float(grid.xs[i]), float(grid.ys[j])
            for turn in turns:
                pieces = crack_pieces(path, cx, cy, turn, scale, spacing)
                if not pieces:
                    continue
                # Every corner on an allowed cell: a piece can be thinner than a cell, or
                # reach past the grid, where its cells alone don't show it.
                corners = np.asarray([q for rim, _b in pieces for q in rim])
                ix = np.floor((corners[:, 0] - grid.x0) / CELL).astype(int)
                iy = np.floor((corners[:, 1] - grid.y0) / CELL).astype(int)
                if ((ix < 0) | (iy < 0) | (ix >= allowed.shape[0]) | (iy >= allowed.shape[1])).any()                         or not allowed[ix, iy].all():
                    continue
                cells = np.zeros(allowed.shape, bool)
                for rim, _boxes in pieces:
                    cells |= _in_convex(rim, grid.gx, grid.gy)
                cells = binary_dilation(cells) if cells.any() else cells
                if not cells.any() or (cells & ~allowed).any():
                    continue
                if core_cells.any() and (core_cells & ~cells).sum() < LAVA_CORE_FREE * core_cells.sum():
                    continue
                if joined(cells, core_cells) != base or (stays and not grid.doors_stay_joined(cells)):
                    continue
                if not _clear_of([rim for rim, _b in pieces], others):
                    continue
                depth = _fissure_depth(spec, room, [q for rim, _b in pieces for q in rim])
                if depth is None:
                    continue
                surface, bed = depth
                for jp, (_rim, boxes) in enumerate(pieces):
                    for k, (bx0, by0, bx1, by1) in enumerate(boxes):
                        rid = (stem if k == 0 else f"{stem}_{k}") if jp == 0 else f"{stem}_{jp}s{k}"
                        spec.regions.append(RegionSpec(
                            id=rid, kind="lava",
                            center_x=(bx0 + bx1) / 2, center_y=(by0 + by1) / 2, center_z=(bed + surface) / 2,
                            extent_x=(bx1 - bx0) / 2, extent_y=(by1 - by0) / 2, extent_z=(surface - bed) / 2))
                if LAVA_MATERIAL not in spec.materials:
                    spec.add_material(LAVA_MATERIAL, f"{LAVA_MATERIAL}.dds", shader=SHADER_OPAQUE,
                                      color=LAVA_COLOR, description="molten lava, glowing orange crust")
                return True
        scale *= LAVA_SHRINK
    return False


def _clear_of(rims, others) -> bool:
    """Does each of a pool's rims stand at least a grid cell from each of the room's other
    pools' (``others``)? The grid sees another pool only by the cell centres its rim holds,
    and a fissure is thinner than a cell (``FISSURE_WIDTH``), so along a stretch it can hold
    none and a later pool's cells cross it unseen: lava_forge seed 20's room_4 had fissure_14
    across fissure_4, each pit's side walls standing in the other's lava."""
    from .room_layouts import CELL
    from .transitions import poly_gap
    return all(poly_gap(r, o) >= CELL for r in rims for o in others)


def _free_stem(spec: ZoneSpec, prefix: str, k: int) -> str:
    """``<prefix>_<k>``, ``k`` stepped by the room count past any stem already taken."""
    stems = {lava_stem(rg.id) for rg in spec.regions if is_pool(rg)}
    while f"{prefix}_{k}" in stems:
        k += max(1, len(spec.rooms))
    return f"{prefix}_{k}"


def settle_lava(spec: ZoneSpec, extra_doors=None, density: Optional[str] = None,
                seed: Optional[int] = None) -> None:
    """Re-seat every lava pool in its room as the room stands now: on its final floor (the
    layout moves floors after the semantic pass), or inside its Outline once its walls are
    drawn (``ai.expand._dress_rooms``). ``extra_doors``: ``{room id: {side: cuts}}``, doors
    no corridor makes. A room whose Room_Type asks for lava and has none yet (it had no
    room for it when the semantic pass ran) is tried again. A pool that doesn't fit is
    dropped, with a ``lava_no_room`` note.

    ``density`` (the Features control, once the room is dressed: ``_dress_rooms``) also cuts
    each room's floor feature pool (``floor_pool_form``, step 328), drawn from ``seed`` (the
    spec's rooms seed, else its seed); one that doesn't fit is left out quietly, as a
    Feature is. A feature pool already there is re-seated like any other."""
    def seat(room: RoomSpec, stem: str, kind: str, quiet: bool = False) -> bool:
        if place_lava(spec, room, stem, (extra_doors or {}).get(room.id), kind):
            return True
        if spec.layout is not None and not quiet:
            if kind == "water":
                note = f"pool_no_room: {room.id} has no room for its water pool"
            else:
                note = f"lava_no_room: {room.id} has no room for its lava pool"
            notes = spec.layout.setdefault("notes", [])
            if note not in notes:
                notes.append(note)
        return False

    hosts = set()
    rooms = {r.id: r for r in spec.rooms}
    first: Dict[str, LavaPool] = {}
    for p in lava_pools(spec, strict=False):
        first.setdefault(p.stem, p)     # a crack's pieces (step 339) are seated as one
    owns = {stem: p.form == "lava" or (p.kind == "water" and _floods(rooms[p.room]))
            for stem, p in first.items()}
    # Each room's own pool first, with its feature pools lifted out (step 339): a forge's
    # fissures, seated after its lava, no longer keep its lava (a channel under a Bridge) off
    # the floor they took.
    spec.regions = [rg for rg in spec.regions if not (is_pool(rg) and owns.get(lava_stem(rg.id)) is False)]
    for stem in sorted(first, key=lambda st: not owns[st]):
        p = first[stem]
        room = rooms[p.room]
        spec.regions = [rg for rg in spec.regions if not (is_pool(rg) and lava_stem(rg.id) == stem)]
        if owns[stem]:
            hosts.add(room.id)          # the Room_Type's own pool (a feature pool is not)
        seat(room, stem, p.kind, quiet=not owns[stem])
    # A flooded room its doors leave dry (``flood_levels``, step 318) holds a water pool.
    levels = None
    for i, room in enumerate(spec.rooms):
        rt = ROOM_TYPES.get(room.semantic_type)
        if rt is None or rt.region not in ("lava", "water") or room.id in hosts:
            continue
        if rt.region == "water":
            if levels is None:
                levels = flood_levels(spec)
            if room.id in levels:
                continue
            prefix = SLIME_PREFIX[:-1] if sump_slime(spec, room) else POOL_PREFIX[:-1]
        else:
            prefix = "lava"
        seat(room, _free_stem(spec, prefix, i), rt.region)
    if density is None or density == "none":
        return
    # Each room's floor feature pool (step 328): cut when the room is dressed.
    if seed is None:
        seed = spec.rooms_seed if spec.rooms_seed is not None else (spec.seed or 0)
    records = (spec.layout or {}).get("rooms", {})
    have: Dict[str, set] = {}
    for p in lava_pools(spec):
        have.setdefault(p.room, set()).add(p.form)
    for i, room in enumerate(spec.rooms):
        scale = (records.get(room.id, {}).get("scales") or {}).get("structure", 5)
        form = floor_pool_form(spec, room, seed, density, scale)
        if form is None or form in have.get(room.id, ()):
            continue
        if form == "fissure":
            n = random.Random(f"fissures:{seed}:{room.id}").randint(*FISSURE_COUNT)
            for _ in range(n):
                if not seat(room, _free_stem(spec, "fissure", i), "lava", quiet=True):
                    break
        else:
            seat(room, _free_stem(spec, form, i), "water", quiet=True)


def _set_room_light(spec: ZoneSpec, room: RoomSpec, idx: int,
                    r: float, g: float, b: float) -> None:
    """
    Re-tint the pacing light for this room (matched by position) to the semantic
    mood. If no light exists at the room (add_lights=False), lighting stays off
    — semantic lighting only refines lights that pacing already placed.
    """
    r = max(0.0, min(1.0, r))
    g = max(0.0, min(1.0, g))
    b = max(0.0, min(1.0, b))
    for lt in spec.lights:
        if abs(lt.x - room.center_x) < 1.0 and abs(lt.y - room.center_y) < 1.0:
            lt.r, lt.g, lt.b = r, g, b
            lt.radius = max(lt.radius, max(room.width, room.depth) * 0.9)
            lt.id = f"light_{idx}_{room.semantic_type}"
            return


# ---------------------------------------------------------------------------
# Districts (districts spec Requirement 2, umbrella 23.4-23.5, 23.8, 23.10)
#
# A multi-District zone labels each room from its own District's Purpose and
# realises each District's palette and light. A District's palette is its
# Purpose's at a variant level: 0 as built, 1 ``abandoned`` (half saturation,
# dimmer and greyer light), 2 ``ruined`` (further still). The level is in the
# palette key (``temple``, ``temple_abandoned``) and so in the Material_Name,
# which keys the texture. Nothing here runs for a one-District zone.
# ---------------------------------------------------------------------------

#: Palettes for the four archetypes that had none (A3). Used ONLY in
#: multi-District zones (archive decision 4): a one-District war_city keeps
#: the base materials it always had.
_DISTRICT_PALETTES: Dict[str, Dict[str, Tuple[Tuple[int, int, int], str]]] = (
    _file_palettes(_THEME_HOLDS[1]))

#: Every Purpose's palette, multi-District zones only.
PURPOSE_PALETTES: Dict[str, Dict[str, Tuple[Tuple[int, int, int], str]]] = {
    **_THEME_PALETTES, **_DISTRICT_PALETTES,
}

#: Variant levels: name (in the palette key), light mood, colour saturation and
#: value, light intensity, and how much of its colour the light loses (step 62: it
#: fades toward grey at its own hue, no longer toward cold, which made every faded
#: District read like a cave).
VARIANTS: Tuple[str, ...] = ("", "abandoned", "ruined")
LIGHT_MOODS: Tuple[str, ...] = ("lit", "dim", "faint")
_VARIANT_SAT = (1.0, 0.5, 0.25)
_VARIANT_VALUE = (1.0, 0.85, 0.7)
_VARIANT_LIGHT = (1.0, 0.65, 0.45)
_VARIANT_FADE = (0.0, 0.25, 0.45)
#: Each Purpose's own light and the margin two lights must differ by (step 62,
#: P-7-11): ``rules/lights/districts.toml``. Multi-District zones only.
DISTRICT_LIGHTS_FILE = Path(__file__).resolve().parent.parent / "rules" / "lights" / "districts.toml"


def _load_district_lights():
    data = tomllib.loads(DISTRICT_LIGHTS_FILE.read_text(encoding="utf-8"))
    lights = {name: colorsys.hsv_to_rgb(v["hue"] / 360.0, v["saturation"], v["value"])
              for name, v in data["purpose"].items()}
    return lights, {k: float(v) for k, v in data["margin"].items()}


PURPOSE_LIGHTS: Dict[str, Tuple[float, float, float]]
PURPOSE_LIGHTS, _MARGIN = _load_district_lights()
#: Two lights read alike under this many degrees of hue apart ...
LIGHT_HUE_MARGIN = _MARGIN["hue"]
#: ... and under this many times apart in level (HSV value).
LIGHT_LEVEL_MARGIN = _MARGIN["level"]
#: A light under this saturation has no hue to tell it by.
LIGHT_GREY = _MARGIN["grey"]


def lights_alike(a: Sequence[float], b: Sequence[float]) -> bool:
    """Whether two lights (r, g, b) read alike: hues under :data:`LIGHT_HUE_MARGIN`
    apart (or either one grey) and levels under :data:`LIGHT_LEVEL_MARGIN` apart."""
    ha, sa, va = colorsys.rgb_to_hsv(*_clamp(a))
    hb, sb, vb = colorsys.rgb_to_hsv(*_clamp(b))
    hue = abs(ha - hb) * 360.0
    hue = min(hue, 360.0 - hue)
    if min(sa, sb) < LIGHT_GREY:
        hue = 0.0
    lo, hi = sorted((va, vb))
    if hi <= 0.0:
        return True
    return hue < LIGHT_HUE_MARGIN and (lo > 0.0 and hi / lo < LIGHT_LEVEL_MARGIN)


def purpose_light(purpose: str, level: int = 0) -> Tuple[float, float, float]:
    """A Purpose's own light at a condition *level* (what its Districts lean toward)."""
    return _district_light(PURPOSE_LIGHTS[purpose], level % len(VARIANTS))


def _lean_to_purpose(rgb: Tuple[float, float, float], purpose: str) -> Tuple[float, float, float]:
    """A District room's light: its Purpose's hue and saturation at the room's own level
    (its Room_Type's light) times the Purpose's level. So every room of a District shares
    one hue, and two Districts differ as their Purposes do in the table."""
    own = PURPOSE_LIGHTS.get(purpose)
    if own is None:
        return rgb
    h, s, v = colorsys.rgb_to_hsv(*own)
    return colorsys.hsv_to_rgb(h, s, v * max(rgb))


def _light_apart(parent: Tuple[float, ...], child: Tuple[float, ...]) -> Tuple[float, ...]:
    """*child* dimmed to just past :data:`LIGHT_LEVEL_MARGIN` below *parent*."""
    pv, cv = max(_clamp(parent)), max(_clamp(child))
    if cv <= 0.0:
        return child
    k = pv / (LIGHT_LEVEL_MARGIN * 1.01) / cv
    return tuple(c * k for c in child)


def palette_key(purpose: str, level: int = 0) -> str:
    """A District's palette key: ``temple``, ``temple_abandoned``, ``temple_ruined``."""
    variant = VARIANTS[level % len(VARIANTS)]
    return f"{purpose}_{variant}" if variant else purpose


def palette_level(key: str) -> Tuple[str, int]:
    """``(purpose, level)`` of a palette key (inverse of :func:`palette_key`)."""
    for level in range(len(VARIANTS) - 1, 0, -1):
        suffix = "_" + VARIANTS[level]
        if key.endswith(suffix):
            return key[: -len(suffix)], level
    return key, 0


def set_district_palette(district: DistrictSpec, level: int) -> None:
    """Point *district* at its Purpose's palette and light mood at *level*."""
    level %= len(VARIANTS)
    district.palette = palette_key(district.purpose, level)
    district.light_mood = LIGHT_MOODS[level]


def _district_palette(district: DistrictSpec) -> Tuple[str, int]:
    """``(purpose, level)`` of a District, its Purpose at level 0 when unset."""
    if district.palette:
        return palette_level(district.palette)
    return district.purpose, 0


def separate_threshold_palettes(districts, pairs: Sequence[Tuple[int, int]]) -> None:
    """Umbrella 23.5 for the material sets: for each ``(parent, child)`` pair of
    District ids (parents first), a child whose palette equals its parent's
    takes the next variant level. *districts* maps id -> DistrictSpec (or is a
    list indexed by id). Draws nothing."""
    for p, c in pairs:
        parent, child = districts[p], districts[c]
        p_purpose, p_level = _district_palette(parent)
        c_purpose, c_level = _district_palette(child)
        if (p_purpose, p_level) == (c_purpose, c_level):
            set_district_palette(child, p_level + 1)
        elif not child.palette:
            set_district_palette(child, c_level)


def _desaturate(color: Tuple[int, int, int], level: int) -> Tuple[int, int, int]:
    grey = sum(color) / 3.0
    sat, val = _VARIANT_SAT[level], _VARIANT_VALUE[level]
    return tuple(max(0, min(255, int(round((grey + (c - grey) * sat) * val))))
                 for c in color)


def _district_light(rgb: Tuple[float, float, float], level: int) -> Tuple[float, float, float]:
    """A variant's light: the same hue, some of its colour lost (toward grey at the same
    level), then dimmed. One Purpose's conditions so sit the variant steps apart (x1.54,
    x1.44), each past :data:`LIGHT_LEVEL_MARGIN` (step 62)."""
    fade, k = _VARIANT_FADE[level], _VARIANT_LIGHT[level]
    top = max(rgb)
    return tuple((c * (1.0 - fade) + top * fade) * k for c in rgb)


def _label_districted(spec: ZoneSpec, rooms: List[RoomSpec], rng: random.Random,
                      districts: Sequence[DistrictSpec], race: str,
                      tint: Optional[str], overrides: Dict[str, str],
                      dais_rooms: Set[str] = frozenset()) -> None:
    """``label_rooms`` with Districts: each room's arc is its District's
    Purpose, sampled by in-District depth; a room the layout drew a dais room
    takes the nearest type with a dais (``_dais_typed``), as there.

    A District's entrance is its shallowest room (ties to the lowest index):
    the zone entrance for District 0, else the child side of its Threshold,
    since the Threshold is the only way in (archive decision 5). The same
    bridge makes in-District depth ``graph_depth`` less the entrance's. A
    District entrance takes its Purpose's entrance type (unless an override,
    its kind or the climax role says otherwise); the climax role, one per
    District, is set by pacing.
    """
    by_id = {d.id: d for d in districts}
    first = by_id[min(by_id)]
    archs = {d.id: ARCHETYPES.get((d.purpose or "").lower(), ARCHETYPES[DEFAULT_ARCHETYPE])
             for d in districts}

    zone_arch = archs[first.id]
    spec.dungeon_theme = zone_arch.name
    spec.dungeon_race = (race or "default").lower()
    spec.elemental_tint = zone_arch.tint if tint is None else tint

    def home(r: RoomSpec) -> int:
        return r.district if r.district in by_id else first.id

    start: Dict[int, int] = {}
    for i, r in enumerate(rooms):
        d = home(r)
        if d not in start or r.graph_depth < rooms[start[d]].graph_depth:
            start[d] = i
    depth = [r.graph_depth - rooms[start[home(r)]].graph_depth for r in rooms]
    max_depth: Dict[int, int] = {}
    for i, r in enumerate(rooms):
        d = home(r)
        max_depth[d] = max(max_depth.get(d, 0), depth[i])
    kmaps = {d: kind_types(a.name) for d, a in archs.items()}

    races = {d.id: (d.race or spec.dungeon_race) for d in districts}
    for i, r in enumerate(rooms):
        d = home(r)
        arch, md = archs[d], max_depth[d]
        kmap = _room_kind_types(arch.name, races[d], r, spec.elemental_tint,
                                district_theme=arch.name, base=kmaps[d])
        if r.id in overrides and overrides[r.id] in ROOM_TYPES:
            type_name = overrides[r.id]
        elif r.role == "climax":
            # Each District's boss room is its climax (step 62, P-7-13): pacing sets one
            # per District, while the grown graph's ``deep`` room is the zone's alone. A
            # kind still draws its jitter, so no other room's type moves.
            if r.kind and r.kind in kmap:
                _pick_at(kmap[r.kind], depth[i], md, rng)
            type_name = arch.climax_type
        elif r.kind and kmap.get(r.kind) == (arch.climax_type,):
            # A ``deep`` room that is not its District's climax takes the arc at its
            # depth (no jitter, no draw), never a second boss room such as a stray
            # crystal grotto (seed 1840275513).
            type_name = _arc_at(arch, depth[i], md)
            if r.id in dais_rooms:
                type_name = _dais_typed(arch.arc or ("passage",), type_name, r.kind)
        elif r.kind and r.kind in kmap:
            type_name = _pick_at(kmap[r.kind], depth[i], md, rng)
            if r.id in dais_rooms:
                type_name = _dais_typed(kmap[r.kind], type_name, r.kind)
        elif i == start[d] or r.role == "entrance":
            type_name = arch.entrance_type
        elif r.role == "hub":
            type_name = arch.hub_type
        elif arch.arc:
            type_name = _pick_at(arch.arc, depth[i], md, rng)
            if r.id in dais_rooms:
                type_name = _dais_typed(arch.arc, type_name, r.kind)
        else:
            type_name = "passage"
        rt = ROOM_TYPES.get(type_name, ROOM_TYPES["passage"])

        r.semantic_type = type_name
        r.room_theme = arch.name
        r.boss = r.role == "climax"
        r.prop_hints = list(rt.props)
        r.encounter_intent = rt.encounter
        # A District with a race of its own sinks its floors in its H (Req 4).
        _apply_shape(r, rt, (by_id[r.district].race if r.district in by_id else "") or race)


def _realize_districted(spec: ZoneSpec, districts: Sequence[DistrictSpec],
                        thresholds: Sequence[Tuple[int, int]]) -> None:
    """``realize_semantics`` with Districts (see there)."""
    by_id = {d.id: d for d in districts}
    first = by_id[min(by_id)]

    def home(room: RoomSpec) -> DistrictSpec:
        return by_id.get(room.district, first)

    ends = [(a, b) for a, b in thresholds
            if 0 <= a < len(spec.rooms) and 0 <= b < len(spec.rooms)]
    pairs = []
    for a, b in ends:
        pa, pb = home(spec.rooms[a]).id, home(spec.rooms[b]).id
        if pa != pb:
            pairs.append((pa, pb))
    separate_threshold_palettes(by_id, pairs)

    for room in spec.rooms:
        purpose, level = _district_palette(home(room))
        _apply_district_materials(spec, room, purpose, level, home(room).race)
    _apply_tag_materials(spec)

    tint = spec.elemental_tint
    _, tint_rgb, tint_imult = _TINTS.get(tint, ("", None, 1.0))
    moods: List[Tuple[float, float, float]] = []
    for i, room in enumerate(spec.rooms):
        rt = ROOM_TYPES.get(room.semantic_type, ROOM_TYPES["passage"])
        if rt.region:
            _add_room_region(spec, room, rt.region, i)
        purpose, level = _district_palette(home(room))
        rgb = _lean_to_purpose(_room_light(room, rt), purpose)
        intensity = rt.intensity
        if tint_rgb is not None and rt.region:
            rgb = tint_rgb
            intensity *= tint_imult
        intensity *= max(0.5, 1.0 - room.graph_depth * 0.05)
        if room.role == "entrance":
            intensity = max(intensity, 0.95)
        moods.append(_district_light(tuple(c * intensity for c in rgb), level))

    for i, room in enumerate(spec.rooms):
        _set_room_light(spec, room, i, *moods[i])
    separate_threshold_lights(spec, ends)


def _room_lamp(spec: ZoneSpec, room: RoomSpec) -> Optional[LightSpec]:
    """The light :func:`_set_room_light` tints for *room* (matched by position), or None."""
    for lt in spec.lights:
        if abs(lt.x - room.center_x) < 1.0 and abs(lt.y - room.center_y) < 1.0:
            return lt
    return None


def separate_threshold_lights(spec: ZoneSpec, thresholds: Sequence[Tuple[int, int]]) -> None:
    """The light half of 23.5 (step 62, P-7-11): the child end of a Threshold whose light
    still reads alike with the parent end's (:func:`lights_alike`) is dimmed past the level
    margin. *thresholds* are ``(parent side, child side)`` indices into ``spec.rooms``,
    parents first so a chain settles. The layout calls it again on its final Thresholds,
    which a crossing swap can move after :func:`realize_semantics`. Draws nothing."""
    n = len(spec.rooms)
    for a, b in thresholds:
        if not (0 <= a < n and 0 <= b < n):
            continue
        la, lb = _room_lamp(spec, spec.rooms[a]), _room_lamp(spec, spec.rooms[b])
        if la is None or lb is None or la is lb:
            continue
        pa, pb = (la.r, la.g, la.b), (lb.r, lb.g, lb.b)
        if lights_alike(pa, pb):
            lb.r, lb.g, lb.b = _clamp(_light_apart(pa, pb))


def _clamp(rgb) -> Tuple[float, ...]:
    return tuple(max(0.0, min(1.0, c)) for c in rgb)


def _apply_race_ceiling(spec: ZoneSpec, room: RoomSpec, race: str) -> None:
    """Roof *room* with the zone's shared ceiling under *race*'s word (S-331): the same rock
    (shader, colour, description), registered on first use, so ``builder.material_density``
    scales it by *race*'s ``texture_scale`` as it does the room's floor and walls."""
    shared = material_name(texture_set(spec.zone_type, spec.dungeon_race), "ceiling")
    src = spec.materials.get(shared)
    if src is None or room.ceiling_material not in ("ceiling", shared):
        return
    name = material_name(texture_set(spec.zone_type, race), "ceiling")
    if name not in spec.materials:
        spec.add_material(name, f"{name}.dds", shader=src.shader, color=src.color,
                          description=src.description)
    room.ceiling_material = name


def _apply_district_materials(spec: ZoneSpec, room: RoomSpec, purpose: str,
                              level: int, race: str = "") -> None:
    """Point the room at its District's floor/wall variants (registered on
    first use), named by the room's own race where it scales textures otherwise than
    the zone's (``texture_scale``: a giant District in a goblin zone is
    ``giant_<purpose>_wall``, a kobold one ``goblin_<purpose>_wall``; *race* "" is the
    zone's), so they scale as their builders do (S-327). The ceiling is the shared rock, as in
    ``_apply_materials``, but under the room's race word where it scales otherwise
    (``giant_dungeon_ceiling``, S-331): a giant's hall is roofed at the giants' scale."""
    palette = PURPOSE_PALETTES.get(purpose)
    if not palette:
        return
    key = palette_key(purpose, level)
    race = race or spec.dungeon_race
    if texture_scale(race) == texture_scale(spec.dungeon_race):
        # Scales as the zone's race: keeps the zone's name, so a zone with no race over
        # 1 builds byte-identical (the name seeds the texture's variety).
        race = spec.dungeon_race
    else:
        _apply_race_ceiling(spec, room, race)
    for base in ("floor", "wall"):
        if base not in palette:
            continue
        name = material_name(texture_set(spec.zone_type, race, key), base)
        if name not in spec.materials:
            color, desc = palette[base]
            if level:
                color = _desaturate(color, level)
                desc = f"{VARIANTS[level]}, faded: {desc}"
            spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE,
                              color=color, description=desc)
        if base == "floor":
            room.floor_material = name
        else:
            room.wall_material = name


def load_district_lights(path: Path = DISTRICT_LIGHTS_FILE) -> Dict[str, Tuple[float, float, float]]:
    """``rules/lights/districts.toml`` checked: [margin] ``hue`` (degrees), ``level`` (over 1)
    and ``grey`` (0-1); [purpose] one light per District Purpose (``ARCHETYPES``), ``hue``
    0-360 and ``saturation`` and ``value`` 0-1. Raises ``RuleSetError`` naming every failure.
    The lights as RGB, by Purpose."""
    from generators.topology.ruleset import _Checker, _is_number, _one_of, _read_toml
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk) or {}
    chk.raise_if_failed()
    chk.keys(data, "top level", ("margin", "purpose"), required=("margin", "purpose"))
    margin = chk.table(data.get("margin", {}), "top level", "margin", "[margin] hue = 30.0") or {}
    chk.keys(margin, "margin", ("hue", "level", "grey"), required=("hue", "level", "grey"))
    for k, lo, hi, what in (("hue", 0, 180, "degrees 0-180"), ("level", 1, 100, "a ratio over 1"),
                            ("grey", 0, 1, "a saturation 0-1")):
        v = margin.get(k)
        if k in margin and not (_is_number(v) and lo <= v <= hi and not (k == "level" and v <= 1)):
            chk.fail("margin", k, v, what)
    lights: Dict[str, Tuple[float, float, float]] = {}
    tbl = chk.table(data.get("purpose", {}), "top level", "purpose", "[purpose] temple = { hue = 292, ... }") or {}
    for name, body in tbl.items():
        where = f"purpose.{name}"
        if name not in ARCHETYPES:
            chk.fail("purpose", name, "an unknown Purpose", _one_of(sorted(ARCHETYPES)), raw=True)
        light = chk.table(body, "purpose", name, "{ hue = 292, saturation = 0.5, value = 1.0 }")
        if light is None:
            continue
        chk.keys(light, where, ("hue", "saturation", "value"), required=("hue", "saturation", "value"))
        ok = True
        for k, hi in (("hue", 360), ("saturation", 1), ("value", 1)):
            v = light.get(k)
            if k in light and not (_is_number(v) and 0 <= v <= hi):
                chk.fail(where, k, v, f"a number 0-{hi}")
                ok = False
        if ok and all(k in light for k in ("hue", "saturation", "value")):
            lights[name] = colorsys.hsv_to_rgb(light["hue"] / 360.0, light["saturation"], light["value"])
    chk.raise_if_failed()
    return lights


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="lights", title="District lights", order=110,
    files=lambda: [DISTRICT_LIGHTS_FILE],
    check=lambda folder, name: load_district_lights(folder / name),
    names=lambda: {"purpose": tuple(sorted(ARCHETYPES))},
)
