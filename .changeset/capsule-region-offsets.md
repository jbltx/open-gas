---
'ugas': patch
---

[Fixed] §17.4 says how a region's shape is placed. `Origin` is the only field that places a region; a capsule's `P0` and `P1` are offsets from it, so occupancy is `OverlapCapsule(Origin + P0, Origin + P1, Radius)`. A box without `Orientation` is not rotated.

The text called `Origin` the capsule's "reference point" and `P0`/`P1` its "endpoints", which could be read as world positions or as offsets, and the only example had `Origin` at zero, where both readings agree. Offsets keep one field in charge of position, as for a sphere and a box. The schema descriptions say the same, and the conformance example now uses a non-zero `Origin`.
