---
'ugas': patch
---

[Added] A curve is data: the new `curve` entity type (`schemas/curve.json`) holds the points that a `ScalableFloat` magnitude reads through `Curve` (§9.4.2).

- `Points` are objects with `In` and `Out`, in strictly ascending `In`, as `CurvePoints` already are on an input modifier. The curve is linear between two points and flat outside them. A runtime refuses a curve whose points are out of order.
- `Magnitude.Curve` names a `curve` by `Name`, and curve names are unique in a data set. The reference checker (`check_example_references.py` and `checkReferences` in `@ugas/spec`) reports a `Curve` that names none, a repeated name, and points that are not ascending.
- Curve tables are no longer an engine seam (§15.5). A data set that named a curve supplied by engine code now needs a `curve` document for it.
- The example `SimpleDamageEffect` scales with level through the new `DamageByLevel` example curve; it still deals 25 at level 1.
