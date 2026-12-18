My runner has 300 MoveSpeed.

- Slowed: for 6 seconds MoveSpeed is exactly 50, whatever bonuses the runner has. Tag `State.Debuff.Slowed`.
- Frozen: for 2 seconds MoveSpeed is exactly 0. Tag `State.Debuff.Frozen`.
- Sprint: +50% MoveSpeed for 4 seconds.

When slowed and frozen are both on, frozen wins, whichever of the two landed first. When frozen ends and slowed is still running, MoveSpeed is 50. When neither is left, MoveSpeed is what it would be without them.

Use these names:

- attribute set `RunnerAttributes`, with the attribute `MoveSpeed`
- effects `GE_Slowed`, `GE_Frozen` and `GE_Sprint`
- controller `GC_Runner`

Write the entity files as YAML under `ugas/control/entities/`, including the tag registry.
