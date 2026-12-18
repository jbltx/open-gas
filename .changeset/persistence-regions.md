---
'ugas': patch
---

[Changed] Spec §14, §17.4, §18 — region membership is saved and restored, and a load evaluates no region.

- A snapshot has a fourth component, `Regions`: the regions the GC is a member of, each with the handles of the instances it applied (`RegionMembership`).
- Effects a region applied through `AppliedEffects` are ordinary records. Only the `GrantedTags` effect is generated, again for each saved membership.
- §14.4 step 4 restores memberships and evaluates nothing, so an expired region effect stays expired, a failed application is not retried, and nothing executes on application again.
- §14.4.1: a `Regions` handle that no record has is `malformed`; an unknown region is `unknown-reference`.
- §17.4 *Persistence*, §18.2, §18.3, §18.5 and §18.6 follow.

**Breaking for runtimes that persist state**: a runtime that left region effects out of a save and re-evaluated regions at load now saves them and restores membership from the snapshot instead.
