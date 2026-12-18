---
'ugas': patch
---

[Fixed] Client prediction: a replay re-ends a cancelled attempt right after re-activating it, ending again is the full local end of §8.6, a pending async request under a cancelled attempt is locally Cancelled, a replay emits no cues of its own (looping cues follow the net count), and State lists active and pending attempts with their `(Base, Sub)`.
