My hero has 100 MaxHealth, 100 Health and 10 Armor. Health stays between 0 and MaxHealth.

Two permanent upgrades can be bought, any number of times. Toughness raises MaxHealth by 20% for good: taking it twice gives 100, then 120, then 144. Iron Skin adds 5 Armor for good. Neither is something that can be removed or that runs out, and neither changes Health.

Use these names:

- attribute set `HeroAttributes`, with the attributes `Health`, `MaxHealth` and `Armor`
- effects `GE_Toughness` and `GE_IronSkin`
- controller `GC_Hero`

Write the entity files as YAML under `ugas/upgrade/entities/`.
