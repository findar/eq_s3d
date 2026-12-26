"""What a built shape is cut from (step 497, S-497-Req-6 and Req-7): the stone of a rail, a
block, a platform, a course round a drop or a step's front.

It goes by the families of the recipes of the floor the shape stands on and the wall beside it
(``textures.recipes``), never by a theme's name: on bare ground a shape is hewn from the rock, on
a laid floor it is cut stone of the kind the door frames wear.
"""

from __future__ import annotations

from typing import Optional, Tuple

from .textures.recipes import DOORFRAME_SUFFIX, NATURAL, resolve

#: What a shape is: cut from the rock it stands on or by, or laid in dressed stone.
HEWN, DRESSED = "hewn", "dressed"
#: The floors a shape is hewn from whatever the wall is.
ROCK_FLOORS = ("cave_rock", "ice")
#: The cut stone of a laid floor where neither its set nor its wall's has a frame.
FALLBACK_STONE = "fortress_doorframe_wall"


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


def stone_of(floor: str, wall: str, frame: str = "") -> Tuple[str, str]:
    """What a shape standing on ``floor`` beside ``wall`` is cut from: ``(HEWN or DRESSED, the
    material whose picture it wears)``. ``frame`` is the door frame of the room, if it has one."""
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
    return DRESSED, FALLBACK_STONE


def dressed_of(floor: str, wall: str, frame: str = "") -> str:
    """The cut stone for what is built on a laid floor's edges, or "" where the floor is natural
    ground: :func:`stone_of`'s where that is dressed, and the fallback on a laid floor between
    walls of ice."""
    kind, material = stone_of(floor, wall, frame)
    if kind == DRESSED:
        return material
    laid = _family(floor) not in NATURAL
    return FALLBACK_STONE if laid and _family(wall) == "ice" else ""
