My hero has 100 Health and 100 MaxHealth. Health never goes above MaxHealth, and normally never below 0.

A hit removes 40 Health at once.

Undying lasts 5 seconds, with the tag `State.Buff.Undying`. While it is on, hits still land, but Health cannot go below 1: it stops at 1. Once Undying is over, a hit can take Health to 0 again.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`, and any other attribute you need
- effects `GE_Hit` and `GE_Undying`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/undying/entities/`, including the tag registry.
