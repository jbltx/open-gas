My hero has 100 MaxHealth and starts the fight wounded, at 80 Health. Health stays between 0 and MaxHealth.

Health regenerates by 5 every second for the whole life of the hero, with the first 5 coming one second in. The hero has this regeneration from the start: nothing has to apply it. A hit removes 30 Health at once.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`
- effects `GE_HealthRegen` and `GE_Hit`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/regen/entities/`.
