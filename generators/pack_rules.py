"""
generators/pack_rules.py
------------------------
The rule editor's entry for ``rules/packs.toml``, which ``packs`` reads: a pack's limits, and what
each kind of Prop is like by default. ``packs`` stands below this and can't declare it itself.
"""

from __future__ import annotations

from generators.rule_registry import RuleFamily
from packs.rules import PACKS_FILE, load_rules

RULE_FAMILY = RuleFamily(
    name="packs", title="Asset packs", order=95,
    files=lambda: [PACKS_FILE],
    check=lambda folder, name: load_rules(folder / name),
)
