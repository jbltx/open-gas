---
'ugas': patch
---

[Added] A UGAS YAML document must read the same under YAML 1.1 and YAML 1.2 (§1.3, Data Formats). Plain scalars that the two versions read differently, such as `yes`, `010`, `1:30` or `2001-12-14`, must be quoted. `scripts/check_yaml_portability.py` enforces it in CI.
