---
type: regex
pattern: '\\defterm\{[\w-]+\}\{ct-(blue|vermilion|green|purple)\}'
match: contains
target: { source: file, path: dft.tex }
---

Terms are defined with palette colors (CE5).
