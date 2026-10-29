---
type: regex
pattern: '#[0-9A-Fa-f]{6}\b'
match: not_contains
target: { source: file, path: bayes.qmd }
---

The spec uses palette names, not hex codes; the user did not ask for custom colors (CE5).
