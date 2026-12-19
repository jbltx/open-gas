---
'ugas': patch
---

[Fixed] The engine conformance format schema states again which scenarios save what: a scene's `save` names no `controller`, and with several controllers and no scene a `save` names one and there is no `load`, no `advance` and no `load`, `advance` or `missed` check. The runner still reports its own sentence for these rules.
