My hero has 100 Health, between 0 and MaxHealth, which is 100. The hero is alive: it always has the tag `State.Alive`.

Stun lasts 2 seconds and gives the tag `State.Debuff.Stunned`. Only living units can be stunned: the unit needs `State.Alive`.

Unstoppable lasts 5 seconds and gives the tag `Status.Immune.Stun`. A unit that has that tag cannot be stunned: the stun fails and changes nothing.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health` and `MaxHealth`
- effects `GE_Stun` and `GE_Unstoppable`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/stun/entities/`, including the tag registry.
