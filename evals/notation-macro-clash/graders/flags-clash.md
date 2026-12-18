---
type: llm
focus: last_message
---

temperature.qmd defines its own `\T` as the room temperature, which clashes with the house-style macro `\T` for
the transpose. Pass if the final reply points out this clash and either asks the user how to resolve it, or says
which symbol it renamed and why. Fail if the reply does not mention the clash.
