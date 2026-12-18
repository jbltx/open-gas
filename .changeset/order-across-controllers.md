---
'ugas': patch
---

[Fixed] The order of events at one instant covers every controller, not each one alone (§9.3 rule 4).

§9.3 rule 4 ordered the executions and expiries of one GC. With a magnitude read from another GC, the order across GCs can be seen, and it was not stated: a runtime that finished one controller before starting the next gave a result that depended on which was created first.

- **One clock.** GCs that can affect one another share one tick-time clock.
- **One order.** At one due time every periodic execution, on whichever GC, precedes every expiry; within each group, instances are processed in the order they became active, across all GCs. Waits due at one instant complete in the order they began waiting, whichever GCs own them (§10.7).
- **Engine scenario `E07`.** A buff expires on one controller at the instant a periodic execution on another reads it: the execution still sees the buff.
