"""
generators/zone_spec.py
-----------------------
The ZoneSpec: a structured, serialisable description of a zone that sits
between the plan (``ai/schema.py``) and the generators.

``ai.expand.plan_to_spec`` makes a ZoneSpec from a plan; the generators turn it
into a zone. The spec is also hand-editable JSON, so a user can tweak it directly.

Coordinate system: EverQuest units. 1 unit ≈ 1 foot. A player is ~6 units tall.
EQ uses a right-handed system where Z is up.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

from .room_features import POI, Feature
from .outline import Outline

from .zone_types import canonical_zone_type, read_zone_type, DEFAULT_ZONE_TYPE

# ---------------------------------------------------------------------------
# Spec components
# ---------------------------------------------------------------------------

@dataclass
class RoomSpec:
    """
    A rectangular room (box) in the zone.

    Position is the room's centre on the XY plane; floor_z is the floor height.
    The room extends `width`/`depth` horizontally and `height` vertically.
    """
    id: str
    center_x: float
    center_y: float
    floor_z: float = 0.0
    width: float = 200.0        # X extent
    depth: float = 200.0        # Y extent
    height: float = 60.0        # Z extent (floor to ceiling)

    # Material names (keys into ZoneSpec.materials)
    floor_material: str = "floor"
    wall_material: str = "wall"
    ceiling_material: str = "ceiling"

    # Which walls to omit (for openings into corridors): any of N/S/E/W
    open_walls: List[str] = field(default_factory=list)

    # Pacing (derived from the room graph):
    #   role        — entrance | hub | deadend | climax | standard
    #   graph_depth — hops from the entrance (0 = entrance). Progression axis.
    # NOTE: named graph_depth to avoid colliding with `depth` (the Y-extent).
    role: str = "standard"
    graph_depth: int = 0

    # Content / semantic layer (assigned on top of the pacing graph).
    #   semantic_type    — what the room *is* (e.g. "barracks", "flooded_crypt").
    #   room_theme       — the zone archetype label this room belongs to (e.g.
    #                       "fortress"); same across every room of a district.
    #   district         — which district this room belongs to (0 = the only
    #                       district for single-theme zones). Set by Step 2.
    # Suggestion fields (DATA / NOTES ONLY — never placed as geometry):
    #   prop_hints       — set-dressing suggestions ("submerged altar", "braziers").
    #   encounter_intent — spawn/encounter note ("undead ambush, medium").
    #   boss             — whether this room is a suggested boss/climax chamber.
    semantic_type: str = ""
    room_theme: str = ""
    district: int = 0
    prop_hints: List[str] = field(default_factory=list)
    encounter_intent: str = ""
    boss: bool = False

    # The rule set's room kind (graph layout engine: entrance, chamber, hall,
    # deep, ...); "" for classic layouts. Rules set kinds, the theme maps them
    # to semantic types (generators/semantics.py). Left out of the JSON when
    # "" so classic Zone_Spec JSON is unchanged.
    kind: str = ""

    # Its graph node's tags (rules/tags/tags.toml, rule design change 2): what its rule set
    # tagged it or what it grew from. Left out of the JSON when empty.
    tags: List[str] = field(default_factory=list)

    # Its graph node's own look (rules/materials/materials.toml, material roles): its floor
    # and wall over any role. Left out of the JSON when "".
    look: str = ""

    # Textures used with its wall on the same flat wall (S-453): the material painted on the
    # wall's lower part (``wall_base``), the trim course capping it (``wall_trim``) and the trim
    # along the wall's top under the ceiling (``wall_cap``). Set by a look's ``base``, ``trim``
    # and ``cap`` (rules/materials/materials.toml); left out of the JSON when "".
    wall_base: str = ""
    wall_trim: str = ""
    wall_cap: str = ""
    door_surround: str = ""     # a finished wall's doorway surround material (S-453)
    # The wall's matched tiles (the user, Dec 19; ``generators/textures/matched.py``): its own
    # masonry with a carved frieze course (``wall_frieze``) or a carved panel (``wall_panel``)
    # painted in, laid on the wall's own courses. Left out of the JSON when "".
    wall_frieze: str = ""
    wall_panel: str = ""

    # The room's real walls inside its Box (generators/outline.py, step 8).
    # None is a plain Box; left out of the JSON then, so those specs are unchanged.
    outline: Optional[Outline] = None

    # What stands in the room, and its points of interest (generators/features.py, step 9).
    # Empty on most rooms and left out of the JSON then.
    features: List[Feature] = field(default_factory=list)
    pois: List[POI] = field(default_factory=list)

    @property
    def bounds(self) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
        hw, hd = self.width / 2, self.depth / 2
        return (
            (self.center_x - hw, self.center_y - hd, self.floor_z),
            (self.center_x + hw, self.center_y + hd, self.floor_z + self.height),
        )


@dataclass
class Transition:
    """What stands in a corridor where two wall styles meet (``generators.transitions``)."""
    form: str           # seam, frame or breach
    x: float            # the middle of its line across the corridor
    y: float
    z: float
    along_x: bool       # the corridor's way at that line
    depth: float = 1.0  # how far along the corridor it reaches, each side of the line (u)

    # A frame's or breach's solids: how far a jamb stands in from its wall, how far a frame's
    # lintel drops from the ceiling (u), and what they're made of.
    jamb: float = 0.0
    lintel: float = 0.0
    material: str = ""

    # The corridor's look past the line, going from_room to to_room. No floor material means
    # the corridor keeps one look all the way.
    floor_material: str = ""
    wall_material: str = ""
    ceiling_material: str = ""
    rough: float = 0.0


@dataclass
class HiddenWall:
    """A hidden wall (step 329, the S-325 design): a panel filling one of a corridor's
    doorways, drawn in that room's wall texture, that a player walks through
    (``geometry.MeshBuilder.add_hidden_wall``: every face passable).

    ``end``: ``"from"`` or ``"to"``, the room whose doorway the panel fills; it stands in that
    room's wall plane, so from inside the room the wall reads unbroken. ``way``: ``"both"`` or
    ``"one_way"``: over a drop, the drop's upper end (walked one way, as the drop is); on a flat
    corridor, walked from the other room into the ``end`` room only (``layout.panel_arc``), the
    wall from both sides and solid on its far face (step 340). ``place``: why it stands there
    (``secret``, ``shortcut``, ``climax``, ``link`` or ``drop``); a ``shortcut`` or ``climax``
    one is a back door, with a panel in both its doorways (``geometry.hidden_ends``)."""
    end: str
    way: str = "both"
    place: str = ""


@dataclass
class CorridorSpec:
    """
    A straight corridor connecting two rooms (or arbitrary points).

    Defined by two endpoints on the XY plane plus a width and height.
    The corridor is axis-aligned: it runs along whichever axis (X or Y) has
    the larger horizontal delta between the endpoints.

    Elevation: if from_z != to_z the corridor ramps (slopes) between the two
    heights. The player walks up/down the slope. Set `steps` > 0 to build a
    stepped staircase instead of a smooth ramp.
    """
    id: str
    from_x: float
    from_y: float
    to_x: float
    to_y: float
    from_z: float = 0.0         # floor height at the `from` end
    to_z: float = 0.0           # floor height at the `to` end
    width: float = 50.0
    height: float = 50.0        # clearance from floor to ceiling
    steps: int = 0              # 0 = smooth ramp; >0 = number of stair steps

    floor_material: str = "floor"
    wall_material: str = "wall"
    ceiling_material: str = "ceiling"

    # Which rooms this corridor connects (room ids). Optional for hand-authored
    # specs; the layout sets them so backends know the exact endpoints rather
    # than guessing from wall-point proximity (the cave backend needs this to
    # anchor tunnels to the right two chambers).
    from_room: str = ""
    to_room: str = ""

    # A U-route (step 7, a stair between stacked rooms): both openings are on
    # walls facing this way ("N", "S", "E" or "W"), each stub leaves its wall
    # outward and the middle leg runs past both rooms (``routing.plan_u_route``).
    # "" (every corridor before step 7) lets ``corridor_route`` pick the
    # straight / Z / L route; the JSON carries the key only when it is set.
    side: str = ""

    # A Bridge (step 7 task 11): the id of a lower room this corridor crosses
    # at height, over a slot cut in that room's ceiling
    # (``geometry.bridge_layout``). "" for every other corridor; the JSON
    # carries the key only when it is set.
    bridge: str = ""

    # A corridor in a rock wall style (step 8): how far its walls and ceiling come in,
    # as a share of its width and height. 0 is square; the JSON carries it only when set.
    rough: float = 0.0

    # A rough corridor's winding (step 23): per leg of its route, how far that leg's
    # centreline may stray sideways (``routing.wind_leg``); 0 keeps a leg straight. Measured
    # from the finished spec (``transitions.measure_winds``). The JSON carries it only when
    # some leg winds, so a spec from before step 23 loads with [] (every leg straight).
    wind: List[float] = field(default_factory=list)

    # A rough corridor's winding route (step 25): its whole centreline, opening to opening,
    # when it clears everything else (``transitions.measure_winds``). ``path[1]`` and
    # ``path[-2]`` end the straight run-outs from the two openings. The JSON carries it
    # only when set, so a spec from before step 25 loads with [] (built from ``wind``).
    path: List[Tuple[float, float]] = field(default_factory=list)

    # A cave's bearing placement (random placement task 10): the angle (degrees, signed,
    # counter-clockwise in plan) each run-out leaves its opening at, off the wall's normal,
    # [from end, to end]; [] runs both out square. The JSON carries it only when set, so
    # every other corridor's bytes are unchanged.
    entry: List[float] = field(default_factory=list)

    # Where two wall styles meet in this corridor; None for most. The JSON carries it only when set.
    transition: Optional[Transition] = None

    # The one corridor joining two Districts (districts spec Req 1, umbrella 23.3). Label
    # only, never geometry; the JSON carries it only when set.
    threshold: bool = False

    # A drop (district races step 31, Req 7): the corridor enters its LOWER room this many u
    # up that room's wall, and the wall below the opening stays, so it is walked one way only,
    # from the upper room (the higher ``floor_z``; equal floors, ``from_room``) down. Its end
    # at the lower room is at that room's floor plus the drop (``from_z`` or ``to_z``); the
    # upper end stays flush. 0 for every other corridor; the JSON carries it only when set.
    drop: float = 0.0

    # A drop's flush return (step 32 task 3): the link ``layout._add_return`` laid from an
    # intruder entered only by drops back to its host, so the player crosses the District to
    # get out. Recorded where the layout lays it (``LayoutGenerator.drop_returns``) and read
    # by the map, not inferred. Label only, never geometry; the JSON carries it only when set.
    drop_return: bool = False

    # A water column (step 38 task 5): a planned stair built as a flooded shaft in its own
    # stairwell, swum up or down (``generators.shafts``; its water is a ``RegionSpec`` the
    # layout adds). False for every other corridor; the JSON carries it only when set.
    shaft: bool = False

    # A pit ramp (step 218): a planned stair a digging race made, built as a dug pit with a
    # rough ramp round its wall where one fits (``geometry._layout_pit``). Set by the layout
    # (``LayoutGenerator._facing_cor``/``_u_cor``); False for every other corridor; the
    # JSON carries it only when set.
    pit: bool = False

    # A ladder (step 308): a planned stair built as a dry shaft in its own stairwell with a
    # placed ladder model up it (``generators.ladders``): ``"ledge"`` (the ladder leans on the
    # face under the upper square, its top at the lip) or ``"hatch"`` (the upper floor over
    # the shaft, the ladder upright in a hole in it). "" for every other corridor; the JSON
    # carries it only when set. Its placement is a ``LadderSpec`` in ``ZoneSpec.ladders``.
    ladder: str = ""

    # A hidden wall in one of its doorways (step 329): None for every other corridor; the
    # JSON carries it only when set.
    hidden: Optional[HiddenWall] = None

    # The entryway (step 346): the passage from the entrance room's wall to the zone-in's dead
    # end, its shape (``"z"``, ``"l"``, ``"straight"``, ``"u"`` or ``"winding"``, step 369).
    # It names no ``to_room`` and is never a room-graph edge; ``routing.corridor_route`` reads
    # its exits from it (an L's dead end leaves square to its wall). "" for every other
    # corridor; the JSON carries it only when set.
    entryway: str = ""

    # The entryway's bends (step 369): one per corner of its route, wall to dead end,
    # ``(x, y, back, on)``: the corner as an offset from its ``from`` point (so it moves with
    # the passage), and how far its bend is cut back along the leg in and on along the leg
    # out (u; both 0 for a square bend). ``routing.corridor_route`` takes its legs from the
    # corners, ``routing.entryway_line`` its built line from the cuts. Empty for every other
    # corridor and a Z or L entryway from before step 369; the JSON carries it only when set.
    turns: List[Tuple[float, float, float, float]] = field(default_factory=list)

    # The material of the frames that break up its long, straight, level stretches (step 497);
    # where they stand is worked out from the plan (``shapes.passage_frames``). "" for a passage
    # with none, and every one from before step 497; the JSON carries it only when set.
    frames: str = ""

    # Back-compat: `floor_z` as an alias that sets both ends flat
    @property
    def floor_z(self) -> float:
        return self.from_z

    @floor_z.setter
    def floor_z(self, value: float) -> None:
        self.from_z = value
        self.to_z = value


@dataclass
class LightSpec:
    """A point light."""
    id: str
    x: float
    y: float
    z: float
    r: float = 1.0
    g: float = 0.6
    b: float = 0.2
    radius: float = 40.0


@dataclass
class PlantSpec:
    """A tree or bush stood in a room (``generators.vegetation.planted``): the Species
    ``species`` of the vegetation kit ``kit`` (``styles/vegetation.json``), its model's
    origin (``x``, ``y``, ``z``: the ground under the trunk), ``yaw`` (radians) and
    ``scale``. The material test zone stands one of each Species in a room."""
    kit: str
    species: str
    x: float
    y: float
    z: float
    yaw: float = 0.0
    scale: float = 1.0


@dataclass
class LadderSpec:
    """A placed ladder (step 308, ``generators.ladders``): advisory record of the ladder a
    corridor is climbed by, as the builder places it. ``foot`` is the model's origin (the foot's
    middle, on the lower floor) and ``top`` the middle of its top (``overshoot`` over the upper
    floor); ``yaw``, ``lean`` (degrees, toward the wall) and ``model`` (its ZON model name,
    ``OBJ_LADDER_<RACE>_<length>.MOD``) how it stands; ``end`` ``"ledge"`` or ``"hatch"``;
    ``race`` whose scale it is built at, ``length`` its rails' length. The walk gate links its
    foot and top only where a model so named stands at it (``analyzer.traverse.find_climbs``)."""
    corridor: str
    foot: Tuple[float, float, float]
    top: Tuple[float, float, float]
    yaw: float = 0.0
    lean: float = 0.0
    model: str = ""
    end: str = "ledge"
    race: str = ""
    length: float = 0.0

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "LadderSpec":
        d = dict(d)
        d["foot"] = tuple(float(v) for v in d["foot"])
        d["top"] = tuple(float(v) for v in d["top"])
        return cls(**d)


@dataclass
class RegionSpec:
    """
    A region volume (water, lava, zoneline, etc).

    *kind* is one of: water, lava, pvp, zoneline, ice, generic.
    """
    id: str
    kind: str                   # water | lava | pvp | zoneline | ice | generic
    center_x: float
    center_y: float
    center_z: float
    extent_x: float = 30.0      # half-widths
    extent_y: float = 30.0
    extent_z: float = 10.0


@dataclass
class GateSpec:
    """
    A lock-and-key gate: a locked door on a corridor, and the key that opens
    it placed in a room reachable before the lock. Guarantees solvable
    progression (the key is always obtainable before the door that needs it).

    This is carried as data for the EQEmu export (a door object + a key item);
    the geometry backend can also place a visible door MOD at the lock point.
    """
    id: str
    corridor_id: str            # which corridor this door sits on
    lock_x: float               # world position of the locked door
    lock_y: float
    lock_z: float
    key_room_id: str            # room where the key is found
    key_x: float                # world position of the key placement
    key_y: float
    key_z: float
    tier: int = 0               # nesting depth (0 = outermost lock)


@dataclass
class MaterialSpec:
    """
    A material definition. The *texture* is a DDS filename that will be
    generated (Phase 3) or supplied as a placeholder.
    """
    name: str                   # logical name referenced by rooms/corridors
    texture: str                # DDS filename, e.g. "stone_wall.dds"
    shader: str = "Opaque_MaxCB1.fx"
    description: str = ""        # what the texture shows, in words
    # Placeholder solid colour (RGBA 0-255) used until a real texture exists
    color: Tuple[int, int, int] = (128, 128, 128)
    # World units per texture repeat on surfaces using this material
    # (interesting textures spec Req 6). None keeps the box backend's
    # historical 100 u; the builder sets it from the theme's measured
    # Texture_Profile, so the choice is recorded with the zone.
    texel_density: Optional[float] = None


def _room_dict(room: RoomSpec) -> Dict[str, Any]:
    """A room's JSON; ``kind`` and ``outline`` only when set (classic rooms
    carry neither)."""
    d = asdict(room)
    for key in ("kind", "tags", "look", "wall_base", "wall_trim", "wall_cap", "door_surround", "wall_frieze", "wall_panel",
                "outline", "features", "pois"):
        if not d.get(key):
            d.pop(key, None)
    for key in ("lift", "drop", "extra_doors"):     # empty on most rooms
        if "outline" in d and not d["outline"][key]:
            del d["outline"][key]
    return d


def _corridor_dict(cor: CorridorSpec) -> Dict[str, Any]:
    """A corridor's JSON; ``side``, ``bridge``, ``rough``, ``wind``, ``path``, ``entry``,
    ``transition``, ``threshold``, ``drop``, ``drop_return`` and ``shaft`` only when set (step 6 corridors
    carry none of them; ``wind`` only when a leg winds)."""
    d = asdict(cor)
    for key in ("side", "bridge", "rough", "path", "entry", "transition", "threshold", "drop",
                "drop_return", "shaft", "pit", "ladder", "hidden", "entryway", "turns", "frames"):
        if not d.get(key):
            d.pop(key, None)
    if not any(d.get("wind") or ()):
        d.pop("wind", None)
    return d


@dataclass
class DistrictSpec:
    """One District of a multi-District dungeon (districts spec Req 1, umbrella
    "DistrictSpec"). Label data: realised through its rooms' palette and light,
    never written into geometry.

    Room and corridor references are ids (as ``GateSpec`` and
    ``CorridorSpec.from_room`` use).
    """
    id: int                                   # 0 = the District holding the zone entrance
    purpose: str = ""                         # an archetype name (semantics.ARCHETYPES)
    entrance_room: str = ""                   # zone entrance, or the child side of its Threshold
    climax_room: str = ""
    room_ids: List[str] = field(default_factory=list)
    threshold_corridor: Optional[str] = None  # corridor id into this District; None for 0
    relationship: str = ""                    # shared across the zone
    palette: str = ""
    light_mood: str = ""
    # The District's own race (district races Req 4): its rooms and corridors are
    # sized by its body height, a Threshold by the smaller of its two Districts'.
    # "" is the zone's race (``ZoneSpec.dungeon_race``); written only when set.
    race: str = ""
    # An abandoned District's collapsed passages (S-456-Req-2): the room pairs whose link
    # the collapse dropped, as ``[room id, room id]``. Written only when set.
    collapsed: List[List[str]] = field(default_factory=list)


def _district_dict(district: DistrictSpec) -> Dict[str, Any]:
    """A District's JSON; ``race`` and ``collapsed`` only when set (a District without
    either is the JSON it always was)."""
    d = asdict(district)
    for key in ("race", "collapsed"):
        if not d.get(key):
            d.pop(key, None)
    return d


# ---------------------------------------------------------------------------
# Top-level spec
# ---------------------------------------------------------------------------

@dataclass
class ZoneSpec:
    """
    Complete description of a zone to generate.

    Usage::

        spec = ZoneSpec(name="myrealm", zone_type="dungeon")
        spec.materials["wall"] = MaterialSpec("wall", "stone_wall.dds", color=(90,85,80))
        spec.rooms.append(RoomSpec("entry", 0, 0, width=300, depth=300, height=80))
        spec.save("myrealm.json")
    """
    name: str
    zone_type: str = "dungeon"
    style_profile: str = "dungeon"

    # The random seed this spec was generated from. Threaded through so the
    # geometry backends (cave/terrain) seed from the *user seed* rather than a
    # hash of the (timestamped, always-unique) name — otherwise pinning a seed
    # couldn't reproduce an organic/outdoor zone. None = hand-authored spec with
    # no recorded seed; backends then fall back to a stable hash of the name.
    seed: Optional[int] = None

    # Content / semantic layer (dungeon theme). A theme is archetype × race ×
    # elemental tint; these are advisory metadata realised by the pipeline.
    #   dungeon_theme  — archetype label ("fortress", "temple", "sunken_ruin"…).
    #   dungeon_race   — inhabiting race, a global scale multiplier ("giant"…).
    #   elemental_tint — optional overlay ("lava" | "ice" | "water" | "").
    dungeon_theme: str = ""
    dungeon_race: str = ""
    elemental_tint: str = ""

    ambient_light: Tuple[float, float, float] = (0.1, 0.1, 0.12)
    safe_point: Tuple[float, float, float] = (0.0, 0.0, 0.0)

    materials: Dict[str, MaterialSpec] = field(default_factory=dict)
    rooms: List[RoomSpec]       = field(default_factory=list)
    corridors: List[CorridorSpec] = field(default_factory=list)
    lights: List[LightSpec]     = field(default_factory=list)
    regions: List[RegionSpec]   = field(default_factory=list)
    gates: List["GateSpec"]     = field(default_factory=list)

    # Open-world wilderness payload (wilderness spec task 2). ``None`` for every
    # room-graph zone. When set it carries the inputs the wilderness pipeline
    # rebuilds the landscape from: ``{"biome": str, "edges": {side: type}}``.
    # Omitted from ``to_dict()`` when unset so dungeon/city output is unchanged.
    wilderness: Optional[Dict[str, Any]] = None

    # Height of the visual water plane (wilderness spec task 6). ``None`` for
    # zones with no water level; omitted from ``to_dict()`` when unset.
    water_level: Optional[float] = None

    # The layout engine's record (graph-layout Req 7.5): engine, rule set and
    # layers, the rules applied, each room's kind / size class / district,
    # edge_fidelity, relations_broken. ``None`` for classic layouts and left
    # out of ``to_dict()`` then (G1: classic Zone_Spec JSON unchanged). The
    # builder adds the shape measures when it writes the sidecar.
    layout: Optional[Dict[str, Any]] = None

    # Sites in the wilderness (POIs spec Req 8.1; read by wilderness and
    # outdoor-dungeon builds only). ``sites`` is the Sites control (none,
    # sparse, normal, dense); ``inhabitant`` pins one Inhabitant ("" = the
    # biome's mix); ``sites_source`` says who set the control (default, cli,
    # web; "prompt" in old saves), as ``trees_source`` does. Left out of ``to_dict()`` at
    # their defaults, so existing spec JSON is unchanged.
    sites: str = "normal"
    inhabitant: str = ""
    sites_source: str = "default"

    # Props in rooms (room-decor spec Req 10; dungeon, city and outdoor-dungeon
    # builds). ``decor`` is the Decor control (none, sparse, normal, dense);
    # ``None`` means nobody chose one: ``ZoneBuilder`` then places nothing and
    # ``generate_validated`` (the CLI and Server path) resolves it to the
    # default control. ``decor_seed`` salts the Props' own streams (``None``:
    # the zone's seed). Left out of ``to_dict()`` while unset.
    decor: Optional[str] = None
    decor_seed: Optional[int] = None
    # The Attach stage's seed (world-sockets Req 4): the rooms' layout, walls, Scales and
    # Features and the Sites' placement. ``None``: ``seed``. The World, textures and trees
    # stay on ``seed``. Left out of ``to_dict()`` while unset, so the spec hash holds.
    rooms_seed: Optional[int] = None
    # Rooms that keep their own decor seed (partial-rebuild Req 3): room id -> the seed its
    # Props are placed with. Whether a room is bare is still drawn with the zone's decor seed
    # (``builder.decor_for``). Left out of ``to_dict()`` while empty.
    room_decor_seeds: Dict[str, int] = field(default_factory=dict)
    # The plan's Winding (winding-control Req 3): what every rough corridor's tunnel wander is
    # multiplied by (``wall_styles.tunnel_rules_for``). Left out of ``to_dict()`` at 1.0.
    winding: float = 1.0
    # The plan's Hall length (hall-length Req 1): what its layout's room spacing was scaled
    # by (``layout.LayoutGenerator``'s ``hall_length``). Left out of ``to_dict()`` at 1.0.
    hall_length: float = 1.0
    # Districts (districts spec Req 1): empty for a one-District zone. Left out of
    # ``to_dict()`` while empty, so existing spec JSON is unchanged.
    districts: List[DistrictSpec] = field(default_factory=list)
    # The plan's District notes for this spec (districts spec Req 4.3: ``districts_ignored``,
    # ``districts_reduced``, ...), which ``ZoneBuilder.build`` adds to the build's warnings, so a
    # rebuild or an edit of the saved spec keeps them. Left out of ``to_dict()`` while empty.
    notes: List[str] = field(default_factory=list)
    # Ladders (step 308, ``generators.ladders``): ``None`` until the builder has chosen them
    # (a spec from before step 308, or fresh from the layout), then the ladders placed, one
    # per corridor whose ``ladder`` is set. Left out of ``to_dict()`` while ``None``.
    ladders: Optional[List[LadderSpec]] = None
    # Trees and bushes stood in rooms (``PlantSpec``); left out of ``to_dict()`` while empty.
    plants: List[PlantSpec] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "zone_type": self.zone_type,
            "style_profile": self.style_profile,
            "seed": self.seed,
            "dungeon_theme": self.dungeon_theme,
            "dungeon_race": self.dungeon_race,
            "elemental_tint": self.elemental_tint,
            "ambient_light": list(self.ambient_light),
            "safe_point": list(self.safe_point),
            "materials": {k: asdict(v) for k, v in self.materials.items()},
            "rooms": [_room_dict(r) for r in self.rooms],
            "corridors": [_corridor_dict(c) for c in self.corridors],
            "lights": [asdict(l) for l in self.lights],
            "regions": [asdict(r) for r in self.regions],
            "gates": [asdict(g) for g in self.gates],
            **({"wilderness": self.wilderness} if self.wilderness is not None else {}),
            **({"water_level": self.water_level} if self.water_level is not None else {}),
            **({"layout": self.layout} if self.layout is not None else {}),
            **({"sites": self.sites} if self.sites != "normal" else {}),
            **({"inhabitant": self.inhabitant} if self.inhabitant else {}),
            **({"sites_source": self.sites_source} if self.sites_source != "default" else {}),
            **({"decor": self.decor} if self.decor is not None else {}),
            **({"decor_seed": self.decor_seed} if self.decor_seed is not None else {}),
            **({"rooms_seed": self.rooms_seed} if self.rooms_seed is not None else {}),
            **({"room_decor_seeds": dict(self.room_decor_seeds)} if self.room_decor_seeds else {}),
            **({"winding": float(self.winding)} if self.winding != 1.0 else {}),
            **({"hall_length": float(self.hall_length)} if self.hall_length != 1.0 else {}),
            **({"districts": [_district_dict(x) for x in self.districts]} if self.districts else {}),
            **({"notes": list(self.notes)} if self.notes else {}),
            **({"ladders": [asdict(x) for x in self.ladders]} if self.ladders is not None else {}),
            **({"plants": [asdict(x) for x in self.plants]} if self.plants else {}),
        }

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2))
        return p

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ZoneSpec":
        # Legacy LOAD boundary (Req 11.1, 11.2 / Property 12): prefer
        # ``zone_type``, accept the legacy ``theme`` key, map the legacy
        # ``outdoor`` value to ``wilderness`` and any undefined value (including
        # the removed-in-M0 "cave" theme) to ``dungeon``.
        zone_type = canonical_zone_type(read_zone_type(d)) or DEFAULT_ZONE_TYPE
        spec = cls(
            name=d["name"],
            zone_type=zone_type,
            style_profile=d.get("style_profile", "dungeon"),
            seed=d.get("seed"),
            dungeon_theme=d.get("dungeon_theme", ""),
            dungeon_race=d.get("dungeon_race", ""),
            elemental_tint=d.get("elemental_tint", ""),
            ambient_light=tuple(d.get("ambient_light", (0.1, 0.1, 0.12))),
            safe_point=tuple(d.get("safe_point", (0.0, 0.0, 0.0))),
            wilderness=d.get("wilderness"),
            water_level=d.get("water_level"),
            layout=d.get("layout"),
            sites=d.get("sites", "normal"),
            inhabitant=d.get("inhabitant", ""),
            sites_source=d.get("sites_source", "default"),
            decor=d.get("decor"),
            decor_seed=d.get("decor_seed"),
            rooms_seed=d.get("rooms_seed"),
            room_decor_seeds={str(k): int(v) for k, v in (d.get("room_decor_seeds") or {}).items()},
            notes=[str(n) for n in d.get("notes") or []],
            winding=float(d.get("winding", 1.0)),
            hall_length=float(d.get("hall_length", 1.0)),
        )
        for k, mv in d.get("materials", {}).items():
            mv = dict(mv)
            if "color" in mv:
                mv["color"] = tuple(mv["color"])
            spec.materials[k] = MaterialSpec(**mv)
        for r in d.get("rooms", []):
            r = dict(r)
            if r.get("outline"):
                r["outline"] = Outline.from_dict(r["outline"])
            r["features"] = [Feature.from_dict(x) for x in r.get("features", [])]
            r["pois"] = [POI.from_dict(x) for x in r.get("pois", [])]
            spec.rooms.append(RoomSpec(**r))
        for c in d.get("corridors", []):
            c = dict(c)
            if c.get("transition"):
                c["transition"] = Transition(**c["transition"])
            if c.get("hidden"):
                c["hidden"] = HiddenWall(**c["hidden"])
            if c.get("path"):
                c["path"] = [(float(x), float(y)) for x, y in c["path"]]
            if c.get("turns"):
                c["turns"] = [tuple(float(v) for v in t) for t in c["turns"]]
            spec.corridors.append(CorridorSpec(**c))
        for l in d.get("lights", []):
            spec.lights.append(LightSpec(**l))
        for rg in d.get("regions", []):
            spec.regions.append(RegionSpec(**rg))
        for g in d.get("gates", []):
            spec.gates.append(GateSpec(**g))
        if d.get("ladders") is not None:
            spec.ladders = [LadderSpec.from_dict(x) for x in d["ladders"]]
        for x in d.get("plants") or []:
            spec.plants.append(PlantSpec(**x))
        for x in d.get("districts") or []:
            x = dict(x)
            x["room_ids"] = [str(r) for r in x.get("room_ids", [])]
            spec.districts.append(DistrictSpec(**x))
        return spec

    @classmethod
    def load(cls, path: str | Path) -> "ZoneSpec":
        return cls.from_dict(json.loads(Path(path).read_text()))

    # ------------------------------------------------------------------
    # Convenience builders
    # ------------------------------------------------------------------

    def add_material(self, name: str, texture: str, shader: str = "Opaque_MaxCB1.fx",
                     color: Tuple[int, int, int] = (128, 128, 128),
                     description: str = "") -> MaterialSpec:
        m = MaterialSpec(name=name, texture=texture, shader=shader, color=color,
                         description=description)
        self.materials[name] = m
        return m

    def __repr__(self) -> str:
        return (
            f"ZoneSpec({self.name!r}, zone_type={self.zone_type!r}, "
            f"rooms={len(self.rooms)}, corridors={len(self.corridors)}, "
            f"lights={len(self.lights)}, regions={len(self.regions)}, "
            f"gates={len(self.gates)})"
        )
