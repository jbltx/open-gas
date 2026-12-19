---
'ugas': patch
---

[Fixed] A world load sets which GC each local player controls as a scene load does, and it is a change of GC for every player (§14.6, §11.9). `ResetToDefaults` on an Action Set the data does not define does nothing and is not an error (§11.8).
