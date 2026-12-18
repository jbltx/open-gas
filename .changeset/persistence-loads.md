---
'ugas': patch
---

[Changed] Spec §14.4 — a load is all or nothing and says why it refused.

- New step 0: a load checks the whole document before it changes anything. A refused load leaves the GC exactly as it was.
- New §14.4.1 names six reasons: `unsupported-version`, `malformed`, `unknown-reference`, `content-mismatch`, `dependency-cycle`, `value-mismatch`. The table order is the order a runtime SHOULD check in; any reason that applies is a correct report.
- Step 6 is now a MUST: a `CurrentValue` copy that does not come back within the runtime's tolerance refuses the load. The copies are optional, so a title that patches balance leaves them out or strips them.
- The restored state is checked once for a dependency cycle (§9.4.2).
- A restore replaces the state of the GC: activations in progress end with no event.

**Breaking for runtimes that persist state**: a load that used to warn, skip an unknown attribute or effect, or discard a record now refuses the whole document and changes nothing.
