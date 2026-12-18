---
'ugas': patch
---

[Fixed] The reference solution of the `mage-duel` authoring task uses `ApplyEffectToOwner`. It named `ApplyEffectToSelf`, which is not a core task: the schema accepts it as an extension task, and a runtime refuses to grant an ability that uses one it does not implement (§10.7).
