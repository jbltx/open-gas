---
'ugas': patch
---

[Added] The behaviour corpus pins §13.4 on invalid seeds: a `submit` whose `seed` is not unsigned decimal text or is above 2^64−1 is not predicted, whatever its nodes draw (`R4-invalid-seed-text`, `R4-invalid-seed-range`). The schema no longer rejects such a seed as a malformed fixture.
