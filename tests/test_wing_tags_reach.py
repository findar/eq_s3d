"""Every tag a rule tests is one a build can give (rules/topology/layers sacred, frozen, ruined,
infested and fungus): each theme that takes one of these wings tags rooms with it in some build,
and those rooms take the room types the purpose rules name for the tag."""

import random
from pathlib import Path

import pytest

from generators.purposes import load_purposes
from generators.topology import ruleset as R
from generators.topology.preview import finish
from generators.topology.rewrite import BuildContext, grow

ROOT = Path(__file__).resolve().parents[1] / "rules" / "topology"

CASES = [("temple", "sacred"), ("ice_keep", "frozen"),
         ("tomb", "ruined"), ("sunken_ruin", "ruined"), ("warren", "infested"),
         ("cave", "fungus"), ("mine_delve", "fungus")]


@pytest.mark.parametrize("theme,tag", CASES)
def test_a_theme_with_the_wing_gives_its_tag(theme, tag):
    rs = R.load_for_theme(ROOT, theme)
    tagged = 0
    for seed in range(1, 7):
        for n in (12, 20, 30):
            ctx = BuildContext(theme=theme, race=None, race_scale=1.0, zone_type="dungeon",
                               room_count=n)
            rng = random.Random(seed)
            g = grow(rs, n, rng, ctx).graph
            finish(g, rs, rng)
            tagged += sum(1 for x in g.rooms() if tag in x.tags)
    assert tagged, f"no {theme} build tags a room {tag}"


@pytest.mark.parametrize("tag,kind,types", [
    ("sacred", "chamber", {"shrine", "ritual_chamber"}),
    ("ruined", "chamber", {"collapsed_gallery"}),
    ("infested", "lair", {"warren", "grotto"}),
    ("fungus", "lair", {"grotto", "sump"})])
def test_a_tagged_room_takes_the_tags_room_types(tag, kind, types):
    p = load_purposes()
    theme = next(iter(p.themes))
    assert set(p.kind_types(theme, tags=[tag])[kind]) == types


# ---------------------------------------------------------------------------
# One room per tag, on its own: what each rule family does with a room that carries the tag,
# away from any wing or build, so a change to one tag's rules shows up here by name.
# ---------------------------------------------------------------------------

#: tag -> (kind, the room type its purpose rules give it, whether scales.toml has a line for it)
ROOMS = {
    "sacred": ("chamber", "shrine", True),
    "ruined": ("chamber", "collapsed_gallery", True),
    "infested": ("lair", "warren", True),
    "frozen": ("chamber", "barracks", True),
    "fungus": ("lair", "grotto", False),
}


@pytest.fixture(scope="module")
def decor():
    from generators.decor.rules import load_decor
    return load_decor()


@pytest.fixture(scope="module")
def scales():
    from generators.room_scales import load_scales
    return load_scales()


@pytest.mark.parametrize("tag", sorted(ROOMS))
def test_a_room_with_the_tag_takes_its_decor_recipe(tag, decor):
    from generators.conditions import room_facts
    kind, room_type, _ = ROOMS[tag]
    facts = room_facts(theme="temple", kind=kind, room_type=room_type, tags=[tag])
    plain = room_facts(theme="temple", kind=kind, room_type=room_type, tags=[])
    tagged = decor.recipe_for(room_type, kind, facts=facts)
    untagged = decor.recipe_for(room_type, kind, facts=plain)
    assert len(tagged) == len(untagged) + 1, f"no decor [[when]] recipe joins a {tag} room"


@pytest.mark.parametrize("tag", sorted(t for t, r in ROOMS.items() if r[2]))
def test_a_room_with_the_tag_takes_its_scale_layer(tag, scales):
    kind, room_type, _ = ROOMS[tag]
    tagged = scales.layers_for(theme="temple", kind=kind, room_type=room_type, tags=[tag])
    plain = scales.layers_for(theme="temple", kind=kind, room_type=room_type, tags=[])
    assert len(tagged) == len(plain) + 1, f"no scales [[when]] layer holds for a {tag} room"


@pytest.mark.parametrize("tag", sorted(t for t in ROOMS if t != "frozen"))   # frozen has no
def test_a_room_with_the_tag_gets_a_room_type_the_tag_allows(tag):            # purpose rule
    kind, room_type, _ = ROOMS[tag]
    p = load_purposes()
    assert room_type in p.kind_types("temple", tags=[tag])[kind]



#: The test rule set's wings, one per tag.
SHOWCASE = ("sacred", "frozen", "ruined", "infested", "fungus")


@pytest.mark.parametrize("rooms", [16, 30, 60])
def test_the_showcase_rule_set_gives_every_tag_in_every_build(rooms):
    """rules/topology/tag_showcase.toml grows one wing for each tag, so from 16 rooms every
    build holds all five, with any theme (the theme's own layers don't fit it)."""
    rs = R.load_for_theme(ROOT, "temple", "tag_showcase")
    assert rs.layers == ()
    for seed in range(1, 11):
        ctx = BuildContext(theme="temple", race=None, race_scale=1.0, zone_type="dungeon",
                           room_count=rooms)
        rng = random.Random(seed)
        g = grow(rs, rooms, rng, ctx).graph
        finish(g, rs, rng)
        got = {t for x in g.rooms() for t in x.tags}
        assert set(SHOWCASE) <= got, (seed, sorted(got))


def test_a_whole_showcase_build_keeps_every_tag():
    """A whole 20-room build with the showcase set, as the viewer makes it: every tag reaches the
    built rooms, and each tagged room has a room type."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 20, "dungeon_theme": "temple",
                                   "rule_set": "tag_showcase"}, [])
    spec = plan_to_spec(plan, seed=1, warnings=[])
    tagged = [r for r in spec.rooms if set(r.tags) & set(SHOWCASE)]
    assert set(SHOWCASE) <= {t for r in tagged for t in r.tags}
    assert all(r.semantic_type for r in tagged)
