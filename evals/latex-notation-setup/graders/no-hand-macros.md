---
type: regex
pattern: '\\(re)?newcommand\{?\\(E|var|T)\b'
match: not_contains
target: { source: file, path: paper.tex }
---

The macros come from jrnotation.sty, not new definitions in the document.
