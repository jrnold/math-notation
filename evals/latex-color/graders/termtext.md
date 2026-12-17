---
type: regex
pattern: '\\termtext\{[\w-]+\}\{'
match: contains
target: { source: file, path: dft.tex }
---

The sentence names the terms with \\termtext (CE3).
