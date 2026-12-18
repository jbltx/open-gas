---
'ugas': patch
---

[Fixed] The input and cue chapters settle six open points.

- A hold's press time is the tick time of its input call; a hold is ordered like a wait begun at its press, and one call that changes several Actions orders them by set priority, set name and binding order.
- A completed hold is an edge, and its trigger can be buffered.
- A set that becomes active under a held input starts no hold.
- A buffered entry is governed by the set it came through.
- After a `RunInMerge`, cue notifications carry the latest application's context.
- An application with no instigator named is self-applied.
