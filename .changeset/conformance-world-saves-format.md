---
'ugas': patch
---

[Added] The engine conformance format writes world saves (§14.6): in a scenario with a scene a `save` captures the world, a `restore` or a `load` replaces it, and an `advance` advances it as one document. A scenario with several controllers and no scene saves one controller alone with `controller` on its `save`. A `saved` check reads a world save whole (`time`, `instances`, `order`, `copies`, `capture_timestamp`) or one instance's snapshot with `controller` and `regions`; an expected record may hold `SourceLastValues` and `CapturedAttributes` and leave out `InstigatorGC`; a `missed` entry has `owner`. The reference refuses both kinds by name, and with `--results` checks a reported world save. A scenario id takes three digits past 99.
