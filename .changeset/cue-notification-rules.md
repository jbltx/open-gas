---
'ugas': patch
---

[Changed] Gameplay Cue notifications are stated (§9.7, §12.3, §12.4).

- A cue's lifetime follows the count of active effect instances that carry its tag, not a granted tag's count.
- `Instant` effects send `Execute`; durational effects send `Add` and `Remove`; periodic effects also send `Execute` at each execution, after the `Add`.
- Queued `RunInSequence` instances count for no cue until they start; a `RunInMerge` sends nothing.
- `CueContext` is defined: cue tag, notification type, target, effect name, `Level`, `EffectContext`, tick time.
