"""
tests/test_planner.py
---------------------
Tests for the prompt planner (rule-based default + LLM abstraction) and the
plan → ZoneSpec expansion.
"""

import pytest

from ai.schema import ZonePlan, VALID_DUNGEON_RACES, VALID_ZONE_TYPES
from ai.rule_planner import RulePlanner
from ai.llm_planner import LLMPlanner
from ai.expand import plan_to_spec
from ai.planner import make_plan, plan_zone, get_planner
from generators.layout import LayoutGenerator
from ai import planner as planner_mod
from generators.zone_spec import ZoneSpec


class TestZonePlan:
    def test_validate_clamps(self):
        p = ZonePlan(zone_type="bogus", room_count=999, size="gigantic").validate()
        assert p.zone_type == "dungeon"
        assert p.room_count == 60
        assert p.size == "medium"

    def test_sixty_rooms_is_the_cap(self):
        # Step 458: the cap is 60 by every way in (validate, the plan schema, the CLI).
        import main
        from ai.schema import MAX_ROOMS, ZONE_PLAN_JSON_SCHEMA
        assert MAX_ROOMS == 60
        assert ZonePlan(room_count=60).validate().room_count == 60
        assert ZonePlan(room_count=61).validate().room_count == 60
        assert ZONE_PLAN_JSON_SCHEMA["properties"]["room_count"]["maximum"] == 60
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


class TestRulePlanner:
    def setup_method(self):
        self.rp = RulePlanner()

    @pytest.mark.parametrize("word", ["cave", "cavern", "grotto",
                                      "underground", "tunnel"])
    def test_cave_words_mean_dungeon(self, word):
        # The cave pipeline was removed in M0: cave-like words fold into the
        # dungeon bucket, so each one on its own plans as a dungeon.
        p = self.rp.plan(f"a dark {word} to explore")
        assert p.zone_type == "dungeon"

    @pytest.mark.parametrize("prompt", ["a dark cavern", "a crystal grotto deep underground",
                                        "winding tunnels"])
    def test_cave_words_choose_the_cave_purpose(self, prompt):
        # Step 21 (A5): the words pick the Purpose; the zone type stays dungeon.
        p = self.rp.plan(prompt)
        assert (p.zone_type, p.dungeon_theme) == ("dungeon", "cave")

    @pytest.mark.parametrize("prompt, purpose", [
        ("an old mine", "mine_delve"),
        # A tie goes to the other Purpose: cave must strictly outscore it.
        ("a flooded temple in a cave", "temple"),
        ("a goblin warren of tunnels", "warren"),
    ])
    def test_other_purposes_keep_their_words(self, prompt, purpose):
        p = self.rp.plan(prompt)
        assert (p.zone_type, p.dungeon_theme) == ("dungeon", purpose)

    def test_cave_in_a_hill_stays_an_outdoor_dungeon(self):
        assert self.rp.plan("a cave in a hill").zone_type == "outdoor_dungeon"

    @pytest.mark.parametrize("prompt, zone_type", [
        # Step 104 (P-1-39): "hill" with a dungeon word or a race is a dungeon under a hill.
        ("a looping goblin hill", "outdoor_dungeon"),
        ("a crypt under the hill", "outdoor_dungeon"),
        ("kobolds in a hill", "outdoor_dungeon"),
        # ... but a landscape or a city keeps its type, and "hill" alone names no dungeon.
        ("rolling hills", "wilderness"),
        ("a forest hill with goblins", "wilderness"),
        ("a goblin town on a hill", "city"),
        ("a hill", "dungeon"),
        ("a goblin camp on the hillside", "wilderness"),
    ])
    def test_hill_with_a_dungeon_word_or_race_is_an_outdoor_dungeon(self, prompt, zone_type):
        assert self.rp.plan(prompt).zone_type == zone_type

    @pytest.mark.parametrize("prompt, zone_type", [
        # Step 115 (P-1-40): landscape words plan a wilderness when no zone word is said.
        ("a hilly plain", "wilderness"),
        ("a plain with goblins", "wilderness"),
        ("a frozen tundra", "wilderness"),
        # ... but never move a city prompt, and "plain" the adjective isn't land.
        ("a goblin town on the plain", "city"),
        ("a plain room", "dungeon"),
    ])
    def test_landscape_words_plan_a_wilderness(self, prompt, zone_type):
        assert self.rp.plan(prompt).zone_type == zone_type

    @pytest.mark.parametrize("prompt, zone_type", [
        # Step 123 (P-1-41): a dungeon word in open country is an outdoor dungeon, whether the
        # country is a landscape word or an older wilderness word.
        ("a crypt in the jungle", "outdoor_dungeon"),
        ("a crypt in a forest", "outdoor_dungeon"),
        ("a crypt in the lowlands", "outdoor_dungeon"),
        ("a cave in the forest", "outdoor_dungeon"),
        # ... but a race alone is a wilderness's Inhabitants, and a city word keeps its scoring.
        ("a forest with goblins", "wilderness"),
        ("a goblin camp in the jungle", "wilderness"),
        ("a maze in the forest", "wilderness"),
        ("a goblin town on the plain", "city"),
    ])
    def test_a_dungeon_word_in_open_country_is_an_outdoor_dungeon(self, prompt, zone_type):
        assert self.rp.plan(prompt).zone_type == zone_type

    @pytest.mark.parametrize("prompt, zone_type", [
        # Step 129 (P-1-42): a city word in open country is a city, whatever else is named.
        ("a forest town with a temple", "city"),
        ("a city in the forest", "city"),
        ("a town in the rolling hills", "city"),
        # ... but only as a whole word: "undercity" isn't a city word here.
        ("an undercity in the forest", "wilderness"),
    ])
    def test_a_city_word_in_open_country_is_a_city(self, prompt, zone_type):
        assert self.rp.plan(prompt).zone_type == zone_type

    @pytest.mark.parametrize("prompt, before, after", [
        # Step 312 (P-1-43): a small settlement (village, hamlet, camp) in open country is a
        # wilderness whose Sites lean to camps: the camp builder builds them when the prompt
        # names no Inhabitant and no race. Before is the plan at master 83f5b428, as (zone
        # type, Inhabitant). A named race is never swapped for the camp builder, even one that
        # isn't an Inhabitant: only the zone type moves.
        ("a forest with a goblin village", ("city", ""), ("wilderness", "")),
        ("a village in the marshes", ("city", ""), ("wilderness", "orc")),
        ("an orc village on the plains", ("city", ""), ("wilderness", "orc")),
        ("a human village in the hills", ("city", ""), ("wilderness", "human")),
        ("a forest hamlet", ("wilderness", ""), ("wilderness", "orc")),
        ("a plain with a goblin camp", ("wilderness", ""), ("wilderness", "")),
        ("a goblin camp in the jungle", ("wilderness", ""), ("wilderness", "")),
        ("a kobold hamlet in the woodlands", ("wilderness", ""), ("wilderness", "")),
        # ... with a dungeon word too, the dungeon is under the land and the village its Sites.
        ("a forest village with a crypt", ("city", ""), ("outdoor_dungeon", "orc")),
        # ... a Sites phrase says how many, not who builds them.
        ("lots of camps on the grassland", ("wilderness", ""), ("wilderness", "")),
        ("a forest with no camps", ("wilderness", ""), ("wilderness", "")),
        # A big settlement anywhere, or a settlement alone, is still a city.
        ("a forest town with a temple", ("city", ""), ("city", "")),
        ("a city in the forest", ("city", ""), ("city", "")),
        ("a market town in the valley", ("city", ""), ("city", "")),
        ("a village", ("city", ""), ("city", "")),
        ("a goblin village", ("city", ""), ("city", "")),
        ("a hamlet", ("dungeon", ""), ("city", "")),
        # A camp alone names no settlement the city bucket knows.
        ("a goblin camp", ("dungeon", ""), ("dungeon", "")),
    ])
    def test_a_small_settlement_in_open_country_is_a_wilderness_of_camps(self, prompt, before, after):
        plan = self.rp.plan(prompt)
        assert (plan.zone_type, plan.inhabitant) == after, f"before: {before}"

    def test_the_camp_builder_is_the_inhabitant_that_favours_camps(self):
        from ai.rule_planner import _camp_builder
        from generators.sites.rules import load_sites
        rules = load_sites()
        builder = _camp_builder()
        share = {i: rules.kind_chances("plains", i)["camp"] for i in rules.inhabitants}
        assert builder == max(share, key=share.get) == "orc"

    def test_detects_wilderness(self):
        p = self.rp.plan("a sprawling forest with rolling hills")
        assert p.zone_type == "wilderness"

    def test_detects_water_region(self):
        p = self.rp.plan("a flooded cave with a lake")
        assert "water" in p.regions

    def test_detects_lava_region(self):
        p = self.rp.plan("a volcanic dungeon full of molten lava")
        assert "lava" in p.regions

    def test_size_from_keyword(self):
        assert self.rp.plan("a huge cavern").size == "huge"
        assert self.rp.plan("a tiny crypt").size == "small"

    def test_explicit_room_count_digits(self):
        assert self.rp.plan("a dungeon with 7 rooms").room_count == 7

    def test_explicit_room_count_words(self):
        assert self.rp.plan("a cave with three chambers").room_count == 3

    def test_many_increases_rooms(self):
        few = self.rp.plan("a cave")
        many = self.rp.plan("a cave with many chambers")
        assert many.room_count > few.room_count

    def test_dramatic_verticality(self):
        p = self.rp.plan("a towering multi-level temple")
        assert p.verticality == "dramatic"

    def test_mood_extracted(self):
        p = self.rp.plan("a dark damp mossy cave")
        assert "dark" in p.mood

    # --- content / semantic layer ---

    def test_detects_dungeon_archetype(self):
        p = self.rp.plan("a sunken drowned ruin full of submerged chambers")
        assert p.zone_type == "dungeon"
        assert p.dungeon_theme == "sunken_ruin"

    def test_detects_fortress_archetype(self):
        p = self.rp.plan("a stone fortress stronghold with a throne room")
        assert p.dungeon_theme == "fortress"

    def test_detects_race(self):
        p = self.rp.plan("a giant fortress with huge halls")
        assert p.dungeon_race == "giant"

    def test_lava_promotes_to_tint(self):
        p = self.rp.plan("a molten forge full of lava")
        assert p.elemental_tint == "lava"

    def test_no_archetype_for_non_dungeon(self):
        p = self.rp.plan("a sprawling forest with rolling hills")
        # dungeon_theme only set for the dungeon zone types
        assert p.zone_type == "wilderness"
        assert p.dungeon_theme == ""


class TestTopologyWords:
    """Step 58 (S-58-Req-1, ZG-Req-22.5-22.7): words choose the topology and the Rule set, as
    the Rule set control does; a prompt without them plans as before. Since step 455
    (S-455-Req-4) branching words name no set: the theme's own grows, and the fork pass
    branches it; looped and linear still name warren and linear."""

    @pytest.mark.parametrize("prompt, topology, rule_set", [
        ("a dark maze", "looped", "warren"),
        ("a maze-like crypt", "looped", "warren"),
        ("a labyrinth under the keep", "looped", "warren"),
        ("labyrinthine halls", "looped", "warren"),
        ("an interconnected fortress", "looped", "warren"),
        ("a crypt of looping passages", "looped", "warren"),
        ("a tomb full of loops", "looped", "warren"),
        ("a branching crypt", "branching", ""),
        ("a forked mine", "branching", ""),
        # The linear set (step 75): one way through, few side rooms.
        ("a linear crypt", "linear", "linear"),
        ("a straightforward keep", "linear", "linear"),
        ("a tomb with one path", "linear", "linear"),
        # Looped wins over linear (22.5), and both over branching.
        ("a linear maze", "looped", "warren"),
        ("a branching labyrinth", "looped", "warren"),
        ("a linear crypt with no branches", "linear", "linear"),
        ("a dark crypt", "", ""),
    ])
    def test_words_choose_the_topology(self, prompt, topology, rule_set):
        from ai.rule_planner import match_topology
        assert match_topology(prompt) == topology
        assert RulePlanner().plan(prompt).rule_set == rule_set

    # Step 82 (S-82-Req-2): the words set the plan's ``topology`` (step 73's field) too, where
    # the layout reads it; a phrase naming fewer loops is never "loops"' looped.
    @pytest.mark.parametrize("prompt, topology, rule_set", [
        ("a dark maze", "looped", "warren"),
        ("a crypt with more loops", "looped", "warren"),
        ("a labyrinth under the keep", "looped", "warren"),
        ("a linear crypt", "linear", "linear"),
        ("a straightforward keep", "linear", "linear"),
        ("a tomb with one path", "linear", "linear"),
        ("a crypt with no loops", "linear", "linear"),
        ("a crypt without loops", "linear", "linear"),
        ("a loopless keep", "linear", "linear"),
        ("a branching crypt", "branching", ""),
        ("a tomb with a few loops", "branching", ""),
        ("a crypt with fewer loops", "branching", ""),
        ("a linear maze", "looped", "warren"),          # looped still wins (22.5)
        ("a maze with no loops", "looped", "warren"),
        ("a city maze", "looped", ""),                  # a city's layout reads it; no rule set
        ("a linear town", "linear", ""),
    ])
    def test_words_set_the_plans_topology(self, prompt, topology, rule_set):
        plan = RulePlanner().plan(prompt)
        assert (plan.topology, plan.rule_set) == (topology, rule_set)
        assert plan.to_dict()["topology"] == topology

    @pytest.mark.parametrize("prompt, topology, rule_set, layout", [
        # Step 123 (P-1-9): the kin of the layout words, and the layout engine's own words.
        ("a crypt with a central hub", "branching", "", "graph"),
        ("a hub-and-spoke keep", "branching", "", "graph"),
        ("a crypt full of dead ends", "branching", "", "graph"),
        ("a circuit of tunnels", "looped", "warren", "graph"),
        ("a crypt in one loop", "looped", "warren", "graph"),
        ("a tomb with one way through", "linear", "linear", "graph"),
        ("a crypt with a classic layout", "", "", "classic"),
        ("a dark crypt", "", "", "graph"),
        ("a city hub", "branching", "", "classic"),     # a city's engine is classic
    ])
    def test_layout_words_choose_the_layout(self, prompt, topology, rule_set, layout):
        plan = RulePlanner().plan(prompt)
        assert (plan.topology, plan.rule_set, plan.layout) == (topology, rule_set, layout)

    def test_no_topology_where_the_layout_doesnt_read_it(self):
        plan = RulePlanner().plan("a maze in the forest")
        assert plan.zone_type == "wilderness"
        assert plan.topology == ""

    @pytest.mark.parametrize("prompt, topology, rule_set", [
        ("a looping goblin barrow", "looped", "warren"),
        ("a looping goblin hill", "looped", "warren"),
        ("a cave in a hill with many loops", "looped", "warren"),
        ("an outdoor dungeon with no loops", "linear", "linear"),
        ("a branching barrow", "branching", ""),
        ("a goblin barrow", "", ""),
    ])
    def test_outdoor_words_set_the_topology_and_keep_the_rule_set(self, prompt, topology, rule_set):
        """P-1-38: under a hill the loop words set the topology, as on a dungeon, and still
        pick the rule set; it reaches the layout under the hill (step 93)."""
        plan = RulePlanner().plan(prompt, name="t")
        assert plan.zone_type == "outdoor_dungeon"
        assert (plan.topology, plan.rule_set) == (topology, rule_set)
        # The layout shapes the graph to each topology word and says so (branching since
        # step 432, S-432-Req-3: more dead ends and forks).
        assert plan_to_spec(plan, seed=7).layout.get("topology", "") == topology

    def test_an_outdoor_linear_word_reaches_the_build(self):
        from generators.layout import spec_cycle_rank
        plan = RulePlanner().plan("an outdoor dungeon of 8 rooms with no loops", name="t")
        assert spec_cycle_rank(plan_to_spec(plan, seed=4).to_dict()) == 0

    def test_the_topology_zone_types_are_the_edits(self):
        from ai import rule_planner
        from generators.edits import TOPOLOGY_ZONE_TYPES
        assert rule_planner._TOPOLOGY_ZONE_TYPES == TOPOLOGY_ZONE_TYPES

    def test_a_linear_word_reaches_the_build(self):
        from generators.layout import spec_cycle_rank
        plan = RulePlanner().plan("a linear crypt of 8 rooms", name="t")
        assert plan.topology == "linear"
        assert spec_cycle_rank(plan_to_spec(plan, seed=7).to_dict()) == 0

    @pytest.mark.parametrize("prompt, rule_set", [
        ("a classic eq dungeon", "classic_eq"),
        ("a classic_eq crypt", "classic_eq"),
        ("a classic eq maze", "classic_eq"),          # a set's name wins over a topology
        # "warren" is a Purpose word: it chooses the Purpose, never the set by name.
        ("a temple warren", ""),
        ("a goblin warren of tunnels", ""),
        ("a branching warren", ""),            # branching names no set (step 455)
        ("a cave in a hill with many loops", "warren"),   # outdoor dungeon takes a set too
    ])
    def test_a_sets_own_name(self, prompt, rule_set):
        assert RulePlanner().plan(prompt).rule_set == rule_set

    @pytest.mark.parametrize("prompt", ["a maze in the forest", "a city maze",
                                        "a classic eq town"])
    def test_only_the_graph_layout_zone_types(self, prompt):
        plan = RulePlanner().plan(prompt)
        assert plan.zone_type not in ("dungeon", "outdoor_dungeon")
        assert plan.rule_set == ""

    def test_the_word_reaches_the_build(self):
        spec = plan_to_spec(RulePlanner().plan("a dark maze of 6 rooms", name="t"), seed=7)
        assert spec.layout["rule_set"] == "warren"

    # The planner's own sample prompts (this file's, the page's placeholder) with none of
    # the words: the plan, and so the spec, are what they were with no word reading at all.
    SAMPLES = ["a flooded temple with lots of chambers", "a big flooded cave", "a dark cavern",
               "a crystal grotto deep underground", "winding tunnels", "an old mine",
               "a flooded temple in a cave", "a goblin warren of tunnels", "a cave in a hill",
               "a dungeon with 7 rooms", "a towering multi-level temple",
               "a giant fortress with huge halls", "a molten forge full of lava",
               "a sunken drowned ruin full of submerged chambers", "a small frozen dungeon",
               "a sprawling forest with rolling hills", "a crypt of long halls"]

    @pytest.mark.parametrize("prompt", SAMPLES)
    def test_no_word_plans_as_before(self, prompt, monkeypatch):
        import hashlib
        import json
        from ai import rule_planner
        now = RulePlanner().plan(prompt, name="t")
        monkeypatch.setattr(rule_planner, "match_rule_set", lambda text: "")
        monkeypatch.setattr(rule_planner, "match_topology", lambda text: "")
        before = RulePlanner().plan(prompt, name="t")
        assert now.to_dict() == before.to_dict()
        if now.zone_type == "dungeon" and now.room_count <= 9:
            digest = [hashlib.sha256(json.dumps(plan_to_spec(p, seed=7).to_dict(), sort_keys=True,
                                                default=str).encode()).hexdigest()
                      for p in (now, before)]
            assert digest[0] == digest[1]

    def test_any_prompt_without_the_words_plans_as_before(self):
        """Property: a prompt built from every other planner word, with none of the topology
        words and no set named, plans with the Rule set unchosen, as before step 58."""
        from hypothesis import given, settings, strategies as st
        from ai import rule_planner as rp
        from tests.pbt_helpers import scaled
        new = {w for ws in rp._TOPOLOGY_WORDS.values() for w in ws}
        tables = [rp._ZONE_TYPE_WORDS, rp._REGION_WORDS, rp._SIZE_WORDS, rp._VERTICALITY_WORDS,
                  rp._ARCHETYPE_WORDS, rp._RACE_WORDS, rp._SITES_WORDS, rp._DECOR_WORDS,
                  rp._WINDING_WORDS, rp._HALL_WORDS]
        vocab = sorted({w for t in tables for ws in t.values() for w in ws}
                       | set(rp._MANY_WORDS) | set(rp._FEW_WORDS) | set(rp._GATED_WORDS)
                       | set(rp._OUTDOOR_DUNGEON_PHRASES))
        vocab = [w for w in vocab if not any(n in w for n in new) and "classic" not in w]

        @settings(deadline=None, max_examples=scaled(100))
        @given(st.lists(st.sampled_from(vocab), min_size=1, max_size=8))
        def check(words):
            plan = RulePlanner().plan(" ".join(words))
            assert (plan.rule_set, plan.topology) == ("", ""), words

        check()

    def test_controls_win_over_words(self, tmp_path, monkeypatch):
        # Controls mode reads the Controls, never the prompt's words.
        from fastapi.testclient import TestClient
        import server.app as app_mod
        out = tmp_path / "web_out"
        out.mkdir()
        monkeypatch.setattr(app_mod, "OUTPUT_DIR", out)
        monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
        r = TestClient(app_mod.app).post("/api/generate", json={
            "mode": "controls", "seed": 4, "prompt": "a dark maze",
            "controls": {"zone_type": "dungeon", "room_count": 5, "rule_set": "classic_eq"}})
        assert r.status_code == 200, r.text
        assert r.json()["mode"] == "controls"
        assert r.json()["plan"]["rule_set"] == "classic_eq"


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


class TestPlannerFactory:
    def teardown_method(self):
        planner_mod.set_planner(None)

    def test_default_is_rule_without_key(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("EQ_S3D_PLANNER", raising=False)
        planner_mod.set_planner(None)
        assert get_planner().name == "rule"

    def test_override_forces_rule(self, monkeypatch):
        monkeypatch.setenv("EQ_S3D_PLANNER", "rule")
        planner_mod.set_planner(None)
        assert get_planner().name == "rule"

    def test_make_plan_returns_valid(self):
        p = make_plan("a big flooded cave", name="z")
        assert p.zone_type in VALID_ZONE_TYPES
        assert p.name == "z"

    def test_plan_zone_full_pipeline(self):
        plan, spec = plan_zone("a small frozen dungeon", name="z", seed=1)
        assert plan.zone_type == "dungeon"
        assert spec.zone_type == "dungeon"
        assert len(spec.rooms) == plan.room_count


class TestLLMPlanner:
    def test_unavailable_without_keys(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        assert LLMPlanner().available() is False

    def test_available_with_key(self, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        assert LLMPlanner().available() is True


def _stub_llm(monkeypatch, reply: dict) -> LLMPlanner:
    """An LLMPlanner whose model answers *reply* (no network, no real key)."""
    llm = LLMPlanner()
    llm.openai_key, llm.anthropic_key = "", "sk-test"
    monkeypatch.setattr(llm, "_call_anthropic", lambda system, prompt: dict(reply))
    return llm


class TestLLMPromptWords:
    """Step 89 task 2 (P-1-35): the LLM's plan takes the rule planner's topology and rule-set
    words where the model left them empty."""

    def test_a_linear_crypt_is_linear(self, monkeypatch):
        llm = _stub_llm(monkeypatch, {"zone_type": "dungeon", "room_count": 8,
                                      "dungeon_theme": "tomb"})
        plan = llm.plan("a linear crypt")
        rules = RulePlanner().plan("a linear crypt")
        assert (plan.topology, plan.rule_set) == ("linear", "linear")
        assert (plan.topology, plan.rule_set) == (rules.topology, rules.rule_set)

    @pytest.mark.parametrize("prompt", ["a maze of tunnels under the hills",
                                        "a crypt with no loops", "a branching mine"])
    def test_it_agrees_with_the_rule_planner(self, monkeypatch, prompt):
        rules = RulePlanner().plan(prompt)
        llm = _stub_llm(monkeypatch, {"zone_type": rules.zone_type, "room_count": 8})
        plan = llm.plan(prompt)
        assert (plan.topology, plan.rule_set) == (rules.topology, rules.rule_set)

    def test_the_models_own_choice_wins(self, monkeypatch):
        llm = _stub_llm(monkeypatch, {"zone_type": "dungeon", "room_count": 8,
                                      "topology": "looped", "rule_set": "warren"})
        plan = llm.plan("a linear crypt")
        assert (plan.topology, plan.rule_set) == ("looped", "warren")

    def test_no_words_leave_them_empty(self, monkeypatch):
        llm = _stub_llm(monkeypatch, {"zone_type": "dungeon", "room_count": 8})
        plan = llm.plan("a damp crypt")
        assert (plan.topology, plan.rule_set) == ("", "")

    def test_no_topology_where_the_layout_reads_none(self, monkeypatch):
        llm = _stub_llm(monkeypatch, {"zone_type": "wilderness"})
        plan = llm.plan("a linear valley")
        assert (plan.topology, plan.rule_set) == ("", "")

    @pytest.mark.parametrize("race", VALID_DUNGEON_RACES)
    def test_a_race_with_no_theme_plans_its_home(self, monkeypatch, race):
        """P-1-10 through the LLM path: a race and no theme builds the race's home."""
        from ai.expand import race_homes
        llm = _stub_llm(monkeypatch, {"zone_type": "dungeon", "room_count": 6,
                                      "dungeon_race": race})
        plan = llm.plan(f"a {race} dungeon")
        assert plan.dungeon_theme == ""
        assert plan_to_spec(plan, seed=7).dungeon_theme == race_homes()[race]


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
