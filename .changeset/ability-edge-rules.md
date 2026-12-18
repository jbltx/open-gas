---
'ugas': patch
---

[Fixed] Six ability rules a second runtime found open are stated (§8.3, §8.4, §8.6, §10.7, §10.8).

- **A grant never blocks or cancels itself (§8.3).** `BlockAbilitiesWithTags` and `CancelAbilitiesWithTags` act on other grants. Whether a grant runs several attempts at once is decided by `Instancing` alone.
- **A cancel reaches every attempt (§8.4, §8.6).** `CancelAbility` and `CancelAbilitiesWithTags` cancel every active attempt of a grant, in the order the attempts were activated.
- **A bad cost or cooldown effect is refused at grant (§8.3).** A runtime refuses to grant an ability whose `Cooldown` effect is not durational or grants no `Cooldown.*` tag, or whose `Cost` effect is not `Instant`. It does not grant it and fail at the first Commit.
- **A `WaitAny` child can wait (§10.7).** An instantaneous core task is not a valid child, and the `gameplay_ability` schema rejects it. When a child completes during its own activation, the children after it are not activated.
- **`WaitDelay` with `Duration: 0` is no wait (§10.8).** The task completes during its own activation.

**Breaking for authored data:** an ability with an instantaneous core task as a `WaitAny` child no longer validates. No pack or example has one.
