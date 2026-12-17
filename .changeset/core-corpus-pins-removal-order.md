---
'ugas': patch
---

[Added] Four core conformance scenarios pin where an explicit removal falls within one instant (§9.3 rule 6): `P14` (an effect removed at the instant of an execution does not execute at it), `P15` (a removal at the instant of expiry comes first: no last execution, no expiry), `B14` (an Instant write at the instant a buff is removed is made under the buff) and `X19` (an instance removed at the instant it was applied exists for every application of that instant). The corpus is now 86 scenarios. A runtime that processes removals before the applications of an instant, or after its executions, now fails.
