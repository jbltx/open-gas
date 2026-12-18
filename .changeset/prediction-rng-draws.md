---
'ugas': patch
---

[Added] The behaviour model's `prediction` model draws RNG words: `submit` takes a `seed`, a node takes `draws`, and the new `rolls` observation shows the words each surviving speculative node drew. A node draws from the stream of its Base's Seed and its Sub, and replay draws the same words again (§9.5). New fixtures `R4-replay-restores-stream` and `R4-streams-per-seed-and-sub`. `R4-authority-fallback` and `R4-late-nonpredictable` now draw and expect `rolls: {}`, so an adapter that passes them today must now report draws.
