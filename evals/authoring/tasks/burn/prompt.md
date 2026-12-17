My hero has 100 Health, between 0 and MaxHealth, which is 100.

Burn deals 4 damage every second for 3 seconds, with the first damage one second after it is applied. While burning the hero has the tag `State.Debuff.Burning`. Burn never stacks: applying it again while the hero burns only keeps the fire going until 3 seconds after the newest application. The damage rhythm is not restarted.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`
- effect `GE_Burn`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/burn/entities/`, including the tag registry.
