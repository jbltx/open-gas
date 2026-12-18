---
'ugas': patch
---

[Changed] A random stream has exactly one holder and is part of its state (§9.5 rule 3). There are three kinds: the controller stream of a GC, the activation stream of an attempt that commits, and the effect stream of one application of an effect that has `Executions`. `context.RNG` is always the effect stream. A stream starts another by a derived seed, two raw words of the parent, high then low (§9.5.1). The applier draws an effect's seed before the §9.1 tests, whatever their result. An attempt with no `PredictionKey` takes its seed from its GC's controller stream at the start of Commit, and the host or the authority gives each GC its Seed at creation (§9.5 rule 5, §18.6). "Effects retain the stream", the release rule and handle order for simultaneous ticks are gone.

**Breaking for runtimes** that run Execution Calculations: hold one stream per effect instance, seeded by a derived seed from the activation or controller stream; do not share a stream between an activation and its effects; do not create a fresh stream per execution.
