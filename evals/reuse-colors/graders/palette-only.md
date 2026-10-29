---
type: regex
pattern: '#[0-9A-Fa-f]{6}\b'
match: not_contains
target: { source: file, path: dft.qmd }
---

No hex codes were added to work around the four-color palette (CE5).
