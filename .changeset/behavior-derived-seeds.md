---
'ugas': patch
---

[Added] The behaviour corpus pins derived seeds (§9.5.1) and per-holder streams (§9.5 rule 3, §13.8.6): model `rng` gains the op `derive` and the observation `derived`; model `prediction` gains `tick_draws`, `tick_seed` and `state.period.stream`, the periodic instance's effect stream. New fixtures `R7-*` and `R8-*` show the seed arithmetic, an update re-basing an instance stream, holders that do not share a cursor, a withheld stream that is not drawn, and a State that carries no controller stream. No existing fixture changes its expected values.
