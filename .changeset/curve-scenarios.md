---
'ugas': patch
---

[Added] The core conformance corpus covers levels and curves: series M, fourteen scenarios the reference implementation runs.

- **Format.** A timeline `apply` takes an optional `level` (default 1). A world has `curves`, written as the `curve` entity writes them. A `Duration` or `Magnitude` that reads a curve is `{"Type": "ScalableFloat", "Curve": ...}` with an optional `Value`. A pack scenario reads the pack's `curve` entities and the `Level` of a startup effect.
- **Series M.** A curve at, between and outside its points; `Value × Curve`; a one-point curve; a `Duration` read from a curve; each instance at its own level; a `RunInMerge` re-application at another level, also on a periodic effect; a queued instance; an unresolved curve, a refused curve and a `Duration` that evaluates to zero, each failing the application.
- **§9.6.** A merged instance keeps its place wherever effects are ordered by when they were applied: a merge does not make it the last applied. `X22` pins it.
- The reference simulator replaces a merged instance's magnitudes with the latest application's, as §9.6 already said.
