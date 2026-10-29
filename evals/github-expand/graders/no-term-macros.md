---
type: regex
pattern: '\\term\{|\{term='
match: not_contains
target: { source: file, path: variance.md }
---

No colorterms markup is left; GitHub cannot render it.
