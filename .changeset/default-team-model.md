---
'ugas': patch
---

[Added] A default team model: a controller's `Team` decides who is `Allied`, `Hostile` and `Neutral` (§17.2).

`Affiliation: Hostile` is what every pack's abilities say, but the spec left "who is hostile" to each runtime, with no way to write it in data. A scene could not put a placement on a side, so the same data could select different targets on two runtimes.

- **`Team` on a controller configuration and on a scene placement.** A non-empty string. The placement's value replaces the configuration's for that instance, which is how one configuration is placed on two sides.
- **The relation (§17.2).** Two GCs with the same `Team` are `Allied`, with different teams `Hostile`, and a GC without a team is `Neutral` to every other. Every runtime provides this model as its default.
- **`Team` is not state.** It is part of what a GC is created from, like `OwnedTags`: no Effect changes it and it is not saved (§14.2).
- **A title MAY replace the model** through the §15.5 seam, for relations that are not a partition into teams. Data that relies on a replaced model is not portable.
- The `team` of a controller in a conformance scenario is this `Team`.
- The arena example writes its sides as `Team: Player` and `Team: Enemy` in place of `Faction.*` startup tags, and the genre packs say that a side is a `Team`.
