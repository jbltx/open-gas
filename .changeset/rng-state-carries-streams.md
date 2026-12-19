---
'ugas': patch
---

[Changed] An authoritative update's State carries the activation stream of each active attempt and the effect stream of each instance it lists, each on its holder, and not the controller stream (§13.8.6). Installing State replaces the client's stream positions for those holders. The authority may leave a stream out; the client then does not run that holder's Execution Calculations and takes their results from a later update. A checkpoint's "Random streams" row holds every stream the runtime has for the GC (§13.8.3).

**Breaking for runtimes** that predict and run Execution Calculations: install the stream positions State carries, and do not run a calculation whose stream State left out.
