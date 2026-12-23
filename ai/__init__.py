"""
eq_s3d.ai — the plan.

A ``ZonePlan`` holds what the controls ask for; ``plan_to_spec`` expands it into the
ZoneSpec the generators build.
"""

from .schema import ZonePlan

__all__ = ["ZonePlan", "plan_to_spec"]


def __getattr__(name: str):
    # ``plan_to_spec`` is imported on first use, not when the package loads: ``ai.expand``
    # imports the generators, and ``generators.semantics`` imports ``ai.themes`` (the theme
    # files) when it loads, so importing it here would be an import cycle.
    if name == "plan_to_spec":
        from .expand import plan_to_spec
        globals()["plan_to_spec"] = plan_to_spec
        return plan_to_spec
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
