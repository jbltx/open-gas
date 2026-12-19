---
'ugas': patch
---

[Changed] An offline advance of a save (§14.5) now has a stated contract: the advanced document is the capture of a world loaded from the save and run for the elapsed time with no call, except that periodic executions are listed instead of made, so its structure is that of live play and its values are those of the capture. An advanced document always loads: the advance removes every `CurrentValue` copy once a record ended or started. Records that start at one instant follow the order in which their predecessors became active, and the list of missed executions has one entry per instance, executions on application included. `CaptureTimestamp` is set to the reading the caller gives, or removed.
