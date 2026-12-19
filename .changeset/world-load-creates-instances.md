---
'ugas': patch
---

[Fixed] A world load creates its instances and ends every GC the world held (§14.6): a snapshot without `Stream` gives the stream of the instance's Seed, an entry without `Position` gives no anchor, the scene the world holds is not an invalid saved state, setting the clock passes no time, and cue notifications sent before the load stand. A restore drops pending attempts with no outcome, a `Rotation` without `Position` is `malformed`, and the Cue Manager's `SyncFromState` stops looping cues the restored state does not have.
