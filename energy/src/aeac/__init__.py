"""AEAC — Adaptive Enphase Autonomous Controller.

Layered per docs/superpowers/specs/2026-06-21-aeac-design.md:
contracts (public shapes), state (sanitizer, watermark, snapshot),
and later conditioning/rules/adaptive/dispatch layers.  V1 dispatch
is simulator/no-op only per the capability audit
(.workgraph/planforge/20260621-175434/enphase-capability-audit.md).
"""