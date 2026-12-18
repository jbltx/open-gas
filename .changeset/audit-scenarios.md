---
'ugas': patch
---

[Added] Conformance scenarios for rules a runtime audit found unpinned: `X23` (a Modifier on an unregistered attribute is skipped), `E09` (a target exactly at `MaxRange` is in range), `E10` (evaluate, then write), `E11` (a queued instance snapshots when queued) and `E12` (a merge captures a `Snapshot` again). §9.6 now says a `RunInMerge` re-application evaluates every magnitude again, recapturing a `Snapshot` from the latest application's source. The reference runner now skips such Modifiers before evaluating their magnitudes, as §9.1 says.
