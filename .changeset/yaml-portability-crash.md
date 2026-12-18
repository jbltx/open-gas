---
'ugas': patch
---

[Fixed] `scripts/check_yaml_portability.py` no longer crashes on a plain scalar that YAML 1.1 resolves as a number or a timestamp but cannot convert, such as `0b_`, `0x_` or `2001-13-45`. It reports it as not portable.
