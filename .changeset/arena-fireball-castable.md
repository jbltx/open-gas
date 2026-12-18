---
'ugas': patch
---

The arena example's `FireballAbility` can now be cast from its data. `PlayerCharacter` owns
`State.CanCast`, which the ability requires and nothing granted, and its grant names the `Fire`
input action. The ability's `Tasks` no longer wait on a gameplay event that only engine code could
send: the cast time is a `WaitDelay`, and the hit is an `ApplyEffectToTarget` with
`SimpleDamageEffect` on the nearest hostile controller in range.
