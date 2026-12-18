---
'ugas': patch
---

[Fixed] The arena example's `FireballAbility` can be cast from its data.

- `PlayerCharacter` owns `State.CanCast`, which the ability requires and nothing granted, and its grant names the `Fire` input action.
- The ability's `Tasks` no longer wait on a gameplay event that only engine code could send. The cast time is a `WaitDelay`, and the hit is an `ApplyEffectToTarget` with `SimpleDamageEffect` on the nearest hostile controller in range.
