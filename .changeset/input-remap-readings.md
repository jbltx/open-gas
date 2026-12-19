---
'ugas': patch
---

[Changed] Six remapping and routing points a runtime found open are stated (§11.4, §11.8, §11.9): the order of `RemapResult.Reason`, fixed bindings and unknown Actions give `NoMatch`, a same-Action binding is not a conflict, the component count of `Touch` and `Custom` inputs is the host's declaration (one by default), saved remaps for other platforms are kept and refused ones dropped at load, and giving a player its own GC changes nothing.
