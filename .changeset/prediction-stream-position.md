---
'ugas': patch
---

[Fixed] §9.5 rule 3 now says which stream position a replay restores: the position at the point the replay resumes from. An activation run again from its start draws from the start of its stream, as the behaviour corpus pins; an activation that is not run again keeps the raw-draw count recorded for the checkpoint frame. §13.4 now treats a seed that is not an unsigned 64-bit integer as a missing seed: the client does not predict that request.
