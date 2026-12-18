---
'ugas': patch
---

[Fixed] The run trace format states four points about positions, regions and scenes.

- A state has `position` whenever its controller has an anchor, also outside scenes.
- `regions` changes at the `entered` and `left` events.
- A `scene` observation is `{"loaded": true}` for a scene that loads.
