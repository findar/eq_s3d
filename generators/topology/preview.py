"""
generators/topology/preview.py
------------------------------
What a topology rule set grows, drawn for the rule editor's preview (``web/rules.html``,
``POST /api/rules/preview``): the same drawings as ``scripts/topology_rules.py draw``, made
from the file being edited, plus sample graphs and, per rule, the graphs it can make.

- **Samples:** the set grows ``samples`` graphs at the chosen room count, one per seed, so
  the page shows a spread of what the whole set makes.
- **Per rule:** its before and after diagram and notes (``draw.rule_svg``, ``rule_notes``),
  how many samples it fired in, and its **permutations**: a graph from one of those grows just
  before the rule fired, with every place the rule matches ringed, then the graphs the rule
  makes at up to ``alternatives`` of those places (the one the grow picked first). Each after
  graph keeps the before graph's node places (``draw.layout_from``), so only what the rule
  changed moves. A placement the driver would reject (a broken invariant, a doubled edge, past
  the room count) is left out, as the driver leaves it out.
- **Wings:** each sample is finished as the layout engine finishes a grown graph
  (:func:`finish`): the climax moved to the far end (``layout_engine.deep_to_far_end``), then
  the theme's wings claim their branches (``wings.claim_wings``, step 439). A sample's
  ``wings`` lists each claim (layer, tag, rooms), and its drawing rings the claimed rooms. The
  engine's ``branching`` forks are not run: the preview has no topology setting.

Nothing here changes how a zone is built: it reads the set through ``rewrite.grow``'s
``observe`` hook and applies rules to copies.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from generators.topology import draw
from generators.topology.graph import TopologyGraph
from generators.topology.rewrite import (
    Application, BuildContext, RewriteConflict, TopologyError, apply_rule, find_matches,
    fresh_ids, grow, invariant_violation,
)
from generators.topology.ruleset import Rule, RuleSet

SAMPLES = 6
ALTERNATIVES = 4
#: Room counts the page may ask for (the rule page's build panel allows the same).
MIN_ROOMS, MAX_ROOMS = 3, 60


@dataclass
class _Step:
    sample: int
    seed: int
    index: int              # the step's place in its grow, from 1
    before: TopologyGraph
    app: Application


def _root(graph: TopologyGraph) -> Optional[str]:
    return draw._root(graph)


def _positions(graph: TopologyGraph) -> Dict[str, draw.Point]:
    return draw.layout(graph.node_ids(), [(e.a, e.b) for e in graph.edges()], _root(graph))


def finish(graph: TopologyGraph, rule_set: RuleSet, rng: random.Random) -> List[Dict[str, Any]]:
    """What the layout engine does to a grown graph before it places it (``GraphEngine
    .generate``), in its order: the climax to the far end, then the set's wings claim their
    branches, drawing from ``rng`` after the grow as the engine does. Changes ``graph`` in place;
    returns each wing that claimed rooms as ``{"layer", "tag", "rooms"}``, in the set's order."""
    from generators.layout_engine import deep_to_far_end
    from generators.topology.wings import claim_wings
    deep_to_far_end(graph)
    claimed = claim_wings(graph, rule_set.wings, rng)
    return [{"layer": w.layer, "tag": w.tag, "rooms": list(claimed[w.layer])}
            for w in rule_set.wings if claimed.get(w.layer)]


def _measures(graph: TopologyGraph) -> Dict[str, Any]:
    out: Dict[str, Any] = {"rooms": len(graph.rooms()), "dead_end_share": round(graph.dead_end_share(), 2),
                           "loops": graph.cycle_rank()}
    try:
        out["deep_end_distance"] = round(graph.deep_end_distance(), 2)
    except (ValueError, ZeroDivisionError):
        out["deep_end_distance"] = None
    return out


def _apply_copy(graph: TopologyGraph, rule: Rule, placement: Sequence[str],
                rooms: int) -> Optional[Tuple[TopologyGraph, Tuple[str, ...]]]:
    """The graph ``rule`` makes at ``placement`` and the nodes it touched, or None where the
    driver would reject it."""
    g2 = graph.copy()
    # New ids start past every id in use, as the driver's counter does: a matched node is
    # taken out before the new ones are named, so its id must not be handed out again.
    nums = [int(n[1:]) for n in graph.node_ids() if n[:1] == "n" and n[1:].isdigit()]
    try:
        touched = apply_rule(g2, rule, placement, fresh_ids(g2, max(nums, default=-1) + 1))
    except RewriteConflict:
        return None
    if len(g2) > rooms or invariant_violation(g2) is not None:
        return None
    return g2, touched


def permutations(rule: Rule, step: _Step, rooms: int, ctx: BuildContext, extra: Sequence[str],
                 alternatives: int = ALTERNATIVES, picked: bool = True) -> Optional[Dict[str, Any]]:
    """The before graph of ``step`` with the rule's matches ringed, and the graphs the rule makes
    at up to ``alternatives`` places (the grow's own pick first when ``picked``); None when no
    place there is legal."""
    before = step.before
    places = find_matches(before, rule, ctx)
    if picked:
        own = tuple(step.app.nodes[:len(rule.match)])
        places = [own] + [p for p in places if tuple(p) != own]
    made = []
    for place in places:
        got = _apply_copy(before, rule, place, rooms)
        if got is not None:
            made.append((tuple(place), got))
    if not made:
        return None
    pos = _positions(before)
    matched = sorted({g for place, _ in made for g in place})
    afters = []
    for k, (place, (g2, touched)) in enumerate(made[:alternatives]):
        p2 = draw.layout_from(g2.node_ids(), [(e.a, e.b) for e in g2.edges()], pos, _root(g2))
        afters.append({
            "picked": picked and k == 0,
            "matched": list(place),
            "svg": draw.graph_svg(g2, extra_kinds=extra, captions=False, standalone=False,
                                  positions=p2, ring=touched),
        })
    return {
        "sample": step.sample, "seed": step.seed, "stage": step.app.stage, "step": step.index,
        "places": len(made),
        "before": draw.graph_svg(before, extra_kinds=extra, captions=False, standalone=False,
                                 positions=pos, ring=matched),
        "afters": afters,
    }


def examples(rule: Rule, fired: Sequence[_Step], rooms: int, ctx: BuildContext, extra: Sequence[str],
             alternatives: int = ALTERNATIVES, look: int = 12) -> List[Dict[str, Any]]:
    """Up to ``alternatives`` graphs the rule made or could have made, in groups that share a
    before graph: first the firing (of the first ``look``) with the most legal places, then
    firings in other samples, so a rule with one place per graph still shows several."""
    tried = [(st, permutations(rule, st, rooms, ctx, extra, alternatives)) for st in fired[:look]]
    tried = [(st, p) for st, p in tried if p is not None]
    if not tried:
        return []
    best = max(range(len(tried)), key=lambda k: (tried[k][1]["places"], -k))
    order = [tried[best]] + [t for k, t in enumerate(tried) if k != best]
    groups: List[Dict[str, Any]] = []
    shown = 0
    seen_samples = set()
    seen_svgs = set()
    for st, perm in order:
        if shown >= alternatives:
            break
        if groups and st.sample in seen_samples:
            continue                                    # another sample shows more
        if perm["before"] in seen_svgs:
            continue                                    # the same graph, grown the same way
        afters, svgs = [], set(seen_svgs)
        for a in perm["afters"]:                        # a match read both ways makes one graph
            if a["svg"] not in svgs and len(afters) < alternatives - shown:
                afters.append(a)
                svgs.add(a["svg"])
        if not afters:
            continue
        perm = dict(perm, afters=afters)
        groups.append(perm)
        shown += len(afters)
        seen_samples.add(st.sample)
        seen_svgs = svgs | {perm["before"]}
    return groups


def _why_not(rule: Rule, rule_set: RuleSet, ctx: BuildContext) -> str:
    stages = [s.name for s in rule_set.recipe if rule.name in s.apply]
    if not stages:
        return "It is in no stage of the recipe, so it never fires."
    if not rule.when_holds(ctx):
        return (f"Its condition ({draw.condition_text(rule)}) doesn't hold for this preview's "
                "race and room count, so the grow never offers it.")
    return ("No sample graph had a place for it while its stage ran: it found no match, or the "
            "grow had no room left in the room count for what it adds. Try more rooms or other "
            "seeds.")


def preview(rule_set: RuleSet, *, rooms: int = 12, seed: int = 1, context: Optional[BuildContext] = None,
            focus: Optional[Sequence[str]] = None, samples: int = SAMPLES,
            alternatives: int = ALTERNATIVES) -> Dict[str, Any]:
    """The preview of ``rule_set`` as JSON-ready data (module doc). ``focus`` names the rules
    that get a card (all of the set's, in file order, when None); ``context`` is the build the
    ``when`` conditions read (a dungeon at race scale 1 when None)."""
    rooms = max(MIN_ROOMS, min(MAX_ROOMS, int(rooms)))
    seed = max(0, int(seed))
    ctx = context or BuildContext(zone_type="dungeon", race_scale=1.0)
    ctx = BuildContext(theme=ctx.theme, race=ctx.race, race_scale=ctx.race_scale,
                       zone_type=ctx.zone_type, room_count=rooms)
    extra = list(rule_set.kinds)

    steps: List[_Step] = []
    out_samples: List[Dict[str, Any]] = []
    for i in range(samples):
        s = seed + i
        mine: List[_Step] = []

        def observe(before, app, _after, i=i, s=s, mine=mine):
            mine.append(_Step(i, s, len(mine) + 1, before, app))

        rng = random.Random(s)
        try:
            res = grow(rule_set, rooms, rng, ctx, observe=observe)
        except TopologyError as exc:
            out_samples.append({"seed": s, "rooms": rooms, "ok": False, "error": str(exc), "svg": None,
                                "fired": {}, "measures": None, "wings": []})
            steps += mine
            continue
        steps += mine
        fired: Dict[str, int] = {}
        for a in res.applied:
            fired[a.rule] = fired.get(a.rule, 0) + 1
        wings = finish(res.graph, rule_set, rng)
        out_samples.append({
            "seed": s, "rooms": rooms, "ok": True, "error": None,
            "svg": draw.graph_svg(res.graph, extra_kinds=extra, captions=False, standalone=False,
                                  ring=[r for w in wings for r in w["rooms"]]),
            "fired": fired, "measures": _measures(res.graph), "wings": wings,
        })

    names = list(rule_set.rules) if focus is None else [n for n in focus if n in rule_set.rules]
    cards = []
    for name in names:
        rule = rule_set.rules[name]
        own = [st for st in steps if st.app.rule == name]
        groups = examples(rule, own, rooms, ctx, extra, alternatives)
        could = False
        if not groups and rule.when_holds(ctx):
            # Never picked: the first graph in the grows where it could have gone.
            for st in steps:
                if any(name in s.apply for s in rule_set.recipe if s.name == st.app.stage):
                    perm = permutations(rule, st, rooms, ctx, extra, alternatives, picked=False)
                    if perm is not None:
                        groups, could = [perm], True
                        break
        in_samples = sum(1 for x in out_samples if x["fired"].get(name))
        cards.append({
            "name": name, "description": rule.description, "source": rule.source,
            "stages": [s.name for s in rule_set.recipe if name in s.apply],
            "when": draw.condition_text(rule), "holds": rule.when_holds(ctx),
            "diagram": draw.rule_svg(rule, extra_kinds=extra, standalone=False),
            "notes": draw.rule_notes(rule),
            "fired_in": in_samples, "fired": sum(x["fired"].get(name, 0) for x in out_samples),
            "permutations": groups, "never_picked": could,
            "why_not": None if groups else _why_not(rule, rule_set, ctx),
        })

    return {
        "set": rule_set.name, "description": rule_set.description, "layers": list(rule_set.layers),
        "rooms": rooms, "seed": seed,
        "context": {"theme": ctx.theme, "race": ctx.race, "race_scale": ctx.race_scale},
        "style": draw.STYLE,
        "legend": draw.legend_svg(extra),
        "start": draw.graph_svg(rule_set.start_graph(), extra_kinds=extra, standalone=False),
        "recipe": [{"stage": s.name, "share": "rest" if s.is_rest else s.share,
                    "apply": dict(s.apply)} for s in rule_set.recipe],
        "samples": out_samples,
        "rules": cards,
    }


__all__ = ["SAMPLES", "ALTERNATIVES", "MIN_ROOMS", "MAX_ROOMS", "finish", "permutations", "examples",
           "preview"]
