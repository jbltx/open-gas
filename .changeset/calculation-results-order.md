---
'ugas': patch
---

[Fixed] The results of an effect's Execution Calculations have a defined order (§9.5). In one execution every `Execute` is called before anything is written, so a calculation sees the values from before the execution. Then the effect's Modifiers are written in authored order, then the results of each calculation in declaration order, each as an Instant Modifier on the Base Value. `ModifierResult` is now defined.
