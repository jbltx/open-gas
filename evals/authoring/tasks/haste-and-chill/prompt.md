A runner moves at 600 MoveSpeed.

Haste gives +50% move speed for 5 seconds. Chill gives -30% move speed for 4 seconds. Several hastes add their percentages together (two hastes are +100%), and so do several chills (two chills are -60%). But haste and chill multiply each other: one of each gives 600 x 1.5 x 0.7 = 630.

While they are active, Haste grants `State.Buff.Haste` and Chill grants `State.Debuff.Chilled`.

Use these names:

- attribute set `MovementAttributes`, with the attribute `MoveSpeed`
- effects `GE_Haste` and `GE_Chill`
- controller `GC_Runner`

Write the entity files as YAML under `ugas/movement/entities/`, including the tag registry.
