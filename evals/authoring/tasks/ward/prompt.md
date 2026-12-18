My hero has 100 Health, between 0 and MaxHealth, which is 100, and 50 Attack.

Two debuffs:

- Poisoned: 5 damage every second for 4 seconds, the first one second after it lands. Tag `State.Debuff.Poisoned`.
- Weakened: -20% Attack for 6 seconds. Tag `State.Debuff.Weakened`.

Ward lasts 5 seconds, with the tag `State.Buff.Warded`. No debuff can land on a warded hero: it fails and changes nothing. A debuff that is already on stays and keeps working.

Exploit Weakness removes 30 Health at once. It only lands on a hero that has at least one debuff, whichever it is. I will add more debuffs under `State.Debuff` later, and Exploit Weakness must work with them without being edited.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health`, `MaxHealth` and `Attack`
- effects `GE_Poisoned`, `GE_Weakened`, `GE_Ward` and `GE_ExploitWeakness`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/ward/entities/`, including the tag registry.
