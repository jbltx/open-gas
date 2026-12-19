---
'ugas': patch
---

[Added] The round-trip pass of the core conformance runner (§14.1). `run_core_conformance.py --round-trip` runs every scenario that does not save, restore or load again with a save and an immediate restore inserted at the instants of its `state` and `grants` checks, and requires the same observations and the same trace. A runtime takes part with `--round-trip-corpus DIR` (the rewritten scenarios to run), then `--results observed.json --round-trip` or `--traces DIR --round-trip`. The README also says that a pack world's snapshot writes every Attribute Set its controller registers, an empty one included.
