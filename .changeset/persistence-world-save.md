---
'ugas': patch
---

[Added] Spec §14, §18 — a world save, and the activation order across controllers.

- §14.3.5: a running record may carry `ActivationOrder`, its rank among the running instances of the world. A world save requires it; a lone snapshot restored into a running world ranks its instances after every active one, in record order.
- §14.6 *World Save*: the clock, every instance in creation order with its anchor and snapshot. A world load sets the clock to `Time`, restores each snapshot, evaluates no region and emits nothing.
- §14.4.1: new `malformed` and `unknown-reference` cases for `ActivationOrder`, `InstanceId`, scenes, controller configurations and placements. A world load is refused as a whole when any part of it is.
- §17.2, §18.3 and §18.6 cite §14.6.
- §14.5: offline advancement of a world save advances every snapshot by the same time and adds it to `Time`. A record that starts in the gap gets an `ActivationOrder` above every other when its snapshot's running records carry one; a record that expires in the gap leaves the `AppliedEffects` of its regions.
