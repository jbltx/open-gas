---
'ugas': patch
---

[Added] The core conformance format loads a document written in a scenario (§14.4, §14.4.1). A `load` timeline entry gives a `GCSnapshot` inline; a `load` check asserts the outcome (`loaded`, or `refused` with its reason), and the trace has one `loaded` or `refused` event. The reference makes the checks of §14.4 step 0, and a refused load changes nothing. Series S gains S13 (a hand-written snapshot loads onto a later clock), S20 to S43 (one scenario per refusal rule one controller can show, each document with exactly one fault) and S44 (a pack world saves the attributes it keeps). The README says that a restore and a load are made in place, and the `saved` check compares the attributes of each set. `schemas/README.md` shows a current controller configuration in place of a snapshot-shaped example.
