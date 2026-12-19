---
'ugas': patch
---

[Changed] A save holds the random streams (§14.3.6). `GCSnapshot.Stream` is the controller stream and `ActiveEffectRecord.Stream` the effect stream, each a `StreamState` on its holder. A record has `Stream` exactly when its effect has `Executions`; a waiting record has `Draws` 0; a save holds no activation stream. A restore installs the streams and draws no seed. Three new causes of an invalid saved state fall under `malformed`, `unknown-reference` and `content-mismatch`. Offline advancement draws for the missed executions it runs. The exception of §14.1 for random draws after a load is gone.

**Breaking for runtimes that persist state** and run Execution Calculations: write the controller stream and each effect stream in the snapshot, and install them on restore.
