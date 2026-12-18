---
'ugas': patch
---

[Fixed] A refused grant does not stop a controller from being created, and `@ugas/spec` exports the task classes.

§10.7 and §8.3 say a runtime refuses to grant some abilities, and did not say what becomes of a controller whose configuration lists one. A runtime could fail the whole controller, so one unimplemented task took down scenarios that never touch the ability.

- **A refused grant (§4.3).** The GC is created without that ability, the runtime reports the ability and the reason, and activating it fails the Granted check. `GrantAbility` returns an invalid handle.
- **An unknown type (§10.7).** A runtime cannot tell an unimplemented extension task from a mistyped name. An authoring tool that knows a title's extension tasks SHOULD report every other type.
- **`@ugas/spec`.** `CORE_TASK_TYPES`, `PRESENTATION_TASK_TYPES` and `taskClass(type)`, so a tool can tell a core or presentation task from anything else.
