---
'ugas': patch
---

[Added] The engine conformance format gives Seeds beyond one controller: a `seed` on each controller entry or scene configuration (required on every controller when an effect of the world has `Executions`), and a `seed` on an `activate` entry, the attempt's `PredictionKey.Seed` with Sub 0. Both are engine parts the reference refuses by name. New engine scenarios `E62` to `E67` pin which stream gives each seed (§9.5 rule 3): an activation's effects from its activation stream, an attempt without a seed from its controller's stream at Commit, another controller's effect from the activation, a save that ends the ability and keeps its effects' streams, a region's application from the target's stream, and a failed Commit that draws nothing. `E68` pins the clamp order of one Base Value write across a bound and a live magnitude (§5.2).
