---
'ugas': patch
---

[Fixed] Cues after a load are stated (§12.4, §14.4). A restore sends no cue notification, during or after it. The runtime gains a required read, `GetActiveCues(gc)`, which returns one `CueContext` per active cue tag, with the context of the running instance carrying the tag that became active first. A Cue Manager starts its looping cues from it with `SyncFromState` after a restore, a reconnection or a late start.

**Breaking for runtimes:** a runtime that sends `Add` at the end of a restore must stop and expose `GetActiveCues` instead.
