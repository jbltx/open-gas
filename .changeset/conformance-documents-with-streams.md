---
'ugas': patch
---

[Fixed] The core conformance runner accepts a runtime's saved documents that carry a `Stream` (§14.3.6) and checks them for form (§14.4.1), so the advance pass runs on such a runtime's observations; the snapshot's `Stream` is compared as a field an advance keeps.
