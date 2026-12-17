My hero has 100 MaxHealth and 100 Health. Health stays between 0 and MaxHealth.

Vigor raises MaxHealth by 50 for 5 seconds. A potion restores 50 Health at once. A hit removes 30 Health at once.

Drinking the potion during Vigor shows 150 Health. Once Vigor ends the hero shows 100 again.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`
- effects `GE_Vigor`, `GE_Potion` and `GE_Hit`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/vigor/entities/`.
