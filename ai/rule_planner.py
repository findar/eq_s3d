"""
ai/rule_planner.py
------------------
Rule-based (no-API) prompt planner. Parses a natural-language prompt with
keyword heuristics into a ZonePlan. This is the DEFAULT planner — it runs with
no API key, deterministically, and makes the prompt box genuinely responsive
even offline.

It won't match an LLM's nuance, but "a big flooded cavern with lots of chambers"
should reliably produce a large dungeon with a water region and a high room
count (the cave pipeline was removed in M0, so cave-like prompts plan as
dungeons).
"""

from __future__ import annotations

import functools
import re
import tomllib
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .schema import (
    MAX_ROOMS,
    DECOR_ZONE_TYPES, DEFAULT_SITES, DISTRICT_ZONE_TYPES, HIDDEN_WALL_ZONE_TYPES, LAYOUT_ZONE_TYPES,
    SITES_ZONE_TYPES, ZonePlan, available_rule_sets,
)


# Keyword → zone_type. Cave-like words fold into the dungeon bucket: the cave
# pipeline was removed in M0, so a cave prompt plans as a dungeon (realised as a
# natural, cave-like dungeon archetype). `mine` also stays in the mine_delve
# archetype, so a mine prompt yields zone_type `dungeon` AND archetype
# `mine_delve`. The word lists are unchanged by the rename — only the key for
# the open-air bucket moved from `outdoor` to `wilderness` (Req 11.1).
_ZONE_TYPE_WORDS = {
    "wilderness": ["outdoor", "forest", "field", "meadow", "hills", "plains",
                   "valley", "mountain", "wilderness", "swamp", "desert", "coast",
                   # Plains / Karana wording routes an open-wilderness prompt to
                   # the wilderness zone type so biome resolution lands on
                   # `plains` (Req 1.1). "karana"/"karanas" are the EQ zone name;
                   # the rest are generic open-grassland synonyms.
                   "karana", "karanas", "grassland", "grasslands", "prairie",
                   "steppe", "steppes", "savanna", "savannah", "pasture",
                   "moor", "moors", "heath", "grassy", "open plain",
                   "rolling hills"],
    "city": ["city", "town", "village", "hamlet", "market", "bazaar", "streets", "plaza"],
    "dungeon": ["dungeon", "crypt", "catacomb", "ruin", "temple", "keep",
                "fortress", "lair", "stronghold", "vault",
                "cave", "cavern", "grotto", "tunnel", "underground", "mine"],
}

# Phrases naming an outdoor dungeon (a dungeon under a hill, entered from open
# ground). Checked before the word scores: they contain words ("cave",
# "hills", "outdoor") the other buckets would otherwise claim.
_OUTDOOR_DUNGEON_PHRASES = [
    "outdoor dungeon", "outdoor-dungeon", "cave in a hill", "cave in the hill",
    "cave in the hills", "hillside cave", "cave in a hillside", "barrow",
    "warren in the hills", "warren in a hill", "burrow in the hills",
]
# "hill" on its own (step 104, P-1-39): a prompt that would plan a dungeon and says "hill" as a
# whole word, with a dungeon word or a race ("a looping goblin hill", "a crypt under the hill"),
# is a dungeon under a hill, an outdoor dungeon. Whole words only ("hills", "hilly",
# "hillside" don't count), and only a dungeon becomes one: a landscape ("rolling hills", "a
# hilly plain", "a forest hill with goblins") or a city ("a goblin town on a hill") keeps its
# zone type.
_HILL = re.compile(r"\bhill\b")
# Landscape words (step 115, P-1-40): open country a prompt names that no word above catches
# ("a hilly plain" planned a dungeon). Whole words only. They plan a wilderness only when the
# prompt names no zone-type word at all, so a city prompt never moves; beside a dungeon word they
# plan an outdoor dungeon ("a crypt in the lowlands", step 123). "plain" counts only as a noun, at the end of the prompt or
# before punctuation or a joining word ("a hilly plain", "a plain with goblins"), not as the
# adjective in "a plain room".
_LANDSCAPE = re.compile(
    r"\b(?:hilly|lowlands?|highlands?|uplands?|woodlands?|countryside|glades?|dales?"
    r"|vales?|glens?|marsh(?:es|land|lands)?|fens?|tundra|jungles?|badlands|farmlands?"
    r"|scrublands?|wilds|heathlands?|wetlands?|downs"
    r"|plain(?=\s*(?:$|[,.;:!?]|(?:of|with|and|or|where|in|under|near|by|beside|dotted|full)\b)))\b")


def _names_a_dungeon(text: str) -> bool:
    """Whether *text* says a dungeon word as a whole word (a plural counts)."""
    alts = "|".join(re.escape(w) for w in sorted(_ZONE_TYPE_WORDS["dungeon"], key=len, reverse=True))
    return re.search(rf"\b(?:{alts})(?:s|es)?\b", text) is not None


# Small settlements (step 312, P-1-43): in open country a village, hamlet or camp is a Site out
# in the land, not a city ("a forest with a goblin village" is a wilderness with camps). Said
# without open country, a village or hamlet still plans a city (both stay in the city bucket
# above); a camp was never a city word. Every other city word is a big settlement, a city
# wherever it stands.
_SMALL_SETTLEMENT_WORDS = ("village", "hamlet", "camp", "encampment")
_BIG_CITY_WORDS = tuple(w for w in _ZONE_TYPE_WORDS["city"] if w not in _SMALL_SETTLEMENT_WORDS)


def _names_any(words, text: str) -> bool:
    """Whether *text* says one of *words* as a whole word (a plural counts)."""
    alts = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
    return re.search(rf"\b(?:{alts})(?:s|es)?\b", text) is not None


def _names_a_big_city(text: str) -> bool:
    """Whether *text* says a big settlement word (city, town, market...) as a whole word."""
    return _names_any(_BIG_CITY_WORDS, text)


def _names_a_small_settlement(text: str) -> bool:
    """Whether *text* says a small settlement word (village, hamlet, camp) as a whole word."""
    return _names_any(_SMALL_SETTLEMENT_WORDS, text)


def _big_city_score(text: str) -> int:
    """The city bucket's score without its small settlement words (``str.count``, as scored)."""
    return sum(text.count(w) for w in _BIG_CITY_WORDS)


def _names_a_dungeon_or_race(text: str) -> bool:
    """Whether *text* says a dungeon word or a race as a whole word (a plural counts)."""
    words = list(_ZONE_TYPE_WORDS["dungeon"]) + [w for ws in _RACE_WORDS.values() for w in ws]
    alts = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
    return re.search(rf"\b(?:{alts})(?:s|es)?\b", text) is not None

# Keyword → region kind
_REGION_WORDS = {
    "water": ["water", "flooded", "lake", "pool", "pond", "river", "underwater",
              "aquatic", "sea", "ocean", "wet"],
    "lava": ["lava", "magma", "volcanic", "molten", "fire", "volcano"],
    "ice": ["ice", "frozen", "frost", "glacier", "icy", "snow"],
}

_SIZE_WORDS = {
    "huge": ["huge", "massive", "enormous", "vast", "sprawling", "gigantic"],
    "large": ["large", "big", "grand", "expansive", "spacious"],
    "small": ["small", "tiny", "cramped", "cozy", "little", "compact"],
    # Named, medium differs from unset on a wilderness or outdoor dungeon (whose area an
    # unset Size draws from stock's whole range); on a dungeon both are medium.
    "medium": ["medium", "mid-sized", "midsized", "modest"],
}

# Words implying a keyed / gated dungeon
_GATED_WORDS = ["locked", "key", "keyed", "sealed", "gated", "vault", "secured",
                "barred", "warded", "sanctum", "forbidden"]

_VERTICALITY_WORDS = {
    "dramatic": ["towering", "vertical", "multi-level", "multilevel", "layered",
                 "steep", "cliffs", "tiered", "stacked"],
    "flat": ["flat", "level", "single-level", "ground-level", "even"],
}

# Winding (winding-control step 26): how far rough corridors stray. Whole words
# on word boundaries, so "irregular" isn't "regular" and "straightforward" isn't
# "straight". Straight words win a tie, as "flat" does for verticality. "winding"
# before a stair word names the stair, not the tunnels, so it's left out. These
# words feed nothing else: "labyrinthine" still raises the room count too, through
# _MANY_WORDS' "labyrinth", which agrees with it (a labyrinth is many rooms AND
# twisty passages).
_WINDING_STRAIGHT = 0.25
_WINDING_TWISTY = 1.75
_WINDING_WORDS = {
    _WINDING_STRAIGHT: ["straight", "regular", "orderly"],
    _WINDING_TWISTY: ["twisting", "twisty", "winding", "meandering", "serpentine",
                      "labyrinthine"],
}
_WINDING_STAIR = re.compile(r"\bwinding\s+(?:stair|stairs|staircase|stairway|steps)\b")

# Hall length (hall-length step 30): how long the halls between rooms run, a multiple of
# today's. Whole words and phrases on word boundaries; bare "long" and "short" never fire
# ("a long-forgotten crypt", "short on light"), only before a hall word. Short words win a
# tie, as Winding's straight words do. "sprawling" also means huge (_SIZE_WORDS) and many
# rooms (_MANY_WORDS), "compact" and "cramped" also mean small: they agree (a sprawling
# zone has its rooms far apart, a cramped one close together).
_HALL_SHORT = 0.6
_HALL_LONG = 2.0
_HALL_NOUNS = r"(?:halls?|hallways?|corridors?|passages?|passageways?|tunnels?)"
_HALL_WORDS = {
    _HALL_SHORT: ["compact", "tight", "cramped", "close-set"],
    _HALL_LONG: ["sprawling", "far-flung", "spread out"],
}
_HALL_SHORT_PHRASE = re.compile(rf"\bshort\s+{_HALL_NOUNS}\b")
_HALL_LONG_PHRASE = re.compile(rf"\blong\s+{_HALL_NOUNS}\b")

# Topology (prompt-words step 58, ZG-Req-22.5-22.7): how the rooms join, linear, branching or
# looped. Whole words and phrases on word boundaries. Looped wins over linear, and both over
# branching (22.5). "maze" and "labyrinth" also raise the room count (_MANY_WORDS), and
# "labyrinthine" also twists the halls (_WINDING_WORDS): they agree. "winding" is left out
# (22.5 names it): since step 26 it is the Winding control's word, for twisty halls, and
# "winding stairs" would read as a maze. "straight" and "straightforward" also straighten
# the halls (Winding) where "straight" is said: they agree too.
# Step 123 (P-1-9) adds the kin: a loop or circuit is looped, one way through is linear, and a
# hub with spokes (a middle room the rest branch off) or dead ends is branching, which the
# layout draws with more dead ends and forks than the graph as drawn (step 432, S-432-Req-3).
_TOPOLOGY_WORDS = {
    "looped": ["maze", "mazes", "maze-like", "mazelike", "labyrinth", "labyrinths",
               "labyrinthine", "interconnected", "looped", "looping", "loops", "loopy",
               "loop", "circuit", "circuits"],
    "linear": ["linear", "straight", "straightforward", "one path", "single path",
               "no branches", "unbranching", "one way through", "one route"],
    "branching": ["branching", "branched", "branches", "branchy", "forking", "forked",
                  "hub", "hubs", "hub-and-spoke", "spokes", "radial", "dead ends", "dead-ends"],
}
# The layout engine (ai.schema VALID_LAYOUTS; step 123, P-1-9): "graph" is the default on a
# dungeon, so only the classic engine's words choose one. "" leaves it to the default.
_LAYOUT_WORDS = {"classic": ["classic layout", "classic engine"],
                 "graph": ["graph layout", "graph engine"]}
# The rule set each topology grows with (the Rule set control, rules/topology/): warren grows
# the most loops (cycle rank per room 0.23 against classic_eq's 0.13, warren.toml's header);
# linear (step 75) grows one way through, its longest path at least 0.8 of the rooms, no loops
# (linear.toml's header). Branching names no set (step 455, S-455-Req-4): since step 432 the
# layout's fork pass makes a branching zone branch, so "a tomb with dead ends" keeps the
# theme's own set (its grammar) rather than trading it for classic_eq.
_TOPOLOGY_SETS = {"looped": "warren", "linear": "linear"}
# Phrases that name FEWER loops (step 82): each is its own topology, never "loops"' looped, so
# "a crypt with no loops" is linear and "a tomb with a few loops" branching (the theme's own
# set, branched by the fork pass). A looped word elsewhere in the prompt still wins (22.5).
_FEWER_LOOPS = {
    "linear": ["no loops", "no loop", "without loops", "loopless"],
    "branching": ["few loops", "fewer loops", "less loops"],
}
# The zone types whose layout reads the plan's topology (step 73): generators/edits.py
# TOPOLOGY_ZONE_TYPES, which tests/test_planner.py pins this to. An outdoor dungeon's layout
# under its hill takes it as a dungeon's does (step 93), so its words set it too (step 98),
# and still pick its rule set.
_TOPOLOGY_ZONE_TYPES = ("dungeon", "city", "outdoor_dungeon")

# Rough room-count hints
_MANY_WORDS = ["many", "lots", "numerous", "maze", "labyrinth", "sprawling", "warren"]
_FEW_WORDS = ["few", "couple", "single", "one big", "simple"]

# Keyword → dungeon archetype (semantic layer). Scored like themes; first/best
# hit wins. Order roughly specific → general.
_ARCHETYPE_WORDS = {
    "sunken_ruin": ["sunken", "flooded ruin", "drowned", "undercity", "cistern",
                    "submerged"],
    "lava_forge": ["forge", "foundry", "smithy", "molten", "furnace"],
    "ice_keep": ["ice keep", "frozen keep", "glacier", "frost castle", "icy keep"],
    "wizard_lair": ["wizard", "mage", "magician", "arcane", "laboratory",
                    "sorcerer", "warlock", "necromancer"],
    "temple": ["temple", "shrine", "cathedral", "sanctuary", "monastery",
               "chapel"],
    "corrupted_sanctum": ["corrupted", "defiled", "desecrated", "fallen temple",
                          "profaned"],
    "tomb": ["tomb", "crypt", "catacomb", "mausoleum", "necropolis", "burial",
             "sepulcher", "ossuary"],
    "mine_delve": ["mine", "delve", "quarry", "excavation", "shaft", "dig"],
    "warren": ["warren", "den", "burrow", "nest", "lair"],
    "war_city": ["war city", "citadel", "capital", "metropolis"],
    "fortress": ["fortress", "stronghold", "keep", "castle", "garrison", "fort",
                 "bastion"],
    # Natural caves (step 21, A5). Last on purpose: a tie goes to the Purpose
    # listed earlier, so "a flooded temple in a cave" stays a temple and cave
    # wins only when it strictly outscores every other Purpose. Roots only:
    # substring counting already finds "caverns", "caves" and "tunnels" through
    # "cave" and "tunnel", and listing them too would count one word twice.
    "cave": ["cave", "grotto", "underground", "tunnel", "stalactite",
             "stalagmite", "subterranean"],
}

# Every word that already chooses a Purpose: a rule set named by one ("warren") isn't
# chosen by its name (match_rule_set).
_PURPOSE_WORDS = {w for words in _ARCHETYPE_WORDS.values() for w in words}

# Keyword → inhabiting race (scales rooms/corridors).
_RACE_WORDS = {
    "giant": ["giant", "giants", "titan", "colossal", "kromzek", "kromrif"],
    "ogre": ["ogre", "ogres"],
    "troll": ["troll", "trolls"],
    "froglok": ["froglok", "frogloks", "frog people", "frogmen", "amphibian"],
    "goblin": ["goblin", "goblins"],
    "kobold": ["kobold", "kobolds"],
    "lizardman": ["lizardman", "lizardmen", "lizard men", "reptilian"],
    "gnoll": ["gnoll", "gnolls"],
    "sarnak": ["sarnak", "iksar"],
    "dragon": ["dragon", "dragons", "wyrm", "wurm"],
}

# Sites (step 10; wilderness / outdoor dungeon only). Whole words or phrases,
# matched on word boundaries ("orc" must not fire on "torch"). Checked in this
# order, so "sparsely settled" is sparse and "unsettled" never reads as settled.
_SITES_WORDS = {
    "none": ["no camps", "no sites", "no settlements", "no buildings",
             "empty wilderness", "uninhabited", "deserted", "unsettled",
             "untouched wilderness"],
    "sparse": ["few camps", "few sites", "few settlements", "lone camp",
               "sparsely settled", "thinly settled"],
    "dense": ["lots of camps", "many camps", "camps everywhere", "lots of sites",
              "many sites", "many settlements", "settled", "well settled",
              "populated", "densely settled"],
}

# Who builds the Sites: one Inhabitant (rules/sites/inhabitants.toml). A
# farmstead is a human place, so its words name humans; there is no Site-kind
# control, so they choose nothing else.
_INHABITANT_WORDS = {
    "orc": ["orc", "orcs", "orcish"],
    "gnoll": ["gnoll", "gnolls"],
    "centaur": ["centaur", "centaurs"],
    "human": ["human", "humans", "farmstead", "farmsteads", "farms", "farm",
              "farmers", "farmer", "homestead", "homesteads", "settlers"],
}

# Decor (room-decor step 11; dungeon, city, outdoor dungeon): how much stands
# in the rooms. Whole words or phrases, in this order, so "unfurnished" and
# "sparsely furnished" never read as furnished. No word leaves it unchosen
# (the default, none since decor-off step 34). "Bare" means no decor (step 41, P-1-19):
# sparse is more than the default.
_DECOR_WORDS = {
    "none": ["no props", "no decor", "no furniture", "unfurnished", "empty rooms",
             "stripped bare", "nothing in the rooms", "bare", "bare rooms"],
    "sparse": ["sparsely furnished", "sparse rooms", "spartan",
               "austere", "barren", "few props", "little furniture"],
    "dense": ["cluttered", "furnished", "well furnished", "richly furnished",
              "lavish", "lavishly", "crowded", "full of stuff", "lots of props",
              "lots of furniture"],
}

# Hidden walls (step 329): "secret passages", "hidden walls" and the like set the share
# (``ZonePlan.hidden_walls``); "many" or "lots of" before them asks for more, "no" for none.
# Whole words; none of them leaves it at none, as before.
_HIDDEN_NOUNS = (r"(?:secret\s+(?:passages?|doors?|walls?|ways?|rooms?|tunnels?)"
                 r"|hidden\s+(?:passages?|doors?|walls?|ways?|rooms?)|false\s+walls?|illusory\s+walls?)")
_HIDDEN_NONE = re.compile(rf"\b(?:no|without)\s+(?:any\s+)?{_HIDDEN_NOUNS}\b")
_HIDDEN_MANY = re.compile(rf"\b(?:many|lots\s+of|full\s+of|riddled\s+with|plenty\s+of)\s+{_HIDDEN_NOUNS}\b")
_HIDDEN_ANY = re.compile(rf"\b{_HIDDEN_NOUNS}\b")


def match_hidden_walls(text: str) -> str:
    """The Hidden walls share a lower-cased prompt names (``ai.schema.VALID_HIDDEN_WALLS``):
    ``many`` for "many secret passages", "riddled with hidden walls"...; ``few`` for any
    other naming of them; ``none`` for "no secret passages" or none named."""
    if _HIDDEN_NONE.search(text):
        return "none"
    if _HIDDEN_MANY.search(text):
        return "many"
    return "few" if _HIDDEN_ANY.search(text) else "none"


# Districts (districts spec Req 4.2, umbrella 23.9): a bundled contrasting-area
# phrase turns Districts on, proposing one Purpose per named area and one
# relationship. Each row: a regex (whole words, on the lower-cased prompt), the
# relationship, and the areas in District id order. An area is ``THEME`` (the
# prompt's own archetype, as ``_match_archetype`` finds it; open when it finds
# none), ``TAKER`` (what the phrase's last captured word names, through
# ``_TAKER_WORDS``; open when it names none), an archetype, or "" (open: the
# relationship chooses). ``COUNT`` in a row's areas repeats the area before it up
# to the count the phrase's number word names (2 or 3). The first row that
# matches wins. These words never feed the zone type or the archetype.
THEME, TAKER, COUNT = "<theme>", "<taker>", "<count>"
INTRUSION = "intrusion"
# The intrusion verbs: tunnelled / tunneled, burrowed, dug, and their -ing forms, before
# "into" or "through" ("their way" may stand between; a bare "in" never counts: "dwarves
# digging in the mines" is a mine). A word that can't be the intruder ("it was tunnelled
# into") never is.
_DIG = r"(?:tunnell?ed|burrowed|dug)"
_DIGGING = r"(?:tunnell?ing|burrowing|digging)"
_INTO = r"(?:(?:their|its) way )?(?:into|through)\b"
_NOT_TAKER = r"(?!(?:was|were|been|is|are|be|being|has|have|had|it|they|who|that|which)\b)"
_DISTRICT_PHRASES: List[Tuple[str, str, Tuple[str, ...]]] = [
    (r"\b(?:the )?living and (?:the )?dead\b", "factional", (THEME, "tomb")),
    (r"\b(?:the )?dead and (?:the )?living\b", "factional", ("tomb", THEME)),
    (r"\b(two|three|2|3) (?:rival |warring )?(?:factions|clans|tribes|houses|sides)\b",
     "factional", (THEME, "", COUNT)),
    (r"\b(?:rival|warring) (?:factions|clans|tribes|houses)\b", "factional", (THEME, "")),
    (r"\bupper,? middle,? and lower\b", "sequential", (THEME, THEME, THEME)),
    (r"\bupper and lower\b", "sequential", (THEME, THEME)),
    (r"\b(?:fallen|lost) to (?:the )?([a-z]+)", "abandoned_vs_active", (THEME, TAKER)),
    (r"\b(?:overrun|overtaken|taken|seized|infested) (?:by|with) (?:the )?([a-z]+)",
     "abandoned_vs_active", (THEME, TAKER)),
    (r"\bold and new\b", "abandoned_vs_active", (THEME, THEME)),
    # Intrusion (district races step 31, Req 10): what tunnelled, burrowed or dug into the
    # place is a second District that breaks into it. Last, so every phrase above keeps
    # its reading. The passive first: in "was tunnelled into by goblins" the word before
    # the verb is "was". The verb phrase never feeds the zone type or the archetype
    # (RulePlanner.plan reads them with it cut out): "tunnel", "burrow" and "dig" are
    # cave, warren and mine words there.
    (rf"\b{_DIG} (?:into|through) by (?:the )?([a-z]+)", INTRUSION, (THEME, TAKER)),
    (rf"\b{_NOT_TAKER}([a-z]+) (?:have |had |has )?{_DIG} {_INTO}", INTRUSION, (THEME, TAKER)),
    (rf"\b{_NOT_TAKER}([a-z]+) (?:are |were |is |was )?{_DIGGING} {_INTO}", INTRUSION, (THEME, TAKER)),
]

# What took a fallen or overrun place: the word after "fallen to" / "overrun by"
# -> the Purpose of the area it holds. A word missing here is also tried
# against the archetype words; otherwise that area is left open.
_TAKER_WORDS: Dict[str, Tuple[str, ...]] = {
    "tomb": ("dead", "undead", "ghosts", "ghouls", "skeletons", "zombies", "liches",
             "lich", "spirits", "wraiths", "graves", "grave"),
    "warren": ("goblins", "kobolds", "gnolls", "rats", "ratmen", "vermin", "beasts",
               "spiders", "insects", "monsters"),
    "corrupted_sanctum": ("cult", "cultists", "corruption", "darkness", "evil", "demons",
                          "shadow", "shadows", "heretics", "plague"),
    "sunken_ruin": ("sea", "water", "waters", "flood", "floods", "tide", "swamp"),
    "ice_keep": ("ice", "frost", "cold", "snow", "winter"),
    "lava_forge": ("fire", "flame", "flames", "lava", "magma"),
    "war_city": ("army", "armies", "soldiers", "orcs", "invaders", "raiders"),
}

# The fewest rooms that make the named count of Districts (umbrella 23.1:
# 2 from 8 rooms, 3 from 14); a prompt naming no room count is raised to it.
_DISTRICT_ROOMS = {2: 8, 3: 14}

# size → base room count and footprint multiplier
# A dungeon left to its size is stock-sized (step 458: stock runs 20 to 30 rooms, up to 77).
_SIZE_ROOMS = {"small": 3, "medium": 16, "large": 24, "huge": 40}


class RulePlanner:
    name = "rule"

    def available(self) -> bool:
        return True

    def plan(self, prompt: str, name: str = "zone") -> ZonePlan:
        text = (prompt or "").lower()
        # An intrusion phrase's verbs ("tunnelled", "burrowed", "digging") are cave,
        # warren and mine words: the zone type and the archetype read the prompt
        # without the phrase. Every other prompt reads as it always did.
        phrase = _match_phrase(text)
        shape = (text[:phrase[0].start()] + " " + text[phrase[0].end():]
                 if phrase and phrase[1] == INTRUSION else text)

        zone_type = self._match_zone_type(shape)
        # No size word leaves Size unset: medium rooms, and on a wilderness or outdoor
        # dungeon an area drawn from stock's range (ZonePlan.validate, step 35 task 6).
        size = self._match_one(text, _SIZE_WORDS, default="")
        verticality = self._match_one(text, _VERTICALITY_WORDS, default="moderate")
        winding = match_winding(text)
        hall_length = match_hall_length(text)
        regions = self._match_regions(text)
        room_count = self._room_count(text, size)
        elevation = verticality != "flat"
        mood = self._extract_mood(text)
        locks = self._lock_count(text, room_count)

        # Content / semantic layer (only meaningful for the dungeon zone type).
        dungeon_theme = (self._match_archetype(shape)
                         if zone_type in ("dungeon", "outdoor_dungeon") else "")
        dungeon_race = self._match_one(text, _RACE_WORDS, default="")
        elemental_tint = self._match_tint(regions)

        # Sites (only meaningful for the landscape zone types).
        landscape = zone_type in SITES_ZONE_TYPES
        sites = _match_words(text, _SITES_WORDS, DEFAULT_SITES) if landscape else DEFAULT_SITES
        inhabitant = _match_words(text, _INHABITANT_WORDS, "") if landscape else ""
        # A small settlement in the land (step 312) leans its Sites to camps: when the prompt
        # names no Inhabitant and no race at all, the camp builder builds them (the Inhabitant
        # whose Weights give a camp the largest share, rules/sites/inhabitants.toml). A race the
        # prompt names is never swapped for it, even one that isn't an Inhabitant ("a goblin
        # village" keeps today's Inhabitant choice). A Sites phrase ("lots of camps", "no
        # camps") says how many Sites, not who builds them, so it doesn't count.
        if (landscape and not inhabitant and not dungeon_race and sites != "none"
                and _names_a_small_settlement(_without_sites_phrases(shape))):
            inhabitant = _camp_builder()
        # Decor (only meaningful for the room-graph zone types).
        decor = _match_words(text, _DECOR_WORDS, "") if zone_type in DECOR_ZONE_TYPES else ""
        # Districts (dungeon only; on any other zone type plan_to_spec ignores them
        # with a note). A dungeon naming no room count gets enough for the count.
        districts = match_districts(text, dungeon_theme)
        if (districts is not None and zone_type in DISTRICT_ZONE_TYPES
                and _explicit_count(text) is None):
            room_count = max(room_count, _DISTRICT_ROOMS[len(districts[0])])
        # A District phrase naming two races gives each District its own (step 31);
        # the zone's race is then the entrance District's.
        if districts is not None:
            proposals, zone_race = match_district_races(text, phrase, districts[0])
            districts = (proposals, districts[1])
            if zone_race is not None:
                dungeon_race = zone_race
        # The Rule set (graph-layout zone types only; step 58): a set's own name, else the
        # topology's set. No such word leaves it "" (the theme's), as before.
        rule_set = match_rule_set(text) if zone_type in LAYOUT_ZONE_TYPES else ""
        # The topology (step 73's field; step 82): the same words shape the room graph where
        # the layout reads it. No such word leaves it "" (the graph as drawn), as before.
        topology = match_topology(text) if zone_type in _TOPOLOGY_ZONE_TYPES else ""
        # The layout engine (step 123): its own words, else "" (the default, as before).
        layout = _match_words(text, _LAYOUT_WORDS, "") if zone_type in LAYOUT_ZONE_TYPES else ""
        # Hidden walls (step 329): a room-graph zone's secret passages.
        hidden_walls = match_hidden_walls(text) if zone_type in HIDDEN_WALL_ZONE_TYPES else "none"

        return ZonePlan(
            name=name,
            zone_type=zone_type,
            room_count=room_count,
            size=size,
            elevation=elevation,
            verticality=verticality,
            winding=winding,
            hall_length=hall_length,
            layout=layout,
            rule_set=rule_set,
            topology=topology,
            hidden_walls=hidden_walls,
            regions=regions,
            locks=locks,
            dungeon_theme=dungeon_theme,
            dungeon_race=dungeon_race,
            elemental_tint=elemental_tint,
            sites=sites,
            inhabitant=inhabitant,
            decor=decor,
            districts=districts is not None,
            district_plan=list(districts[0]) if districts else [],
            district_relationship=districts[1] if districts else "",
            mood=mood,
            prompt=prompt or "",
        ).validate()

    # ------------------------------------------------------------------

    def _match_zone_type(self, text: str) -> str:
        # An outdoor-dungeon phrase wins outright. Otherwise score each zone
        # type by keyword hits; default dungeon. Same scoring and tie rule as
        # before the rename (first key with the strictly highest score wins;
        # dict insertion order breaks ties).
        if any(p in text for p in _OUTDOOR_DUNGEON_PHRASES):
            return "outdoor_dungeon"
        best, best_score = "dungeon", 0
        scores = {}
        for zone_type, words in _ZONE_TYPE_WORDS.items():
            score = scores[zone_type] = sum(text.count(w) for w in words)
            if score > best_score:
                best, best_score = zone_type, score
        # A dungeon in open country (step 123, P-1-41): a dungeon word, said as a whole word,
        # beside a wilderness or landscape word ("a crypt in the jungle", "a crypt in a forest")
        # is a dungeon under the land, an outdoor dungeon, as "hill" is (step 104). A race
        # alone doesn't count: "a forest with goblins" is a wilderness its Inhabitants build
        # Sites in.
        open_country = scores["wilderness"] > 0 or _LANDSCAPE.search(text) is not None
        # A city in open country (step 129, P-1-42): a big city word, said as a whole word,
        # beside a wilderness or landscape word ("a city in the forest", "a forest town with a
        # temple") is a city out in that land, whatever else the prompt names; the land is its
        # setting. A small settlement there is not a city (step 312, below).
        if open_country and _names_a_big_city(text):
            return "city"
        if _big_city_score(text) == 0 and _names_a_dungeon(text) and open_country:
            return "outdoor_dungeon"
        # A small settlement in open country (step 312, P-1-43): "a forest with a goblin village"
        # is a wilderness whose Sites are the settlement (plan() leans them to camps).
        if open_country and _names_a_small_settlement(text):
            return "wilderness"
        if best_score == 0 and _LANDSCAPE.search(text):
            best = "wilderness"
        if best == "dungeon" and _HILL.search(text) and _names_a_dungeon_or_race(text):
            return "outdoor_dungeon"
        return best

    def _match_one(self, text: str, mapping: dict, default: str) -> str:
        for value, words in mapping.items():
            if any(w in text for w in words):
                return value
        return default

    def _match_archetype(self, text: str) -> str:
        """Score each archetype by keyword hits; "" if none match (default)."""
        best, best_score = "", 0
        for arch, words in _ARCHETYPE_WORDS.items():
            score = sum(text.count(w) for w in words)
            if score > best_score:
                best, best_score = arch, score
        return best

    def _match_tint(self, regions: List[str]) -> str:
        """Promote a detected lava/ice/water region to the elemental tint."""
        for kind in ("lava", "ice", "water"):
            if kind in regions:
                return kind
        return ""

    def _match_regions(self, text: str) -> List[str]:
        found = []
        for kind, words in _REGION_WORDS.items():
            if any(w in text for w in words):
                found.append(kind)
        return found

    def _room_count(self, text: str, size: str) -> int:
        # Explicit number in the prompt wins ("5 rooms", "three chambers")
        n = _explicit_count(text)
        if n is not None:
            return max(1, min(MAX_ROOMS, n))

        base = _SIZE_ROOMS.get(size, 5)
        if any(w in text for w in _MANY_WORDS):
            base = int(base * 1.8)
        elif any(w in text for w in _FEW_WORDS):
            base = max(2, int(base * 0.5))
        return max(1, min(MAX_ROOMS, base))

    def _lock_count(self, text: str, room_count: int) -> int:
        """
        Infer the number of locked gates from the prompt. A keyed/sealed/
        vaulted dungeon gets 1–2 locks scaled to its size; otherwise open (0).
        An explicit number ("two locked doors") wins.
        """
        if not any(w in text for w in _GATED_WORDS):
            return 0
        import re
        # Explicit digit: "2 locked doors"
        m = re.search(r"(\d+)\s+(?:locked|keyed|sealed|key)", text)
        if m:
            return max(1, min(5, int(m.group(1))))
        # Explicit word number: "two locked doors"
        for word, num in _WORD_NUMBERS.items():
            if re.search(rf"\b{word}\s+(?:locked|keyed|sealed|key)", text):
                return max(1, min(5, num))
        # Otherwise 1 lock for small zones, 2 for larger keyed dungeons.
        return 2 if room_count >= 10 else 1

    def _extract_mood(self, text: str) -> str:
        mood_words = ["dark", "damp", "gloomy", "bright", "ancient", "ruined",
                      "overgrown", "icy", "fiery", "eerie", "sacred", "cursed",
                      "misty", "foggy", "mossy", "crumbling"]
        found = [w for w in mood_words if w in text]
        return ", ".join(found[:4])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_WORD_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12,
    "fifteen": 15, "twenty": 20,
}

_COUNT_NOUNS = r"(?:rooms?|chambers?|caverns?|clearings?|halls?|areas?)"


def match_districts(text: str, theme: str = "") -> Optional[Tuple[List[Dict[str, str]], str]]:
    """The Districts a prompt's contrasting-area phrase names (umbrella 23.9): ``None``
    when it has none, else ``(proposals, relationship)``, the proposals one
    ``{"purpose": name}`` per named area (2-3), "" where the words name none. *theme* is
    the prompt's archetype (``THEME`` areas)."""
    found = _match_phrase(text)
    if found is not None:
        m, relationship, areas = found
        names: List[str] = []
        for area in areas:
            if area == COUNT:
                count = {"two": 2, "2": 2, "three": 3, "3": 3}[m.group(1)]
                names = (names + [names[-1]] * 3)[:count]
            elif area == THEME:
                names.append(theme)
            elif area == TAKER:
                names.append(_taker(m.group(m.lastindex)))
            else:
                names.append(area)
        # The theme stands for its own area only: when the phrase names it for
        # another ("a crypt of the living and the dead"), that area keeps it and
        # the theme's area is left open, so two contrasting areas don't share it.
        named = {n for n, a in zip(names, areas) if a != THEME}
        names = [("" if a == THEME and n in named else n) for n, a in zip(names, areas)]
        return [{"purpose": n} for n in names], relationship
    return None


def _match_phrase(text: str):
    """The first ``_DISTRICT_PHRASES`` row matching *text*: ``(match, relationship,
    areas)``, or ``None``."""
    for pattern, relationship, areas in _DISTRICT_PHRASES:
        m = re.search(pattern, text)
        if m is not None:
            return m, relationship, areas
    return None


def _race_of(word: str) -> str:
    """The race *word* names on its own ("goblins" -> goblin), or ""."""
    for race, words in _RACE_WORDS.items():
        if word in words:
            return race
    return ""


def _races_named(text: str) -> List[str]:
    """The races *text* names, each once, in the order it first names them (the same
    substring reading as the zone's race)."""
    first: Dict[str, int] = {}
    for race, words in _RACE_WORDS.items():
        spots = [text.find(w) for w in words if w in text]
        if spots:
            first[race] = min(spots)
    return sorted(first, key=lambda r: first[r])


def match_district_races(text: str, phrase, proposals: List[Dict[str, str]]
                         ) -> Tuple[List[Dict[str, str]], Optional[str]]:
    """Each District's own race from a District phrase's words (district races Req 10):
    ``(proposals, zone_race)``, the proposals with a ``race`` where one is set and the
    zone's race (the entrance District's) when the words change it, else ``None``.

    A phrase whose captured word is a race ("the goblins tunnelled into", "overrun by
    kobolds") gives that race to the area it holds and the other race named (before or
    after it) to the rest. An intrusion sets them even with one race named: "a fortress
    the goblins dug into" is a goblin intruder in a fortress of the zone's default
    race. The other phrases need two races named, to give each area the race named in
    its order ("two warring clans, goblins and kobolds"). Otherwise nothing changes, so
    a prompt naming one race (or none) plans as it always did. *phrase* is
    ``_match_phrase``'s result for *text*."""
    if phrase is None:
        return proposals, None
    m, relationship, areas = phrase
    if TAKER in areas:
        start, end = m.span(m.lastindex)
        theirs = _race_of(m.group(m.lastindex))
        rest = _races_named(text[:start] + " " + text[end:])
        host = rest[0] if rest else ""
        if theirs == host or not (theirs and host or relationship == INTRUSION):
            return proposals, None
        races = [theirs if a == TAKER else host for a in areas]
        zone = host
    else:
        named = _races_named(text)
        if len(named) < 2:
            return proposals, None
        races = (named + [""] * len(proposals))[:len(proposals)]
        zone = named[0]
    out = [dict(p, race=r) if r else dict(p) for p, r in zip(proposals, races)]
    return out, zone


def _taker(word: str) -> str:
    """The Purpose of the area *word* (what took the place) holds, or "" for none."""
    for purpose, words in _TAKER_WORDS.items():
        if word in words:
            return purpose
    for purpose, words in _ARCHETYPE_WORDS.items():
        if word in words:
            return purpose
    return ""


def match_topology(text: str) -> str:
    """The topology a prompt's words name: "looped", "linear" or "branching", "" for none.
    Looped wins over linear and both over branching (ZG-Req-22.5). A phrase naming fewer
    loops (``_FEWER_LOOPS``) counts as its own topology, not as a looped "loops" (step 82).
    *text* is lower-cased."""
    named = set()
    for value, phrases in _FEWER_LOOPS.items():
        for w in phrases:
            pattern = rf"\b{re.escape(w)}\b"
            if re.search(pattern, text):
                named.add(value)
                text = re.sub(pattern, " ", text)
    named.add(_match_words(text, _TOPOLOGY_WORDS, ""))
    return next((value for value in _TOPOLOGY_WORDS if value in named), "")


def match_rule_set(text: str) -> str:
    """The Rule set a prompt's words name (step 58): a base set's own name ("classic_eq" or
    "classic eq"), else the set of the topology its words name (``_TOPOLOGY_SETS``: looped or
    linear; branching names none), else "" (the theme's, as before). A name that is already a Purpose word ("warren") stays one: it
    chooses the Purpose, which grows with its own set (rules/topology/themes.toml), so "a
    temple warren" plans as it always did. A name that is a topology word ("linear", step 75)
    is read as that word, so looped still wins over it ("a linear maze" is warren's).
    *text* is lower-cased."""
    topology_words = {w for ws in _TOPOLOGY_WORDS.values() for w in ws}
    for name in available_rule_sets():
        spoken = {name, name.replace("_", " ")}
        if spoken & (_PURPOSE_WORDS | topology_words):
            continue
        if any(re.search(rf"\b{re.escape(w)}\b", text) for w in spoken):
            return name
    return _TOPOLOGY_SETS.get(match_topology(text), "")


def match_winding(text: str) -> float:
    """The Winding a prompt's words name: 0.25 for straight words, 1.75 for twisting
    ones, else 1.0 (the stock tunnel). *text* is lower-cased."""
    return _match_words(_WINDING_STAIR.sub(" ", text), _WINDING_WORDS, 1.0)


def match_hall_length(text: str) -> float:
    """The Hall length a prompt's words name: 0.6 for short words ("compact", "short
    halls"), 2.0 for long ones ("sprawling", "long corridors"), else 1.0 (today's halls).
    Short wins a tie. *text* is lower-cased."""
    if _HALL_SHORT_PHRASE.search(text) or _match_words(text, _HALL_WORDS, 1.0) == _HALL_SHORT:
        return _HALL_SHORT
    if _HALL_LONG_PHRASE.search(text):
        return _HALL_LONG
    return _match_words(text, _HALL_WORDS, 1.0)


def _without_sites_phrases(text: str) -> str:
    """*text* with every Sites phrase (``_SITES_WORDS``) taken out, on word boundaries."""
    for words in _SITES_WORDS.values():
        for w in words:
            text = re.sub(rf"\b{re.escape(w)}\b", " ", text)
    return text


@functools.lru_cache(maxsize=1)
def _camp_builder() -> str:
    """The Inhabitant whose Site-kind Weights give a camp the largest share (read once)."""
    path = Path(__file__).resolve().parent.parent / "rules" / "sites" / "inhabitants.toml"
    with open(path, "rb") as f:
        table = tomllib.load(f).get("inhabitants", {})

    def share(name: str) -> float:
        weights = table[name].get("weights", {})
        total = sum(float(v) for v in weights.values())
        return float(weights.get("camp", 1.0)) / total if total else 0.0
    return max(sorted(table), key=share)


def _match_words(text: str, mapping: dict, default):
    """The first value with a word or phrase in ``text`` on word boundaries."""
    for value, words in mapping.items():
        if any(re.search(rf"\b{re.escape(w)}\b", text) for w in words):
            return value
    return default


def _explicit_count(text: str) -> int:
    # Digit form: "5 rooms", "12 chambers"
    m = re.search(rf"(\d+)\s+{_COUNT_NOUNS}", text)
    if m:
        return int(m.group(1))
    # Word form: "three chambers"
    for word, num in _WORD_NUMBERS.items():
        if re.search(rf"\b{word}\s+{_COUNT_NOUNS}", text):
            return num
    return None
