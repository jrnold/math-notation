---
type: regex
pattern: '\\term\{|\\color|\\textcolor'
match: not_contains
target: { source: file, path: normal.tex }
---

The equation is not colored.
