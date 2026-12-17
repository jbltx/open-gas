A knight has 10 Armor, 500 MoveSpeed, 120 MaxHealth and starts at 120 Health. Health stays between 0 and MaxHealth. A knight always has the tag `Class.Knight`.

The knight starts the game wearing plate armor. As long as it is worn it gives +20 Armor, -10% MoveSpeed and the tag `Equipment.Armor.Plate`. The plate is an effect, so that it can be taken off later: do not bake it into the base numbers.

Use these names:

- attribute set `KnightAttributes`, with the attributes `Health`, `MaxHealth`, `Armor` and `MoveSpeed`
- effect `GE_PlateArmor`
- controller `GC_Knight`

Write the entity files as YAML under `ugas/knight/entities/`, including the tag registry.
