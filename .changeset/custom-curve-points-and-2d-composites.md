---
'ugas': patch
---

[Added] A `Custom` response curve reads its `CurvePoints` in ascending `In`, linear between two points and flat outside them; one point makes it constant (§11.6). `In` and `Out` are required on each point. The reference checker reports `Forward` or `Backward` set on a composite binding of an `Axis2D` action (§11.5), and `CurvePoints` of an input modifier that repeat an `In` (§11.6).
