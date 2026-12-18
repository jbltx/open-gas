---
'ugas': patch
---

[Changed] §11 input: a consuming binding hides its Device Inputs from other Actions' bindings of strictly lower binding Priority, and an Action turned off by hiding triggers no OnReleased; a hidden binding stays off until its input returns to zero. A binding is on when its value is nonzero after modifiers; each modifier is defined on a one-component value, with parameter defaults. Each player has one input buffer, configured per Action Set; the chapter says what enters it, and the buffer drains at each update, and clears on the first activation. HoldThreshold turns a binding on at an exact tick time. Action tags are metadata with no defined behaviour.
