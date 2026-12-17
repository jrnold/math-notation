---
type: regex
pattern: 'notation-profile:\s*ml'
match: not_contains
target: { source: file, path: cate.qmd }
---

A causal note that uses an ML model stays in the house style, not the ML profile (N14).
