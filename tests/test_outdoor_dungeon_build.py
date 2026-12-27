"""Outdoor-dungeon task 6: the backend and the gate (D4, D6, D7, retry); task
12: the time budget (Req 8.3). Each case here reads a build or runs the
pipeline; planning alone is tested on the World corpus
(``test_attach_hillside.py``, ``test_world_corpus.py``)."""

import random
import time

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer import bowl_gate
from generators import outdoor_dungeon as od
from generators.backends import TerrainBackend
from generators.builder import ZoneBuilder
from generators.pipeline import DEFAULT_TIMEOUT_S, GenerationFailed, generate_validated
from generators.wilderness.build import _landscape, build_wilderness_ter, wilderness_spec


def _build(tmp_path, seed, name="odtest"):
    spec = od.outdoor_dungeon_spec(name, seed)
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    return spec, result


@pytest.mark.parametrize("seed", [0, 5, 11])
def test_every_room_reached_from_outdoor_spawn(tmp_path, seed):
    """D4: the bowl passes, every room is reached from the outdoor Spawn
    (through the Entrance: the dungeon is otherwise sealed), and every
    corridor is continuous. D6 on the first seed: the same seed gives the
    same .eqg (the PFS footer's write time aside); it shares this build
    rather than making two of its own (world-sockets task 12). Planning on
    its own (rooms in the Envelope, the Tunnel, the Apron) is tested on the
    World corpus in ``test_attach_hillside.py``."""
    spec, result = _build(tmp_path / "a", seed)
    report = bowl_gate.outdoor_dungeon_report(result.eqg_path, spec)
    assert report.rooms[0].room_id == "bowl"
    assert report.total_rooms == len(spec.rooms) + 1
    assert report.passed, report.summary()
    assert report.checked_corridors and report.corridors_passed
    if seed == 0:
        _, again = _build(tmp_path / "b", seed)
        assert again.eqg_path.read_bytes()[:-4] == result.eqg_path.read_bytes()[:-4]


def test_plain_wilderness_unchanged():
    """D7: a wilderness spec with no dungeon still builds the plain
    wilderness TER through the terrain backend."""
    spec = wilderness_spec("plain", 4, None)
    assert not od.is_outdoor_dungeon(spec)
    built = TerrainBackend().build(spec, "ter_plain", 2)
    assert built.to_bytes() == build_wilderness_ter(spec, "ter_plain", 2).to_bytes()


def test_planning_failure_is_retried_on_a_fresh_seed(tmp_path):
    """A seed whose dungeon can't be planned is a rejected attempt: the
    pipeline tries a fresh seed; a pinned one fails with a ``plan`` check."""
    seeds = []

    def factory(seed):
        seeds.append(seed)
        if len(seeds) == 1:
            raise od.EntranceError("no wall")
        return od.outdoor_dungeon_spec("odretry", seed)

    vb = generate_validated(factory, zone_type="wilderness", zone_id="odretry",
                            output_dir=tmp_path, write_glb=False,
                            rng=random.Random(1), failure_log=None)
    assert vb.attempts == 2 and vb.validated
    assert len(set(seeds)) == 2

    def never(seed):
        raise od.EntranceError("no wall")

    with pytest.raises(GenerationFailed) as err:
        generate_validated(never, zone_type="wilderness", zone_id="odpinned", seed=9,
                           output_dir=tmp_path, write_glb=False, failure_log=None)
    assert err.value.failures[0].checks == ["plan"]
    assert not (tmp_path / ".attempts").exists()


@pytest.mark.slow
@pytest.mark.timed
def test_full_generate_fits_the_time_budget(tmp_path):
    """Req 8.3: a full gated generate (planning with its retries, the build,
    the bowl and room gate, the format check, maps and the GLB) of the
    heaviest theme takes at most 60 s, the pipeline's own timeout."""
    _landscape.cache_clear()  # time a cold build, not a cache hit
    plan = ZonePlan(name="odtime", zone_type="outdoor_dungeon", room_count=5,
                    dungeon_theme="fortress").validate()
    t0 = time.perf_counter()
    vb = generate_validated(lambda s: plan_to_spec(plan, seed=s, trees="dense",
                                                   trees_source="cli"),
                            zone_type="outdoor_dungeon", zone_id="odtime",
                            output_dir=tmp_path, rng=random.Random(12), failure_log=None)
    elapsed = time.perf_counter() - t0
    assert vb.validated
    assert elapsed <= DEFAULT_TIMEOUT_S["outdoor_dungeon"] == 60.0, elapsed


@pytest.mark.slow
@pytest.mark.parametrize("seed", [15, 17])
def test_dragon_30_crash_seeds_build_and_pass_the_gate(tmp_path, seed):
    """Step 66 task 1 (P-7-53): dragon, 30 rooms, moderate, seeds 15 and 17 crashed in
    ``plan_dungeon``'s retry (``math.floor`` of a raised try's -inf gap). Pinned, they
    plan, build and pass the gate in one attempt."""
    plan = ZonePlan(name="oddragon", zone_type="outdoor_dungeon", dungeon_race="dragon",
                    room_count=30, verticality="moderate").validate()
    vb = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="outdoor_dungeon",
                            zone_id="oddragon", seed=seed, output_dir=tmp_path,
                            write_glb=False, failure_log=None, verticality="moderate")
    assert vb.validated and vb.attempts == 1
