---
'ugas': patch
---

[Changed] An ability granted by a Gameplay Effect lasts as long as the effect instance that holds it (§9.8). A `GrantedAbilities` entry's `Level` is at least 1 and defaults to 1. **Breaking for data:** `RemoveOnEffectRemoval` is gone (every effect grant behaves as `true` did; an `Infinite` effect is the permanent grant), and `GrantedAbilities` is refused on an Instant effect.
