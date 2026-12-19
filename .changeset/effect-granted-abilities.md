---
'ugas': patch
---

[Added] Abilities granted by an effect (§9.8): an effect instance makes one grant per `GrantedAbilities` entry when it becomes active, holds it while it runs, and removes it when it ends, after cancelling its attempts and before its modifiers and tags leave. Each instance holds its own grants under `RunInParallel`, a merge changes none, and a `RunInSequence` successor grants anew. The grant's level is its entry's. §4.5, §8.1, §8.6, §9.6 and §17.4 gain the matching sentences, and `AbilitySpec` gains `SourceEffect`. **For runtimes**: hold effect grants on the instance, refuse `RemoveAbility` on them, and follow the removal order of §9.8 rule 4.
