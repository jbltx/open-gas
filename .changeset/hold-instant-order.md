---
'ugas': patch
---

[Fixed] §11.10 orders the bindings of one call across mappings: the current platform's mapping first, then the one that names no platform. §11.5 makes a repeated pair of `ActionSet` and `Platform` an authoring error that a runtime refuses. Rule _Hold thresholds_ now states that outside calls, including a release, and changes of the active Action Sets at a hold's instant are processed before the hold completes.
