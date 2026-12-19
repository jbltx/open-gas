---
'ugas': patch
---

[Added] A runtime's adapter can take part in the advance pass of the core conformance runner: `--advance-corpus DIR` writes the rewritten scenarios, and `--results observed.json --advance` compares the runtime's advanced documents with its own live saves. An `executions`, `saved` or `missed` check may hold `"report": true` in place of its asserted values.
