---
'ugas': patch
---

[Fixed] `conformance/core/README.md` no longer says the specification is silent on explicit removals: the order within one instant cites §9.3 rule 6 (after applications, before executions). It also states what an implementer had to infer: an Instant application emits `applied` only and `executed` is a periodic execution, an execution due at its effect's expiry counts towards `executions`, a `before:` check at `t = 0` sees the owned tags and startup effects, and scenario times are passed to the runtime's update unscaled.
