---
'ugas': patch
---

[Added] Only the authority makes grants (§13.7, §13.8). A predicted application of an effect with `GrantedAbilities` applies its modifiers and tags and makes no grant; the grants arrive with State under the authority's handles. Until then the ability is not granted on the client, and a runtime must not predict the grant to hide it. A predicted removal removes the instance's grants inside the speculation, and an installed State that no longer holds the instance drops its grants and their attempts with no cancellation or cue. The checkpoint and State carry each grant's handle and the handles each instance holds.
