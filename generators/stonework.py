"""What a built shape is cut from (step 497, S-497-Req-6 and Req-7): the stone of a rail, a
block, a platform, a course round a drop or a step's front.

It goes by the families of the recipes of the floor the shape stands on and the wall beside it
(``textures.recipes``), never by a theme's name: on bare ground a shape is hewn from the rock, on
a laid floor it is cut stone of the kind the door frames wear, and between walls of iron with no
stone frame it is blocks cut from the floor's stone.
"""

from __future__ import annotations

import math
from typing import Optional, Tuple

from .textures.factory import cut_frame_wall
from .textures.library import DOORWAY_PREFIX
from .textures.recipes import DOORFRAME_SUFFIX, NATURAL, frame_params, resolve

#: What a shape is: cut from the rock it stands on or by, or laid in dressed stone.
HEWN, DRESSED = "hewn", "dressed"
#: The walls of iron plates.
PLATES = "metal"
#: The floors a shape is hewn from whatever the wall is.
ROCK_FLOORS = ("cave_rock", "ice")
#: The cut stone of a laid floor where neither its set nor its wall's has a frame.
FALLBACK_STONE = "fortress_doorframe_wall"
#: The timber of a rail on natural ground: the pack picture a corridor's doorway frame takes.
TIMBER_STEM = "wall_wood_trimsheet"
TIMBER = f"doorway_{TIMBER_STEM}_wall"


def _family(name: str) -> Optional[str]:
    """The recipe family of material ``name``, or None where no recipe draws it."""
    recipe = resolve(name)
    return None if recipe is None else recipe.family


def _laid_frame(name: str) -> bool:
    """Whether ``name`` is a door frame of laid stone: a wall's own masonry, laid as a frame."""
    return name.endswith(DOORFRAME_SUFFIX + "_wall") and resolve(name) is not None


def _frame_of_set(material: str) -> Optional[str]:
    """The door frame of the texture set ``material`` belongs to, where the recipes have one.
    A set's rough rock (``tomb_rock_wall``) takes the set's own (``tomb_doorframe_wall``)."""
    texture_set = material.rpartition("_")[0].removesuffix("_rock")
    frame = f"{texture_set}{DOORFRAME_SUFFIX}_wall"
    return frame if _laid_frame(frame) else None


def cut_from_floor(floor: str) -> str:
    """The material of blocks cut in the colour of ``floor``, as a cut doorway frame is cut in its
    wall's (``factory.cut_frame_wall``)."""
    return f"{DOORWAY_PREFIX}{floor}_wall"


def stone_of(floor: str, wall: str, frame: str = "") -> Tuple[str, str]:
    """What a shape standing on ``floor`` beside ``wall`` is cut from: ``(HEWN or DRESSED, the
    material whose picture it wears)``. ``frame`` is the door frame of the room, if it has one.
    A passage's dark copy of a rock (S-502) is read as the rock."""
    from .textures.recipes import plain_rock
    wall = plain_rock(wall)
    ground, side = _family(floor), _family(wall)
    if ground in ROCK_FLOORS:
        return HEWN, floor
    if ground == "earth" and side in NATURAL:
        return HEWN, wall
    if _laid_frame(frame):
        return DRESSED, frame
    own = _frame_of_set(wall) or _frame_of_set(floor)
    if own:
        return DRESSED, own
    if side == "ice":
        return HEWN, wall
    if side == PLATES:
        return DRESSED, cut_from_floor(floor)    # no other set's sandstone among the iron
    return DRESSED, FALLBACK_STONE


def dressed_of(floor: str, wall: str, frame: str = "") -> str:
    """The cut stone for what is built on a laid floor's edges, or "" where the floor is natural
    ground: :func:`stone_of`'s where that is dressed, and blocks cut from the floor on a laid floor
    between walls of ice."""
    kind, material = stone_of(floor, wall, frame)
    if kind == DRESSED:
        return material
    laid = _family(floor) not in NATURAL
    return cut_from_floor(floor) if laid and _family(wall) == "ice" else ""


def pillar_stone(wall: str, base: str, frame: str = "") -> Tuple[str, str, str]:
    """What a pillar that reaches the roof is made of, between walls of ``wall`` whose foot is
    ``base``: ``(HEWN or DRESSED, its body's material, its foot's and cap's)``. Raw rock, clay or
    ice: the wall's own picture, whatever the floor is. An iron wall: its plates, between casings
    like its doors'. Any other: the room's stone wall between the stone of its door frame."""
    family = _family(wall)
    if family in NATURAL:
        return HEWN, wall, wall
    if family == PLATES:
        return DRESSED, wall, frame or wall
    body = base or wall
    if _laid_frame(frame):
        return DRESSED, body, frame
    return DRESSED, body, _frame_of_set(body) or FALLBACK_STONE


# The rails a zone needs (step 497, S-497-Req-6)
# ---------------------------------------------------------------------------

def rail_material(floor: str, wall: str) -> str:
    """The material a passage's rail wears, over ``floor`` between walls of ``wall``: cut stone
    on a laid floor, else timber."""
    return dressed_of(floor, wall) or TIMBER


def has_rail(corridor, rooms) -> bool:
    """Whether ``corridor`` builds a rail: along a bridge's deck, or over the well of a stair
    whose two lanes a rail parts. ``rooms`` maps room id to room."""
    from .shapes.bridges import bridge_layout
    from .shapes.stairs import stair_layout
    if corridor.bridge and bridge_layout(corridor, rooms) is not None:
        return True
    lay = stair_layout(corridor, rooms)
    if lay is None or lay.spiral or lay.pit or lay.cramped or lay.dug_ramp:
        return False
    if lay.well == "walled" or lay.divider > 1e-9:
        return False
    # an open well rails only the floor pairs that drop further than ``rail_over``
    return lay.well == "railed" or math.isfinite(lay.rail_over)


def add_stone_materials(spec) -> None:
    """Name in ``spec.materials`` what the zone's built shapes are cut from, so that a build draws
    its picture: the rails' first, then the blocks' and platforms', the drops' rims and the
    steps' fronts."""
    _add_rails_materials(spec)
    _add_block_materials(spec)
    _add_rim_materials(spec)
    _add_step_materials(spec)


def has_steps(corridor, rooms) -> bool:
    """Whether ``corridor`` builds steps: a planned stair's flights or a spiral (not a ramp, and
    not a water column's or a ladder's dry shaft), or a hand-counted stair. ``rooms`` maps room
    id to room."""
    from .shafts import shaft_fits
    from .shapes.stairs import stair_layout
    if corridor.steps > 0:
        return abs(corridor.to_z - corridor.from_z) > 0.01
    layout = stair_layout(corridor, rooms)
    if layout is None or layout.dug_ramp or layout.pit:
        return False
    column = corridor.shaft or corridor.ladder
    return not (column and shaft_fits(layout))


def stone_size(name: str) -> Tuple[float, float]:
    """How many pixels one stone of the cut stone ``name`` is along and across its picture: a
    door frame's strips, or the whole blocks of a picture cut from a floor."""
    recipe = resolve(name)
    if cut_frame_wall(name) is not None:
        return recipe.params["block"][0], recipe.params["block"][1]
    frame = recipe.params.get("frame") or frame_params(recipe.family, recipe.params)
    return frame["along"], frame["band"]


def _add_step_materials(spec) -> None:
    """The cut stone of the fronts of the steps on a laid floor: the passages' stairs', then the
    steps' into the sunken floors. Natural ground's fronts wear the floor, which the zone names
    already."""
    from .room_features import SUNKEN
    rooms = {room.id: room for room in spec.rooms}
    for corridor in spec.corridors:
        if has_steps(corridor, rooms):
            name = dressed_of(corridor.floor_material, corridor.wall_material)
            if name and name not in spec.materials:
                _add_frame_stone(spec, name, corridor.wall_material)
    for room in spec.rooms:
        if any(feature.kind == SUNKEN for feature in room.features):
            name = dressed_of(room.floor_material, room.wall_material, room.door_surround)
            if name and name not in spec.materials:
                _add_frame_stone(spec, name, room.wall_material)


def _add_rim_materials(spec) -> None:
    """The cut stone of the course round a drop, where a laid floor has one: a sunken floor, a
    pit or a pool, not a crack."""
    from .room_features import CUT_KINDS
    from .semantics import lava_pools
    pooled = {pool.room for pool in lava_pools(spec) if pool.form != "fissure"}
    for room in spec.rooms:
        holed = room.id in pooled or any(feature.kind in CUT_KINDS and feature.height < 0
                                         for feature in room.features)
        if holed:
            name = dressed_of(room.floor_material, room.wall_material, room.door_surround)
            if name and name not in spec.materials:
                _add_frame_stone(spec, name, room.wall_material)


def _add_block_materials(spec) -> None:
    """The cut stone of the rooms that hold a block or a platform. Hewn rock is the room's own
    floor or wall, which the zone names already."""
    for room in spec.rooms:
        if any(feature.kind in ("plinth", "dais") for feature in room.features):
            kind, name = stone_of(room.floor_material, room.wall_material, room.door_surround)
            if kind == DRESSED and name not in spec.materials:
                _add_frame_stone(spec, name, room.wall_material)


def _add_rails_materials(spec) -> None:
    """What the zone's rails wear. Nothing where the zone has no rail."""
    rooms = {room.id: room for room in spec.rooms}
    for corridor in spec.corridors:
        if has_rail(corridor, rooms):
            name = rail_material(corridor.floor_material, corridor.wall_material)
            if name not in spec.materials:
                register = _add_timber if name == TIMBER else _add_frame_stone
                register(spec, name, corridor.wall_material)


def _add_timber(spec, name: str, wall: str) -> None:
    """Name the timber as a corridor's doorway frame names it: the same colour and words, so one
    picture is asked for one way."""
    from .textures.library import load_png
    colour = load_png(TIMBER_STEM).reshape(-1, 3).mean(axis=0)
    spec.add_material(name, f"{name}.dds", shader=spec.materials[wall].shader,
                      color=tuple(int(round(c)) for c in colour),
                      description=f"doorway frame ({TIMBER_STEM})")


def _add_frame_stone(spec, name: str, wall: str) -> None:
    """Name a set's frame stone as a room's door frame names it: in the colour and words of the
    set's theme, whatever wall the rail stands by. Blocks cut from a floor take the floor's."""
    floor = cut_frame_wall(name)
    if floor is not None:
        source = spec.materials[floor]
        spec.add_material(name, f"{name}.dds", shader=source.shader, color=source.color,
                          description=f"blocks cut from {floor}")
        return
    texture_set = name.removesuffix(f"{DOORFRAME_SUFFIX}_wall")
    colour = _theme_wall(texture_set)
    if colour is None:
        own = spec.materials.get(f"{texture_set}_wall", spec.materials[wall])
        colour = (own.color, own.description or texture_set)
    spec.add_material(name, f"{name}.dds", shader=spec.materials[wall].shader, color=colour[0],
                      description=f"doorway frame of {colour[1]}")


def _theme_wall(texture_set: str):
    """(colour, words) of the walls of the theme whose surfaces ``texture_set`` names, after any
    race word: the theme that wears that tint, else the theme of that name. None if neither."""
    from ai.themes import themes
    from .semantics import set_race
    key = texture_set[len(set_race(texture_set)):].lstrip("_")
    theme = (next((t for t in themes() if t.tint == key), None)
             or next((t for t in themes() if t.name == key), None))
    if theme is None or "wall" not in theme.colours:
        return None
    return tuple(theme.colours["wall"].rgb), theme.colours["wall"].words
