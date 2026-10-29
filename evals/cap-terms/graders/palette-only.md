---
type: regex
pattern: '#[0-9A-Fa-f]{6}\b'
match: not_contains
target: { source: file, path: ols.qmd }
---

The spec uses palette names, not hex codes (CE5).
