---
'ugas': patch
---

[Fixed] One execution is one Base Value write (§5.2, §9.5). Step 1 re-clamps every Attribute the execution writes, every operation then applies in order with no clamp between two of them (the effect's `Modifiers`, then the results of its calculations), and step 3 clamps once, in dependency order. `Health` at 100 of 100 with `Add Health 50` and a result `Add Health -60` ends at 90, not 40.
[Fixed] Execution Calculation rules a second runtime found open are stated (§9.1, §9.5, §13.7): an application naming a GC on another clock draws no seed; a capture of an unregistered Attribute fails test 3; a `Source` capture with no instigator reads the target; a `RunInMerge` merge takes the `OnApplication` captures again and keeps its first stream; a durational effect with `Executions` and no `Period` still draws a seed; a refused `AuthoritativeOnly` effect has drawn its seed on the client.
