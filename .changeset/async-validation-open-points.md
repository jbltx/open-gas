---
'ugas': patch
---

[Fixed] Four points a runtime found open in asynchronous validation (§8.8) are stated.

- **Timeouts have an order (§8.8.1).** Several due timeouts are delivered in deadline order, then in the order their attempts became pending. A timeout is not a tick-time event: where one call advances both clocks, tick-time events are processed first.
- **The timeout is real time in milliseconds (§8.8.1)**, the adapter's default included. A runtime with no clock of its own takes the monotonic clock from its host.
- **A request names a grant by its handle (§8.8.1).** Nothing chooses between two grants of one ability.
- **The `async` behaviour model** takes `cost` as a request argument. Its README says an adapter may map each (ability, cost) pair to its own ability, and a test keeps the fixtures compatible with that. It also says the two `R4` fixtures need the `prediction` model.
