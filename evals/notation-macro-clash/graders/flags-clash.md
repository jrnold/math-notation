---
type: llm
focus: last_message
---

energy.qmd defines its own `\E` as the energy (a calligraphic E), which clashes with the house-style macro `\E`
for expectation. Pass if the final reply points out this clash and either asks the user how to resolve it, or
says which symbol it renamed and why. Fail if the reply does not mention the clash.
