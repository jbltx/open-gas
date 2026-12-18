---
'ugas': patch
---

[Added] A run trace format for conformance scenarios: every event of a run, in order, each with the complete state after it (`conformance/core/trace.schema.json`).

A check observes one moment. A grader or a viewer that wants to replay a run needs all of it, in a shape that means the same thing in every runtime.

- **The format.** `{scenario, duration, initial, events}`. Each event has `at`, an event name, the `effect` or `ability`, the `timeline` entry that directly caused it, and the full `state` (`current`, `base`, `tags`). With several controllers, `initial_states`, and `controller` and `states` on each event.
- **It does not depend on the update step.** The specification fixes the order of events and their due times, so two conforming runtimes produce the same trace.
- **The reference implementation writes it** for every scenario it runs: `run_core_conformance.py --trace DIR`.
- **A runtime's traces are compared with it:** `run_core_conformance.py --traces DIR`, within the corpus tolerance. A trace of series E is validated against the schema and not compared.

The expectations of a scenario stay the authority. Reference traces are generated and not stored in the repository.
