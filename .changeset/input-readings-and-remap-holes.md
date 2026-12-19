---
'ugas': patch
---

[Fixed] Taps compare `release time <= press time + TapThreshold` and `second press time <= first release time + DoubleTapWindow`, and a long press clears a pending first tap at its release (§11.2). A composite slot is `1` while its input is nonzero (§11.5). A binding that is off gives no value, so an Action's value is that of a binding that is on, or zero (§11.10). A `Digital` or `Axis1D` binding takes no vector Device Input, and the reference checker reports one (§11.5). A remap that would put one input in two slots of a binding is refused with `"DuplicateInput"`; a `Swap` lists the swapped slots in `Conflicts` and `Changed` and releases them like any changed binding; a saved remap names its slot by content and `LoadMappings` drops the ones that no longer apply; `ResetToDefaults` covers every platform (§11.8).
