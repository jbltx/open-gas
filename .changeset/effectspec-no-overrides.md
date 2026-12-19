---
'ugas': patch
---

[Changed] An `EffectSpec` (§9.9) no longer declares `DurationOverride` or `PeriodOverride`: no rule used them and a save could not restore them, so an application's duration and period are always those of its effect's definition. §9.9 also says an instance can lose its instigator after application (§4.3 step 2).
