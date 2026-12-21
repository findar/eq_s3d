"""
eq_s3d.ai — the plan.

A ``ZonePlan`` holds what the controls ask for; ``plan_to_spec`` expands it into the
ZoneSpec the generators build.
"""

from .schema import ZonePlan
from .expand import plan_to_spec

__all__ = ["ZonePlan", "plan_to_spec"]
