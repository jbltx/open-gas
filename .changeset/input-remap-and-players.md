---
'ugas': patch
---

[Changed] Remapping (§11.8) and local players (§11.9) settle what a runtime found open.

- **A remap** replaces the old input in every rebindable binding of the Action that uses it, in any slot, in every Action Set or in one, and may change the device. It must keep the number of components. It returns a `RemapResult` with the changed slots and the conflicts, and a `Swap` mode gives the old input to conflicting bindings.
- **A remapped binding** is released, then new, like a set that stops and starts being active.
- **Remaps belong to a local player**: each player has its own mapper, saves and loads.
- **A player that changes GC** releases its Actions without `OnReleased`, drops its holds and clears its buffer.
- **Several players** keep one call order; per-update steps run in ascending `PlayerIndex`.

**Breaking for runtimes**: a conforming runtime keeps remaps per local player and returns a `RemapResult` from `RemapBinding` instead of nothing.
