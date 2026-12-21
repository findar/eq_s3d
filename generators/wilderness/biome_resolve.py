"""
generators/wilderness/biome_resolve.py
---------------------------------------
The wilderness biome and the record of a swapped one (Requirement 1).

The v1 biome set is ``{"plains"}``, the Karanas, so every landscape is planned as plains
(S-464: no word names another). A version saved when a description could name one still says
which it asked for: its spec's ``biome_substitution``, the biome ``requested`` and the one
``resolved``. The build reads it into a ``WildernessIntent`` for the sidecar (Req 1.4, 1.5).
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Optional

# The only biome shipped in v1 is the Karanas (plains). Further biomes
# (desert, forest, coast, tundra) are a named fast-follow (requirements.md
# "Out of scope").
DEFAULT_BIOME = "plains"
V1_BIOMES = frozenset({DEFAULT_BIOME})


@dataclass
class BiomeSubstitution:
    """Record of a biome fallback (Req 1.4), for the ``.zone.json`` sidecar: the biome
    ``requested`` and the one ``resolved`` in its place."""
    requested: str
    resolved: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class WildernessIntent:
    """The biome a landscape is built as: ``biome``, always a member of ``V1_BIOMES``;
    ``requested_biome``, what was asked for; and ``substitution``, set only when the two
    differ (Req 1.4)."""
    biome: str
    requested_biome: str
    substitution: Optional[BiomeSubstitution] = None

    @property
    def substituted(self) -> bool:
        """Whether a biome fallback occurred (requested != resolved)."""
        return self.substitution is not None

    def sidecar_record(self) -> Dict[str, object]:
        """The biome metadata for the ``.zone.json`` sidecar: the resolved ``biome``, and a
        ``substitution`` block only when a fallback happened (Req 1.4)."""
        rec: Dict[str, object] = {"biome": self.biome}
        if self.substitution is not None:
            rec["substitution"] = self.substitution.to_dict()
        return rec
