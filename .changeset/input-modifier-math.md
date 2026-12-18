---
'ugas': patch
---

[Changed] Tap timing, modifier math on vectors, composites and one value per Action are stated (§11).

**Breaking for runtimes**: `DeadZone` now rescales the band between `InnerThreshold` and `OuterThreshold` to a continuous 0 to 1 output instead of clamping, `ResponseCurve` applies to a vector's length and keeps its direction, `TriggerThreshold` and `Clamp` apply per component, an Action with several bindings on takes the value of the highest-priority one instead of any sum, and a vector Device Input changes all its components in one call.

- **Taps.** `OnTap` triggers at the release when it comes at most `TapThreshold` after the press; `OnDoubleTap` pairs taps within `DoubleTapWindow` and starts over after it triggers.
- **Vector values.** One formula per modifier covers one, two and three components; `Sensitivity` gains `MultiplierZ`, and `SwizzleOrder` is limited to the orders of `XYZ`, `XY` and `YX`.
- **Composites.** X is `Right - Left`, Y `Up - Down`, Z `Forward - Backward`, scaled to length 1; `Forward` and `Backward` are for `Axis3D` only.
