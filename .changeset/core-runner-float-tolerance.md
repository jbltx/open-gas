---
'ugas': patch
---

[Added] `scripts/run_core_conformance.py --results` takes `--rel-tol` and `--abs-tol`, so a runtime that computes in single precision can be checked by the runner at its own documented tolerance instead of failing `1e-9` on values like `0.44`. The tolerances cover attribute values and event times only, cannot go below the corpus's `1e-9`, are refused without `--results` (the reference implementation is always held to `1e-9`), and are stated in the summary line of any run that uses them.
