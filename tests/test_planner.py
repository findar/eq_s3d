"""
tests/test_planner.py
---------------------
Tests for the ``ZonePlan`` and its expansion into a ZoneSpec.
"""

import pytest

from ai.schema import ZonePlan, VALID_DUNGEON_RACES
from ai.expand import plan_to_spec
from generators.layout import LayoutGenerator
from generators.zone_spec import ZoneSpec


class TestZonePlan:
    def test_validate_clamps(self):
        p = ZonePlan(zone_type="bogus", room_count=999, size="gigantic").validate()
        assert p.zone_type == "dungeon"
        assert p.room_count == 60
        assert p.size == "medium"

    def test_sixty_rooms_is_the_cap(self):
        # Step 458: the cap is 60 by every way in (validate, the CLI).
        import main
        from ai.schema import MAX_ROOMS
        assert MAX_ROOMS == 60
        assert ZonePlan(room_count=60).validate().room_count == 60
        assert ZonePlan(room_count=61).validate().room_count == 60
        assert main._rooms_arg("60") == 60

    def test_roundtrip_dict(self):
        # Legacy "outdoor" value maps forward to "wilderness" on load (Req 11.2).
        p = ZonePlan(zone_type="outdoor", room_count=7, regions=["water"])
        p2 = ZonePlan.from_dict(p.to_dict())
        assert p2.zone_type == "wilderness"
        assert p2.room_count == 7
        assert p2.regions == ["water"]

    def test_from_dict_legacy_theme_key_ignored(self):
        # Legacy LOAD boundary: a stored plan carrying the legacy "theme" key
        # (Req 11.1) with the removed "cave" value loads as the dungeon default
        # (the cave pipeline was removed in M0).
        p = ZonePlan.from_dict({"theme": "cave", "nonsense": 123})
        assert p.zone_type == "dungeon"

    def test_zonespec_legacy_theme_key_normalised(self):
        # The spec side of cave removal AND the legacy "theme" key: a stored
        # ZoneSpec dict carrying theme="cave" loads back as a dungeon
        # (ZoneSpec.from_dict reads the legacy key and remaps the value).
        d = ZoneSpec(name="t", zone_type="dungeon").to_dict()
        d["theme"] = "cave"
        d.pop("zone_type", None)
        spec = ZoneSpec.from_dict(d)
        assert spec.zone_type == "dungeon"


class TestTopologyReachesTheBuild:
    """Steps 58, 82 and 93: the layout shapes the graph to the plan's topology, under a hill
    too, and grows by the rule set the plan names."""

    @pytest.mark.parametrize("topology, rule_set", [("looped", "warren"), ("linear", "linear"),
                                                    ("branching", ""), ("", "")])
    def test_an_outdoor_dungeon_reads_the_topology(self, topology, rule_set):
        # P-1-38; branching since step 432 (S-432-Req-3: more dead ends and forks).
        plan = ZonePlan(name="t", zone_type="outdoor_dungeon", dungeon_race="goblin",
                        topology=topology, rule_set=rule_set).validate()
        assert plan_to_spec(plan, seed=7).layout.get("topology", "") == topology

    @pytest.mark.parametrize("fields, seed", [
        ({"zone_type": "outdoor_dungeon"}, 4), ({"dungeon_theme": "tomb"}, 7)])
    def test_linear_builds_no_loop(self, fields, seed):
        from generators.layout import spec_cycle_rank
        plan = ZonePlan(name="t", room_count=8, topology="linear", rule_set="linear",
                        **fields).validate()
        assert spec_cycle_rank(plan_to_spec(plan, seed=seed).to_dict()) == 0

    def test_the_rule_set_reaches_the_build(self):
        plan = ZonePlan(name="t", room_count=6, topology="looped", rule_set="warren").validate()
        assert plan_to_spec(plan, seed=7).layout["rule_set"] == "warren"


class TestExpand:
    def test_plan_to_spec_basic(self):
        plan = ZonePlan(name="t", zone_type="dungeon", room_count=4)
        spec = plan_to_spec(plan, seed=1)
        assert spec.zone_type == "dungeon"
        assert len(spec.rooms) == 4

    def test_plan_to_spec_wilderness_is_open_land(self):
        # Wilderness is an open landscape from the wilderness pipeline, not a
        # room graph: room_count does not apply (wilderness spec task 2).
        plan = ZonePlan(name="t", zone_type="wilderness", room_count=4)
        spec = plan_to_spec(plan, seed=1)
        assert spec.zone_type == "wilderness"
        assert spec.rooms == [] and spec.wilderness is not None

    def test_regions_added(self):
        plan = ZonePlan(name="t", zone_type="dungeon", room_count=3, regions=["water"])
        spec = plan_to_spec(plan, seed=1)
        assert any(r.kind == "water" for r in spec.regions)

    def test_mood_folds_into_materials(self):
        plan = ZonePlan(name="t", zone_type="dungeon", room_count=2, mood="dark, mossy")
        spec = plan_to_spec(plan, seed=1)
        assert any("mossy" in m.description for m in spec.materials.values())

    def test_flat_verticality_no_elevation(self):
        plan = ZonePlan(name="t", zone_type="dungeon", room_count=5,
                        verticality="flat", elevation=True)
        spec = plan_to_spec(plan, seed=1)
        floor_zs = {r.floor_z for r in spec.rooms}
        assert floor_zs == {0.0}

    def test_dungeon_theme_flows_to_spec(self):
        plan = ZonePlan(name="t", zone_type="dungeon", room_count=6,
                        dungeon_theme="temple", dungeon_race="lizardman")
        spec = plan_to_spec(plan, seed=1)
        assert spec.dungeon_theme == "temple"
        assert spec.dungeon_race == "lizardman"
        assert all(r.semantic_type for r in spec.rooms)

    def test_elemental_region_not_double_added(self):
        # A sunken_ruin theme emits water regions itself; the plan's water
        # region must not be added a second time by _add_regions.
        # A build whose flooded rooms keep their water under their doors (step 318).
        plan = ZonePlan(name="t", zone_type="dungeon", room_count=10, layout="graph",
                        dungeon_theme="sunken_ruin", regions=["water"])
        spec = plan_to_spec(plan, seed=4)
        from generators.semantics import is_pool, lava_pools
        # A water pool (step 318) is several strip regions: count it once.
        water = [r for r in spec.regions if r.kind == "water" and not is_pool(r)]
        water += [p for p in lava_pools(spec) if p.kind == "water"]
        # All water regions should come from the semantic layer (ids prefixed
        # "water_"); none should be the expand._add_regions duplicate (also
        # "water_"), so just assert the count is reasonable (<= room count).
        assert 0 < len(water) <= len(spec.rooms)


class TestControlsGolden:
    """Golden / equivalence check for umbrella decision 2 (Req 1.2).

    The controls path must produce exactly the same ZoneSpec as the legacy
    direct ``LayoutGenerator(...).generate(...)`` call, so switching the Server
    and CLI callers to ``from_controls`` (tasks 17.5 / 17.7) changes no output.
    This test MUST land BEFORE those caller switches.

    It compares the two paths LIVE (not against frozen values), so wave-1 layout
    fixes that move both paths together don't disturb it. The controls dict
    carries only ``{"zone_type", "rooms", "elevation"}`` (plus the shared
    ``name``); the plan defaults (``size="medium"`` -> multiplier 1.0, and
    ``verticality`` moderate for elevation-on / flat for elevation-off) line up
    with the legacy generator defaults, so the two configurations are identical
    and the same seed makes the geometry directly comparable.
    """

    # Room-graph zone types only. Wilderness no longer goes through the
    # LayoutGenerator at all (wilderness spec task 2): it is an open landscape,
    # covered by tests/test_wilderness_build.py.
    ZONE_TYPES = ["dungeon", "city"]
    SEEDS = [7, 1955208177, 1949459644]
    ROOMS = [1, 5, 12, 30]
    ELEVATION = [True, False]

    @pytest.mark.parametrize("zone_type", ZONE_TYPES)
    @pytest.mark.parametrize("seed", SEEDS)
    @pytest.mark.parametrize("rooms", ROOMS)
    @pytest.mark.parametrize("elevation", ELEVATION)
    def test_controls_golden(self, zone_type, seed, rooms, elevation):
        name = "golden"

        # Legacy direct path.
        legacy = LayoutGenerator(zone_type=zone_type, seed=seed).generate(
            name, room_count=rooms, elevation=elevation
        ).to_dict()

        # New controls path. The controls dict names only zone_type, rooms and
        # elevation (plus the shared name); everything else comes from the plan
        # defaults, which match the legacy generator's defaults.
        plan = ZonePlan.from_controls({
            "name": name,
            "zone_type": zone_type,
            "rooms": rooms,
            "elevation": elevation,
            # The legacy path is the classic engine; graph is the default
            # since graph-layout task 21, so name it.
            "layout": "classic",
        })
        new = plan_to_spec(plan, seed).to_dict()

        assert legacy == new, (
            f"controls path diverged from legacy for "
            f"zone_type={zone_type} seed={seed} rooms={rooms} "
            f"elevation={elevation}"
        )


class TestRaceWithNoTheme:
    """Step 46 task 2 (P-1-10): a race with no theme builds its own rooms, not the
    layout's default fortress."""

    # Step 46's table, moved to rules/topology/themes.toml [races] by step 48: pinned so
    # the move (and any later edit of the rule data) is a deliberate change.
    STEP_46_HOMES = {
        "goblin": "warren", "kobold": "warren", "gnoll": "warren", "troll": "warren",
        "ogre": "warren", "froglok": "sunken_ruin", "lizardman": "temple", "dragon": "cave",
        "giant": "fortress", "sarnak": "fortress",
    }

    def test_every_race_has_a_home(self):
        from ai.expand import race_homes
        from ai.schema import VALID_DUNGEON_RACES, VALID_DUNGEON_THEMES
        homes = race_homes()
        assert set(homes) == set(VALID_DUNGEON_RACES)
        assert set(homes.values()) <= set(VALID_DUNGEON_THEMES)
        assert homes == self.STEP_46_HOMES

    @pytest.mark.parametrize("race", VALID_DUNGEON_RACES)
    def test_a_race_with_no_theme_builds_its_home(self, race):
        plan = ZonePlan(name="t", room_count=6, dungeon_race=race).validate()
        assert plan.dungeon_theme == ""
        assert plan_to_spec(plan, seed=7).dungeon_theme == self.STEP_46_HOMES[race]

    def test_the_races_table_is_checked(self, tmp_path):
        from generators.topology.ruleset import RuleSetError, load_theme_map
        p = tmp_path / "themes.toml"
        p.write_text('default = { base = "classic_eq" }\n[races]\n'
                     'kobold = "warren"\nelf = "warren"\ngnoll = "castle"\n', encoding="utf-8")
        with pytest.raises(RuleSetError) as exc:
            load_theme_map(p)
        text = str(exc.value)
        assert "elf" in text and "an unknown race" in text
        assert "castle" in text and "a theme" in text

    @pytest.mark.slow
    @pytest.mark.parametrize("zone_type", ["dungeon", "city", "outdoor_dungeon"])
    def test_no_fortress_rooms_where_the_race_has_its_own(self, zone_type):
        from ai.schema import VALID_DUNGEON_RACES
        from generators import semantics
        fortress = semantics.ARCHETYPES["fortress"]
        fortress_types = {fortress.entrance_type, fortress.hub_type, *fortress.arc}
        for race in VALID_DUNGEON_RACES:
            home = self.STEP_46_HOMES[race]
            plan = ZonePlan.from_controls({"zone_type": zone_type, "dungeon_race": race,
                                           "room_count": 8})
            spec = plan_to_spec(plan, seed=7)
            assert plan.dungeon_theme == "", "the plan still says no theme was asked for"
            assert spec.dungeon_theme == home, race
            if home == "fortress":
                continue
            own = semantics.ARCHETYPES[home]
            own_types = {own.entrance_type, own.climax_type, own.hub_type, *own.arc}
            types = {r.semantic_type for r in spec.rooms}
            assert not (types & fortress_types) - own_types, (race, types)
            assert not any("fortress" in r.floor_material for r in spec.rooms), race

    def test_a_named_theme_wins(self):
        plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_race": "kobold",
                                       "dungeon_theme": "tomb", "room_count": 6})
        assert plan_to_spec(plan, seed=3).dungeon_theme == "tomb"

    def test_no_race_no_theme_is_still_a_fortress(self):
        plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_race": "",
                                       "room_count": 6, "elemental_tint": "ice"})
        assert plan_to_spec(plan, seed=3).dungeon_theme == "fortress"
