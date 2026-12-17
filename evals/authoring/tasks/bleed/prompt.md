My hero has 100 Health, between 0 and MaxHealth, which is 100.

Bleed deals 3 damage every second for 4 seconds, with the first damage one second after it is applied. While bleeding the hero has the tag `State.Debuff.Bleeding`. Bleeds stack, each with its own timer, but at most 3 at once: applying a fourth while three are active does nothing at all.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`
- effect `GE_Bleed`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/bleed/entities/`, including the tag registry.
