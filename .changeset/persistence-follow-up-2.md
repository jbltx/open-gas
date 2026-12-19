---
'ugas': patch
---

[Changed] Six more points of state persistence (§14). A world save `Instances` entry without `Controller` names a placement of the scene, and the load is refused `unknown-reference` when the scene has none. World save `Time` is never negative (`minimum: 0`). A region listed twice in one snapshot is `malformed`. §14.6 says which startup state a created instance gets, and that a GC kept outside the world is untouched by a world load. Handles issued between a capture and its restore are dropped with the replaced state. The valid world save fixtures name the scene `SchemaFixture` and serve the schema only. The checkpoint table of §13.8.3 no longer speaks of handles for generated effects, and §9.9 says every successful application takes a handle, an Instant one included, so `LastEffectHandle` counts it.
