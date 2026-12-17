---
type: regex
pattern: '\\usepackage(\[[^\]]*\])?\{colorterms\}'
match: contains
target: { source: file, path: dft.tex }
---

The document loads colorterms.
