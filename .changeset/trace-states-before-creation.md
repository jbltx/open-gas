---
'ugas': patch
---

[Fixed] A run trace with several controllers says what `states` holds for a controller that is not created yet: its `initial_states` entry. Controllers are created in declared order, each with its startup effects, so the startup events of one come before the next exists.
