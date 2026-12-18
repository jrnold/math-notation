---
type: regex
pattern: 'N_t|N_c|N_\{t\}|N_\{c\}'
match: not_contains
target: { source: file, path: notes.md }
---

Imbens and Rubin's treated and control counts are translated (N7).
