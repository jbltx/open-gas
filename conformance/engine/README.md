# Engine conformance scenarios

Scenarios in the [core scenario format](../core/README.md) that need a full runtime:
several Gameplay Controllers, magnitudes read from another controller, ability
activation. They are series **E** of that format, and they are validated against the
same schema, [`../core/format.schema.json`](../core/format.schema.json).

The reference implementation does not run them. `scripts/run_core_conformance.py`
refuses each one by name, and compares the observations of a runtime that does:

```sh
python scripts/run_core_conformance.py --corpus conformance/engine --results observed.json
```

`observed.json` has the shape described under "Consuming the corpus" in the core
README, with the observations of the `activation` and `active` checks added there.

## Status

The table below lists every scenario: one for each part the format gained, and the
others for rules of order and timing that only show with abilities or with several
controllers. They show how the parts are written, and they are a seed, not a corpus
that covers the specification.

Every expected value is worked out by hand from the sections the scenario cites, as
in the core corpus. Unlike the core corpus, nothing in this repository executes them,
so a value here has been checked by reading only. When a runtime disagrees with one,
open an issue with the scenario id and the observation: either the runtime or the
scenario is wrong, and the specification decides which.

| Scenario | Shows | Spec |
|---|---|---|
| `E01` | Two controllers written inline; an Instant whose magnitude is read from the instigator at each application | §9.4.2 |
| `E02` | A durational modifier that follows the instigator's attribute, beside one with `Snapshot: true` that does not | §5.3, §9.4.2 |
| `E03` | A pack ability activated on one controller: required tags, cost, cooldown, a task that applies an effect | §8.3, §8.4, §10.7 |
| `E04` | Two controllers from one pack configuration, with positions and teams; an ability that waits and then hits the target the activation was given; `Instancing: Single` | §4.5, §8.3, §10.7, §10.8, §17.3 |
| `E05` | A wait is due at its own time, whatever the update step; a call made at the instant a wait is due is processed before it | §8.4, §9.3, §10.7 |
| `E06` | A wait due at the instant of a periodic execution completes before it | §5.2, §9.3, §10.7 |
| `E07` | An execution on one controller precedes an expiry on another at the same instant, whichever was created first | §9.3, §9.4.2 |
| `E08` | Of two hostile targets equally near, an ability without a supplied target hits the one created first | §10.8, §17.2 |
| `E09` | A supplied target exactly at the task's `MaxRange` is hit; one just beyond is not | §10.8, §17.2, §17.3 |
| `E10` | Evaluate, then write: a Modifier reads an attribute as it was before its own execution | §9.4.2 |
| `E11` | A queued `RunInSequence` instance takes its `Snapshot` magnitude when it is queued | §9.4.2, §9.6 |
| `E12` | A `RunInMerge` re-application captures a `Snapshot` magnitude again, also from another source | §9.4.2, §9.6 |
| `E13` | An `AttributeBased` `Duration` that evaluates to 0 fails the application | §9.1, §9.4.2 |
| `E14` | A queued `RunInSequence` instance evaluates its `Duration` when it is queued | §9.4.2, §9.6 |
| `E15` | An application whose live magnitude would close a dependency cycle fails and changes nothing | §9.1, §9.4.2 |
| `E16` | A `RunInMerge` merge that would close a cycle through another controller fails; the instance keeps its source and end time | §9.1, §9.4.2, §9.6 |

`E05` and `E06` only tell a runtime apart when the clock is advanced in large steps as
well as small ones. Run them, like the core corpus, at several step sizes.

`manifest.json` lists every scenario id, and the directory holds exactly those files
plus this README and the manifest.
