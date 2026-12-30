"""The blind look's deal and score (scripts/blind_look.py, step 498): no build and no drawing."""

from __future__ import annotations

import hashlib
import json
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import astuple

import pytest

from scripts import blind_look

_THEMES = [f"theme_{number:02d}" for number in range(12)]
_REALS = [f"real_{number:02d}" for number in range(25)]
#: The box of every planted fault of the made-up key: left, top, right, bottom.
_BOX = [100, 200, 300, 400]


@pytest.fixture(scope="module")
def sets():
    return blind_look.deal(_THEMES, _REALS, "a_run")


def test_a_full_look_is_36_sets_and_four_to_each_of_nine_judges(sets):
    assert Counter(one.what for one in sets) == {"ours": 24, "real": 9, "test": 3}
    assert [one.name for one in sets] == [f"z{number:02d}" for number in range(1, 37)]
    assert Counter(one.judge for one in sets) == {judge: 4 for judge in range(1, 10)}


def test_each_zone_goes_to_two_judges_in_two_parts(sets):
    for theme in _THEMES:
        mine = [one for one in sets if one.what == "ours" and one.zone == theme]
        assert sorted(one.part for one in mine) == [0, 1]
        assert len({one.judge for one in mine}) == 2


def test_no_judge_has_a_zone_twice_and_each_has_one_real_one(sets):
    for judge in range(1, 10):
        mine = [one for one in sets if one.judge == judge]
        assert len({one.zone for one in mine}) == len(mine)
        assert [one.what for one in mine].count("real") == 1
    assert len({one.zone for one in sets if one.what == "real"}) == 9


def test_each_test_set_is_of_another_zone_to_a_judge_who_has_not_it(sets):
    tests = [one for one in sets if one.what == "test"]
    assert len({one.zone for one in tests}) == len({one.judge for one in tests}) == 3
    for test in tests:
        held = [one.zone for one in sets if one.judge == test.judge and one.what == "ours"]
        assert test.zone not in held


def test_the_set_names_do_not_say_what_a_set_is(sets):
    other = blind_look.deal(_THEMES, _REALS, "another_run")
    assert [one.what for one in sets] != [one.what for one in other]


@pytest.mark.parametrize("zones", range(1, 12))
def test_a_look_at_fewer_zones_deals_the_same_way_to_fewer_judges(zones):
    for run in ("first", "second", "third"):
        dealt = blind_look.deal(_THEMES[:zones], _REALS, run)
        judges = {one.judge for one in dealt}
        assert len(judges) <= 9                          # eleven zones still fill nine
        assert Counter(one.zone for one in dealt if one.what == "ours") == {
            theme: 2 for theme in _THEMES[:zones]}
        assert Counter(one.judge for one in dealt if one.what == "real") == Counter(judges)
        for judge in judges:
            mine = [one.zone for one in dealt if one.judge == judge]
            assert len(set(mine)) == len(mine)
        assert any(one.what == "test" for one in dealt)


@pytest.mark.parametrize("themes", [("cave",), ("cave", "mine_delve")])
def test_a_small_look_gives_each_judge_a_test_of_a_theme_that_is_not_judged(themes):
    dealt = blind_look.deal(themes, _REALS, "a_run")
    assert Counter(one.judge for one in dealt) == {1: len(themes) + 2, 2: len(themes) + 2}
    for judge in (1, 2):
        mine = [one for one in dealt if one.judge == judge]
        assert Counter(one.what for one in mine) == {"ours": len(themes), "real": 1, "test": 1}
    tested = [one.zone for one in dealt if one.what == "test"]
    assert len(set(tested)) == 2 and not set(tested) & set(themes)
    assert sorted(tested) == sorted(blind_look.planted_themes(themes, "a_run"))


def test_the_runs_name_picks_the_themes_of_a_small_looks_tests():
    picks = {tuple(blind_look.planted_themes(["cave"], f"run{number}")) for number in range(20)}
    assert len(picks) > 1
    assert blind_look.planted_themes(["cave", "tomb", "temple"], "a_run") == []


def test_a_look_at_three_themes_or_more_deals_what_it_always_has():
    """The digest was taken from the code before small looks had tests (step 508)."""
    lines = [astuple(one) for zones in (3, 5, 8, 12)
             for run in ("a_run", "another_run", "look5")
             for one in blind_look.deal(_THEMES[:zones], _REALS, run)]
    assert hashlib.sha256(json.dumps(lines).encode()).hexdigest() == (
        "0aa1f2ff878b124b65259bc91cfede6d79514b1afcf706bec387911a0466c411")


def test_a_look_with_no_game_client_has_no_real_dungeon():
    dealt = blind_look.deal(_THEMES, (), "a_run")
    assert Counter(one.what for one in dealt) == {"ours": 24, "test": 3}


# Scoring
# ---------------------------------------------------------------------------

def _fault(x: int = 10, y: int = 10, noticed: str = "if looking") -> dict:
    return {"kind": "other", "what": "a thing", "x": x, "y": y, "noticed": noticed,
            "sure": "high"}


def _made_up(at_the_bar: int = 5, found: int = 3):
    """A key and the answers to it: two real dungeons that score 4.5 and 3.5, so the bar is
    3.5; the theme ``tomb`` with exactly 3.5 and ``at_the_bar`` pictures with a fault at once;
    the theme ``cave`` with one point less than ``tomb`` in one picture; and three planted
    faults, ``found`` of them found."""
    pictures, answers = {}, {}

    def add(name, what, zone, judge, score, faults=(), planted=None):
        pictures[name] = {"judge": judge, "set": name[:3], "what": what, "zone": zone,
                          "planted": planted}
        answers[name] = {"file": name, "score": score, "faults": list(faults)}

    for number in range(10):
        add(f"z01_{number:02d}.png", "real", "befallen", 1, 4 if number < 5 else 5)
        add(f"z02_{number:02d}.png", "real", "najena", 2, 3 if number < 5 else 4)
    for theme, sets, fewer in (("tomb", ("z03", "z04"), 0), ("cave", ("z05", "z06"), 1)):
        for place, (number, one) in enumerate(
                (number, one) for one in sets for number in range(10)):
            add(f"{one}_{number:02d}.png", "ours", theme, 1 if one == sets[0] else 2,
                (3 if place < 10 else 4) - (fewer if place == 0 else 0),
                [_fault(noticed="at once")] if place < at_the_bar else [])
    for number in range(3):
        add(f"z07_{number:02d}.png", "test", "temple", 3, 2,
            [_fault(200, 300)] if number < found else [],
            planted={"kind": blind_look.KINDS[number], "box": _BOX})
    return pictures, answers


def _tally(**made_up):
    return blind_look.tally(*_made_up(**made_up))


def test_a_theme_at_the_bar_passes_and_one_just_under_it_does_not():
    result = _tally()
    assert result["bar"] == pytest.approx(3.5)
    assert result["counts"]
    assert result["themes"]["tomb"]["score"] == pytest.approx(3.5)
    assert result["themes"]["tomb"]["judges"] == [(1, pytest.approx(3.0)),
                                                  (2, pytest.approx(4.0))]
    assert result["themes"]["tomb"]["passed"]
    assert result["themes"]["cave"]["score"] == pytest.approx(3.45)
    assert not result["themes"]["cave"]["passed"]


def test_five_pictures_with_a_fault_at_once_may_pass_and_six_may_not():
    five, six = _tally(at_the_bar=5)["themes"]["tomb"], _tally(at_the_bar=6)["themes"]["tomb"]
    assert (five["at_once"], five["passed"]) == (5, True)
    assert (six["at_once"], six["passed"]) == (6, False)


@pytest.mark.parametrize("place, hit", [((60, 160), True), ((340, 440), True),
                                        ((59, 300), False), ((200, 441), False)])
def test_a_planted_fault_is_found_within_40_pixels_of_its_box(place, hit):
    assert blind_look.found({"box": _BOX}, {"faults": [_fault(*place)]}) is hit


def test_a_look_counts_with_two_thirds_of_the_faults_found_and_not_with_fewer():
    assert _tally(found=2)["counts"]
    missed = _tally(found=1)
    assert not missed["counts"]
    assert not missed["themes"]["tomb"]["passed"]


def test_no_theme_passes_with_no_real_dungeon():
    pictures, answers = _made_up()
    ours = {name: line for name, line in pictures.items() if line["what"] != "real"}
    result = blind_look.tally(ours, answers)
    assert result["bar"] is None
    assert not result["themes"]["tomb"]["passed"]


def test_a_small_look_counts_and_its_test_sets_are_not_scored():
    pictures, answers = {}, {}
    for one in blind_look.deal(["cave", "mine_delve"], _REALS, "a_run"):
        planted = {"kind": "missing face", "box": _BOX} if one.what == "test" else None
        name = f"{one.name}_01.png"
        pictures[name] = {"judge": one.judge, "set": one.name, "what": one.what,
                          "zone": one.zone, "planted": planted}
        answers[name] = {"file": name, "score": 3, "faults": [_fault(200, 300)]}
    result = blind_look.tally(pictures, answers)
    assert result["counts"] and len(result["planted"]) == 2
    assert sorted(result["themes"]) == ["cave", "mine_delve"]


def _fake_run(tmp_path, monkeypatch, places, planted=True):
    """A run "a_run" whose zones are empty files, one for each (theme, place) of ``places``,
    and a drawing that writes no picture: each set gives one line of the key, a test set's with
    a planted fault when ``planted``."""
    for theme, place in places:
        path = tmp_path / "a_run" / place / theme / f"blind_{theme}" / "v1" / f"{theme}.eqg"
        path.parent.mkdir(parents=True)
        path.touch()

    def draw_place(run, sets, eqgs, folder, judges):
        assert all(one.zone in eqgs for one in sets if one.what != "real")
        return {f"{one.name}_01.png": {"zone": one.zone, "what": one.what,
                                       "planted": planted and one.what == "test" or None}
                for one in sets}, sets[0].zone

    monkeypatch.setattr(blind_look, "OUTPUT", tmp_path)
    monkeypatch.setattr(blind_look, "env_value", lambda name: None)
    monkeypatch.setattr(blind_look, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(blind_look, "draw_place", draw_place)
    return tmp_path / "a_run"


def _small_places(spares=2):
    themes = ["cave", "mine_delve"]
    return ([(theme, "zones") for theme in themes]
            + [(theme, "planted")
               for theme in blind_look.planted_themes(themes, "a_run")[:spares]])


def _key(run):
    return json.loads((run / "key.json").read_text(encoding="utf-8"))["pictures"].values()


def test_draw_marks_a_small_looks_tests_in_the_key(tmp_path, monkeypatch):
    run = _fake_run(tmp_path, monkeypatch, _small_places())
    assert blind_look.main(["draw", "--name", "a_run"]) == 0
    assert Counter(line["what"] for line in _key(run)) == {"ours": 4, "test": 2}


@pytest.mark.parametrize("spares, planted", [(0, True), (2, False)])
def test_draw_stops_at_a_look_with_no_planted_fault(tmp_path, monkeypatch, capsys,
                                                    spares, planted):
    run = _fake_run(tmp_path, monkeypatch, _small_places(spares), planted)
    assert blind_look.main(["draw", "--name", "a_run"]) == 1
    assert "STOPPED: no planted fault" in capsys.readouterr().out
    assert not (run / "key.json").exists()
    assert not list(run.glob("judges/*/*"))

    assert blind_look.main(["draw", "--name", "a_run", "--without-faults"]) == 0
    assert not any(line["planted"] for line in _key(run))


def test_build_makes_the_planted_zones_apart_from_the_judged(monkeypatch):
    built = []
    monkeypatch.setattr(blind_look, "build_zone",
                        lambda run, theme, pack, place="zones":
                        built.append((theme, place)) or (theme, 1, []))
    assert blind_look.main(["build", "--name", "a_run", "--themes", "cave", "mine_delve"]) == 0
    assert sorted(built) == sorted(_small_places())


def test_the_report_says_the_bar_the_table_the_faults_and_what_to_check():
    pictures, answers = _made_up(found=2)
    text = blind_look.report(pictures, answers, {"z03": ["the floor"], "z04": ["the roof"]})
    assert "Bar: 3.50, the mean of 2 real dungeons (4.00) less 0.5" in text
    assert ("| tomb | 3.50 | 3.0 (judge 1), 4.0 (judge 2) | 5 of 20 | yes | "
            "the floor / the roof |") in text
    assert "2 of 3 found (needs 2), so THE LOOK COUNTS" in text
    assert "missed: z07_02.png (judge 3, another theme's roof)" in text
    assert "to check: 10" in text
    assert "z03_00.png (judge 1, tomb) at 10,10: other: a thing" in text


def test_score_reads_a_file_a_judge(tmp_path, monkeypatch, capsys):
    pictures, answers = _made_up()
    monkeypatch.setattr(blind_look, "OUTPUT", tmp_path)
    (tmp_path / "a_run").mkdir()
    (tmp_path / "a_run" / "key.json").write_text(json.dumps({"pictures": pictures}))
    files = []
    for judge in (1, 2, 3):
        files.append(tmp_path / f"judge{judge}.json")
        files[-1].write_text(json.dumps({"pictures": [
            answer for name, answer in answers.items() if pictures[name]["judge"] == judge]}))
    assert blind_look.main(["score", "--name", "a_run", *map(str, files)]) == 0
    assert "| tomb | 3.50 |" in capsys.readouterr().out

    assert blind_look.main(["score", "--name", "a_run", *map(str, files[:2])]) == 1
    assert "no answer for z07_00.png, z07_01.png, z07_02.png" in capsys.readouterr().out


@pytest.mark.parametrize("change, said", [
    (lambda pictures: pictures.append({"file": "z99_01.png", "score": 3, "faults": []}),
     "z99_01.png is not a picture of this run"),
    (lambda pictures: pictures.pop(0), "no answer for z01_00.png"),
    (lambda pictures: pictures.append(dict(pictures[0])), "z01_00.png is answered twice"),
    (lambda pictures: pictures[0].update(score=6), "z01_00.png has the score 6"),
])
def test_a_wrong_answer_is_an_error_that_says_which(change, said):
    pictures, answers = _made_up()
    given = [dict(answer) for _, answer in sorted(answers.items())]
    change(given)
    with pytest.raises(ValueError, match=said):
        blind_look.read_answers(pictures, [("judge.json", {"pictures": given})])


def test_a_refused_seed_gives_way_to_the_runs_next(monkeypatch, tmp_path):
    asked = []

    def run(command, **_):
        asked.append(int(command[command.index("--seed") + 1]))
        failed = len(asked) == 1
        return subprocess.CompletedProcess(command, int(failed), "",
                                           "error: a gap" if failed else "")

    monkeypatch.setattr(blind_look.subprocess, "run", run)
    monkeypatch.setattr(blind_look, "OUTPUT", tmp_path)
    theme, seed, refused = blind_look.build_zone("a_run", "temple", "")
    assert asked == [blind_look.seed_of("a_run", "temple"),
                     blind_look.seed_of("a_run", "temple", 1)]
    assert (theme, seed) == ("temple", asked[1]) and asked[0] != asked[1]
    assert refused == [(asked[0], "exit 1: error: a gap")]
