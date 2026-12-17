---
type: regex
pattern: 'filters:[\s\S]*notation'
match: contains
target: { source: file, path: ate.qmd }
---

The front matter enables the notation filter, so the macros render.
