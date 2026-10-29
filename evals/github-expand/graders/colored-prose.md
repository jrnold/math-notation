---
type: regex
pattern: '\\textcolor\{#[0-9A-Fa-f]{6}\}\{\\text\{'
match: contains
target: { source: file, path: variance.md }
---

The prose terms are colored with `\textcolor` in inline math.
