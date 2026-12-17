---
'ugas': patch
---

[Changed] §14 states four things a second implementation had to work out about snapshots. A snapshot captures a closed instant: every event due at or before the capture time has been processed, which is why `RemainingDuration > 0` and `PeriodElapsed < Period`. §14.3.1 constrains the serialized form, not a runtime's memory, and a restore MUST work from the §14.3 fields alone onto another clock. `ActiveEffects` is in application order and a restore keeps it, as §14.4's pseudocode already assumed. When an effect's expiry is the same instant (§9.3 rule 7) as one of its own executions, the record MUST satisfy `RemainingDuration = (Period − PeriodElapsed) + n × Period`, so that a restore onto a clock with a finer time resolution does not split them and lose the final execution.
