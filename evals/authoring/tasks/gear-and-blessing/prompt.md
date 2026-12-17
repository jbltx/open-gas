My fighter has 100 Attack.

- A sword gives +20 Attack for as long as it is equipped.
- Rage gives +50% Attack for 10 seconds. The percentage counts the sword.
- A blessing gives +7 Attack for 10 seconds. It comes on top of everything else: no percentage ever scales it.

With the sword, rage and the blessing together, Attack is 187. When they are gone, Attack is 100 again.

Use these names:

- attribute set `FighterAttributes`, with the attribute `Attack`
- effects `GE_Sword`, `GE_Rage` and `GE_Blessing`
- controller `GC_Fighter`

Write the entity files as YAML under `ugas/gear/entities/`.
