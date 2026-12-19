---
'ugas': patch
---

[Added] The round-trip pass of the conformance runner takes in scenarios with a scene: the save it inserts is a world save and its restore a world load (§14.6). A scenario with several controllers and no scene is skipped: it has no world save.
