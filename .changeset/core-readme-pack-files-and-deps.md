---
'ugas': patch
---

[Fixed] `conformance/core/README.md` and `genres/README.md` say that a pack entity file may hold several entities as YAML documents separated by `---` (23 of the 256 shipped files do), so a consumer reads every document and finds entities by `$schema` and `Name`. The core README also names the runner's Python dependencies, `PyYAML` and `jsonschema`. Both gaps were reported by the first runtime to consume the corpus, whose importer had merged the documents of such a file.
