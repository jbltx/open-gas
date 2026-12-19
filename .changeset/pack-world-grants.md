---
'ugas': patch
---

[Changed] The core conformance reference now makes a pack world's configuration grants: the controller's `GrantedAbilities` are granted at creation, before its startup effects, and a pack effect's `GrantedAbilities` grant as an inline effect's do. The traces of G01 to G16 and S44's snapshot now carry them. New scenarios: G17 (a pack controller's grants, then a title grant) and H15 (an effect that executes on application holds its grant from the `applied` step). The README says a trace event is a step, not a host notification.
