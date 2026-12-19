---
'ugas': patch
---

[Fixed] The reference conformance runner collects the effects named by a document written inline in an `advance` entry, as it does for a `load` entry. On a pack world, an advance of a record for an effect nothing else in the scenario named was refused as `unknown-reference`.
