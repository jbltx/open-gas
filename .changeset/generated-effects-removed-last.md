---
'ugas': patch
---

[Fixed] A destroyed Gameplay Controller removes its generated effects last, in a fixed order a save can keep: the `GrantedTags` effect of each region it is a member of, in declaration order, then its `StartupTags` effect, then its `OwnedTags` effect (§4.3 step 3). A generated effect has no rank among the running instances (§9.7).
