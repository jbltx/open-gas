My hero has 100 MaxHealth and starts at 20 Health. Health stays between 0 and MaxHealth.

A healing potion restores 10 Health every second for 3 seconds, the first 10 coming one second after it starts working. While a potion works the hero has the tag `State.Buff.Regenerating`.

Potions never overlap. A potion drunk while another is working waits, and starts when that one ends. Only one potion can wait: a third potion, drunk while one works and one waits, is refused and does nothing.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`
- effect `GE_HealingPotion`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/potion/entities/`, including the tag registry.
