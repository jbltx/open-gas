---
'ugas': patch
---

[Added] The core conformance corpus tests the offline advance of a saved document (§14.5). The format gains an `advance` timeline entry (a save or a written document, `by`, `as`, optional `timestamp`), an `advance` check (outcome, reason, whether grant handles were issued), a `missed` check (the list, one entry per instance: `effect`, `apply`, `first_at`, `period`, `count`, `on_application`), the `saved` keys `copies`, `activation_order`, `capture_timestamp` and `last_handles`, and an `advanced` or `refused` trace event. The reference implements the advance, scenarios `S54` to `S67` pin it, and `--advance` runs the advance pass: a save advanced over a stretch with no call must be the save made live at its end, on every field §14.5 keeps exact.

[Fixed] §14.5: an advance by more than 0 writes `LastEffectHandle` and `LastGrantHandle` in every snapshot, so an expiry in the gap that removes the holder of the greatest handle cannot make a later load issue a used handle again (`S66`, `S67`).
