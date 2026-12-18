---
'ugas': patch
---

[Fixed] The GC identifier that breaks ties in spatial queries is defined: creation order (§17.2).

§17.2 and §17.3 broke ties "by GC identifier" without saying what that is, so `Nearest` with two targets equally near could differ between runtimes.

- **GC identifier (§17.2).** The GC's position in the creation order of its world. A scene creates its placements in declaration order, so among placed instances it is placement order. On a networked title the order is the authority's, and a restored world keeps it.
- **Target selection (§10.8).** With an unbounded range no distance is measured: a supplied target is selected even without an anchor, and the nearest candidate is selected at any distance. Of two candidates equally near, the one created first is selected.
- **Engine scenario `E08`.** A hero between two rivals at the same distance hits the one declared first.
