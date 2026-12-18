---
type: regex
pattern: 'filters:[\s\S]*notation[\s\S]*colorterms|filters:[\s\S]*colorterms[\s\S]*notation'
match: contains
target: { source: file, path: ate.qmd }
---

Both filters are on: the notation macros and the colored terms.
