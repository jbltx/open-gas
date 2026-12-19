---
'ugas': patch
---

[Added] The core conformance format saves and restores one controller (§14), and series S pins it with twelve scenarios.

- **Two timeline entries.** `save` captures the controller once every event due at its instant is processed. `restore` replaces the controller's state with a named save, at the save's time or later.
- **One check.** `saved` compares the snapshot a save wrote: its Base Values, and its records in order, field by field. The document must validate against `schemas/gc_snapshot.json`.
- **Two trace events.** `saved` and `restored` carry the snapshot's name and the state after them. A restore emits nothing else.
- **The reference implementation captures and restores.** Records are in activation order, with remaining durations, period phase, scheduled execution counts, queue positions and levels. Handles are never issued twice. The owned-tags effect takes no handle and is generated again.
