---
type: regex
pattern: '<span style="color:#[0-9A-Fa-f]{6}">'
match: contains
target: { source: file, path: variance.md }
---

Colored prose is an HTML span, which Obsidian renders (the default --prose html).
