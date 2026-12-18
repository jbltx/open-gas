---
'ugas': patch
---

[Changed] §11 input: a consuming binding hides its Device Inputs from other Actions' bindings of strictly lower binding Priority, and a hidden Action turns off without OnReleased. A binding is on when its value is nonzero after modifiers; each modifier is defined on a one-component value, with parameter defaults. The input buffer is per Action Set only, says what enters it, drains at each update, and clears on the first activation. HoldThreshold turns a binding on at an exact tick time. Action tags are metadata with no defined behaviour.
