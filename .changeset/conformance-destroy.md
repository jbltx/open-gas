---
'ugas': patch
---

[Added] The destruction of a Gameplay Controller (§4.3) in the conformance corpora: a `destroy` timeline entry (an engine part) with a `destroyed` trace event, and engine scenarios `E53` to `E58` for the removal of a queue (waiting instances first, none starting), the value a live `Source` magnitude keeps, an activation naming a destroyed target, calls on or naming a destroyed controller, creation order after a destruction, and effects that outlive their instigator. A behaviour fixture, `A4-ungrant-retires-in-start-order-not-commit-order`, pins that attempts end in start order, not commit order (§8.6).
