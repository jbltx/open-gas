A runner moves at 600 MoveSpeed. Haste gives +50% move speed for 10 seconds.

Petrify lasts 3 seconds. While it is active MoveSpeed is exactly 0, whatever else is active, and the unit has the tag `State.Debuff.Petrified`. When Petrify ends, the speed is again what the other effects give.

Use these names:

- attribute set `MovementAttributes`, with the attribute `MoveSpeed`
- effects `GE_Haste` and `GE_Petrify`
- controller `GC_Runner`

Write the entity files as YAML under `ugas/petrify/entities/`, including the tag registry.
