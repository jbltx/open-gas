---
'ugas': patch
---

[Fixed] How input meets tick time is stated (§11.10).

The input chapter spoke of frames and left several cases open, so two runtimes could turn the same key presses into different activations.

- **An input change is an outside call**, processed in call order and before the waits, executions and expiries of its instant.
- **When an Action is on.** Several bindings of one Action are alternatives, several `Inputs` of one `Digital` binding are a chord, and a mapping without `Platform` applies alongside the platform's mappings.
- **Edges.** Every press and release triggers, in call order, even when both arrive between two updates.
- **`WhileHeld`** triggers on the press and then once per update while held. It is the one trigger whose count depends on the update rate.
- **A set that becomes active under a held input** triggers nothing until the input is released and pressed again.
- **A set that stops being active** turns its Actions off without triggering `OnReleased`; a `WaitInputRelease` on them completes.
- **Equal priority.** Between two active sets of equal `Priority` that contain the same Action, the one whose `Name` sorts first wins.
