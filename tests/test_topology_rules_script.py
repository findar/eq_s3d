"""scripts/topology_rules.py: check's exit codes and a draw smoke test (graph-layout task 7)."""

from __future__ import annotations

import importlib.util
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("topology_rules", ROOT / "scripts" / "topology_rules.py")
topology_rules = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(topology_rules)


def test_check_passes_on_shipped_files(capsys):
    assert topology_rules.main(["check"]) == 0
    assert "all checks passed" in capsys.readouterr().out


def test_check_fails_with_full_report_on_broken_copy(tmp_path, capsys):
    text = (ROOT / "rules" / "topology" / "classic_eq.toml").read_text(encoding="utf-8")
    text = text.replace('kind = "deep",     size = "huge"', 'kind = "deep",     size = "big"')
    text = text.replace("apply = { loop = 3, ring = 1 }", "apply = { loop = 3, rng = 1 }")
    bad = tmp_path / "classic_eq.toml"
    bad.write_text(text, encoding="utf-8")
    assert topology_rules.main(["check", str(bad)]) == 1
    out = capsys.readouterr().out
    assert "start_nodes[2].size" in out and "apply.rng" in out


def test_draw_writes_parseable_page(tmp_path):
    assert topology_rules.main(["draw", "classic_eq", "--out", str(tmp_path),
                                "--example-rooms", "8"]) == 0
    page = (tmp_path / "classic_eq.html").read_text(encoding="utf-8")
    svgs = re.findall(r"<svg.*?</svg>", page, re.S)
    for s in svgs:
        ET.fromstring(s)
    # legend, start graph, one per rule (base + fitting layers), example graph
    base = topology_rules.load_rule_set(ROOT / "rules" / "topology" / "classic_eq.toml")
    n_rules = len(base.rules) + sum(len(l.rules) for l in topology_rules.fitting_layers(base))
    assert len(svgs) == 2 + n_rules + 1
    assert 'id="rule-shortcut"' in page and 'id="rule-nave"' in page


def test_draw_sites_draws_a_lines_stand_in():
    """S-57 task 2: a line whose ``instead`` picks a stand-in is drawn as the stand-in (named
    in its hover as standing in for the line's own), and the POIs at the line's kind follow it,
    as placement's do; a draw that keeps the line's own Structure draws that."""
    import random
    from dataclasses import replace
    rules = topology_rules.load_sites()
    shrine = rules.recipe_for("shrine", sorted(rules.inhabitants)[0])
    line = next(ln for ln in shrine.structures if ln.instead)
    own, (stand, _c, variant) = line.kind, line.instead[0]

    def drawn(chance):
        lines = tuple(replace(ln, instead=((stand, chance, variant),)) if ln is line else ln
                      for ln in shrine.structures)
        svg = topology_rules._site_svg(replace(shrine, structures=lines), rules, random.Random(1), "t")
        ET.fromstring(svg)
        return re.findall(r"<title>(.*?)</title>", svg)
    titles = drawn(1.0)
    assert any(t.startswith(stand) and f"standing in for {own}" in t for t in titles), titles
    assert not any(t.startswith(own) for t in titles), titles
    at_own = [p.name for p in shrine.pois if p.at == own]
    assert all(any(t.startswith(f"{n}:") and t.endswith(f"at {stand}") for t in titles) for n in at_own)
    titles = drawn(0.0)
    assert any(t.startswith(own) for t in titles) and not any("standing in" in t for t in titles)


def test_dry_run_prints_the_band_measures(capsys):
    """S-455 task 1: dry-run prints the measures tests/test_theme_grammars.py holds each
    theme's grammar to, read after the climax moved to the far end."""
    assert topology_rules.main(["dry-run", "classic_eq", "--graphs", "4", "--rooms", "16"]) == 0
    out = capsys.readouterr().out.split("band measures", 1)[1]
    for _key, label in topology_rules.BAND_MEASURES:
        assert label in out, label


def test_band_measures_read_the_route():
    """e - a - b (below) - d, the deep end, with a hub at a (four links: e, b, c, f), a loop
    a - c - g - f, and a side room h off g (the farthest room, 4 links in: the measures read
    the graph as given; the engine moves the deep end there first)."""
    from generators.topology.graph import Edge, Node, TopologyGraph
    g = TopologyGraph(
        [Node("e", "entrance", "medium"), Node("a", "hub", "large"), Node("b", "chamber", "small"),
         Node("d", "deep", "huge"), Node("c", "chamber", "small"), Node("f", "chamber", "small"),
         Node("g", "chamber", "small"), Node("h", "lair", "small")],
        [Edge("e", "a"), Edge("a", "b", "below"), Edge("b", "d"), Edge("a", "c"), Edge("a", "f"),
         Edge("c", "g"), Edge("g", "f"), Edge("g", "h")])
    m = topology_rules.band_measures(g)
    assert m == {"loops_per_room": 1 / 8, "dead_ends": 3 / 8, "hubs": 1, "depth": 4,
                 "depth_per_room": 4 / 8, "on_loop": 4 / 8, "route_share": 4 / 8,
                 "route_levels": 1, "off_route": 3, "first_hub": 1, "entrance_on_loop": 0}
