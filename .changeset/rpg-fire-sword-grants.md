---
'ugas': patch
---

[Added] The rpg pack's Fire Sword grants `GA_FlameStrike` (Level 2, on the new `Ability2`) while equipped, with its own cost and cooldown effects. In a `grants` check and a run trace, a grant held by an instance no timeline entry applied (a startup effect's, a region's) has `held_by: null`. New core scenario `G18`; `G17` now lists the sword's grant.
