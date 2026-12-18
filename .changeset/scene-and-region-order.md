---
'ugas': patch
---

[Fixed] Four orders and edges of scenes and regions that the JavaScript runtime had to choose are now stated.

- **Startup order of a placement (§18.2).** Rule 1 said the controller is fully initialised first and rule 3 applied `AttributeOverrides` "after base initialisation", which left open whether an override lands before or after the configuration's startup effects. Overrides are Base Values: they are set as soon as the attribute sets are registered, before any effect. `StartupTags` and `StartupEffects` follow the configuration's own tags and effects.
- **The surface of a shape belongs to it (§17.2).** An anchor exactly on the surface of a sphere, box, capsule or cone is returned, a target at exactly `MaxRange` is in range, and an anchor on a region's surface is inside.
- **Entries before exits (§17.4).** When one evaluation finds several membership changes, every entry is processed before any exit, region by region in declaration order and GC by GC in instantiation order. A GC that steps between two regions granting the same tag never loses it.
- **A region's filter reads the tags the GC holds (§17.4),** whatever granted them, including a tag another region granted earlier in the same evaluation.
