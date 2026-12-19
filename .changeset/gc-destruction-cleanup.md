---
'ugas': patch
---

[Changed] The destruction of a GC is written step by step (§4.3). Attempts are ended in one attempt order, by start, across active and pending attempts (§8.6), and instances removed together go waiting first, then running, with no waiting instance starting (§9.6). A destruction requested inside an operation is carried out when the outermost open operation completes. Calls on a destroyed GC answer with their ordinary result, and none is an error.
