"""
ai/llm_planner.py
-----------------
LLM-backed prompt planner. Asks an LLM to fill the ZonePlan JSON schema from a
natural-language prompt, grounded in the measured style profile so choices stay
within real-EQ bounds.

Provider-abstracted: OpenAI or Anthropic, selected by whichever key is present.
Activates only when a key exists; otherwise `available()` is False and the
factory uses the rule-based planner. Any failure (missing lib, bad JSON, network
error) raises so the factory can fall back.
"""

from __future__ import annotations

import json
from typing import Optional

from core.env import env_value
from . import rule_planner as _rules
from .schema import (
    MAX_ROOMS,
    ZonePlan, ZONE_PLAN_JSON_SCHEMA, VALID_DISTRICT_RELATIONSHIPS, VALID_DUNGEON_RACES,
    VALID_DUNGEON_THEMES, VALID_ZONE_TYPES, WINDING_MAX, HALL_MIN, HALL_MAX, LAYOUT_ZONE_TYPES,
)


_SYSTEM_PROMPT = """You are a level designer for EverQuest-style zones.
Given a short description, produce a compact JSON plan for one zone.

Rules:
- Choose exactly one zone_type from: {zone_types}.
- room_count is how many distinct rooms/chambers/clearings (1-{max_rooms}).
- size is the overall footprint: small, medium, large, or huge.
- Set elevation true if the zone should have multiple vertical levels.
- verticality: flat, moderate, or dramatic.
- winding: a number from 0 to {winding_max}, how far the rough (cave) corridors
  stray: 0 straight, 1 the stock tunnel (the default; omit it then), {winding_max}
  twisty with longer cave tunnels. About 0.25 for "straight", "regular" or
  "orderly"; about 1.75 for "twisting", "winding", "meandering", "serpentine" or
  "labyrinthine" passages (not a "winding stair").
- hall_length: a number from {hall_min} to {hall_max}, how long the halls between
  rooms run, a multiple of the stock hall: 1 the default (omit it then). About 0.6
  for "compact", "tight", "cramped", "close-set", "short halls" or "short
  corridors"; about 2 for "long halls", "long corridors", "long passages",
  "sprawling", "far-flung" or "spread out" (not a bare "long" or "short").
- regions: list any special volumes implied by the description
  (water, lava, ice, pvp, zoneline, generic). Empty if none.
- mood: a short atmosphere note (e.g. "dark and damp").
- districts: true only for a dungeon whose description names 2-3 contrasting
  areas ("the living and the dead", "two factions", "upper and lower halls",
  "a temple fallen to the dead", "overrun by kobolds", "a fortress the goblins
  tunnelled into"); omit it otherwise.
- district_plan: with districts, one object per named area, the entrance's
  area first: {{"purpose": <one of {purposes}, or "" when the words name
  none>}}. The same purpose in every entry gives every area that purpose.
  When the words give the areas different races, an entry also takes
  "race": <one of {races}> (omit it for the zone's dungeon_race).
- district_relationship: with districts, one of {relationships}
  (abandoned_vs_active: the areas past the entrance's have fallen or been
  overrun; intrusion: a later area tunnelled, burrowed or dug into the
  entrance's, e.g. "a giant fortress the goblins tunnelled into" is
  [{{"purpose": "fortress", "race": "giant"}}, {{"purpose": "warren", "race": "goblin"}}]
  with intrusion). With districts, room_count is at least 8 (3 areas: 14).

Respond with ONLY the JSON object, no prose.
Honour real-EQ proportions provided in the style guidance.
"""


def system_prompt() -> str:
    """The planner's system prompt, the vocabularies filled in."""
    return _SYSTEM_PROMPT.format(
        zone_types=", ".join(VALID_ZONE_TYPES),
        purposes=", ".join(VALID_DUNGEON_THEMES),
        races=", ".join(VALID_DUNGEON_RACES),
        relationships=", ".join(VALID_DISTRICT_RELATIONSHIPS),
        winding_max=f"{WINDING_MAX:g}", max_rooms=MAX_ROOMS,
        hall_min=f"{HALL_MIN:g}", hall_max=f"{HALL_MAX:g}")


def with_prompt_words(plan: ZonePlan, prompt: str) -> ZonePlan:
    """*plan* with the topology and rule set the rule planner reads from *prompt* (P-1-35),
    where the model left them empty: the model's schema has neither field, so without this
    "a linear crypt" planned with a key set grew the theme's graph. The same words and zone
    types as the rule planner (``match_topology`` on the zone types whose layout reads a
    topology, ``match_rule_set`` on the graph-layout ones), so both planners agree."""
    text = (prompt or "").lower()
    if not plan.topology and plan.zone_type in _rules._TOPOLOGY_ZONE_TYPES:
        plan.topology = _rules.match_topology(text)
    if not plan.rule_set and plan.zone_type in LAYOUT_ZONE_TYPES:
        plan.rule_set = _rules.match_rule_set(text)
    return plan.validate()


class LLMPlanner:
    name = "llm"

    def __init__(self):
        self.openai_key = env_value("OPENAI_API_KEY")
        self.anthropic_key = env_value("ANTHROPIC_API_KEY")

    def available(self) -> bool:
        return bool(self.openai_key or self.anthropic_key)

    def plan(self, prompt: str, name: str = "zone",
             style_hint: str = "") -> ZonePlan:
        system = system_prompt()
        if style_hint:
            system += f"\nStyle guidance:\n{style_hint}\n"

        if self.openai_key:
            data = self._call_openai(system, prompt)
        elif self.anthropic_key:
            data = self._call_anthropic(system, prompt)
        else:
            raise RuntimeError("No LLM API key available")

        plan = ZonePlan.from_dict(data)
        plan.name = name
        plan.prompt = prompt
        return with_prompt_words(plan.validate(), prompt)

    # ------------------------------------------------------------------

    def _call_openai(self, system: str, prompt: str) -> dict:
        from openai import OpenAI
        client = OpenAI(api_key=self.openai_key)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
        )
        return json.loads(resp.choices[0].message.content)

    def _call_anthropic(self, system: str, prompt: str) -> dict:
        import anthropic
        client = anthropic.Anthropic(api_key=self.anthropic_key)
        resp = client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=512,
            system=system + "\nReturn only a JSON object.",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
        )
        text = resp.content[0].text.strip()
        # Strip markdown fences if present
        if text.startswith("```"):
            text = text.strip("`")
            text = text[text.find("{"):text.rfind("}") + 1]
        return json.loads(text)
