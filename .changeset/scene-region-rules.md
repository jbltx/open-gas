---
'ugas': patch
---

[Changed] Scenes and regions: a region evaluation is one instant, its order among the events of that instant is fixed, and evaluation instants are inputs of a run (§17.4, §9.3). Loading a scene ends with one evaluation (§18.3). Exits are decided at each region's turn and removed in application order. A scene with an authoring error is not loaded at all, a disabled placement is not instantiated, and unknown startup or region effect names are authoring errors (§18.2). Box orientation, the boundary note and the override wording are stated (§17.2, §17.4, §18.2). The scene schema now refuses a region `Filter` with `Affiliation` or `MaxResults`: only `RequireTags` and `ExcludeTags` are accepted there. `HalfExtents` components are at least 0.
