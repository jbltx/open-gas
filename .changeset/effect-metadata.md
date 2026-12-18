---
'ugas': patch
---

[Added] A Gameplay Effect accepts `Metadata` (`DisplayName`, `Description`, `Icon`), like an ability, an attribute and a controller already do.

Every entity that a player or a designer sees by name had `Metadata` except the effect, which is the one a status bar shows. The core conformance README already told consumers to ignore an effect's `Metadata`, and the reference adapter already did, but the closed schema refused the key. In the authoring eval runs, 69 of 166 Haiku runs wrote `Metadata` on an effect and had to remove it after the validator refused it.

- `schemas/gameplay_effect.json` and its YAML twin define `Metadata` as a closed object.
- §9.1 lists it and says a runtime must not let it change behaviour: two effects that differ only in `Metadata` behave the same.
- The tag registry still has no `Metadata`; each tag carries its own `Description`. The skills say so.
