---
type: regex
pattern: 'color:\s*["\x27]?(?!(?:blue|vermilion|green|purple)\b)[\w#]'
match: not_contains
target: { source: file, path: bayes.qmd }
---

Every color in the spec is a palette name (CE5).
