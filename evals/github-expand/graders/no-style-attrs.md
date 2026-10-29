---
type: regex
pattern: "style="
match: not_contains
target: { source: file, path: variance.md }
---

Prose colors are inline math, not HTML spans; GitHub strips `style` attributes.
