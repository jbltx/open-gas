---
'ugas': patch
---

[Changed] Prediction text (§13.4, §13.5, §13.7, §13.8, §8.8) now says what the behaviour model does: the window counts the step about to be simulated, a request is one Base with its nodes, an attempt is `(Base, Sub)` on the wire, the watermark counts Bases, an outcome implies incorporation, a record's step comes before its actions, and `Predicted` gates only async-validated abilities. `PredictedInputRecord.Sequence` and `PredictionUpdate.CheckpointSequence` are removed, and `PredictionUpdate.IncludedAttempts` is renamed `IncludedBases`. The behaviour runner compares `state.period.elapsed` within `1e-9` (loosened with `--rel-tol` and `--abs-tol` under `--results`), and the new fixture `N9-watermark-allocation-boundary` pins the watermark's upper bound. No existing fixture changes.
