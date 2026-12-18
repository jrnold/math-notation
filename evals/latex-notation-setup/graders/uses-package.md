---
type: regex
pattern: '\\usepackage(\[ml\])?\{jrnotation\}'
match: contains
target: { source: file, path: paper.tex }
---

The document loads the house package instead of defining the macros by hand.
