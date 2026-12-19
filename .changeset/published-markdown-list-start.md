---
'ugas': patch
---

[Fixed] The markdown of the `@ugas/spec` package numbers the §14.4 load steps from 0, as the source and its citations do. CI now installs pandoc 3.12, and the package build refuses an older pandoc, which dropped the start of a numbered list.
