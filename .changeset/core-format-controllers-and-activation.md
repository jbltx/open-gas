---
'ugas': patch
---

[Added] The core scenario format (`conformance/core/format.schema.json`) writes what needs a full runtime, so an engine can be graded on it:

- **Several controllers.** `world.controllers` and `pack.controllers` declare two or more controllers, each with an `id`. An `apply` entry names its `target` and, optionally, its `source` (the instigator); `state`, `executions`, `events` and `affordable` checks name the `controller` they observe. A pack controller may have a `position` (its §17.1 anchor) and a `team` (same team `Allied`, different teams `Hostile`, none `Neutral`).
- **An `AttributeBased` magnitude written inline**, with the entity schema's field names. The backing attribute may change during the scenario, which is how a live magnitude and a `Snapshot` are told apart.
- **Ability activation**, in pack scenarios: a timeline entry `activate` (with `controller`, `target`, `cancel_at`), a check `activation` (`activated` or `rejected`) and a check `active`.

A scenario that uses one of these is of the new series **E**. The reference implementation runs none of them: `scripts/run_core_conformance.py` fails an E scenario with a message that names the parts it uses, and compares a runtime's observations with `--results`. No other series may use them, so the core corpus is unchanged and still runs in full.

`conformance/engine/` holds four E scenarios, one for each part, listed in the manifest under the new kind `engine-conformance`. Their expected values are worked out by hand from the cited sections and nothing in this repository executes them; the directory's README says so.

`conformance/core/README.md` documents the parts under "Engine parts", including what the harness around a runtime does (presentation tasks complete at once, nothing holds an input) and two things a scenario must not depend on because the specification leaves them to the update step or unordered: the time of what follows a `WaitDelay`, and the order of a task that stops waiting against the executions and expiries of the same instant.
