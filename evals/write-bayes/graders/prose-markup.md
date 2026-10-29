---
type: regex
pattern: '\]\{term=[\w-]+\}'
match: contains
target: { source: file, path: bayes.qmd }
---

The prose names terms with `[words]{term=key}` spans (CE3).
