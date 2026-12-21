"""
tests/test_wilderness_biome.py
------------------------------
The wilderness biome (Requirement 1): every landscape is planned as plains, the only biome
that ships, and a version that recorded a swapped biome still says so in its sidecar.
"""

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.wilderness.biome_resolve import (
    DEFAULT_BIOME,
    V1_BIOMES,
    BiomeSubstitution,
    WildernessIntent,
)


@pytest.mark.parametrize("zone_type", ["wilderness", "outdoor_dungeon"])
def test_a_plan_is_plains_with_no_swap_and_no_trees_of_its_own(zone_type):
    """S-464: the controls name no biome, so nothing is swapped, and without the Trees control
    the build's default density applies."""
    wild = plan_to_spec(ZonePlan(name="b", zone_type=zone_type, room_count=4), seed=1).wilderness
    assert wild["biome"] == DEFAULT_BIOME and DEFAULT_BIOME in V1_BIOMES
    assert not {"biome_substitution", "trees", "trees_source"} & set(wild)


def test_sidecar_record_shape():
    plain = WildernessIntent(biome="plains", requested_biome="plains")
    assert plain.substituted is False
    assert plain.sidecar_record() == {"biome": "plains"}

    swapped = WildernessIntent(
        biome="plains", requested_biome="desert",
        substitution=BiomeSubstitution(requested="desert", resolved="plains"))
    assert swapped.substituted is True
    assert swapped.sidecar_record() == {
        "biome": "plains", "substitution": {"requested": "desert", "resolved": "plains"}}
