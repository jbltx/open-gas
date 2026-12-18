---
'ugas': patch
---

[Changed] §11.4 defines the names of Keyboard, Mouse, Gamepad and Gyro inputs as a closed catalogue, and the input mapping schema enforces it.

The section called Device Inputs "canonical" and "a finite catalogue" but listed only examples, so each implementation had to invent the rest. The genre packs write the digit row as `Key.1`; the first JavaScript runtime chose `Key.Digit1`. A Mapping written for one would bind nothing in the other.

- 133 names: 99 keys, 9 mouse inputs, 22 gamepad inputs, 3 gyro axes.
- A key is named by its position on a US QWERTY layout, not by the character it types.
- On these devices a gesture is not an input: a double click is the Action's `TriggerBehavior`. The puzzle pack's `Mouse.LeftButton.Double` becomes `Mouse.LeftButton`, on an action that already declares `OnDoubleTap`.
- `Touch` identifiers keep the notation but are not catalogued in this version. Other hardware, and keys outside the catalogue, use `Device: Custom`.
- `scripts/check_device_inputs.py` fails when §11.4 and the schema disagree.

**Breaking for authored data:** a `Keyboard`, `Mouse`, `Gamepad` or `Gyro` input outside the catalogue no longer validates.
