---
type: regex
pattern: 'tags:\s*\[statistics\]'
match: contains
target: { source: file, path: variance.md }
---

The note's other front matter survives the expand.
