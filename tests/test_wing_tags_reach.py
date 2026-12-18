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
