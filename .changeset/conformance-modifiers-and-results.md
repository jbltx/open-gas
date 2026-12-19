---
'ugas': patch
---

[Added] Core conformance scenarios `D07` and `D08` pin how an execution of an effect with both `Modifiers` and `Executions` writes: one Base Value write, the `Modifiers` in authored order, then the results of its calculations, clamped once (§5.2, §9.5). The reference simulator now writes each execution that way instead of writing the results in a second Base Value write.
