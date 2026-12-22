"""
packs/fields.py
---------------
Reading a ``pack.toml``: each table's fields are asked for once, a bad value is filed as a
:class:`Fault` and its default given back, so a manifest's every fault is named at once.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from typing import Any, Callable, List, Mapping, Optional, Tuple

MANIFEST = "pack.toml"
NAME = re.compile(r"[a-z][a-z0-9_]{0,31}")
NAMES = "a name is lower-case letters, digits and _, from a letter, 32 at most"


@dataclass(frozen=True)
class Fault:
    """What is wrong, or worth a warning: with which model or picture (none: the pack), in
    which field."""

    model: str
    field: str
    text: str

    def __str__(self) -> str:
        return ": ".join(filter(None, (self.model or MANIFEST, self.field, self.text)))


@dataclass
class Table:
    """A table of the manifest: each field is asked for once, and ``rest`` faults what nothing
    asked for. A bad value is filed as a fault and its default given back."""

    model: str
    data: Mapping[str, Any]
    faults: List[Fault]
    asked: List[str] = field(default_factory=list)

    def fault(self, name: str, text: str) -> None:
        self.faults.append(Fault(self.model, name, text))

    def get(self, name: str, default: Any, wanted: str, good: Callable[[Any], bool]) -> Any:
        self.asked.append(name)
        if name not in self.data:
            if default is None:
                self.fault(name, f"missing: write {wanted}")
            return default
        value = self.data[name]
        if good(value):
            return value
        self.fault(name, f"{value!r} won't do: write {wanted}")
        return default

    def text(self, name: str, wanted: str, default: Optional[str] = None) -> str:
        return self.get(name, default, wanted or "some text",
                        lambda v: isinstance(v, str) and bool(v.strip())) or ""

    def name(self, name: str, wanted: str = "", default: Optional[str] = None) -> str:
        return self.get(name, default, ", ".join(filter(None, (NAMES, wanted))),
                        lambda v: isinstance(v, str) and bool(NAME.fullmatch(v))) or ""

    def names(self, name: str) -> Tuple[str, ...]:
        return tuple(self.get(name, (), f'a list of names, as in ["ice"]: {NAMES}', lambda v: (
            isinstance(v, list)
            and all(isinstance(x, str) and NAME.fullmatch(x) for x in v))))

    def flag(self, name: str, default: bool) -> bool:
        return self.get(name, default, "true or false", lambda v: isinstance(v, bool))

    def positive(self, name: str, default: float) -> float:
        return float(self.get(name, default, "a number over 0", lambda v: (
            isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 1e6)))

    def choice(self, name: str, choices: Any, default: Optional[str], wanted: str) -> str:
        value = self.data.get(name)
        near = nearest(value, choices)
        return self.get(name, default, f"{near!r}?" if near else wanted,
                        lambda v: isinstance(v, str) and v in choices) or ""

    def table(self, name: str, needed: bool = True) -> Mapping[str, Any]:
        """Table ``name``; ``{}`` when it is missing and not ``needed``."""
        self.asked.append(name)
        value = self.data.get(name)
        if isinstance(value, dict):
            return value
        if needed or value is not None:
            self.fault("", f"there is no [{name}] table in it")
        return {}

    def rest(self) -> None:
        for name in self.data:
            if name not in self.asked:
                near = nearest(name, self.asked)
                self.fault(name, f"no such field{f': did you mean {near}?' if near else ''}"
                                 + ("" if near else f": there are {', '.join(self.asked)}"))


def nearest(value: Any, choices: Any) -> Optional[str]:
    if not isinstance(value, str) or value in choices:
        return None
    return next(iter(difflib.get_close_matches(value.lower(), list(choices), 1, 0.7)), None)
