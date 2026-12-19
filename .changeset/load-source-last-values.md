---
'ugas': patch
---

[Fixed] A load refuses a record whose instigator is another GC and whose `SourceLastValues` lacks an Attribute its effect reads by a late `Source` read (`content-mismatch`, §14.3.2, §14.4.1). An advance refuses it too. A key the effect does not read is ignored.
[Fixed] A snapshot that names an Attribute Set or an Attribute the data has but the GC restored into does not register, or a region that is not of the world loaded into, is refused as `unknown-reference` (§14.4.1).
[Added] Engine scenarios `E59` to `E61`: a load refused for a missing kept `Source` value, a load that reads the kept value, and the advance refused for it.
