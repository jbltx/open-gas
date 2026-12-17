---
'ugas': patch
---

[Changed] §9.3 says what happens to an `ExecuteOnApplication` effect that is applied and removed at the same instant: it has executed once. Rule 1 now states that the execution on application is performed as part of the application, and rule 6 that a removal prevents only the scheduled executions due at its instant. Rule 6 used to read "an effect removed at an instant does not execute at it", which contradicted rule 1 for this case. Core conformance scenario `P16` pins it (87 scenarios), and the simulator reference in the `ugas-schema-author` skill no longer says the specification leaves the place of a removal open.
