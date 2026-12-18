---
'ugas': patch
---

[Changed] Client cancellation of a predicted attempt now ends the local activation (§8.8.5): its owned tag and presentation go, its cost and cooldown stay, and the cancel record is re-applied on replay and over any State that still shows the attempt active, until the request is past the watermark and State no longer shows it. Replay and the first prediction run every §8.3 activation check, and the attempt being replayed is not a conflict with itself (§13.8.5). The behaviour model gains an optional `blocked_by` on a node for the checks other than cost. New fixtures `N6-cancel-ends-local-activation`, `N6-cancel-wins`, `N2-replay-rechecks-blocking-state` and `N1-blocked-at-prediction`. **Breaking for adapters that compare `state`:** in `N5-reconnect-clears-identities` and `N3-numeric-representation` the cancelled attempt's tag is no longer in `state.tags` after `cancel`.
