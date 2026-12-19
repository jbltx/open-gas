---
'ugas': patch
---

[Added] The core conformance format writes random draws: `world.seed` gives the controller stream, and an inline effect's `Executions` lists `Roll` calculations that draw `NextInt(Min, Max)` from the instance's effect stream and add `Scale × roll` to a Base Value (§9.5). New series D (`D01` to `D06`) pins the derived seed each application takes before the application tests, one stream per instance, one per Instant application, a waiting instance that keeps its seed and a merge whose seed is unused. The reference does not save a world with `Executions` yet: it refuses such a scenario by name, and the round-trip and advance passes skip it.
