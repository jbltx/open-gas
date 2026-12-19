---
'ugas': patch
---

[Added] Engine scenarios for abilities granted by an effect (§9.8), `conformance/engine/` `E37` to `E52`: the level of a granted ability, cancellation when the granting instance ends (before its tags leave, with nothing refunded), the one-instant order at an expiry or a removal, an ability that removes its own effect, the `RunInSequence` hand-over and the `RunInMerge` re-application, a refused grant, a region that lends an ability, activation by name with several grants, activation by handle that runs the grant it names, an input trigger that attempts every bound grant in grant order (an effect's grant first, or a title grant first), and `RemoveAbility` on a grant an instance holds, which returns false.

The core scenario format gains three engine parts for them: `world.abilities` (abilities written inline with the ability entity's field names, so an inline world can activate them), a `trigger` timeline entry (an Input Action triggering on a controller, §11.9) and an `ungrant` timeline entry (`RemoveAbility` on the grant a `handle` names), with an `ungrant` check of what the call returned. The runner checks that every name they use exists, and the tests check that every inline ability is a valid ability entity. Every existing scenario is unchanged.
