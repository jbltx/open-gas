---
'ugas': patch
---

[Added] A grant's handle, grant order, removing a grant and activation by ability name are stated (§4.3, §4.5, §8.1, §8.3, §8.6, §11.9). Every grant takes a handle above every grant handle the GC issued before, and grant order is ascending handle order. `TryActivateAbilityByName` tries the GC's grants of the ability in grant order and stops at the first that activates; an Input Action trigger attempts every bound grant in grant order. **For runtimes:** add `TryActivateAbilityByName`, `RemoveAbility` and `GetGrantedAbilities`, keep grants in grant order, and destroy a GC by cancelling every attempt first, then removing its effects, then revoking the grants that remain.
