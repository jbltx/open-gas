---
'ugas': patch
---

[Changed] The position of a GC in its world's creation order is now called creation order, not GC identifier, and it is only an order. The identity of a GC is defined once, in §4.2. A prediction checkpoint and a State name another GC by a reference that does not shift when a GC is destroyed (§13.8.3, §13.8.6).
