---
type: regex
pattern: 'filters:[\s\S]*colorterms'
match: contains
target: { source: file, path: bayes.qmd }
---

The front matter enables the colorterms filter.
