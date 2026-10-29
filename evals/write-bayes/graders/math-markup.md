---
type: regex
pattern: '\\term\{[\w-]+\}\{'
match: contains
target: { source: file, path: bayes.qmd }
---

The equation uses `\term{key}{...}` markup.
