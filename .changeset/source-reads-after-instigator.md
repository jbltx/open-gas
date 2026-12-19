---
'ugas': patch
---

[Fixed] Every `Source` read an effect makes other than once at application (a live magnitude, a magnitude evaluated at a periodic execution, an `OnExecution` capture) now keeps a last value once its instigator no longer exists, taken at step 2 of the destruction cleanup. A poison whose damage reads its caster's `AttackPower` at each tick keeps the caster's last value instead of reading its victim's. `SourceLastValues` in a save holds every such Attribute.
