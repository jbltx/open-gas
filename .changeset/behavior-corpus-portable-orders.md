---
'ugas': patch
---

[Changed] The behaviour corpus no longer leans on what the Python reference happens to do, so a second runtime can be checked against it.

- `scripts/run_behavior_conformance.py` no longer stops at the first failing scenario. It prints one `FAIL` line per failing scenario and how many passed; a missing result and a result for an unknown ID are one failure each. `run()` takes an optional `failures` list for the same purpose.
- `conformance/behavior/README.md` now defines what it left to the implementation: "ascending" for strings (Unicode code point order) and for `Base:Sub` labels (by Base, then Sub, as numbers), request identity (compared after defaults are applied), the order of trace entries when one step ends several attempts, what each `max_requests` budget counts, that an ignored `update` is not validated, and that an accepted attempt keeps its `Accepted` outcome.
- The reference model changes in three places to match: timeouts reached by one `advance` are delivered in deadline order instead of start order, `overlays` sort numerically instead of as text, and an omitted optional node field equals its default in a retransmission. No existing expectation changes.
- `format.schema.json` requires a node `target` to be non-empty.
- Seven scenarios pin these rules: `A3-timeouts-in-deadline-order`, `A4-ungrant-retires-in-start-order`, `A6-ids-in-code-point-order`, `A6-request-budget-counts-every-attempt`, `N1-retransmit-with-explicit-defaults`, `N6-overlays-in-numeric-order`, `N9-stale-update-is-not-validated`. The corpus holds 90 scenarios.
